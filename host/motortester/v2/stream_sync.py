"""Fixed-width frames from the live ring or saved raw, with a shared trigger marker."""
from bisect import bisect_left, bisect_right
import struct

from PySide6 import QtCore
import pyqtgraph as pg

from ..gui_stream import StreamViewerPanel, DETAIL_SAMPLES, _HeldReader


def aligned_event(snapshot, width, after=-1, *, pre=None):
    """Newest indexed crossing with a complete, contiguous raw display window.

    Width and prehistory are sample counts. The live ring must contain the
    whole window at the requested trigger position.
    """
    index = snapshot.event_index
    if index is None or snapshot.raw_u16le is None:
        return None
    pre = width // 2 if pre is None else pre
    checked_end = _HeldReader(snapshot).end_sample_index
    for event in reversed(index.events):
        if event.ordinal <= after:
            break
        # A slow edge can legitimately carry baseline_unsettled. Confirm the
        # crossing from adjacent source codes instead of rejecting that flag.
        start = event.trigger_index - pre
        if start < snapshot.raw_available_start or start + width > checked_end:
            continue
        offset = event.trigger_index - snapshot.raw_available_start
        if offset < 1 or offset >= len(snapshot.raw_u16le) // 2:
            continue
        before, current = struct.unpack_from('<HH', snapshot.raw_u16le, (offset - 1) * 2)
        if index.config.high(before) or not index.config.high(current):
            continue
        return event, start, start + width
    return None


class SynchronizedStreamViewer(StreamViewerPanel):
    sync_changed = QtCore.Signal(bool)

    def __init__(self, *args, **kwargs):
        self.event_sync = False
        self._sync_width = 0
        self._file_frame_width = 0
        self._sync_ordinal = -1
        self._aligning = False
        self._sync_waiting = False
        self._scan_to_frame = False
        self._index_full = False
        super().__init__(*args, **kwargs)
        self.trigger_marker = pg.InfiniteLine(angle=90, movable=False,
                                             pen=pg.mkPen('#00d9e3', style=QtCore.Qt.PenStyle.DashLine),
                                             label='Запуск', labelOpts={'position': .93, 'color': '#78f2f4'})
        self.plot.addItem(self.trigger_marker, ignoreBounds=True)
        self.trigger_marker.hide()
        self.previous_button.setText('← Предыдущий кадр')
        self.next_button.setText('Следующий кадр →')
        self.previous_button.setToolTip(
            'Показать предыдущий найденный импульс. Первый переход ищет от правого края экрана.')
        self.next_button.setToolTip(
            'Показать следующий найденный импульс. Первый переход ищет от левого края экрана.')
        self.view_mode_label.setToolTip(
            'В живом режиме экран показывает свежий готовый кадр при обновлении. '
            'В записи можно пройти все найденные кадры кнопками со стрелками.')

    def _prehistory(self, width):
        config = self._config
        fraction = config.pre_samples / config.max_event_samples
        return max(0, min(width - 1, round(width * fraction)))

    def _frame_width(self):
        selected = self._sync_width if self._recording is None else self._file_frame_width
        width = selected or self._config.max_event_samples
        return min(width, DETAIL_SAMPLES)

    def set_event_sync(self, enabled):
        enabled = bool(enabled)
        if enabled and (self._closed or self._recording is not None or self.selection is None):
            return False
        if enabled == self.event_sync:
            return True
        self.event_sync = enabled
        self._sync_ordinal = -1
        self._sync_waiting = False
        self.trigger_marker.hide()
        if enabled:
            self.inspection_reset.emit()
            self._sync_width = self._frame_width()
            self.follow_tail = True
            self._held_live = None
            self._event = None
            self._revision += 1
            self._pending = None
            if self._last_live is not None:
                self._consume_live_view(self._last_live)
        else:
            if self._held_live is None:
                self.follow_tail = True
                self.view_mode_label.setText('Живой просмотр')
                if self._last_live is not None:
                    self._consume_live(self._last_live)
            else:
                self.view_mode_label.setText('Кадр удерживается')
        self.sync_changed.emit(enabled)
        return True

    def set_sync_width(self, width):
        if not self.event_sync:
            if self._recording is not None and self._event is not None:
                self._file_frame_width = max(2, min(int(width), DETAIL_SAMPLES))
                self._select_event(self._event)
                return True
            return False
        self._sync_width = max(2, min(int(width), DETAIL_SAMPLES // 2))
        self._sync_ordinal = -1
        self._sync_waiting = False
        self._revision += 1
        self._pending = None
        self.trigger_marker.hide()
        if self._last_live is not None:
            self._consume_live_view(self._last_live)
        return True

    def _consume_live_view(self, snapshot):
        if not self.event_sync:
            return False
        # Finish the single in-flight frame before scheduling another. The
        # base poll consumes new snapshots before a completed worker result;
        # replacing that result each tick would starve actual screen updates.
        if self._sync_waiting:
            return True
        found = aligned_event(snapshot, self._sync_width, self._sync_ordinal,
                              pre=self._prehistory(self._sync_width))
        if found is None:
            self.view_mode_label.setText('Кадры вживую' if self._sync_ordinal >= 0 else 'Ожидание кадра')
            # Keep the moving signal visible before the first crossing so that
            # the operator can still set a threshold by dragging the line.
            return self._held_live is not None
        event, start, stop = found
        self.inspection_reset.emit()
        self._held_live = snapshot
        self._event_notice = None
        self._sync_waiting = True
        self._aligning = True
        try:
            self.select_range(start, stop, hold_live=False)
        finally:
            self._aligning = False
        self._event = event
        self._sync_ordinal = event.ordinal
        self.view_mode_label.setText('Кадры вживую')
        self._actions()
        return True

    def _draw(self, payload):
        if payload.selection != self.selection:
            return
        self._sync_waiting = False
        if self._event is not None and self.selection.start <= self._event.trigger_index < self.selection.stop:
            self.trigger_marker.setValue((self._event.trigger_index - self.selection.start) / self._identity[3])
            self.trigger_marker.show()
        else:
            self.trigger_marker.hide()
        super()._draw(payload)

    def _set_status(self, text):
        if self.event_sync and text.startswith('Ошибка held:'):
            self.set_event_sync(False)
            self.view_mode_label.setText('Синхронизация остановлена: ошибка подготовки кадра')
        super()._set_status(text)

    def select_range(self, *args, **kwargs):
        if self.event_sync and not self._aligning:
            self.set_event_sync(False)
        super().select_range(*args, **kwargs)
        if self.holding_live and not self._aligning:
            self.view_mode_label.setText('Кадр удерживается')

    def _event_range(self, event):
        first = self._first if self._recording is not None else self._raw_first
        width = min(self._frame_width(), self._end - first)
        start = max(first, min(event.trigger_index - self._prehistory(width), self._end - width))
        return start, start + width

    def _navigation_events(self):
        if self._recording is not None:
            return self._events
        if self._last_live is None or self._last_live.raw_u16le is None:
            return ()
        width = self._frame_width()
        pre = self._prehistory(width)
        reader = _HeldReader(self._last_live)
        # Skip entries whose raw samples were overwritten or whose fixed
        # display frame is still incomplete at the moving buffer boundaries.
        first = bisect_left(self._events, reader.first_sample_index + pre,
                            key=lambda event: event.trigger_index)
        last = bisect_right(self._events, reader.end_sample_index - (width - pre),
                            key=lambda event: event.trigger_index)
        return self._events[first:last]

    def _navigation_positions(self, events):
        if not events or self.selection is None:
            return -1, len(events)
        if self._event is not None:
            ordinal = self._event.ordinal
            key = lambda event: event.ordinal
            return bisect_left(events, ordinal, key=key) - 1, bisect_right(events, ordinal, key=key)
        key = lambda event: event.trigger_index
        return (bisect_left(events, self.selection.stop, key=key) - 1,
                bisect_left(events, self.selection.start, key=key))

    def _actions(self):
        super()._actions()
        events = self._navigation_events()
        previous, following = self._navigation_positions(events)
        self.previous_button.setEnabled(not self._closed and previous >= 0)
        self.next_button.setEnabled(not self._closed and following < len(events))
        if self._event_notice:
            return
        if self._event is not None:
            time_s = (self._event.trigger_index - self._first) / self._identity[3]
            number = self._event.ordinal + 1
            total = f' из {len(events)}' if self._recording is not None and self._scan is None and len(events) > 1 else ''
            time_text = f'{time_s:.4f}'.replace('.', ',')
            suffix = ' · предел индекса' if self._index_full else ''
            self.navigation_label.setText(f'Кадр {number}{total} · {time_text} с{suffix}')
        elif self._scan is not None:
            self.navigation_label.setText(f'Поиск кадров… Найдено {len(events)}')
        elif events:
            self.navigation_label.setText(f'Кадров доступно · {len(events)}' +
                                          (' · предел индекса' if self._index_full else ''))
        elif self.selection is not None:
            self.navigation_label.setText('Кадров пока нет · подберите порог')
        else:
            self.navigation_label.clear()

    def _select_event(self, event):
        self.set_event_sync(False)
        super()._select_event(event)
        if not self._event_notice:
            self.view_mode_label.setText('Кадр удерживается')

    def previous_event(self):
        events = self._navigation_events()
        previous, _ = self._navigation_positions(events)
        if previous >= 0:
            self._select_event(events[previous])

    def next_event(self):
        events = self._navigation_events()
        _, following = self._navigation_positions(events)
        if following < len(events):
            self._select_event(events[following])

    def show_first_frame(self):
        self._scan_to_frame = True
        if self._events:
            self._scan_to_frame = False
            self._select_event(self._events[0])

    def _accept_scan(self, progress):
        status = progress.detector_status
        self._index_full = status is not None and status.outcome == "event_capacity"
        super()._accept_scan(progress)
        if self._scan_to_frame and (self._events or self._scan is None):
            self._scan_to_frame = False
            if self._events:
                self._select_event(self._events[0])

    def change_live_index(self, config, revision):
        if self._sync_width == self._config.max_event_samples:
            self._sync_width = config.max_event_samples
        self._sync_waiting = False
        self._sync_ordinal = -1
        self.trigger_marker.hide()
        super().change_live_index(config, revision)

    def begin_live(self, identity, *, event_config=None, event_config_revision=0):
        if event_config is not None:
            self._config = event_config
        return super().begin_live(identity, event_config=event_config,
                                  event_config_revision=event_config_revision)

    def follow(self):
        self.set_event_sync(False)
        self._event = None
        return super().follow()

    def show_whole_recording(self):
        self._event = None
        return super().show_whole_recording()

    def _reset_source(self):
        self.set_event_sync(False)
        self._sync_width = 0
        self._file_frame_width = 0
        self._scan_to_frame = False
        self._index_full = False
        return super()._reset_source()

    def shutdown(self):
        self.set_event_sync(False)
        super().shutdown()
