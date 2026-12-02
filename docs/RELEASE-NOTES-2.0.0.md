# BookFetch 2.0.0 — Stable

First stable release of BookFetch, a self-hosted web application for organizing authorized ebook, audiobook and comic downloads.

## Highlights

- Responsive desktop and mobile interface, light/dark themes.
- Authorized source search, OPDS catalogs and direct HTTPS links.
- Download queue with progress, pause/resume, history and supported series handling.
- EPUB, CBZ, M4A, MP3 and M4B; configurable audio profiles.
- Storage directories, EPUB/audio export and BookOrbit integration.
- Local administrator and reader accounts with a shared library and queue.

## Installation

Image: **ghcr.io/nyxorlabs/bookfetch:2.0.0**

Linux/amd64. Docker Compose or TrueNAS SCALE 25.10+ Custom App. No GPU is required for normal operation.

- [Installation and configuration](https://github.com/NyxorLabs/BookFetch/blob/main/README.en.md)
- [User guide](https://github.com/NyxorLabs/BookFetch/blob/main/docs/user-guide.en.md)
- [Ready-to-use Compose files](https://github.com/NyxorLabs/BookFetch/tree/main/deploy/examples)
- [Screenshots](https://github.com/NyxorLabs/BookFetch/blob/main/docs/screenshots/README.md)

Back up data and configuration before upgrading. No automatic migration from the predecessor application's database is provided. The official TrueNAS Community listing is not yet available.

## Русский

Первый стабильный выпуск BookFetch: адаптивный веб-интерфейс, поиск по разрешённым источникам, OPDS, очередь загрузок, профили аудио, форматы EPUB/CBZ/M4A/MP3/M4B, управление хранилищем, экспорт в BookOrbit и локальные пользователи.

- [Установка и переменные окружения](https://github.com/NyxorLabs/BookFetch/blob/main/README.md)
- [Иллюстрированное руководство пользователя](https://github.com/NyxorLabs/BookFetch/blob/main/docs/user-guide.md)
- [История версий](https://github.com/NyxorLabs/BookFetch/blob/main/CHANGELOG.md)

Перед обновлением сделайте резервную копию. Автоматический перенос базы приложения-предшественника не поддерживается. Официальная публикация в каталоге TrueNAS ещё не выполнена.

## Release verification and limitations

Published image digest: sha256:3a8c08f4ab373e3ecd9772129b758f1b8db28dc6156c2ac468913abeb8ccecf3.

Image source revision: d0626cbc8be4e6920c8b6f0fa335434b755d3f21. Later documentation and catalog revisions are separate from the published image and are linked from main.

[Stable image CI](https://github.com/NyxorLabs/BookFetch/actions/runs/46807240264) and [standalone installation examples](https://github.com/NyxorLabs/BookFetch/actions/runs/46852775316) passed. The security audit deferred 392 unfixed Debian HIGH/CRITICAL findings under the existing policy; this release is not vulnerability-free. See [release evidence](https://github.com/NyxorLabs/BookFetch/blob/main/docs/RELEASE-004.md) and [licensing review](https://github.com/NyxorLabs/BookFetch/blob/main/docs/LICENSING.md). Use only sources, credentials and content you are authorized to access and copy. No affiliation with any content provider is implied.
