# BookFetch 2.1.0 — bilingual web interface

**Status:** stable container published on 2026-12-03. Both `2.1.0` and `latest` were verified at `sha256:5af89d1e2342dd6b4f541b4ec2ffd65ef999c87d9f9d2477c43b4e6454229f82` by [Server CI 47081426540](https://github.com/NyxorLabs/BookFetch/actions/runs/47081426540).

## English

- Russian and English throughout the web interface: initial setup, sign-in, discovery, OPDS, queue and processing, account management, settings, exports and OAuth callback.
- Explicit RU/EN selector, browser language negotiation and persistent browser-local preference.
- Localized errors and responsive navigation. Book/provider metadata, filenames, account roles, saved profiles and storage configuration are preserved.
- Existing OPDS improvements from 2.0.11 are retained. Database schema remains 14.

## Русский

- Русский и английский интерфейс: первичная настройка, вход, поиск, OPDS, загрузки, обработка, пользователи, настройки, экспорт и OAuth.
- Переключатель RU / EN и сохранение языка в браузере.
- Сохранены метаданные книг, имена файлов, настройки, профили, учётные записи и существующая работа OPDS.
- Схема базы данных не изменена (14).

## Validation / Проверка

RC publication [47076534506](https://github.com/NyxorLabs/BookFetch/actions/runs/47076534506) passed server, desktop/mobile Chromium, TrueNAS bind-mount and direct upgrade checks, plus technical dependency and container audits. Repeat history audit [47078501782](https://github.com/NyxorLabs/BookFetch/actions/runs/47078501782) passed. On 2026-12-03 the owner confirmed all eight RC acceptance checks on TrueNAS including Android and BookOrbit export. Final 2.1.0 Server CI 47081426540 passed both direct upgrade paths, container identity verification, publication and stable tag promotion. Final history audit [47081426446](https://github.com/NyxorLabs/BookFetch/actions/runs/47081426446) passed. Native catalog installation remains unverified.

## Installation and update / Установка и обновление

Use the explicit image tag `ghcr.io/nyxorlabs/bookfetch:2.1.0` or the verified stable `latest` tag. Stop the old instance, make a consistent backup and retain all existing host paths, mounts, environment and UID/GID 568:3000. Update the image only. Never run two instances with the same database. Check `/api/v1/health`: status ok, database ready, version 2.1.0.

Перед обновлением остановите приложение, сделайте согласованную резервную копию данных и конфигурации, затем замените только тег образа на 2.1.0. Пути, переменные окружения и права доступа сохраняются. Проверьте состояние, авторизацию, очереди, язык и экспорт. При необходимости остановите новую версию, восстановите согласованную резервную копию и прежний версионный тег.

BookFetch is not an official TrueNAS catalog app yet. Use authorized sources and content only. Development was AI-assisted; technical security audit results do not constitute legal clearance.
