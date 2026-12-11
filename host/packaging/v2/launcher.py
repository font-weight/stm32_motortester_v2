"""Windowed V2 entrypoint; package verification is explicit and isolated."""
import sys
from pathlib import Path


def main():
    if sys.argv[1:2] == ["--verify-event-frames"]:
        if len(sys.argv) != 3:
            return 2
        from motortester.v2.event_frames_smoke import run
        return run(sys.argv[2])
    if sys.argv[1:2] == ["--verify-display-filter"]:
        if len(sys.argv) != 3:
            return 2
        from motortester.v2.display_filter_smoke import run
        return run(sys.argv[2])
    if sys.argv[1:2] == ["--verify-ringdown"]:
        if len(sys.argv) != 3:
            return 2
        from motortester.v2.ringdown_smoke import run
        return run(sys.argv[2])
    if sys.argv[1:2] == ["--verify-event-frequency"]:
        if len(sys.argv) != 3:
            return 2
        from motortester.v2.event_frequency_smoke import run
        return run(sys.argv[2])
    if sys.argv[1:2] == ["--verify-segment-measurements"]:
        if len(sys.argv) != 3:
            return 2
        from motortester.v2.segment_measurements_smoke import run
        return run(sys.argv[2])
    if sys.argv[1:2] == ["--verify-calibration-live"]:
        if len(sys.argv) != 3:
            return 2
        from motortester.v2.calibration_live_smoke import run
        return run(sys.argv[2])
    if sys.argv[1:2] == ["--verify-unified"]:
        if len(sys.argv) != 3:
            return 2
        from motortester.v2.unified_smoke import run
        return run(sys.argv[2])
    if sys.argv[1:2] == ["--verify-calibration"]:
        if len(sys.argv) != 3:
            return 2
        from motortester.v2.calibration_smoke import run
        return run(sys.argv[2])
    if sys.argv[1:2] == ["--verify-analog"]:
        if len(sys.argv) != 3:
            return 2
        from motortester.v2.analog_smoke import run
        return run(sys.argv[2])
    if sys.argv[1:2] == ["--verify-cursors"]:
        if len(sys.argv) != 3:
            return 2
        from motortester.v2.stream_cursors_smoke import run
        return run(sys.argv[2])
    if sys.argv[1:2] == ["--verify-main-stream"]:
        if len(sys.argv) != 3:
            return 2
        from motortester.v2.main_stream_smoke import run
        return run(Path(sys.argv[2]) / "result.json")
    if sys.argv[1:2] == ["--verify-viewport"]:
        if len(sys.argv) != 3:
            return 2
        from motortester.v2.stream_viewport_smoke import run
        return run(sys.argv[2])
    if sys.argv[1:2] == ["--verify-profiles"]:
        if len(sys.argv) != 3:
            return 2
        from motortester.v2.stream_profiles_smoke import run
        return run(sys.argv[2])
    if sys.argv[1:2] == ["--verify-package"]:
        if len(sys.argv) != 3:
            return 2
        from package_smoke import run
        return run(sys.argv[2])
    from motortester.v2.gui import main as gui_main
    return gui_main()


if __name__ == "__main__":
    raise SystemExit(main())
