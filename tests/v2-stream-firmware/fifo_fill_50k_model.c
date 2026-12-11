/* Native CDC seam: ordered 384-byte FIFO, real runtime admission function and
 * real core, encoder, mode table and queue. No timing or USB PHY is modeled. */
#include "protocol/mt_live_device.h"
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define CHECK(x) do { if (!(x)) { fprintf(stderr, "line %d: %s\n", __LINE__, #x); exit(1); } } while (0)
enum { FIFO_SIZE = 384, DATA = 152 };
typedef struct { mt_live_device device; unsigned initialized, in_step, writer_active; } mt_live_runtime;
typedef struct { int entered; } mt_usb_scope;
static mt_live_runtime owner;
static mt_live_device *const device = &owner.device;
static uint8_t fifo[FIFO_SIZE], wire[4096];
static size_t queued, received;
static int admitted, split, overreport;

#if TEST_STAGED_GUARD
/* Exact production endpoint type, status array and read-only predicate. The
 * model supplies their contents and makes no claim about peripheral timing. */
typedef struct { unsigned unused; } tu_fifo_t;
enum { TUSB_DIR_IN = 1 };
#include "staged.inc"
static tu_fifo_t cdc_fifo;
static xfer_ctl_t *const in = &xfer_status[2][TUSB_DIR_IN];
static void completed_transfer(void) {
    *in = (xfer_ctl_t){.max_packet_size = 64, .ff = &cdc_fifo, .total_len = 307, .queued_len = 307};
}
static void check_staged_guard(void) {
    memset(xfer_status, 0, sizeof xfer_status);
    completed_transfer();
    for (unsigned total = 0; total <= 385; ++total) {
        for (unsigned copied = 0; copied <= 385; ++copied) {
            in->total_len = total;
            in->queued_len = copied;
            xfer_ctl_t previous = *in;
            CHECK(mt_usb_fsdev_cdc_in_fully_staged() == (total && total <= 384 && total == copied));
            CHECK(!memcmp(&previous, in, sizeof previous));
        }
    }
    for (unsigned total = 386; total <= UINT16_MAX; ++total) {
        in->total_len = in->queued_len = (uint16_t)total;
        CHECK(!mt_usb_fsdev_cdc_in_fully_staged());
    }
    completed_transfer();
    for (unsigned ep = 0; ep < CFG_TUD_ENDPPOINT_MAX; ++ep) {
        xfer_status[ep][0] = xfer_status[ep][1] = *in;
    }
    for (unsigned size = 0; size <= 65; ++size) {
        in->max_packet_size = size; CHECK(mt_usb_fsdev_cdc_in_fully_staged() == (size == 64));
    }
    completed_transfer(); in->ff = NULL; CHECK(!mt_usb_fsdev_cdc_in_fully_staged());
    completed_transfer(); in->buffer = fifo; CHECK(!mt_usb_fsdev_cdc_in_fully_staged());
    completed_transfer();
}
#endif

static int mt_usb_bridge_app_enter(mt_usb_scope *s) { return s->entered = admitted; }
static void mt_usb_bridge_leave(mt_usb_scope *s) { CHECK(s->entered); }
static int usable(mt_live_runtime *r) { return r == &owner && admitted; }
static uint32_t tud_cdc_n_write_available(unsigned itf) {
    CHECK(!itf);
    return (uint32_t)(FIFO_SIZE - queued);
}
static size_t tud_cdc_n_write(unsigned itf, const void *bytes, uint32_t length) {
    CHECK(!itf && owner.writer_active && length <= FIFO_SIZE - queued);
    memcpy(fifo + queued, bytes, length);
    queued += length;
    return (size_t)length + (unsigned)overreport;
}
#include "writer.inc"

static void drain(size_t length) {
    CHECK(length <= queued && length <= sizeof wire - received);
    memcpy(wire + received, fifo, length);
    received += length;
    queued -= length;
    memmove(fifo, fifo + length, queued);
}
static void step(void) {
    mt_live_tx_ticket t;
    CHECK(mt_live_device_prepare_tx(device, &t) != MT_LIVE_TX_ERROR);
    CHECK(mt_live_device_step_prepared(device, &t));
}
static uint64_t clock_ms(void *ctx) { CHECK(ctx == &owner); return 100; }
static int start(void *ctx, uint32_t gen) { return ctx == &owner && gen == 3; }
static void stop(void *ctx, mt_live_snapshot *s) {
    CHECK(ctx == &owner);
    *s = (mt_live_snapshot){.hardware_off = 1};
}
static int isolate(void *ctx) { return ctx == &owner && !owner.writer_active; }
static void command(uint8_t type, uint8_t seq, uint32_t arg) {
    mt_wire_message m = {.type = type, .session = type == 1 ? 0u : 41u,
                         .sequence = seq, .request = seq};
    if (type == 1) { m.payload_length = 12; m.payload[0] = (uint8_t)arg; m.payload[8] = 1; }
    else if (type != 2) { m.payload_length = 4; m.payload[0] = (uint8_t)arg; }
    uint8_t frame[MT_WIRE_FRAME_MAX];
    size_t length;
    CHECK(mt_wire_encode_revision(&m, 0, 3, frame, sizeof frame, &length) == MT_WIRE_OK);
    CHECK(mt_live_device_receive(device, frame, length));
}
static void active(void) {
    mt_live_io io = {.context = &owner, .clock_ms = clock_ms, .start = start, .quiesce = stop,
                     .write = live_write, .isolate_tx = isolate, .transaction_bound_ms = 1,
                     .firmware_build = split ? 0x5632534fu : 0x5632534eu};
    owner = (mt_live_runtime){.initialized = 1, .in_step = 1};
    admitted = 1; overreport = 0; queued = received = 0;
    CHECK(mt_live_device_init(device, &io));
    command(1, 1, 41); step(); drain(queued);
    command(2, 2, 0); step(); drain(queued);
    command(8, 3, 1); step(); drain(queued);
    CHECK(device->state == MT_LIVE_STREAMING);
    received = 0;
}
static int offer(unsigned index) {
    uint16_t codes[128];
    for (unsigned i = 0; i < 128; ++i)
        codes[i] = (uint16_t)(0x0850u + (index + i) % 13u);
    return mt_live_device_offer(device, index, codes, 128);
}
/* This is the observed 307/77 case. First DATA is already in the modeled FIFO.
 * No prefix, CRC or queue ownership may advance on a partially accepted frame. */
static void setup_pressure(void) {
    active();
    CHECK(offer(0)); step();
    CHECK(queued == 307 && device->prefix_end == 128);
    uint32_t crc = device->prefix_crc_state;
    for (unsigned block = 1; block <= 4; ++block) {
        CHECK(offer(128 * block));
        step();  /* Normal DMA half: keep whole frames at every depth up to four. */
        CHECK(queued == 307 && device->tx_offset == 0 && device->queue.used == block);
        CHECK(device->prefix_end == 128 && device->prefix_crc_state == crc);
    }
    CHECK(offer(5 * 128));
#if TEST_STAGED_GUARD
    completed_transfer(); in->queued_len = 256;
    step();
    CHECK(queued == 307 && device->tx_offset == 0 && device->prefix_crc_state == crc);
    CHECK(device->prefix_end == 128 && device->queue.used == 5);
    in->queued_len = 307;
#endif
    step();
    CHECK(queued == (split ? FIFO_SIZE : 307));
    CHECK(device->tx_length == 307 && device->tx_offset == (split ? 77 : 0));
    CHECK(device->prefix_end == 128 && device->queue.used == 5 && device->prefix_crc_state == crc);
}
static void check_admission(void) {
    active();
    for (unsigned block = 0; block < 5; ++block) CHECK(offer(128 * block));
    mt_live_tx_ticket ticket;
    CHECK(mt_live_device_prepare_tx(device, &ticket) == MT_LIVE_TX_PREPARED);
    CHECK(device->tx_length == 307);
    for (size_t free_bytes = 0; free_bytes <= FIFO_SIZE; ++free_bytes) {
#if TEST_STAGED_GUARD
        /* Shared FIFO still contains 51 old bytes. Partial admission must wait.
         * A whole offer that fits retains the original runtime behavior. */
        in->queued_len = 256; queued = FIFO_SIZE - free_bytes;
        CHECK(live_write(&owner, device->tx, 307) == (free_bytes >= 307 ? 307u : 0u));
        in->queued_len = in->total_len;
#endif
        queued = FIFO_SIZE - free_bytes;
        size_t expected = free_bytes >= 307 ? 307 : 0;
        if (split && free_bytes >= 64 && free_bytes <= 307 - 64) expected = free_bytes;
        CHECK(live_write(&owner, device->tx, 307) == expected);
        CHECK(queued == FIFO_SIZE - free_bytes + expected);
    }
    /* Only the very first bounded offer may split; an in-flight suffix, other
     * modes and parked control work retain whole-offer semantics. */
    for (unsigned mode = 2; mode <= 5; ++mode) {
        device->mode = device->tx_mode = (uint16_t)mode;
        queued = 307; CHECK(!live_write(&owner, device->tx, 307));
    }
    device->mode = device->tx_mode = 1;
    unsigned *blocked[] = {&device->want_start, &device->want_caps, &device->want_error,
                           &device->want_end, &device->want_ack, &device->stop_seen};
    for (size_t i = 0; i < sizeof blocked / sizeof blocked[0]; ++i) {
        *blocked[i] = 1; CHECK(!live_write(&owner, device->tx, 307)); *blocked[i] = 0;
    }
    device->state = MT_LIVE_DRAINING; CHECK(!live_write(&owner, device->tx, 307));
    device->state = MT_LIVE_STREAMING;
    device->tx_revision = 2; CHECK(!live_write(&owner, device->tx, 307)); device->tx_revision = 3;
    device->tx_count = 127; CHECK(!live_write(&owner, device->tx, 307)); device->tx_count = 128;
    device->tx_type = 153; CHECK(!live_write(&owner, device->tx, 307)); device->tx_type = DATA;
    device->tx_offset = 77; CHECK(!live_write(&owner, device->tx + 77, 230));
    admitted = 0; queued = 0; CHECK(!live_write(&owner, device->tx + 77, 230));
}
static void impossible_accept_count(void) {
    if (!split) return;
    active(); CHECK(offer(0)); step();
    for (unsigned block = 1; block <= 5; ++block) CHECK(offer(128 * block));
    overreport = 1;   /* CDC claims 78 when only 77 were handed to it. */
    mt_live_tx_ticket ticket;
    CHECK(mt_live_device_prepare_tx(device, &ticket) == MT_LIVE_TX_PREPARED);
    CHECK(!mt_live_device_step_prepared(device, &ticket));
    CHECK(device->state == MT_LIVE_FAULT && !device->last_write_known &&
          device->prefix_end == 128 && device->needs_delimiter);
}
static void save_trace(const char *name) {
    FILE *f = fopen(name, "wb");
    CHECK(f && fwrite(wire, 1, received, f) == received && !fclose(f));
}
static void clean_stop(void) {
    setup_pressure();
    command(5, 4, 3);
    CHECK(device->state == MT_LIVE_DRAINING);
    if (split) {
        drain(229); step();  /* 230 remaining: must still wait. */
        CHECK(device->tx_offset == 77 && device->prefix_end == 128);
        drain(1);
    } else drain(307);
    step();
    CHECK(device->prefix_end == 256 && device->queue.used == 4 && !device->tx_length);
    drain(queued);
    for (unsigned block = 2; block <= 5; ++block) {
        step(); drain(queued);
        CHECK(device->prefix_end == 128 * (block + 1) && device->queue.used == 5 - block);
    }
    step(); drain(queued); step(); drain(queued);
    CHECK(device->state == MT_LIVE_NEEDS_HELLO && !device->first_reason);
    save_trace("stop.bin");
}
static void hello_mid_frame(void) {
    setup_pressure(); command(1, 1, 42);
    CHECK(device->state == MT_LIVE_HELLO_PENDING);
    drain(queued); step(); drain(queued);
    if (split) { step(); drain(queued); }
    CHECK(device->state == MT_LIVE_STOPPED && device->nonce == 42 && !device->prefix_end);
    save_trace("hello.bin");
}
static void loss_mid_frame(void) {
    setup_pressure();
    mt_live_device_transport_lost(device);
    CHECK(device->state == MT_LIVE_FAULT && device->prefix_end == 128 && device->needs_delimiter);
    /* Keep the accepted bytes visible: even if some reach the host just
     * before loss, the next HELLO cannot turn an old prefix into valid DATA. */
    drain(queued); command(1, 1, 42); step(); drain(queued); step(); drain(queued);
    CHECK(device->nonce == 42 && device->state == MT_LIVE_STOPPED);
    save_trace("loss.bin");
}
static void queue_overflow(void) {
    setup_pressure();
    for (unsigned block = 6; block <= 8; ++block) CHECK(offer(block * 128));
    CHECK(device->queue.used == 8 && !offer(9 * 128) && device->first_reason == 1);
    for (unsigned turn = 0; turn < 16 && device->state != MT_LIVE_TERMINAL; ++turn) {
        drain(queued); step();
    }
    drain(queued);
    CHECK(device->state == MT_LIVE_TERMINAL && device->prefix_end == 9 * 128 && !device->queue.used);
    save_trace("overflow.bin");
}
int main(int argc, char **argv) {
    CHECK(argc == 2);
    split = !strcmp(argv[1], "SO");
#if TEST_STAGED_GUARD
    check_staged_guard();
#endif
    check_admission();
    impossible_accept_count();
    clean_stop();
    hello_mid_frame();
    loss_mid_frame();
    queue_overflow();
    return 0;
}
