# Публикация V2-29, 11.12.2026

Основной исполнитель готовит документацию и состав Git, проверяет примеры
и отвечает за отправку в V2. Независимый критик `publication_critic` сверяет
подготовленное дерево с исходными материалами и проверяет воспроизводимость.

# V2-29, обнаружение затухания в каждом кадре, 28.11.2026

Root — детектор, GUI, документация и пакет. gain_candidate_review —
независимая разметка окон, контроли и приёмка пакета. Рабочие свидетельства
в build/ringdown-coverage-review-20261128.

# V2-28, автоматический поиск затухания, 28.11.2026

Root — модель, интерфейс, документация, синтетические проверки и Windows-пакет.
event_frames_review — независимые проверки реального файла и отрицательных
примеров, замечания по цветному шуму и смене источника. После исправления
подтвердил GUI v28w2. Из-за лимита сеанса не выпустил итоговое заключение.
gain_candidate_review — независимая приёмка точного пакета v28w2. Отчёт в
docs/verification/ringdown-auto-20261128.

# V2-27, просмотр кадров, 27.11.2026

Root — интерфейс, детектор на ПК, адресные проверки и локальный Windows-пакет.
event_frames_review — независимая проверка кода, пакета и сохранённых записей.
Свидетельства проверки в build/event-frames-review-20261127, отчёт в
docs/verification/event-frames-20261127.

# V2-26, исправление USB, 23.11.2026

Root — аппаратные COM/SWD действия, интеграция, документы и Windows-пакет.
host150_handoff — stream_controller.py, связанные адресные проверки host/tests
и собственные синтетические свидетельства. investigate_packet150 — прошивка
firmware/v2-stream, tests/v2-stream-firmware и собственные свидетельства,
без обращений к аппаратуре. incident150_records — независимая проверка,
декодирование сохранённых данных и отчёт docs/verification/usb-fix-20261123.
Все прежние пользовательские изменения и записи сохраняются.

# V2-23: очистка, 15.11.2026

Root: окончательный allowlist, безопасное удаление PowerShell, ignore-правила,
текущая задача, evidence/прогресс/публикация. unified_panel: read-only аудит
build и запись только build/cleanup-20261115/audit-build.json. unified_input:
read-only аудит кешей вне build. unified_critic: проверка allowlist до удаления,
после — v2-23-cleanup-review.md и critic*.json в verification/cleanup-20261115.
Приложение/прошивка/пользовательские источники не меняются.

# V2-22: публикация, 15.11.2026

Root: состав публикации, git, .gitignore/.gitattributes, текущая задача,
пояснение исходных материалов и фактические свидетельства/прогресс.
unified_input: только README.md и host/README.md. unified_panel: read-only
аудит состава/локальных данных. unified_critic: независимый отчёт
v2-22-publication-review.md и critic*.json в verification/publication-20261115.
Код приложения/прошивка/аппаратная часть в этой итерации не меняются.

# V2-21: области записи, 14.11.2026

Root: интеграция stream_ui/unified_panel/analog_view, synthetic fixtures,
GUI smoke, launcher/build, канонические документы/evidence. unified_panel:
только ringdown.py, test_v2_ringdown.py и model-tests.log. unified_input:
только ringdown_ui.py и docs/ringdown.md. unified_critic: только
v2-21-ringdown-review.md и critic*.json в verification/ringdown-20261114.
Критик не автор; областьSCOPE_RU. COM/SWD/CAD/пользовательские данные не меняются.

# V2-20: области записи, 14.11.2026

Root: analog_view, event_frequency_ui, stream_ui/unified_panel, GUI smoke,
launcher/build и канонические документы. unified_panel: только
event_frequency.py и test_v2_event_frequency.py. unified_input: только
docs/event-frequency.md и read-only анализ переходов UI. unified_critic:
только v2-20-event-frequency-review.md и critic*.json в
verification/event-frequency-20261114. Критик не автор реализации.
COM/SWD/CAD/пользовательские данные не затрагиваются.

# V2-19: области записи, 14.11.2026

Root: analog_view.py, measurement_ui.py, общий GUI smoke, launcher/build,
канонические документы и author evidence. unified_panel: только
segment_measurements.py и test_v2_segment_measurements.py. unified_input:
legacy_view.py, test_v2_legacy_measurements.py, docs/segment-measurements.md
и docs/unified-ui.md. unified_critic: только v2-19-segment-measurements-review.md
и critic*.json в verification/segment-measurements-20261114. Он не автор.
COM/SWD/плата/CAD не затрагиваются; границы зафиксированы в SCOPE_RU.

# V2-18: области записи, 14.11.2026

Root: calibration_ui, main/inline integration, учебный источник, GUI smoke,
сборка, канонические документы и evidence. unified_panel: только новый
calibration_live.py и test_v2_calibration_live.py. unified_input: только
calibration_report.py и test_v2_calibration_report.py; sample PDF в
build/v21-report-dev. unified_critic: только v2-18-calibration-live-review.md
и critic*.json в verification/calibration-live-20261114. Критик не автор.
Область — SCOPE_RU; физический COM/SWD/CAD не затрагиваются.

# V2-17: области записи, 13.11.2026

Root: unified_gui/smoke, публичный entrypoint, launcher/сборщик, README и
канонические документы/evidence. unified_panel: unified_panel.py и его
целевые тесты. unified_input: inline_input.py, legacy_view.py, их тесты;
docs/unified-ui.md, calibration-wizard.md, stream-analog-input.md,
stream-reconnect.md. unified_critic: только docs/reviews/v2-17-unified-review.md
и critic*.json в docs/verification/unified-ui-20261113. Критик не автор кода.
Область зафиксирована в SCOPE_RU; COM/SWD/CAD и реальные записи не меняются.

# V2-16: области записи, 13.11.2026

Root: calibration_ui/io/smoke, analog_ui/gui, launcher, сборщик, канонические
документы и evidence. calibration_model: calibration.py, analog_profile.py,
test_v2_calibration*.py и model-tests evidence. first_power_guide: инструкция
MD/PDF, tools/first_power_guide, first-power evidence. calibration_critic:
только docs/reviews/v2-16-calibration-review.md и critic*.json в
docs/verification/calibration-20261113; не автор реализации. COM/SWD/CAD
не затрагиваются. Scope зафиксирован до реализации.

# HW-PICKUP-GUIDE: области записи, 06.11.2026

Root: извлечение pickup-r4-source, tools/pickup_guide, руководство PDF,
docs/guides/capacitive-pickup-ru.md, канонические разделы и авторские
свидетельства docs/verification/pickup-guide-20261106. pickup_guide_critic:
только docs/reviews/pickup-guide-review.md и
docs/verification/pickup-guide-20261106/critic.json. Не автор инструкции,
проверяет документацию/расчёт и точный manifest. Физических действий нет.

# DIP-V2-02: области записи, 04.11.2026

Правка 30.11.2026: root собирает DOCX, проверяет вёрстку и ведёт канонические
документы. В `build/diploma-chapter2-revision-20261130` hardware_read отвечает
за `hardware/`, host_read — за `gain-diagrams/`. Независимый chapter1_critic
пишет только `docs/reviews/diploma-chapter2-revised-review.md` и
`docs/verification/diploma-chapter2-revised/critic.json`.

Root: глава в готовые документы, build/diploma-chapter2-20261104 кроме
назначенных папок, канонические документы и author-evidence.
hardware_read: только build/diploma-chapter2-20261104/hardware-math,
независимый пересчёт и авторская перерисовка схем; CAD не изменяет.
host_read: только build/diploma-chapter2-20261104/software-figures,
иллюстрации по прочитанному коду; приложение/прошивка только чтение.
chapter1_critic: только docs/reviews/diploma-chapter2-review.md и
docs/verification/diploma-chapter2/critic*.json; не автор главы или рисунков.
Приёмка документа/расчёта отделена от других текущих аппаратных задач.

# HW-R53-USER: области записи, 04.11.2026

Root: импорт архива, build/r53-user-review-20261104, отчёты проверок
docs/verification/r53-user-20261104, канонические документы. Исходные CAD
и пользовательская разводка только для чтения. r53_erc_critic:
build/r53-user-review-20261104/critic-analysis.json,
docs/reviews/r53-user-review-20261104.md и
docs/verification/r53-user-20261104/critic.json. Не автор реализации.

# HW-R53-ERC: области записи, 03.11.2026

Root: резервные копии и кандидат в build/r53-erc-fix, исправленная схема,
проверки/утилита и канонические документы. Исходные архивы и пользовательская
медь сохраняются. r53_erc_critic: независимое read-only сравнение и только
docs/reviews/r53-erc-fix-review.md, docs/verification/r53-erc-fix/critic.json.

# V2-15: области записи, 02.11.2026

Root: stream_ui/gui, stream_cursors, новый analog_view, ограниченный hook
gui_stream, native/frozen сценарий, пакет, канонические документы/evidence.
analog_model: input.py, analog_profile.py, stream_device.py, stream_files.py,
stream_capture.py и test_v2_analog_profile.py. analog_controls: analog_ui.py,
stream_search_ui.py и отдельная проверка диалога. analog_critic: только
docs/reviews/v2-15-analog-review.md и docs/verification/v2-analog/critic.json;
не автор, без физических действий. CAD/прошивка/исходные материалы сохранены.

# DIP-V2-01e: области записи, 30.11.2026

Root: чистовая глава, рабочая папка `build/diploma-chapter1-no-equivalent-20261130`
и канонические документы. `chapter1_critic`: независимая проверка и запись
только `docs/reviews/diploma-chapter1-no-equivalent-review.md` и файла
`docs/verification/diploma-chapter1-no-equivalent/critic.json`.

# DIP-V2-01d: области записи, 30.11.2026

Root: правка Word и вёрстка, `build/diploma-chapter1-marked-20261130`,
кроме подпапки `figure/`, а также канонические документы. `hardware_read`:
только `figure/`, новая схема 1.2 и основание размеров. `chapter1_critic`:
независимая сверка пометок и ревью финального документа, запись только
`docs/reviews/diploma-chapter1-marked-review.md` и его `critic.json` в
`docs/verification/diploma-chapter1-marked/`. Исходник с пометками сохраняется.

# DIP-V2-01c: области записи

## R5.3 compact PCB, 02.11.2026

Root: новый hardware/v2-input/r53-compact-20261102, tools/pcb_r53,
docs/verification/r53-compact-pcb (кроме critic.json), канонические документы.
R52_router: только build/analog-r53-compact/router-candidate, компоновка,
генератор и маршруты кандидата; прежний CAD R5.2 не трогает.
R52_parts_audit: build/analog-r53-compact/parts-audit, аудит размеров и
расположения; печатные файлы нового проекта только после передачи root.
R52_pcb_critic: только docs/reviews/r53-compact-pcb-review.md и
docs/verification/r53-compact-pcb/critic.json; независимое чтение готового
результата, не автор размещения. R5.2 сохранён, включая снимок рассмотренного
комплекта в build/analog-r53-compact/baseline-r52-reviewed.zip.

## R5.2 PCB, 02.11.2026

Root: новая PCB/локальная библиотека/документы и печатные карты, только
hardware/v2-input/r52-lut-20261102 и build/analog-r52-pcb плюс текущие
канонические разделы, docs/verification/r52-pcb (кроме critic.json).
R52_parts_audit: build/analog-r52-pcb/parts-audit.*, export_prints.py,
hardware/v2-input/r52-lut-20261102/print; read-only исходная схема/BOM/посадки.
R52_router: router.py, ground_analysis.py, fp-debug и routing-search внутри
build/analog-r52-pcb, перенос воспроизводимых утилит в tools/pcb_r52;
не меняет root CAD. R52_pcb_critic:
только docs/reviews/r52-pcb-review.md и docs/verification/r52-pcb/critic.json,
независимое чтение готового CAD/свидетельств; не автор разводки. Старые файлы
R5.1, программа и прошивка не редактируются. Уровень — проект CAD под ЛУТ,
физическая сборка и аналоговые измерения отсутствуют.

## R5.1, 02.11.2026 — сверка и предложение без реализации

Root: импорт исходного архива, docs/analog-r5-1-profile-proposal.md,
канонические docs, proposed JSON и manifest/evidence. R51_wire_audit:
read-only firmware/host формат, без COM/SWD. R51_analog_audit: независимые
расчёты только build/analog-r5-1-review/audit-agent, без правок исходного архива.
R51_profile_critic: только docs/reviews/r51-profile-proposal-review.md и
 docs/verification/r51-profile-proposal/critic.json; независимая оценка
точного предложения по manifest, без реализации и физических действий.

Root: сокращённая глава в `готовые документы/`, авторские материалы
`build/diploma-chapter1-short-20261102`, канонические документы и evidence.
chapter1_critic: только `docs/reviews/diploma-chapter1-short-review.md` и
`docs/verification/diploma-chapter1/critic-short*.json`. Критик не меняет главу.
Уровень — документ/вёрстка; аппаратные, прошивочные и GUI-тесты не входят.

# V2-14: области записи

Root: lifecycle GUI/bridge, адресный сценарий, пакет, canonical docs/evidence.
Trigger_controls_critic: только docs/reviews/v2-14-reconnect-review.md и
docs/verification/v2-reconnect/critic.json; read-only код/свидетельства,
без повторных тестов, COM/SWD/прошивки. Итог после source freeze и пакета.

# V2-13: области записи

Root: захват/формат/GUI, адресный сценарий, пакет, canonical docs и свидетельства.
Trigger_controls_critic: только docs/reviews/v2-13-single-capture-review.md и
docs/verification/v2-single-capture/critic.json. Read-only ревью реализации,
без повторных запусков и без COM/SWD/прошивки; итог после freeze/свидетельств.

# V2-12: области записи

Root: viewer/GUI, адресный сценарий, пакет, canonical docs и свидетельства.
Trigger_controls_critic: только docs/reviews/v2-12-live-sync-review.md и
docs/verification/v2-live-sync/critic.json. Независимое ревью без реализации,
повторных тестов и аппаратных действий. COM/SWD/прошивка не входят.

# V2-11: области записи

Root: программные настройки поиска, companion v4, GUI, адресные проверки,
Windows-пакет, canonical docs и архив свидетельств. Trigger_controls_critic:
только docs/reviews/v2-11-trigger-controls-review.md и
docs/verification/v2-trigger-controls/critic.json. Независимый критик не
меняет реализацию и не повторяет тесты. COM/SWD/прошивка не затрагиваются.

# V2-10: области записи

Root: viewer/GUI, адресный сценарий, пакет, документация и архивы.
Event_navigation_critic: только docs/reviews/v2-10-event-navigation-review.md
и docs/verification/v2-event-navigation/critic.json. Без production/tests/COM/SWD.

# V2-09a: области записи

Root: маршруты/подписи GUI, адресный main_stream_smoke, пакет и canonical docs.
Connection_entry_critic: только docs/reviews/v2-09a-connection-entry-review.md
и docs/verification/v2-connection-entry/critic.json; независимое ревью без
реализации, повторных тестов и аппаратных действий. COM/SWD/firmware не входят.

# V2-08: завершённая область записи

Root — GUI-интеграция, курсоры, адресные проверки, пакет и canonical docs.
Stream200_critic — только docs/reviews/v2-08-cursors-review.md и
docs/verification/v2-cursors/critic.json, без реализации. COM/SWD/firmware
не затрагиваются. V2-07 исходники/архивы сохраняются как принятая база.
Итог V2-08 и следующая пользовательская проверка — docs/progress.md/task.md.
Production заморожена в148a950, новых запусков не назначено.

# V2-07: завершённая область записи

Root — gui_stream.py, V2 stream UI, адресная Qt-проверка, документация и
пакет приложения. Независимый stream200_critic — только review/critic JSON
готового результата, без реализации. COM/SWD/firmware не затрагиваются.
Исходники заморожены в commit2b79909; результаты и итоговое заключение —
docs/progress.md и reviews/v2-07-viewport-review.md. Новые запуски не назначены.

# U2: завершённая область записи

U2 завершён. Фактический результат/независимое заключение — progress и
reviews/v2-06u-physical-review.md. Новые аппаратные действия не назначены;
SN оставлена на плате. Ниже сохранены области завершённой работы.

U1 production/native/host заморожены и приняты отдельно. Root владеет
build/v6u-board-01, exact планом/архивом/документами и единолично COM/SWD.
Stream200_critic проверяет план, затем фактический результат; source PASS
не переносится на стабильные150k. Никаких повторных проверок U1 без новой
причины; старое «готово» SL уже использовано. Ниже — предыдущие области.

# U/SN: области записи U1

Higher_fs_review — firmware/v2-stream/**, новый runner
tests/v2-stream-firmware/check_collect_local.py, build/v6u-* кроме root
archive/board и host outputs. Host_200k — только collect_local_model.c,
два offline diagnostic decoder, новый collect_identity_check.py и
build/v6u-host-*. Native/ARM запускает автор; host выполняет только свой
узкий identity check. Stream200_critic — независимая проверка готового
точного результата, без правок реализации. Root — canonical документы,
архивы/интеграция и единолично аппаратные действия. До принятия образа
новых Flash/Reset/START нет. Остальные области ниже — история.

# S2 followup: области записи

Higher_fs_review пишет только `build/v6s-followup/analysis.md`, offline source/
evidence разбор; implementation/build/tests/аппаратура запрещены в этом scope.
Stream200_critic — независимый physical report, затем отдельное чтение
followup; root — canonical docs/архив/коммиты. S2 START уже использован,
SL оставлена остановленной. Предыдущие области ниже — история.

# S2: текущая область записи

S1 source/native/host заморожены в `build/v6s-freeze.json` и production-01.
Новых тестов/правок этих файлов без обнаруженной причины не выполнять.
Root единолично владеет `build/v6s-board-01/`, S2 canonical progress/task,
архивами plan/installation/physical и аппаратными действиями.
Stream200_critic независимо читает exact план и последующий фактический
результат; код реализации не правит. Source9,60 не переносить на physical150k.
Предшествующее распределение S1 ниже сохранено для происхождения работы.

# Координация самостоятельного V2

S implementation: higher_fs_review — firmware/v2-stream/**, native runner в
 tests/v2-stream-firmware/** (кроме postcopy_handoff_model.c), build/v6s-*
кроме root board/archive/host outputs. Host_200k — decode_usb_gate.py,
decode_stream_progress.py, два старых checker только future-negative строки,
новый host/tests/postcopy_identity_check.py и единственный native model
 tests/v2-stream-firmware/postcopy_handoff_model.c. Author один запускает native
и ARM; host один identity checker после actual SL fixture. Stream200_critic —
независимое ревью source/resources/evidence, без реализации. Root — canonical
docs/архив/интеграция, единолично аппаратура. Новых аппаратных действий пока нет.


S draft: higher_fs_review — только build/v6s-design/contract-draft.md;
stream200_critic — независимое ревью canonical S и design-01. Root —
канонические документы и архив; новых аппаратных действий нет. Production
остаётся SK до отдельного принятия контракта и назначения областей реализации.


После R2: root — факты/архив/канонические документы, единолично аппаратные
действия; новых START/Reset/Flash нет. Higher_fs_review — только
build/v6r-followup/analysis.md и небольшие supporting JSON, offline-разбор,
без production/сборок/тестов. Stream200_critic — независимое ревью сохранённого
физического R2, без аппаратуры/повторных запусков. SK остаётся остановленной.


R1: higher_fs_review — firmware/v2-stream/**, tests/v2-stream-firmware/**,
build/v6r-* кроме root board/decoder/archive; только24B gate observer по
принятому контракту. Host_200k — host/tools/decode_usb_gate.py,
host/tools/decode_stream_progress.py (явный SK), host/tests/usb_gate_decoder_check.py
и build/v6r-decoder-*. Также разрешена одна строка negative-build fixture
в host/tests/stream_progress_decoder_check.py (SK теперь поддержан). Root — канонические документы, архивы и единолично
аппаратура. Stream200_critic — независимое ревью contract/source/plan/result,
не пишет реализацию. До отдельного плана новых START/Flash/Reset нет.

После Q2: root — архив физического результата, канонические документы и
единолично аппаратура; новых START/Reset/Flash сейчас нет. Higher_fs_review —
только build/v6q-followup/analysis.* с offline-разбором последнего фрагмента,
без кода/сборок/тестов. Stream200_critic — независимый physical-review точного
Q2, без повторных опытов. Host_200k завершил модель Q1. SJ оставлена на плате.

Q: higher_fs_review — firmware/v2-stream/**, tests/v2-stream-firmware/**,
build/v6q-* кроме root board/decoder/archive. Один узкий collect-only после
полного cached DATA1024 commit и прежнего flush, одна адресная actual-C
проверка с active observer/exact SJ header, ARM/resources/freeze.
Root — канонические документы, архивы, интеграция и единолично COM/SWD.
Root также ведёт explicit SJ offline decoder. Stream200_critic — независимое
ревью exact source/plan/result, без реализации. P2 завершён;
его единственный START не повторять, фактическое состояние — в progress.

P: higher_fs_review — firmware/v2-stream/**, tests/v2-stream-firmware/**,
build/v6p-* кроме board/decoder; общий generated build id и одна адресная
actual-C/ARM проверка. Root — decoder/checker, документы, архивы, подготовка
плана и единолично COM/SWD. Stream200_critic — независимый exact result и
последующий отдельный аппаратный план/результат, без реализации.
O2 завершён, SH оставлена остановленной; дополнительных START старого плана нет.

O: higher_fs_review — firmware/v2-stream/**, tests/v2-stream-firmware/**,
build/v6o-* кроме board/decoder; одна корректировка late grant, адресный
actual-runtime model, ARM/resource audit, freeze. Root — offline decoder
SG/SH, канонические документы, архивы и единолично COM/SWD. Stream200_critic —
независимый proposal/source/exact-plan/physical review без реализации.
N2 завершён и сохранён; его попытки не повторять. На плате SG до нового плана.

N: higher_fs_review — firmware/v2-stream/**, tests/v2-stream-firmware/**,
build/v6n-* кроме board/decoder; точный компактный trace ABI, hooks, native,
ARM/resources и freeze. Root — канонические документы, offline decoder,
build/v6n-board-*, интеграция/архивы и единолично COM/SWD.
Stream200_critic — независимый review N и точного аппаратного плана,
без реализации/новых аппаратных действий. Host/Windows-пакет не меняются.
Host_200k — только tests/v2-stream-firmware/stream_progress_model.c;
единственный запуск через runner автора higher_fs_review, не дублировать.
Пользователь возобновил работу; прежний stop касается завершённого M2,
не запрещает новую обоснованную N. Не включать512B профиль в92B RAM-запас.

M2 после опыта: root сохраняет build/v6m-board-02, канонические документы и
архив physical-02; единолично владеет аппаратными действиями, новых сейчас
нет. Stream200_critic — независимая проверка точного отрицательного результата
в docs/reviews/v2-06m-physical-review.md и соответствующем critic-physical.json.
Higher_fs_review — только offline разбор очереди/передачи в
build/v6m-followup/analysis.*; без новых сборок, тестов, production-правок,
COM/SWD. Host_200k завершил работу. Прежний программный PASS не переносится
на физическую устойчивость.

V2-06m: higher_fs_review — firmware/v2-stream/**, tests/v2-stream-firmware/**,
build/v6m-* кроме board/host; оптимизация serializer, новый freeze и только
необходимые differential/actual-core/ARM проверки. Root —
независимый разбор scheduler, канонические документы, интеграция и единолично
COM/SWD. Stream200_critic — независимая оценка выбранного изменения и точного
результата M. Host_200k — только новая differential C-модель
tests/v2-stream-firmware/batch1024_local_model.c; её единственный запуск
выполняет higher_fs_review своим runner. Wire/host сохраняются.
Выбраны локальные cursor/CRC/code; прежние TIME/runtime/wire не менять.
Пользователь возобновил работу; ограничение остановки L2 больше не действует.

V2-06l L1 после допуска r2: higher_fs_review — firmware/v2-stream/**,
tests/v2-stream-firmware/**, build/v6l-fw-draft, v6l-fw-01,
v6l-core-native-01 и новый freeze; прежний prototype/native01 неизменен.
Host_200k — host/** кроме packaging, build/v6l-host-gui-01; один source GUI.
Root — host/packaging/v2/**, канонические документы, архивы, интеграция,
Windows-пакет и единолично COM/SWD. Stream200_critic — независимые точные
review/critic L. Production V2SE допускается реализовать; Flash только
после проверки готового образа и отдельного аппаратного плана.
Ниже — исторические назначения L prototype и предыдущих этапов.

V2-06l: higher_fs_review — изолированный firmware/v2-stream/batch1024/**,
tests/v2-stream-firmware/batch1024*, build/v6l-native-* и firmware proposal;
host_200k — host/motortester/**, host/tests/test_stream_modes.py, host proposal
и build/v6l-host-*. Root — канонический контракт/docs, архив/интеграция,
единолично COM/SWD. stream200_critic — независимый design/prototype review
и build/v6l-analysis/critic*, docs/reviews/v2-06l*. Production firmware и
пакет пока не интегрировать: первичный ограниченный результат — serializer
и host draft с точными свидетельствами. Предыдущие K artifacts неизменны.

V2-06k реализация после contract PASS: higher_fs_review — firmware/v2-stream/**,
tests/v2-stream-firmware/** (одна новая pair-модель/runner, прежние evidence
не переписывать), build/v6k-fw-*, v6k-native-*, v6k-freeze.json. Host_200k —
host/motortester/**, host/tests/**, host/tools/**, host/docs/**,
build/v6k-host-*. Root — host/packaging/v2/**, канонические документы,
архивы/интеграция/Windows-пакет и единолично COM/SWD. Stream200_critic —
docs/reviews/v2-06k*.md, verification/v2-batch256/critic*.json и свой
build/v6k-analysis/critic*. До отдельного exact-plan допуска аппаратуры нет.

V2-06k анализ: higher_fs_review пишет только build/v6k-analysis/firmware-batch-proposal.md;
host_200k — host-batch-proposal.md в той же папке. Root — канонические документы,
интеграция, единолично будущие COM/SWD. Критик — независимое ревью контракта
и точного результата; области записи реализации назначаются отдельно.
J TIME-оптимизация не внедрялась, её анализ сохраняется. I/SC и пакет заморожены.

V2-06i2: root единолично COM/SWD/Flash, канонические документы и архивы;
higher_fs_review — только offline plan-draft/register decoder/SB READY helper
в build/v6i-board-01; host_200k — offline physical analyzer там же. Критик —
docs/reviews/v2-06i-flash-review.md, v2-06i2-review.md и соответствующие
critic JSON в verification/v2-selectable-profiles. I source/ARM/package
заморожены. Допуск Flash и физических утверждений отдельный от software PASS.

V2-06i реализация после согласования контракта: higher_fs_review пишет
firmware/v2-stream/** и tests/v2-stream-firmware/** кроме замороженного
usb_turnover_model.c, новые build/v6i-* кроме host/board. Host_200k пишет
host/motortester/**, host/tests/**, host/tools/**, host/docs/** и новые
build/v6i-host-*. Root — канонические документы, host/packaging/v2/**,
итоговая Windows-сборка, архивы и единолично будущий COM/SWD. Критик —
build/v6i-analysis/critic-source-findings.md и docs/reviews/v2-06i*.md,
docs/verification/v2-selectable-profiles/critic*.json. H/SB неизменна.
Черновая реализация не является принятой; Flash SC пока не назначен.

V2-06i контракт: root — task/requirements/decisions/progress/coordination,
интеграция и единолично COM/SWD. Higher_fs_review — только
build/v6i-analysis/firmware-contract.md; host_200k — host-contract.md там же.
Production пока не меняется; H/H2 артефакты заморожены. Stream200_critic —
независимые review/critic файлы следующего узла. Области реализации будут
заданы после согласования формата, отдельный аппаратный опыт пока не назначен.

V2-06h2: root — build/v6h-board-01, COM/SWD, план/архивы/канонические
документы. Host_200k — только порученный offline-декодер и последующий
разбор файлов опыта; никаких аппаратных интерфейсов. Stream200_critic —
docs/reviews/v2-06h-flash-review.md, v2-06h2-review.md и
docs/verification/v2-usb-turnover/critic*.json. Software source H заморожен.

V2-06h, анализ: root — канонические документы, TIME/runtime и единолично
COM/SWD. Higher_fs_review пишет только build/v6h-analysis/firmware-findings.md/json;
host_200k — host-findings.md/json и вспомогательный offline-скрипт в этой
папке; stream200_critic — critic-findings.md/json. Production пока читается;
области реализации/проверки будут уточнены после выбора одного исправления.
Пользователь возобновил работу после паузы G2; условный возврат S4 сохраняется.

H реализация: higher_fs_review — firmware/v2-stream/**,
tests/v2-stream-firmware/** кроме usb_turnover_model.c и build/v6h-* кроме
host/critic/root материалов. Host_200k — только usb_turnover_model.c,
build/v6h-model-plan.* и свой offline host-findings. Stream200_critic —
docs/reviews/v2-06h*.md и docs/verification/v2-usb-turnover/critic*.json,
свой analysis. Root — канонические документы, архивы, интеграция и только
он — COM/SWD. Flash не входит в программную приёмку H.

V2-06g2: root единолично COM/SWD, build/v6g-board-01 и канонические
документы. Host_200k — только offline decode_diagnostics.py, затем явно
порученный разбор сохранённых данных. Stream200_critic — отдельный
docs/reviews/v2-06g-flash-review.md и v2-06g2-review.md,
docs/verification/v2-tx-prepare/critic*.json. Firmware source G заморожен;
один аппаратный опыт только после отдельного допуска. Автовозврата S4
после любого отказа больше нет: действует новое указание пользователя.

V2-06g: higher_fs_review — firmware/v2-stream/**, tests/v2-stream-firmware/**
и build/v6g-*, кроме tests/v2-stream-firmware/tx_prepare_model.c и
build/v6g-model-plan.* (только host_200k). Автор фиксирует API до модели,
владеет runner/guard proof/ARM; host пишет одну actual-core модель.
stream200_critic — docs/reviews/v2-06g*.md и
docs/verification/v2-tx-prepare/critic*.json. Root — канонические документы,
интеграция и аппаратные действия, которые в программном этапе не разрешены.
Плата остаётся S4, приложение/Windows-пакет неизменны.

V2-06f2: root единолично владеет COM/SWD, build/v6f-board-01 и каноническими
документами. После F1 требуется отдельное ревью точного образа/плана от
stream200_critic: docs/reviews/v2-06f-flash-review.md и последующий
docs/reviews/v2-06f2-review.md. Область будущего опыта — диагностический
профиль с обязательным возвратом S4, не приёмка100k. Автор/host при необходимости
читают сохранённые данные offline; никаких аппаратных обращений агентов.

V2-06f1: разрешён черновик параллельно с исправлениями проекта. Автор
higher_fs_review — firmware/v2-stream, tests/v2-stream-firmware,
build/v6f-fw-*,build/v6f-native-*,build/v6f-freeze.json; root — канонические
документы/интеграция. Исключение в tests: host_200k пишет только
tests/v2-stream-firmware/stream_profile_model.c; также владеет независимым
offline decoder/fixtures в build/v6f-decoder. Runner модели остаётся автору.
Критик stream200_critic — проект и независимые
docs/reviews/v2-06f*.md, docs/verification/v2-stream-profile/critic*.json.
Host/Windows-пакет прежние. COM/SWD никому не поручены; новый Flash
допускается только отдельно после exact source/image review.

V2-06f, проект диагностики: higher_fs_review пишет только
build/v6f-analysis/profiling-plan.md/json; stream200_critic — только
build/v6f-analysis/critic-plan.md/json; root — канонические документы.
На этой стадии firmware/host/COM/SWD не меняются. Для реализации будет
отдельно уточнён scope после разбора проекта; E остаётся REWORK.

V2-06e: root — аппаратные действия, build/v6e-board-01, канонические документы;
higher_fs_review — firmware/v2-stream, tests/v2-stream-firmware и build/v6e-*;
host_200k — только порученный offline-разбор физических файлов;
stream200_critic — docs/reviews/v2-06e*.md и
docs/verification/v2-100ksps-schedule/critic*.json. Приложение/пакет неизменны.
Никто кроме root не открывает COM/SWD. S8 требует отдельного точного допуска.

V2-06d: root — COM/ST-Link, build/v6d-board-01, упаковка Windows,
канонические документы и интеграция. higher_fs_review — firmware/v2-stream,
tests/v2-stream-firmware и build/v6d-fw-*/v6d-native-*; host_200k — host/motortester,
host/tests, host/tools и build/v6d-host-*. stream200_critic — только
docs/reviews/v2-06d*.md и docs/verification/v2-100ksps/critic*.json.
Никто кроме root не использует COM/SWD; аппаратный опыт только после
отдельного допуска точного образа. Прежние S5/S6 и свидетельства неизменны.

V2-06c: root единолично COM/ST-Link, build/v6-board-02 и канонические
документы; stream200_critic — только docs/reviews/v2-06c-flash-review.md,
docs/reviews/v2-06c-review.md и docs/verification/v2-200ksps-board2/critic*.json.
Программный V2S6 заморожен; новый аппаратный опыт допускается отдельно.

V2-06b: higher_fs_review владеет только firmware/v2-stream,
tests/v2-stream-firmware и build/v6b-*; root — канонические документы
и фиксация опыта V2-06a. host_200k пишет только offline файлы
build/v6-board-01/analyze_failure.py, wire-failure-analysis.json и
received-prefix.u16le. stream200_critic — независимое ревью V2-06a и
docs/reviews/v2-06b-review.md, docs/verification/v2-200ksps-usb/critic*.json.
COM/ST-Link не открывать никому кроме root; новый USB-кандидат не прошивать.

V2-06a, база `2c281cc`: root единолично управляет COM/ST-Link,
свежей резервной копией, опытом и каноническими документами.
stream200_critic не открывает аппаратные интерфейсы; пишет только
`docs/reviews/v2-06a-flash-review.md`, `docs/reviews/v2-06a-review.md`
и `docs/verification/v2-200ksps-board/critic*.json`.
Не менять проверенные V2-06 образ, исходники или старые свидетельства.

V2-06, база `d8d1a27`, ветка `codex/stream-200ksps`:
root — канонические документы, резервная копия, host/packaging/v2 и интеграция;
higher_fs_review — firmware/v2-stream, tests/v2-stream-firmware и build/v6-fw-*;
host_200k — host/motortester, host/tests, host/tools и build/v6-host-*;
stream200_critic — только docs/reviews/v2-06-review.md и
docs/verification/v2-200ksps/critic*.json, без авторства реализации.
Уровень — software/firmware candidate, native Qt и Windows-пакет;
без COM/ST-Link/flash. Прежние материалы и неудачные сборки сохраняются.

DIP-V2-01b: root редактирует ту же главу, её исходные авторские материалы
и канонические документы. chapter1_critic пишет только
`docs/reviews/diploma-chapter1-editorial-review.md` и
`docs/verification/diploma-chapter1/critic-editorial*.json`.
Критик оценивает финальный SHA/рендер после редакционных изменений;
он не правит главу. Область — текст и иллюстрации, уровень документации.

DIP-V2-01, база `6c5af6e52bd7aa3e273aed43e79d7213ed7cedd8`:
root — первая глава в `готовые документы/`, task/requirements/decisions/
sources/progress/coordination и авторские материалы `build/diploma-chapter1`;
chapter1_critic — только `docs/reviews/diploma-chapter1-review.md` и
`docs/verification/diploma-chapter1/critic*.json`. Критик не автор главы.
Область — литературная/проектная глава и её вёрстка; без новых испытаний
программы, COM/ST-Link, измерений, закупки или публикации Git.

HW-V2-02e, база `50dcb5f4e0ff38a93e1ef718efbfd2fbb8133725`:
root — netlist/materials/README/schematic P1 и общие канонические документы;
p1_r3_model — model/JSON/plot/графики P1 и verification/hw-v2-02e/model-notes.md;
p1_r3_guide — docs/guides/*, docs/guide-assets/*, Word/рендер и guide-evidence.json;
p1_r3_critic — только reviews/hw-v2-02e-review.md, verification/hw-v2-02e/critic*
и manifest.json. Критик не автор реализации. Область — документация/расчёт r3;
COM, ST-Link, приложение, прошивка, физическая сборка и покупка не затрагиваются.

HW-V2-02d, база `7ee0919df6bf53eb5fcabe4e92bcecbe7d01be14`:
root — netlist/materials/README/schematic P1, общие task/requirements/
architecture/bench/validation/hardware-input/decisions/progress/sources;
p1_r2_model — model/JSON/plot/графики P1 и verification/hw-v2-02d/model-notes.md;
p1_r2_guide — docs/guides/* и docs/guide-assets/*, Word/рендер;
p1_r2_critic — только reviews/hw-v2-02d-review.md,
verification/hw-v2-02d/critic* и manifest.json. Критик не автор.
Область: расчётная r2 и объяснения. Приложение, firmware, COM, ST-Link,
закупка и физические соединения не затрагиваются.

HW-V2-02c, база 29503934e1c3bf833d7eded7664f553ac0c3abbb:
root — task/architecture/decisions/progress/sources/coordination,
docs/verification/hw-v2-02c/compare_resistors.py и comparison.json;
input_model — независимая арифметика без записи; input_critic —
только docs/reviews/hw-v2-02c-review.md и
docs/verification/hw-v2-02c/critic-check.json, manifest.json.
Схемы, BOM, Word, прошивка и приложение не изменяются.

HW-V2-02b, база `c28363188eddd6c517917549c4742249a0c21600`:
root — docs/guides/* и ссылки/общая документация; input_research —
только docs/guide-assets/*; input_model — чтение/арифметика без записи;
input_critic — только docs/reviews/hw-v2-02b-review.md
и docs/verification/hw-v2-02b/*. Критик не пишет учебный текст/рисунки.
Не затрагиваются измерительные соединения, firmware, COM и приложение.

HW-V2-02a, база `8ba6227890091b0c1e1e683891287b729ceda6df`:
root — materials-ru.md, ссылки из README/netlist P1-LV и task/progress/coordination;
input_critic — только независимый docs/reviews/hw-v2-02a-review.md
и docs/verification/hw-v2-02a/*. Схема, модель, COM/ST-Link, firmware
и приложение не входят в это пояснение перечня материалов.

HW-V2-02, база `24cce1928e8a400010536bb38715e34948c17246`:
root — соединения/BOM P1-LV и документация; input_research — чтение первичных
паспортов/сравнение вариантов, затем только schematic.py/SVG/PNG по нетлисту root;
input_model — только новые model.py/plot.py
и их расчётные артефакты в `hardware/v2-input/p1-lv`; input_critic — независимый
отчёт и manifest, без авторства реализации. COM, ST-Link, firmware и приложение
не входят в эту документационно-расчётную итерацию.

V2-05a, база `375600c`: root — stream_ui, интеграция, документация и пакет;
v2_core — stream_endpoint/bridge/controller, v2/stream_device и адресные
backend-проверки; v2_docs — stream_stop_smoke и его подключение в stream_smoke;
requirements_audit — независимый отчёт без авторства реализации.
Прошивка и реальный COM не затрагиваются; пакетный источник синтетический.

V2-05, база `a746825`: root — stream_ui/device_ui/gui, единое владение COM,
общие документы, чтение/возврат платы, интеграция и Windows-пакет;
v2_core — stream_controller/bridge/provenance, v2/stream_device и адресные
backend-проверки; v2_docs — новый firmware/v2-stream и tests/v2-stream-firmware;
requirements_audit — независимый критик без авторства реализации.
Реальные COM/ST-Link использует только root. Сначала отдельный допуск точного
образа к ограниченному опыту; результаты измерений не подменяются сборкой.

V2-04a, база `cdd868a`: root — диагностика/stream_ui/документы/упаковка;
v2_core — адресный GUI-сценарий диалога и подключение его в stream_smoke;
v2_docs — пакетные задания stream_session и адресные test_stream_storage_batch;
requirements_audit — независимый критик, только новый отчёт.

V2-04, исходная база `db0592a06a03ecbc6844ed931fa0e5cb31f136b4`:
root — UI/интеграция/упаковка и текущие task/requirements/decisions/progress;
v2_core — новые stream_device/stream_demo и адресные тесты;
v2_docs — hardware-input/architecture/sources и hardware/v2-input;
requirements_audit — единственный независимый критик, без авторства реализации.
Проверяется программный поток и расчётное предложение, физические утверждения
в область приёмки не входят. Фактическая оценка и версия — в progress.

Действует с 20.10.2026. Разработка ведётся только в [stm32_motortester_v2](https://github.com/font-weight/stm32_motortester_v2). Исходный [stm32_motortester](https://github.com/font-weight/stm32_motortester) используется для чтения; Dot A/B продолжают собственные задачи там. Их прежнее распределение файлов не ограничивает изменения `host/` в V2.

Основной агент ведёт интеграцию и итоговую согласованность. Параллельные агенты получают непересекающиеся файлы, интерфейсы согласуются до изменений. Один независимый критик V2 читает результат и проверяет его по [quality-gate.md](quality-gate.md); он не пишет проверяемый код. Другие аккаунты/чаты не считаются запущенными или согласовавшими изменения без фактического подтверждения.

Перед публикацией проверять `origin`: только `https://github.com/font-weight/stm32_motortester_v2.git`. `upstream-readonly` предназначен для чтения и имеет отключённый push. Не применять force-push и не переносить все старые ветки. История/авторство до выбранной базы сохраняются. Новый UI развивается в `ui-v2/initial-design`; право на разрешённые пользователем публикации V2 не означает право изменять исходный проект.

Неизвестный аппаратный параметр блокирует только зависящее от него измерение. На DEMO и файлах продолжаются UI, пересчёт, запись и экспорт. Изменение firmware или wire требует отдельной ограниченной задачи и собственного доказательства совместимости. Профили UI, физического входа и захвата — разные контракты.

Каждая передача обновляет [progress.md](progress.md): репозиторий, ветка, версия, сделанное, выполненные проверки, открытые ограничения и следующий шаг. Пользователю после этапа сообщать, что ему запустить или проверить дальше. Не обещать фоновое продолжение без доступного механизма.

---

<details>
<summary>Исторический документ исходного проекта, до V2 (сохранён без изменения содержания)</summary>

> Этот раздел не задаёт действующий scope V2, владельцев файлов или текущую готовность. Ссылки и оценки относятся к исходному проекту и указанным в нём версиям.

# Два Dot и агенты: порядок совместной разработки

Редакция 1.2, 10.10.2026. Оба Dot отвечают за разработку кода, Dot B получает Windows-приложение целиком; каждому назначается независимый критик с порогом 9,5/10. Репозиторий: [font-weight/stm32_motortester](https://github.com/font-weight/stm32_motortester). Выполнено только чтение его метаданных текущим подключением; подключение двух Dot, создание задач, публикации и настройка защиты веток не выполнялись.

## Результат и границы

Команда должна довести ограниченный MVP до воспроизводимой сборки и подготовить физическую проверку: STM32F103C8T6, встроенный АЦП, USB, один измерительный канал, приложение Windows 10 и объяснения на русском. Второй канал — после готовности основы; анализ данных и ML — последующее расширение. Полный состав результата и критерии — в [task.md](../task.md), [requirements.md](../requirements.md) и [validation.md](validation.md).

Работа включает реализацию, исправление найденных дефектов и документацию. Планирование должно завершаться конкретными задачами для кода и схем. Аппаратные измерения, которых агенты не выполняли, остаются незакрытыми и передаются пользователю понятными инструкциями.

Не создавать два конкурирующих приложения, две прошивки или отдельные несовместимые протоколы. Общий репозиторий хранит единственный согласованный продукт. Рабочие ветки и варианты исследований допустимы, но в основной проект входит одно обоснованное решение.

## Два направления разработки

- **Dot A — разработчик прошивки и интегратор прибора.** Отвечает за `firmware/`, `hardware/`, общий контракт `protocol/` и сквозную совместимость. Сам пишет начальную сборку и связывающий код управления захватом/передачей, исправляет интеграционные дефекты в назначенных ему файлах. Делегирование модулей не заменяет его личный вклад в реализацию. Только он выполняет слияния в основную ветку при предоставленном праве на это.
- **Dot B — разработчик и владелец Windows-приложения.** Отвечает за `host/`: транспорт на ПК, формат записей, график, режимы, UI, симулятор прибора, тесты приложения и Windows-пакет. Сам реализует первоначальный путь «сообщение → массив → файл → график» и интегрирует работу своих агентов. Не ждёт окончания прошивки: начинает по согласованному протоколу и эмулятору.
- Оба Dot могут быть авторами кода; конкретный файл в конкретной задаче имеет одного владельца. Собственные изменения каждого проверяет другой агент, не участвовавший в их написании. Личное участие Dot не означает одновременное редактирование модулей его агентов.
- Каждый Dot работает со своей авторизацией GitHub. Не пересылать токены, cookies или пароли между аккаунтами, в переписку, Issues или репозиторий. Доступ каждого аккаунта настраивается отдельно владельцем либо доступным ему штатным способом.

Dot A распределяет области между командами и разрешает споры об общих интерфейсах. После подтверждённой передачи области Dot B самостоятельно создаёт, назначает и реализует задачи внутри неё: отдельного разрешения Dot A на каждый файл или PR не требуется. Если одна команда пишет код для другой, владелец передаёт конкретную задачу и временно исключает пересекающиеся правки.

При первом подключении зафиксировать владельцев и исходный commit. Если Dot B ещё не запущен, Dot A вправе начать необходимую часть приложения своей командой. Когда B подключится, выполнить однократную передачу текущих задач/веток, а не параллельно начать вторую реализацию. Отсутствие одной команды не останавливает проект.

Перед первым изменением GitHub установить URL, основную ветку, разрешённые ветки/операции, права на публикацию PR и слияние. Один раз записать эти границы; не спрашивать одно и то же перед каждой разрешённой итерацией. При отсутствии права слияния готовить проверенные PR и продолжать независимые задачи.

## Семь рабочих ролей главного Dot

Это пул из семи ролей Dot A для работы вместе с Dot B. Состав активных задач меняется по этапу; семь одновременно запущенных процессов не являются критерием эффективности. При меньшем лимите запускать волнами. Первые два агента могут писать параллельно только после фиксации границы захвата и транспорта; до этого один готовит код, второй — тесты или интерфейс следующего модуля.

| Роль | Основная работа | Предлагаемая область записи |
|---|---|---|
| 1. Захват STM32 | Таймер, АЦП, DMA, триггер, предыстория и владение буфером | Модуль `firmware/acquisition/`; имена уточнить по проекту |
| 2. USB на STM32 | USB-класс, приём команд, framing, выдача данных, сбои связи | Модуль `firmware/transport/`; общий контракт меняет назначенный владелец |
| 3. Электроника | Датчик, аналоговый тракт, питание/защита, три схемы, BOM и расчёты | `hardware/`, аппаратные разделы `docs/` |
| 4. Независимая проверка совместимости | Эталонные векторы, неправильные пакеты, тесты соответствия протоколу, сквозные сценарии | `tests/conformance/`; не дублирует модульные тесты `host/` |
| 5. Сборка и общая интеграция | Toolchain firmware, карта памяти, общая CI, состав релиза | Общие `scripts/` и CI; Windows-packaging вызывает готовыми командами команды B |
| 6. Объяснения и сайт | Прошивка/сборка устройства, объяснения электроники и алгоритмов, сборка документа/PDF/сайта | `docs/` и `site/`, кроме исходников справки приложения, закреплённых за B |
| 7. Critic-A — независимый критик | Проверка firmware/hardware, интерфейсов и доказательств; блокировка при оценке <9,5/10 или незакрытых обязательных проверках | Отчёт по quality-gate.md; не пишет проверяемую реализацию |

Пути — стартовое предложение, не требование создавать пустые каталоги. В существующем репозитории сначала изучить структуру, затем назначить точные файлы. В каждой задаче один владелец записи; по одной папке нельзя молча считать владение исключительным, если внутри уже выделены подзадачи.

Dot B распределяет своих доступных агентов между ядром/файлами, UI/графиком, симулятором/тестами и Windows-пакетом/справкой. Число его агентов не предполагается равным семи. Эти направления принадлежат команде B целиком; команда A проверяет согласованность, не реализуя параллельно второй UI или транспорт ПК.

В команде B обязательно выделяется **Critic-B**, независимый от авторов проверяемого приложения. Critic-A занимает седьмую роль A; Critic-B — роль в пуле B. При нехватке одновременных слотов проверку выполнять следующим запуском отдельного агента; автор не заменяет критика оценкой самому себе.

## Обязательный порог приёмки

Канонические правила — [quality-gate.md](quality-gate.md). Решение, PR или результат не принимаются с оценкой ниже **9,5/10**, без действующей оценки либо при незакрытых обязательных проверках. Для изолированной области нужен её критик; общая архитектура, wire-протокол, изменения обеих сторон и релиз требуют обоих критиков, каждый ≥9,5. Оценки не усредняются между критиками.

Критик проверяет конкретную версию и заявленный уровень готовности. Черновик/ветка с низкой оценкой сохраняются для исправления; их нельзя объявить принятым решением или готовым результатом. Интегратор не может снять блокировку административным решением. Программная оценка не закрывает физические испытания. Машинная проверка отчётов и защита основной ветки — задача настройки при запуске проекта; наличие этого документа не означает, что GitHub уже технически блокирует слияния.

Windows-сборка, установщик и исходники встроенной справки принадлежат B. A подключает команды сборки B к общей CI и включает согласованные материалы B в общий документ/сайт. Формат записи принадлежит B; wire-протокол — A с проверкой применимости на ПК со стороны B. Новые файлы общего контракта не появляются независимо в двух вариантах.

## Как распределять нагрузку по этапам

1. **Старт:** A готовит сборку STM32 и минимальный общий протокол, B — сборку приложения и эмулятор. Электроника исследуется параллельно. Документация фиксирует решения по мере появления, а не заполняется выдуманной реализацией.
2. **Первый сквозной результат:** A и его агенты соединяют АЦП с USB; B и его агенты соединяют транспорт с файлом и простым графиком. На этом этапе число независимых программистов ограничено зависимостями; лишний агент не должен менять те же файлы.
3. **Расширение до MVP:** после первого совместимого окна распределить режимы, UI, аппаратный тракт, отказные сценарии и инструкции по независимым задачам.
4. **Стабилизация:** больше ресурсов направить на воспроизведение ошибок, проверку Windows-пакета, сквозные тесты и сверку инструкций; перестать добавлять функции вне MVP.

После каждого этапа оценивать время до работающего результата, очередь готовых PR, число конфликтов и повторных исправлений. Долгое ожидание слияния или общего контракта означает, что A должен сначала устранить этот блокер, а не взять ещё один большой модуль. Распределение — инженерная гипотеза, которую корректируют по фактическому продвижению; оптимальность заранее не заявляется.

## Очередь и назначение задач

GitHub Issues — общая очередь; PR — конкретные изменения. Не полагаться на память двух отдельных чатов. Если инструменты Issues/PR недоступны, зафиксировать ограничение и вести эквивалентную очередь в репозитории до восстановления доступа.

Минимальная карточка задачи содержит:

- цель, связанное требование и критерий готовности;
- входы и зависимости, включая версию контракта или исходный commit;
- владельца Dot/агента, разрешённые файлы и проверяющего;
- ожидаемый результат и способ проверки;
- статус `ready / in_progress / review / blocked / done`, ветку/PR;
- последний checkpoint, блокер и конкретное следующее действие.

Для общих и пересекающих границы задач назначение выполняет Dot A. В закреплённой области приложения диспетчер — Dot B; внутри firmware/hardware — Dot A. Для каждой области есть ровно один диспетчер, поэтому нет двух независимых назначений одного файла. Комментарий «занял до такого-то времени» полезен как запись, но сам по себе не является атомарной блокировкой: два аккаунта могут написать его одновременно.

Если появится доступный механизм действительно атомарного назначения, его можно использовать после проверки. До этого единственный диспетчер каждой области предотвращает двойное владение. Истечение срока отметки не разрешает автоматически перехватить работу: сначала проверить ветку и последний checkpoint; перераспределение записывает диспетчер области, а передачу между командами — Dot A. Смена диспетчера должна быть явной, с остановкой прежнего назначения.

Размер задачи — один проверяемый результат, обычно один небольшой PR. Связанные изменения протокола и обеих сторон могут требовать координированного PR; не дробить так, чтобы основная ветка переставала собираться.

## Контракты до параллельного кода

Владелец протокола вместе с прошивкой и приложением фиксирует версию сообщений, порядок байтов, размеры, состояния захвата, единицы и ошибки. Владелец формата записи фиксирует метаданные, исходные отсчёты и совместимость. UI и ядро фиксируют небольшой программный интерфейс. Готовность контракта означает документ плюс общие примеры/проверяемые векторы, а не многонедельное проектирование.

После фиксации первой версии можно независимо реализовывать обе стороны и симулятор устройства. Симулятор должен явно отличаться от реального оборудования; его успешный запуск не подтверждает АЦП, USB платы или аналоговый тракт.

Изменение общего контракта требует задачи с описанием влияния, обновления версии при несовместимости и синхронного обновления проверок. Не менять молча длину пакета, масштаб осей или смысл флага, пока другой агент пишет по старому контракту.

## Ветки, ревью и интеграция

1. Создать отдельную ветку от актуальной основной ветки: например `dot-a/123-adc-capture`. Каждый агент работает в отдельном checkout/worktree, если он доступен, либо последовательно в общей рабочей копии без одновременной смены веток.
2. Реализовать ограниченную задачу; выполнить относящиеся к ней проверки; обновить документацию в её основном месте. Не добавлять формальные тесты только для количества.
3. Подать PR с проблемой, изменением поведения, проверками и тем, что проверить не удалось. Указать issue и commit проверенной версии; приложить воспроизводимые команды и существенные артефакты.
4. Независимый проверяющий оставляет один собранный список замечаний с важностью и способом воспроизведения. Автор отвечает исправлением либо техническим обоснованием. Не создавать бесконечный обмен «проверь ещё раз» без новых изменений или доказательств.
5. После изменения проверяемого кода повторить затронутые проверки и ревью существенной разницы. Старое одобрение не считать проверкой нового состояния автоматически.
6. Главный интегратор сверяет зависимости, обязательные проверки CI, действующие вердикты нужных критиков по quality-gate.md и конфликты. Каждый требуемый балл ≥9,5 без округления вверх; блокирующих дефектов нет. Сливает только в пределах предоставленных полномочий. При изменении связанной основной ветки проверить итоговую совместимость; оценка другого commit не принимается автоматически.
7. Закрыть задачу с результатом и остаточными ограничениями; обновить [progress.md](progress.md). Прохождение CI не закрывает физические испытания из [validation.md](validation.md).

Не заменять работу другого агента незаметным массовым форматированием. Конфликты разрешает владелец затронутого узла с интегратором, сохраняя пользовательские изменения. Зависимости, лицензии и сведения об их версиях фиксировать при добавлении.

## Работа между сессиями

Желание работать круглосуточно — цель организации, а не доказанная возможность конкретной платформы. В начале проверить доступность фонового выполнения, штатного планировщика, лимиты агентов/аккаунтов и доступ к репозиторию. Не обещать 24/7, если механизм не установлен и не проверен.

Официальная документация описывает фоновых агентов Dot и самостоятельное возобновление работы. Для облачного кода требуется заранее созданная среда Codex с репозиторием и настройкой; локальная задача требует подключённого компьютера в сети с открытым приложением. Выбор другой машины не переносит уже созданную задачу. Эти условия проверить отдельно для каждого аккаунта ([Tasks and memory](https://learn.chatgpt.com/docs/dots/tasks-and-memory), запись источника — [sources.md](sources.md)).

Наличие общего GitHub не доказывает, что один Dot автоматически разбудит другого на другом аккаунте. Пользователь запускает обоих отдельными заданиями `DOT_START.md` и `DOT_PEER_START.md`. Дальнейшее обнаружение новых задач и PR должно опираться на действительно доступные события/возобновление; если их нет, нужен явный перезапуск с checkpoint. Локальная доступность Windows 10 и реальной платы проверяется отдельно от облачной сборки.

Если штатное продолжение доступно и разрешено, каждое возобновление читает очередь и checkpoint, выбирает готовую задачу и выполняет ограниченную итерацию. CI собирает и проверяет изменения; его не превращают в бесконечный цикл запуска LLM, цепочки пустых commits или взаимных упоминаний двух Dot. Не обходить ограничения аккаунтов.

Без фонового выполнения оставить возобновляемое состояние: ветка и commit, результат, выполненные проверки, блокеры, следующий шаг и назначение владельца. Честно сообщить, что для продолжения требуется следующая сессия. Не изображать работающего агента после остановки.

При аппаратном блокере продолжать независимые задачи: сборку, симулятор, UI, формат записи, инструкции и проверку схем. Само измерение передать пользователю одним коротким воспроизводимым опытом с ожидаемым результатом и формой отчёта. Не требовать уточнения катушек для реализации низковольтного тракта.

## Граница завершения

Завершение MVP определяется [mvp-spec.md](mvp-spec.md); очередь этапов — в [task.md](../task.md), физические методики — в [validation.md](validation.md). После готовности версии подготовить выпуск, известные ограничения и очередь расширений. Отдельно указать готовность программных артефактов и статус физического устройства.

Улучшение брать в работу, если есть дефект, не закрытое требование, измеренный предел, результат пользовательской проверки или отдельная приоритетная задача. Отсутствие нового доказанного улучшения — повод завершить итерацию, а не переписать работающую систему ради занятости. Второй канал, ML, импорт DIAMAG и смена MCU не включать в MVP незаметно.

Первое действие принимающего Dot: прочитать существующие инструкции и документы, проверить доступ к указанному репозиторию, согласовать владельцев и контракты, затем открыть ограниченные задачи реализации. Не заканчивать стартовую сессию одним общим планом, если доступные входы уже позволяют написать и проверить следующий компонент.

</details>
