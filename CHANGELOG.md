# Changelog / История версий

Application releases and user-visible changes. Documentation and catalog package revisions do not change the application version.

## 2.1.0 — bilingual web interface / двуязычный интерфейс

- Стабильный выпуск подготовлен после подтверждённой владельцем приёмки RC на TrueNAS и Android. Русский и английский языки, сохранение выбора, переведённые сообщения и настройки.
- Stable release preparation following all eight operator-reported acceptance checks on TrueNAS, including Android. No changes to database schema (14), storage mappings, source behavior or API contracts compared with RC.
- Final CI checks direct upgrades from the pinned 2.0.11 and 2.1.0-rc.1 images. Publication and stable tag promotion require successful CI.

## 2.1.0-rc.1 — bilingual web interface (release candidate)

- Полная локализация основных разделов интерфейса RU / EN: вход, настройка, поиск, OPDS, загрузки, управление пользователями, настройки и OAuth. Выбор языка сохраняется в браузере.
- Browser-local language selection, locale negotiation, localized errors, and English/Russian desktop/mobile Chromium regression tests. Provider metadata and existing database schema remain unchanged.
- Candidate upgrade validation from the published 2.0.11 image; stable tag promotion is disabled for prereleases.

## 2.0.11 — live OPDS feeds and persistent cover cache

- Каталоги и поиск всегда запрашиваются у источника; кэшируются только параметры OpenSearch и публичные обложки. Совпадающие активные запросы могут разделять свежий ответ при разрешающей HTTP-политике.
- Дисковый кэш обложек в каталоге данных, лимит 256 МиБ и 24 часа по умолчанию; очистка по сроку и LRU. Исправлена проверка версии CI и смещение проверенного тестового значения в аудите.
- Live OPDS results, bounded persistent anonymous cover cache, and in-flight request coalescing without retained search results.

## 2.0.10 — OPDS single-flight and circuit breaker

- Совпадающие публичные запросы ожидают один активный запрос и используют только разрешённый HTTP-кэш; защитная пауза для нестабильного источника, повтор HTTP 500.
- Coalesced cacheable anonymous feed misses, host-scoped circuit breaker after exhausted transient failures, and retryable HTTP 500.

## 2.0.9 — OPDS pagination

- Подгрузка следующей страницы в существующую выдачу, загрузка всех страниц пакетами с остановкой, счётчики записей и страниц, исключение дублей, обновление уже открытого диапазона.
- OPDS 1.x OpenSearch and OPDS 2.0 pagination metadata, incremental results, cancellable sequential batches, stable-ID deduplication and refresh of loaded pages.

## 2.0.8 — OPDS cancellation, refresh and per-attempt timeout

- Настройки количества попыток и тайм-аута каждой попытки, остановка операции и обновление текущего раздела без повторного поиска.
- Per-attempt timeout, expanded attempt limits, session-scoped cancellation and forced refresh of the current OPDS page.

## 2.0.7 — configurable OPDS attempts and result layout

- Настраиваемое количество попыток OPDS для каждого каталога (1–3, по умолчанию 2), общий бюджет 60 секунд сохранён; увеличивающаяся задержка повторов.
- Компактные двухколоночные карточки с обложкой слева, автором, серией, статусом обложки и действиями в едином блоке.
- Per-catalog bounded attempt limit and compact two-column result cards.

## 2.0.6 — OPDS progress and compact results

- Реальный номер попытки и фаза запроса, состояние ожидания повтора, прошедшее время; техническая диагностика сворачивается.
- Исправлено перекрытие стилей ссылок автора/серии, мобильная сетка и выравнивание обложек. Состояния обложек сохранены.
- Session-scoped live operation progress, retry reporting and compact responsive results.

## 2.0.5 — OPDS transport timeout regression

- Увеличены ограниченные тайм-ауты сетевых фаз OPDS после измерений на TrueNAS. Общий бюджет метаданных 60 секунд, обложек 30 секунд; проверка TLS и пределы параллелизма сохранены.
- Relaxed bounded OPDS phase timeouts after operator measurements; 60-second metadata and 30-second cover budgets, verified TLS and existing concurrency limits retained.

## 2.0.4 — OPDS cache and cover states

- Кэш публичных метаданных, OpenSearch и обложек с учётом HTTP Cache-Control.
- Раздельные состояния отсутствующей, загружаемой и недоступной обложки; последовательная загрузка видимых изображений.
- Public OPDS metadata, discovery and thumbnail caches with conservative HTTP freshness rules, shared origin limits and explicit cover loading states.

## 2.0.3 — OPDS reliability

- Ограничение ожидания метаданных OPDS, единый бюджет повторов, обработка Retry-After, диагностика фаз и повтор последнего запроса.
- Bounded OPDS metadata operations, structured upstream errors, retry budget and preserved previous results with an explicit timestamp.

## 2.0.2 — Compact OPDS results

- Компактный список, переключатель «Список / Плитка», запоминание вида, переходы по автору и серии, сворачиваемые описания и кнопки форматов.
- Обложки OPDS 1.x/2.0 с безопасным серверным получением изображений с того же HTTPS-хоста и запасной иконкой.
- Compact list and grid views with saved preference, author/series navigation, collapsible descriptions and download format actions. Same-origin OPDS raster thumbnails use authenticated server-side retrieval and a fallback icon.

## 2.0.1 — OPDS UI fix

- Исправлено примыкание поля поиска OPDS к кнопке «Найти»: общий адаптивный ряд, отступы между элементами и место для обводки фокуса.
- Fixed OPDS search input/button spacing and responsive wrapping using the shared form row. No API, database or download behavior changes.

## 2.0.0 — Stable

Первый стабильный выпуск BookFetch.

- Адаптивный веб-интерфейс, светлая и тёмная темы.
- Поиск по разрешённым источникам, OPDS и прямые HTTPS-ссылки.
- Очередь загрузок, пауза, возобновление, история и поддерживаемые серии.
- EPUB, CBZ, M4A, MP3 и M4B; профили загрузок и обработки аудио.
- Настраиваемое хранилище, экспорт EPUB и аудио, интеграция с BookOrbit.
- Локальные аккаунты и общая очередь.
- Установка Docker Compose и TrueNAS Custom App.

First stable BookFetch release.

- Responsive web interface, light and dark themes.
- Authorized source search, OPDS and direct HTTPS links.
- Download queue, pause/resume, history and supported series.
- EPUB, CBZ, M4A, MP3 and M4B; download and audio profiles.
- Configurable storage, EPUB/audio export and BookOrbit integration.
- Local accounts and shared queue.
- Docker Compose and TrueNAS Custom App installation.

[Руководство пользователя](docs/user-guide.md) · [User guide](docs/user-guide.en.md) · [Release notes](docs/RELEASE-NOTES-2.0.0.md)
