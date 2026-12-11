"""Exercise the display-only filter through the unified window with synthetic data."""
import hashlib
import json
import platform
import sys
import time
import traceback
from pathlib import Path
from unittest.mock import patch


def run(directory):
    import numpy as np
    from PySide6 import QtWidgets
    from ..gui_stream import DETAIL_SAMPLES
    from .ringdown_examples import write_capture
    from .stream_demo import PacedStreamPeer
    from .unified_gui import MainWindow

    output = Path(directory).resolve()
    output.mkdir(parents=True, exist_ok=False)
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication(['display-filter-check'])
    app.setQuitOnLastWindowClosed(False)
    app.setStyle('Fusion')
    report = dict(status='FAIL', platform=platform.platform(), qt_platform=app.platformName(),
                  frozen=bool(getattr(sys, 'frozen', False)), real_serial_open_calls=0,
                  physical_measurements=False, checks=[], callback_errors=[])
    window = None
    old_hook = sys.excepthook
    sys.excepthook = lambda *exc: report['callback_errors'].append(''.join(traceback.format_exception(*exc)))

    def wait(predicate, message):
        deadline = time.monotonic() + 15
        while True:
            app.processEvents()
            if report['callback_errors']:
                raise AssertionError(report['callback_errors'][-1])
            if predicate():
                return
            if time.monotonic() > deadline:
                raise AssertionError(message)
            time.sleep(.005)

    def check(name, condition):
        if not condition:
            raise AssertionError(name)
        report['checks'].append(name)

    def forbid(*args, **kwargs):
        report['real_serial_open_calls'] += 1
        raise AssertionError('Physical COM forbidden')

    # A spike once every 200 samples and a genuine 16-sample plateau. The
    # median should suppress the former even when thousands of codes are binned.
    def signal(_peer, index):
        phase = index % 200
        if phase == 33:
            return 3100
        return 2072 if 70 <= phase < 86 else 2048

    try:
        with patch('serial.serialwin32.Serial.open', side_effect=forbid), \
             patch('motortester.transport._serial_factory', side_effect=forbid), \
             patch.object(PacedStreamPeer, '_sample', signal):
            window = MainWindow(settings_path=output/'settings.ini', port_provider=lambda: [])
            window.resize(1366, 768)
            window.show()
            panel = window.panel
            view = panel.viewer
            switch = panel.smoothing
            check('Default off in main window', switch.isVisible() and not switch.isChecked())

            def interior_max():
                x, y = view.curve.getData()
                if x is None or len(x) < 4:
                    return None
                # A section boundary can itself be a spike. Inspect the
                # interior so regression tests do not depend on timer phase.
                central = y[(x > x[0] + .0001) & (x < x[-1] - .0001)]
                return central.max() if len(central) else None

            assert panel.start_demo('oscilloscope')
            wait(lambda: interior_max() == 3100, 'Original pulse in live graph')
            path = output/'display-filter.mtstream'
            assert panel.record_path(path)
            wait(lambda: panel.bridge.state.phase == 'recording', 'Start recording')
            switch.click()
            wait(lambda: interior_max() == 2072, 'Median live plot')
            received = panel.bridge.state.validated_samples
            wait(lambda: panel.bridge.state.validated_samples > received + DETAIL_SAMPLES + 4096,
                 'Reception while filtering')
            check('Live graph suppressed solitary peaks, recording continued',
                  panel.bridge.state.phase == 'recording' and view.follow_tail)
            panel.pause_button.click()
            wait(lambda: view.holding_live and not view.busy, 'Hold current live view')
            held_range = view.selection
            switch.click()
            wait(lambda: interior_max() == 3100, 'Raw held frame')
            switch.click()
            wait(lambda: interior_max() == 2072, 'Re-filter held frame')
            check('Toggle on paused frame preserves acquisition and time window',
                  view.selection == held_range and panel.bridge.state.phase == 'recording')
            assert panel.stop()
            wait(lambda: panel.saved_path is not None and not panel.bridge.metadata_pending,
                 'Save original recording')
            digest = hashlib.sha256(path.read_bytes()).hexdigest()

            assert window.open_path(path)
            wait(lambda: panel.archive is not None and not view.busy, 'Reopen recording')
            switch.setChecked(True)
            window.full_signal()
            wait(lambda: view.selection.width > DETAIL_SAMPLES and not view.busy
                 and interior_max() == 2072, 'Filtered file overview')
            check('Wide overview suppresses isolated spikes before decimation', not panel.smoothing_notice.isVisible())
            start = ((panel.archive.first_sample_index + 199) // 200) * 200
            view.select_range(start, start + 600)
            wait(lambda: not view.busy and interior_max() == 2072 and
                 view._measurement_completed is not None and view._measurement_completed.count == 600,
                 'Detailed file measurements')
            check('Peak measurement still includes original narrow peak', view._measurement_completed.max_code == 3100)
            panel.cursors.enabled.click()
            panel.cursors.set_indices(start + 33, start + 70)
            wait(lambda: panel.cursors.values is not None, 'Read original samples at cursors')
            check('Cursors read raw peak and plateau while curve is filtered',
                  (panel.cursors.values.code_a, panel.cursors.values.code_b) == (3100, 2072))
            view.plot.setYRange(2020, 3140, padding=0)
            assert window.grab().save(str(output/'filtered.png'))
            switch.click()
            wait(lambda: interior_max() == 3100, 'Restore original recording graph')
            check('Disabling filter restores narrow peak, file bytes unchanged',
                  hashlib.sha256(path.read_bytes()).hexdigest() == digest)
            assert window.grab().save(str(output/'original.png'))

            shot_path, shot, tail = write_capture(output/'damped.mtshot')
            shot_hash = hashlib.sha256(shot_path.read_bytes()).hexdigest()
            assert window.open_path(shot_path)
            wait(lambda: panel.archive is not None and panel.archive.identity == shot.identity
                 and not view.busy and view.voltage_display, 'Open nominal CH1 capture')
            window.raw_view.setChecked(True)
            view.select_range(0, 40)
            wait(lambda: not view.busy and len(view._raw_plot_y) == 40, 'Capture source samples')
            original = np.frombuffer(shot.raw_u16le, dtype='<u2')
            np.testing.assert_array_equal(view.curve.getData()[1], original[:40])
            switch.click()
            # At either viewport edge the implementation may have a neighbour
            # outside the visible range. All interior triplets are unambiguous.
            expected = np.median(np.lib.stride_tricks.sliding_window_view(original[:40], 3), axis=1)
            wait(lambda: not view.busy and len(view._raw_plot_y) == 40 and
                 np.array_equal(view.curve.getData()[1][1:-1], expected), 'Median in capture')
            window.raw_view.setChecked(False)
            profile = view.input_profile
            np.testing.assert_allclose(view.curve.getData()[1][1:-1], profile.a * expected + profile.b)
            window.units.setCurrentText('мВ')
            check('CH1 projection follows unit switch using same median codes',
                  view.connector_axis.factor == 1000 and np.allclose(view.curve.getData()[1][1:-1],
                                                                     profile.a * expected + profile.b))
            window.full_signal()
            wait(lambda: not view.busy and view.selection.stop == shot.end_sample_index, 'Full capture')
            panel.ringdown.toggle.click()
            panel.ringdown.set_indices(*tail)
            panel.ringdown.calculate_button.click()
            wait(lambda: panel.ringdown.result is not None, 'Filtered-view ringdown')
            result = panel.ringdown.result
            switch.click()
            panel.ringdown.calculate_button.click()
            wait(lambda: not panel.ringdown.runner.busy and panel.ringdown.result is not None,
                 'Original-view ringdown')
            check('Identical ringdown results and untouched original capture',
                  result.available and panel.ringdown.result == result and
                  hashlib.sha256(shot_path.read_bytes()).hexdigest() == shot_hash)
            report['status'] = 'PASS'
    except BaseException:
        report['error'] = traceback.format_exc()
        if window is not None and window.isVisible():
            window.grab().save(str(output/'failure.png'))
    finally:
        try:
            if window is not None:
                window.close()
                wait(lambda: window.panel.closed and not window.isVisible(), 'Close')
        except BaseException:
            report['cleanup_error'] = traceback.format_exc()
            report['status'] = 'FAIL'
        sys.excepthook = old_hook
        (output/'result.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(report, ensure_ascii=False))
    return 0 if report['status'] == 'PASS' else 1


if __name__ == '__main__':
    raise SystemExit(run(sys.argv[1]))
