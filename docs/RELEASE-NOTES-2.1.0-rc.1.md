# BookFetch 2.1.0-rc.1 — release candidate / кандидат релиза

**Status:** prepared for CI. Do not install until the versioned image is published and verified. Stable image: `ghcr.io/nyxorlabs/bookfetch:2.0.11`. RC will not update `latest`.

## Changes

- Russian and English UI across login/setup, navigation, users, Yandex Books, OPDS, downloads, processing, settings, exports and OAuth callback.
- Explicit browser-local language selection, language negotiation and translated errors. Existing data, metadata, filenames, account roles, profiles and storage configuration are preserved.
- No database schema bump (14). Existing API contracts and OPDS behavior are retained.
- Pre-candidate CI [47060832901](https://github.com/NyxorLabs/BookFetch/actions/runs/47060832901) passed server, browser, deployment, upgrade and technical audit checks. Candidate CI must separately confirm the direct upgrade from the published 2.0.11 digest.
- [Browser screenshots](https://github.com/NyxorLabs/BookFetch/actions/runs/47060832901/artifacts/15697636103) are temporary CI artifacts, not reviewed release screenshots.

## Test installation and upgrade

After publication, use the explicit `ghcr.io/nyxorlabs/bookfetch:2.1.0-rc.1` tag, never `latest`. Prefer a separate test instance with distinct port and writable data/storage/export datasets. To test an upgrade, stop the old instance and make a consistent backup of its database, configuration, tokens, caches and files. Do not start two instances against the same data. Preserve UID/GID 568:3000 and the existing mount mappings. On TrueNAS edit only the image tag of the test app. With Compose, change only its image tag, run `docker compose pull bookfetch` then `docker compose up -d --no-build bookfetch`.

Check `/api/v1/health`: version 2.1.0-rc.1, status ok, database ready. Verify EN/RU on desktop and a real Android browser, sign-in, existing settings, authorized OPDS search, a small authorized download, pause/resume and EPUB/audio export. Test with synthetic or authorized material only. Report errors without tokens, passwords or private paths.

Rollback: stop the RC, restore the consistent pre-upgrade backup if needed, restore the explicit 2.0.11 tag and start again. Do not delete persistent data.

## Русский

Это тестовый выпуск, не Stable. Образ RC можно использовать только после подтверждённой публикации. Предпочтителен отдельный экземпляр с другими путями и портом; не запускайте два контейнера с общей базой. Перед обновлением остановите приложение и сделайте согласованную резервную копию данных, файлов и настроек.

В новой версии переведены все основные разделы интерфейса, поддерживается выбор RU / EN и сохранение языка в браузере. Схема БД остаётся 14. Проверьте авторизацию, сохранность очереди и настроек, OPDS, загрузку, обработку и экспорт на компьютере и Android. Для возврата остановите RC, при необходимости восстановите резервную копию и укажите тег 2.0.11.

Официальный каталог TrueNAS пока не содержит BookFetch. Лицензия и дополнительные требования каталога не считаются согласованными.
