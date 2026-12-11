"""Exercise event frames through the main window and a paced Windows serial fixture."""
import hashlib
import json
from pathlib import Path
import platform
import struct
import sys
import time
import traceback
from unittest.mock import patch

from .serial_smoke import _Factory
from .stream_capture import load_capture
from .stream_device import StreamDeviceBridge, companion_path, open_verified_context
from .stream_profiles_smoke import ProfilesBackend
from .stream_search import suggest_pulse_search
from .unified_gui import MainWindow
from ..stream_model import StreamBlock, StreamIdentity
from ..stream_recording import recover_attempt
from ..stream_wire import Kind


class PulseBackend(ProfilesBackend):
    """One negative front, plateau and short tail per period."""
    codes = (2156,) * 2200 + (1256,) * 6 + (2140,) * 130 + (2176, 2136) * 30 + (2156,) * 2104

    def __init__(self, owner, **settings):
        super().__init__(owner, **settings)
        self.peer._period_samples = len(self.codes)
        self.peer.original_period = struct.pack(f'<{len(self.codes)}H', *self.codes)


def check_single_plateau():
    class Reader:
        identity = StreamIdentity('single-plateau', 1, 1, 50_000, 'synthetic')
        first_sample_index, end_sample_index = 0, 15_000
        raw = struct.pack('<H', 2156) * 5000 + struct.pack('<H', 1256) * 5000 + struct.pack('<H', 2156) * 5000

        def iter_raw(self, start, end):
            for at in range(start, end, 1024):
                yield StreamBlock(self.identity, at, self.raw[2 * at:2 * min(at + 1024, end)])

    try:
        suggest_pulse_search(Reader())
    except ValueError as exc:
        assert 'три повторяющихся импульса' in str(exc)
    else:
        raise AssertionError('Подбор принял одиночную ступень за повторяющиеся импульсы')


def run(output):
    from PySide6 import QtWidgets

    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=False)
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication(['Event-frames-check'])
    app.setStyle('Fusion')
    factory = _Factory(PulseBackend)
    report = dict(status='RUNNING', platform=platform.platform(), qt_platform=app.platformName(),
                  frozen=bool(getattr(sys, 'frozen', False)), real_serial_open_calls=0,
                  physical_measurements=False, modes=[], callback_errors=[])
    window = None

    def forbid(*args, **kwargs):
        report['real_serial_open_calls'] += 1
        raise AssertionError('Physical serial forbidden')

    def bridge(parent, **options):
        if options.get('selection') is not None:
            options['fake_backend_factory'] = factory
        return StreamDeviceBridge(parent, **options)

    def open_window():
        w = MainWindow(settings_path=output / 'settings.ini', bridge_factory=bridge,
                       port_provider=lambda: ['SYNTHETIC_CH1'])
        w.resize(1366, 768)
        w.show()
        return w

    def wait(predicate, label):
        until = time.monotonic() + 12
        while True:
            app.processEvents()
            assert not report['callback_errors'], report['callback_errors']
            if predicate():
                return
            p = window.panel
            assert time.monotonic() < until, (
                f'{label}: {p.bridge.state.phase}, {p.bridge.state.config}, '
                f'{p.search_message}, {p.viewer.view_mode_label.text()}, {p.error_label.text()}')
            time.sleep(.005)

    def connect(rate):
        p = window.panel
        window.rate_combo.setCurrentIndex(window.rate_combo.findData(rate))
        wait(window.connect_button.isEnabled, 'Подключение доступно')
        window.connect_button.click()
        wait(lambda: p.bridge.state.ready and p.bridge.connection is not None
             and p.bridge.connection.observed_caps[4] == rate and not p._return_to_device,
             f'Готово {rate}')

    def aligned(viewer):
        event, frame = viewer._event, viewer.selection
        if event is None or frame is None or viewer._display_origin != frame.start:
            return False
        lead = round(frame.width * viewer._config.pre_samples / viewer._config.max_event_samples)
        return event.trigger_index == frame.start + lead and viewer.trigger_marker.isVisible()

    old_hook = sys.excepthook
    def on_error(kind, value, trace):
        report['callback_errors'].append(''.join(traceback.format_exception(kind, value, trace)))
    sys.excepthook = on_error
    try:
        check_single_plateau()
        report['rejects_single_plateau'] = True
        with patch('serial.serialwin32.Serial.open', side_effect=forbid), \
             patch('motortester.transport._serial_factory', side_effect=forbid):
            window = open_window()
            panel, search = window.panel, window.search
            for rate in (50_000, 100_000, 150_000):
                connect(rate)
                owner = panel.bridge
                backend = factory.backends[-1]
                panel.live_button.click()
                wait(lambda: search.auto_button.isEnabled() and panel.viewer._end >= round(rate * .38),
                     'Исходные отсчёты для подбора')
                search.auto_button.click()
                wait(lambda: panel.viewer.event_sync and aligned(panel.viewer), 'Кадр после подбора')
                initial = owner.state.config
                assert initial.polarity == 'below'
                target = output / f'{rate}.mtstream'
                assert panel.record_path(str(target))
                wait(lambda: owner.state.phase == 'recording' and search.fields.isEnabled(), 'Редактор во время записи')
                revision = owner.state.config_revision
                commands = tuple(backend.commands)
                threshold = 1800 + rate // 10_000 * 4
                search.threshold.spin.setValue(threshold)
                pending = search.candidate()
                panel.smoothing.setChecked(True)
                assert search.candidate() == pending
                panel.smoothing.setChecked(False)
                wait(lambda: owner.state.config_revision > revision and owner.state.config.threshold_code == threshold
                     and aligned(panel.viewer), 'Новый порог и кадр без переподключения')
                updated = owner.state.config
                assert panel.bridge is owner and tuple(backend.commands) == commands
                assert backend.commands.count(Kind.START) == 1 and Kind.STOP not in backend.commands
                panel.pause_button.click()
                assert not panel.viewer.event_sync and panel._paused
                panel.pause_button.click()
                wait(lambda: panel.viewer.event_sync and aligned(panel.viewer), 'Возврат из паузы к кадрам')
                panel.capture.arm_button.click()
                wait(lambda: panel.capture.shot is not None, 'Удержан один импульс')
                shot = panel.capture.shot
                assert shot.config == updated and not panel.viewer.event_sync
                shot_path = output / f'{rate}.mtshot'
                assert panel.capture.save_path(shot_path)
                wait(lambda: not panel.capture.dirty and not panel.busy, 'Захват сохранён')
                assert load_capture(shot_path) == shot
                panel.stop_button.click()
                wait(lambda: panel.saved_path == str(target) and not owner.metadata_pending, 'Запись сохранена')
                files = (target, companion_path(target))
                hashes = tuple(hashlib.sha256(p.read_bytes()).hexdigest() for p in files)
                rec = recover_attempt(target).recording
                bits = rec.identity.retained_bits
                mask = 4092 if bits == 10 else 4095
                raw = b''.join(block.raw_u16le for block in rec.iter_raw())
                expected = tuple(PulseBackend.codes[i % len(PulseBackend.codes)] & mask
                                 for i in range(rec.first_sample_index, rec.end_sample_index))
                assert raw == struct.pack(f'<{len(expected)}H', *expected)
                saved = open_verified_context(target).event_search
                assert saved.config == initial and saved.config_revision == revision
                assert panel.open_path(target)
                wait(lambda: panel.archive is not None and panel.viewer._scan is None and search.fields.isEnabled(),
                     'Запись открыта')
                search.threshold.spin.setValue(1700)
                wait(lambda: panel.search_config().threshold_code == 1700 and panel.viewer._scan is None,
                     'Локальный порог файла')
                search.auto_button.click()
                wait(lambda: panel.viewer._event is not None and not panel.busy and panel.viewer._scan is None,
                     'Первый кадр записи')
                viewer = panel.viewer
                indices = [viewer._event.trigger_index]
                while viewer.next_button.isEnabled():
                    viewer.next_button.click()
                    indices.append(viewer._event.trigger_index)
                assert indices == [event.trigger_index for event in viewer._events] and len(indices) >= 2
                viewer.previous_button.click()
                assert viewer._event.trigger_index == indices[-2]
                wait(lambda: aligned(viewer), 'Маркер и развёртка файла')
                if rate == 150_000:
                    assert window.grab().save(str(output / 'frames-150k.png'))
                panel.close_file_button.click()
                assert not panel._opening and panel.search_config() == updated
                if rate == 150_000:
                    assert panel.open_path(shot_path)
                    wait(lambda: panel.archive == shot and panel.viewer.trigger_marker.isVisible(),
                         'Сохранённый одиночный кадр открыт')
                    panel.close_file_button.click()
                    assert panel.search_config() == updated
                assert hashes == tuple(hashlib.sha256(p.read_bytes()).hexdigest() for p in files)
                report['modes'].append(dict(rate=rate, retained_bits=bits, start_threshold=initial.threshold_code,
                                            live_threshold=threshold, frames=len(indices), raw_sha256=hashlib.sha256(raw).hexdigest()))
            window.close()
            wait(lambda: panel.closed and not window.isVisible(), 'Штатное закрытие')
            window = open_window()
            for result in report['modes']:
                connect(result['rate'])
                assert window.panel.search_config().threshold_code == result['live_threshold']
            # Opening a file right after typing commits the valid live edit
            # even before the edit timer fires.
            last_live = report['modes'][-1]['live_threshold'] + 12
            window.search.threshold.spin.setValue(last_live)
            assert window.panel.open_path(output / '50000.mtstream')
            wait(lambda: window.panel.archive is not None and not window.panel.busy, 'Запись из READY')
            window.panel.close_file_button.click()
            assert window.panel.search_config().threshold_code == last_live
            window.close()
            wait(lambda: window.panel.closed, 'Настройки сохранены между запусками')
            assert all(not backend.is_open for backend in factory.backends)
        report['status'] = 'PASS'
    except Exception:
        report['status'] = 'FAIL'
        report['error'] = traceback.format_exc()
    finally:
        if window is not None and not window.panel.closed:
            window.panel.capture.dirty = False
            window.close()
        sys.excepthook = old_hook
        (output / 'result.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    return 0 if report['status'] == 'PASS' else 1


if __name__ == '__main__':
    raise SystemExit(run(sys.argv[1]))
