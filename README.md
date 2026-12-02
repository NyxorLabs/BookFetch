<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="server/bookfetch-logo-dark.svg">
    <img alt="BookFetch by NyxorLabs" src="server/bookfetch-logo-light.svg" width="520">
  </picture>

  <h3>Find. Download. Deliver.</h3>

  <a href="docs/RELEASE-004.md"><img alt="Version 2.0.0" src="https://img.shields.io/badge/version-2.0.0-5123f5"></a>
  <a href="https://github.com/NyxorLabs/BookFetch/actions/workflows/server-ci.yml"><img alt="Server CI" src="https://github.com/NyxorLabs/BookFetch/actions/workflows/server-ci.yml/badge.svg"></a>
  <a href="https://github.com/NyxorLabs/BookFetch/pkgs/container/bookfetch"><img alt="Docker GHCR" src="https://img.shields.io/badge/Docker-GHCR-2496ed?logo=docker&logoColor=white"></a>
  <a href="LICENSE"><img alt="Intended license PolyForm Noncommercial" src="https://img.shields.io/badge/license-PolyForm%20Noncommercial-lightgrey"></a>

  <p><b>Русский</b> · <a href="README.en.md">English</a></p>
  <p><a href="#установка">Установка</a> · <a href="#возможности">Возможности</a> · <a href="#документация">Документация</a></p>
</div>

## Что такое BookFetch?

**BookFetch** — приложение для домашнего сервера или NAS, которое помогает находить книги, управлять загрузками и сохранять электронные книги, аудиокниги и комиксы в собственную библиотеку. Управление через браузер на компьютере и смартфоне. Данные и файлы остаются на вашем сервере.

## Возможности

| | |
| --- | --- |
| 📚 **Поиск** | Поиск по настроенным источникам, просмотр каталогов OPDS и добавление серий. |
| ⬇️ **Загрузки** | Очередь, прогресс, пауза, возобновление и история. |
| 🎧 **Аудиокниги** | Профили обработки аудио, выбор формата и настройки экспорта. |
| 📖 **Электронные книги** | Работа с EPUB и CBZ. |
| 📂 **Хранилище** | Настраиваемые каталоги данных, загрузок и экспорта. |
| 🔗 **BookOrbit** | Передача готовых файлов в каталог импорта без ручного копирования. |
| 👥 **Пользователи** | Локальные учётные записи администратора и читателей. |
| 🌗 **Интерфейс** | Светлая и тёмная темы, адаптивная навигация. |

## Установка

**Стабильная версия: 2.0.0.** Контейнер Linux/amd64, Docker или TrueNAS SCALE 25.10+. GPU для обычной работы не нужен.

### Docker Compose

Создайте отдельный каталог для новой установки. Не используйте существующую библиотеку для этих команд.

```bash
mkdir bookfetch
cd bookfetch
sudo install -d -m 770 -o 568 -g 3000 data storage export
```

Создайте файл `compose.yaml`:

```yaml
services:
  bookfetch:
    image: ghcr.io/nyxorlabs/bookfetch:2.0.0
    restart: unless-stopped
    user: "568:3000"
    ports:
      - "127.0.0.1:8788:8788"
    volumes:
      - ./data:/data
      - ./storage:/storage
      - ./export:/bookorbit-drop
    environment:
      BOOKFETCH_EXPORT_ENABLED: "0"
      BOOKFETCH_SECURE_COOKIE: "0"
    read_only: true
    tmpfs:
      - /tmp:rw,nosuid,nodev,noexec,size=32m
    cap_drop:
      - ALL
    security_opt:
      - no-new-privileges:true
```

Запустите приложение и получите одноразовый код настройки:

```bash
docker compose pull
docker compose up -d
docker compose exec bookfetch python -m server.admin setup-code
```

Откройте **http://localhost:8788** на сервере и создайте администратора. Для доступа с других устройств используйте адрес доверенной локальной сети вместо 127.0.0.1 в привязке порта либо HTTPS reverse proxy. Не открывайте HTTP напрямую в Интернет.

### TrueNAS SCALE

В **Apps → Discover → Install via YAML** создайте приложение `bookfetch` и вставьте [готовый YAML](deploy/truenas.yaml). Предварительно создайте отдельные датасеты, укажите собственные пути и выдайте контейнеру права записи. Подробности — в [руководстве по установке](docs/DEPLOY-002.md).

Пакет TrueNAS Community проходит подготовку; приложение пока не представлено в официальном каталоге.

### Обновление

Перед изменением версии сделайте согласованную резервную копию данных и конфигурации. Сохраните существующие пути и идентификаторы пользователя. Используйте [инструкцию обновления](docs/DEPLOY-002.md#обновление-существующего-bookfetch). Автоматической миграции из приложения-предшественника нет.

## Интеграция с BookOrbit

Подключите выделенный каталог импорта к `/bookorbit-drop`, разрешите экспорт через конфигурацию контейнера и выберите нужные направления в настройках BookFetch. У обоих приложений должны быть соответствующие права доступа. Подробности — в [руководстве по установке](docs/DEPLOY-002.md).

## Документация

| Раздел | Содержание |
| --- | --- |
| [Установка и обновление](docs/DEPLOY-002.md) | Docker, TrueNAS, резервное копирование |
| [OAuth и авторизация](docs/AUTH-003.md) | Настройка разрешённого OAuth-клиента |
| [Релиз 2.0.0](docs/RELEASE-004.md) | Возможности, результаты проверок и ограничения |
| [История разработки](docs/DEVELOPMENT-HISTORY.md) | Alpha, Beta, RC и стабильные выпуски |
| [Разработка](docs/DEVELOPMENT.md) | Локальная сборка, тесты, публикация |
| [Безопасность](docs/SEC-002.md) | Проверки зависимостей и образа |
| [TrueNAS Community](docs/TRUENAS-006.md) | Состояние подготовки каталога |

## Авторы и лицензия

BookFetch развивается **NyxorLabs**. Благодарим авторов предшествующих проектов и сторонних компонентов — [авторы и благодарности](AUTHORS.md).

Целевая лицензия для собственного кода с подтверждёнными правами — [PolyForm Noncommercial 1.0.0](LICENSE). Условия сторонних компонентов сохраняются. См. [NOTICE](NOTICE.md), [сторонние лицензии](THIRD_PARTY_LICENSES.md) и [условия выпуска](docs/LICENSING.md).

Репозиторий пока приватный, образ 2.0.0 опубликован. Правовые вопросы и остаточные риски описаны в документации. BookFetch не связан с Яндексом или Bookmate. Используйте только источники и материалы, к которым у вас есть необходимые права.
