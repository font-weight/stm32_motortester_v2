"""Exercise actual firmware STOP with a full queue, then verify raw wire data."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import zlib

ROOT = Path(__file__).resolve().parents[2]
TESTS = Path(__file__).resolve().parent
sys.path[:0] = [str(TESTS), str(ROOT / "host")]
from check_usb_gate import function
from motortester.stream_wire import Kind, decode_frame, decode_payload


def verify(path, mode, case, total):
    encoded = path.read_bytes().split(b"\0")
    assert encoded.pop() == b""
    frames = [decode_frame(raw + b"\0", "device") for raw in encoded]
    if case == "replace":
        assert [f.kind for f in frames] == [Kind.HELLO_ACK] and frames[0].nonce == 42
        return
    terminal = 1 if case == "overrun" else 2
    kinds = [f.kind for f in frames[-terminal:]]
    assert kinds == ([Kind.END] if terminal == 1 else [Kind.END, Kind.STOP_ACK])
    index = crc = 0
    for frame in frames[:-terminal]:
        assert frame.kind == Kind.DATA
        raw = decode_payload(frame)
        assert raw.config_id == mode and raw.first_index == index
        mask = 4092 if mode >= 3 else 4095
        assert all(sample == ((17*i+9) & mask) for i,sample in enumerate(raw.samples,index))
        index += len(raw.samples)
        crc = zlib.crc32(raw.raw_samples,crc)
    end = decode_payload(frames[-terminal])
    expected_reason = {"invalid": 2, "overrun": 1}.get(case, 0)
    assert end.reason == expected_reason and end.prefix_end == index == total
    assert end.prefix_crc32 == crc and end.stop_request_id == (0 if terminal==1 else 4)
    assert all(f.sequence == i for i,f in enumerate(frames,4))
    if terminal==2:
        ack=decode_payload(frames[-1])
        assert ack.prefix_end==index and ack.terminal_sequence==frames[-2].sequence


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--image",required=True,type=Path)
    parser.add_argument("--output",required=True,type=Path)
    parser.add_argument("--zig",type=Path,default=ROOT/"build/v5-native-toolchain/zig-x86_64-windows-0.15.2/zig.exe")
    args=parser.parse_args()
    image=args.image.resolve()
    src=image/"patched/v2"
    out=args.output.resolve()
    if not out.is_relative_to(ROOT/"build") or sys.flags.optimize:
        raise ValueError("Use a new build directory and enable Python assertions")
    out.mkdir(parents=True)
    receipt=json.loads((image/"receipt.json").read_text("utf8"))
    build=receipt["config"]["firmware_build"]
    assert build in (0x56325351,0x56325352) and receipt["config"]["queue_slots"]==16
    assert receipt["status"]=="BUILT_STATIC_CHECKED_TRANSPORT_CANDIDATE"
    def checked(path):
        assert hashlib.sha256(path.read_bytes()).hexdigest()==receipt["inputs_before"][str(path)]
        return path.read_text("utf8")
    runtime=checked(src/"app/mt_live_runtime.c")
    observer=checked(src/"platform/mt_stream_progress.c")
    (out/"queue_snapshot.inc").write_text(function(observer,"snapshot"),encoding="utf8")
    bodies="\n".join(function(runtime,key) for key in ("adc_read","adc_write","commit_allowed","commit_timed","commit_timer"))
    fixture=(TESTS/"cen_transaction_model.c").read_text("utf8").split("int main(void)")[0]
    (out/"model.c").write_text(fixture.replace("/* BODIES */",bodies)+"\n"+
                               (TESTS/"queue16_stop_model.c").read_text("utf8"),encoding="utf8")
    names=("platform/adc_timer_dma.c","platform/mt_timebase.c","app/mt_live_adc.c",
           "protocol/mt_live_device.c","protocol/mt_wire.c","protocol/mt_batch1024.c",
           "acquisition/mt_acquisition_profile.c","acquisition/mt_sample_queue.c")
    legacy=image/"source/firmware"
    sources=[src/name if (src/name).exists() else legacy/name for name in names]
    for source in sources: checked(source)
    include=[i for tree in (src,legacy) for folder in ("platform","app","protocol","acquisition")
             for i in ("-I",str(tree/folder))]
    subprocess.run([str(args.zig.resolve()),"cc","-std=c11","-O1","-Wall","-Wextra","-Werror",
                    "-Wno-unused-function","-Wno-unused-parameter",f"-DMT_TEST_FIRMWARE_BUILD={build}u",
                    *include,str(out/"model.c"),
                    *map(str,sources),"-o",str(out/"model.exe")],check=True,timeout=180)
    subprocess.run([str(out/"model.exe")],cwd=out,check=True,timeout=30)
    cases={"full":3071,"wrapped":2559,"single":2049,"empty":2048,"invalid":2048,"overrun":2048,"replace":0}
    for mode in range(1,6):
        for case,total in cases.items(): verify(out/f"{mode}-{case}.bin",mode,case,total)
    result={"status":"PASS","exact_image":receipt["artifacts"]["MotortesterV2-stream-candidate.bin"],
            "modes":[1,2,3,4,5],"cases_per_mode":cases,"snapshot_queue_depths_checked":[0,17],
            "scope":"Native logic/MMIO and independent wire verification."}
    (out/"result.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf8")
    print(json.dumps(result))


if __name__=="__main__": main()
