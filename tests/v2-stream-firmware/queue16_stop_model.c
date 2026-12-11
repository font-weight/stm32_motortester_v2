/* Appended to the logical MMIO/CEN fixture; the real adapter and protocol
 * are linked. A stalled USB writer accepts nothing until STOP is received. */
#include "mt_live_adc.h"
#include "mt_stream_progress.h"

/* Exercise the core part of the exact diagnostic snapshot. The USB mock
 * declines entry, as can happen after a lifecycle loss. */
volatile mt_stream_progress_record mt_stream_progress;
typedef struct {unsigned active;} mt_usb_scope;
static uint32_t mt_usb_bridge_lock(void) {return 0;}
static void mt_usb_bridge_unlock(uint32_t key) {(void)key;}
static void mt_gate_freeze(void) {}
static int mt_usb_bridge_app_enter(mt_usb_scope *scope) {(void)scope;return 0;}
static void mt_usb_bridge_leave(mt_usb_scope *scope) {(void)scope;}
static uint32_t tud_cdc_n_write_available(unsigned channel) {(void)channel;return 0;}
static int mt_usb_fsdev_irq_held(void) {return 0;}
static int mt_usb_fsdev_ctr_deferred(void) {return 0;}
static int tud_task_event_ready(void) {return 0;}
#include "queue_snapshot.inc"

static mt_live_device dev;
static mt_live_adc adapter;
static FILE *wire_output;
static unsigned room;
static uint64_t ms;
static uint64_t clock_ms(void *context) { (void)context; return ms; }
static int start(void *context, uint32_t generation) { (void)context; return generation != 0; }
static int isolate(void *context) { (void)context; return 1; }
static size_t emit(void *context, const uint8_t *data, size_t count) {
    (void)context;
    if (!room) return 0;
    size_t accepted = count > room ? room : count;
    CHECK(fwrite(data, 1, accepted, wire_output) == accepted);
    return accepted;
}
static void quiesce(void *context, mt_live_snapshot *snapshot) {
    (void)context;
    mt_live_adc_quiesce(&adapter, snapshot);
}
static uint16_t sample(uint64_t index) { return (uint16_t)((index*17+9) & 4095u); }
static void configure(unsigned mode) {
    setup(4);
    CHECK(mt_adc_dma_profile_ready(&driver,(uint16_t)mode));
    CHECK(mt_adc_dma_start_transaction(&driver,&guard,transaction)==MT_ADC_DMA_OK);
    driver.last_poll_us=adc_now(NULL);
    driver.last_progress_us=driver.last_poll_us;
    adapter=(mt_live_adc){.driver=&driver,.clock=&clock_state,.device=&dev,.initialized=1};
    mt_live_io io={.clock_ms=clock_ms,.start=start,.quiesce=quiesce,.write=emit,
                   .isolate_tx=isolate,.transaction_bound_ms=1,.firmware_build=MT_TEST_FIRMWARE_BUILD};
    CHECK(mt_live_device_init(&dev,&io));
    /* State immediately after a successful START/ACK. */
    dev.state=MT_LIVE_STREAMING; dev.mode=(uint16_t)mode; dev.revision=3;
    dev.nonce=41; dev.generation=3; dev.rx_next=4; dev.last_request=3;
    dev.tx_next=4; dev.prefix_crc_state=UINT32_MAX;
    mt_sample_queue_init(&dev.queue,0);
    room=0; ms=1;
}
static void command(unsigned type, unsigned id) {
    mt_wire_message msg={.type=(uint8_t)type,.sequence=type==1?1:4,.request=type==1?1:4};
    if(type==1) {msg.payload_length=12; msg.payload[0]=42; msg.payload[8]=(uint8_t)id;}
    else {msg.session=41; msg.payload_length=4; msg.payload[0]=(uint8_t)id;}
    uint8_t frame[MT_WIRE_FRAME_MAX]; size_t length;
    CHECK(mt_wire_encode_revision(&msg,0,3,frame,sizeof frame,&length)==MT_WIRE_OK);
    CHECK(mt_live_device_receive(&dev,frame,length));
}
static void push_blocks(unsigned blocks) {
    uint16_t samples[128];
    for(unsigned b=0;b<blocks;b++) {
        for(unsigned i=0;i<128;i++)samples[i]=sample(b*128+i);
        CHECK(mt_live_device_offer(&dev,b*128,samples,128));
    }
    CHECK(dev.queue.used==blocks);
}
static void set_frozen(unsigned blocks, unsigned count) {
    unsigned first=blocks*128, pos=first%1024;
    CHECK(pos==0 || pos==512);
    driver.first_sample_index=first;
    driver.next_half=pos!=0;
    for(unsigned i=0;i<1024;i++)driver.dma_samples[(pos+i)%1024]=sample(first+i);
    unsigned left=1024-((pos+count)%1024);
    *reg(0x40020000u)=count>=512?(pos?2u:4u):0u;
    *reg(0x4002000cu)=left;
}
static void run_case(unsigned mode,unsigned blocks,unsigned tail,const char *name) {
    char filename[80];
    snprintf(filename,sizeof filename,"%u-%s.bin",mode,name);
    wire_output=fopen(filename,"wb"); CHECK(wire_output);
    configure(mode); push_blocks(blocks); set_frozen(blocks,tail);
    if(!strcmp(name,"overrun")) {
        uint16_t next[128]={0};
        CHECK(!mt_live_device_offer(&dev,blocks*128,next,128));
        CHECK(dev.first_reason==1 && !dev.frozen_remaining && dev.queue.sealed);
    } else {
        if(!strcmp(name,"invalid"))driver.dma_samples[(blocks*128)%1024]=4096;
        command(5,3);
        CHECK(dev.hardware_off && dev.state==MT_LIVE_DRAINING);
        if(!strcmp(name,"invalid"))CHECK(dev.first_reason==2 && !dev.frozen_remaining);
        else {
            CHECK(!dev.first_reason);
            unsigned free_blocks=MT_SAMPLE_QUEUE_SLOTS-blocks;
            unsigned queued=tail < free_blocks*128 ? tail : free_blocks*128;
            CHECK(dev.frozen_remaining==tail-queued);
        }
    }
    if(!strcmp(name,"replace")) {
        command(1,mode);
        CHECK(dev.frozen_ring==NULL && !dev.frozen_remaining);
        room=64;
        for(unsigned i=0;i<20 && dev.state!=MT_LIVE_STOPPED;i++)CHECK(mt_live_device_step(&dev));
        CHECK(dev.state==MT_LIVE_STOPPED && !dev.queue.used);
    } else {
        room=67;
        for(unsigned i=0;i<1000 && (!dev.end_complete || dev.want_ack);i++)
            CHECK(mt_live_device_step(&dev));
        CHECK(dev.end_complete && !dev.want_ack && !dev.frozen_remaining && dev.frozen_ring==NULL);
        CHECK(!dev.queue.used && !dev.produced_known);
    }
    CHECK(fclose(wire_output)==0);
}
int main(void) {
    CHECK(MT_SAMPLE_QUEUE_SLOTS==16);
    for(unsigned used=0;used<=17;used++) {
        mt_stream_progress=(mt_stream_progress_record){.queue_used=UINT8_MAX};
        dev.queue.used=used;
        snapshot(&dev);
        if(used<=16) {
            CHECK(mt_stream_progress.queue_used==used && (mt_stream_progress.flags&MT_N_CORE_SNAPSHOT));
        } else {
            CHECK(mt_stream_progress.queue_used==UINT8_MAX && (mt_stream_progress.flags&MT_N_METADATA_INVALID));
        }
    }
    for(unsigned mode=1;mode<=5;mode++) {
        run_case(mode,16,1023,"full");
        run_case(mode,12,1023,"wrapped");
        run_case(mode,16,1,"single");
        run_case(mode,16,0,"empty");
        run_case(mode,16,1,"invalid");
        run_case(mode,16,1023,"overrun");
        run_case(mode,16,1023,"replace");
    }
    puts("PASS real ADC stop, buffer and firmware drain for five modes.");
    return 0;
}
