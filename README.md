<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="server/bookfetch-logo-dark.svg">
    <img alt="BookFetch by NyxorLabs" src="server/bookfetch-logo-light.svg" width="520">
  </picture>

  <h3>Find. Download. Deliver.</h3>

  <a href="CHANGELOG.md"><img alt="Version 2.0.0" src="https://img.shields.io/badge/version-2.0.0-5123f5"></a>
  <a href="https://github.com/NyxorLabs/BookFetch/actions/workflows/server-ci.yml"><img alt="Server CI" src="https://github.com/NyxorLabs/BookFetch/actions/workflows/server-ci.yml/badge.svg"></a>
  <a href="https://github.com/NyxorLabs/BookFetch/pkgs/container/bookfetch"><img alt="Docker GHCR" src="https://img.shields.io/badge/Docker-GHCR-2496ed?logo=docker&logoColor=white"></a>
  <a href="LICENSE"><img alt="Intended license PolyForm Noncommercial" src="https://img.shields.io/badge/license-PolyForm%20Noncommercial-lightgrey"></a>

  <p><b>Русский</b> · <a href="README.en.md">English</a></p>
  <p><a href="#установка">Установка</a> · <a href="#возможности">Возможности</a> · <a href="#скриншоты">Скриншоты</a> · <a href="#переменные-окружения">Environment</a> · <a href="#документация">Документация</a></p>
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

## Скриншоты

![BookFetch — добавление книг на компьютере](docs/screenshots/desktop-add-books.png)

<p align="center">
  <img src="docs/screenshots/mobile-add-books.png" alt="Добавление книг — мобильный вид" width="230">
  <img src="docs/screenshots/mobile-downloads.png" alt="Загрузки — мобильный вид" width="230">
  <img src="docs/screenshots/mobile-system.png" alt="Состояние приложения — мобильный вид" width="230">
</p>

Реальный интерфейс версии 2.0.0. Мобильный вид снят в режиме эмуляции браузера. [Все 13 скриншотов](docs/screenshots/README.md).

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
      BOOKFETCH_YANDEX_ENABLED: "1"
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

### Готовые конфигурации

| Сценарий | Файл Compose |
| --- | --- |
| Обычная установка | [standard.yaml](deploy/examples/standard.yaml) |
| OPDS и прямые ссылки | [opds.yaml](deploy/examples/opds.yaml) |
| Экспорт в BookOrbit | [bookorbit.yaml](deploy/examples/bookorbit.yaml) |

Сохраните один из файлов как `compose.yaml` в отдельном новом каталоге. [Инструкция к примерам](deploy/examples/README.md#русский) содержит требования к правам и команды запуска. Клонировать исходный код не требуется.

### TrueNAS SCALE

В **Apps → Discover → Install via YAML** создайте приложение `bookfetch` и вставьте [готовый YAML](deploy/truenas.yaml). Предварительно создайте отдельные датасеты, укажите собственные пути и выдайте контейнеру права записи. Подробности — в [руководстве пользователя](docs/user-guide.md).

Пакет TrueNAS Community проходит подготовку; приложение пока не представлено в официальном каталоге.

Для Docker Compose и Portainer можно выбрать `ghcr.io/nyxorlabs/bookfetch:latest` — тег последней стабильной версии (после успешной публикации). Версионный тег предпочтителен для воспроизводимой установки. Alpha, beta и RC не обновляют `latest`. В официальном кандидате TrueNAS используется конкретная версия и digest.

### Обновление

Перед изменением версии сделайте согласованную резервную копию данных и конфигурации. Сохраните существующие пути и идентификаторы пользователя. Используйте [инструкцию обновления](docs/user-guide.md#обновление-и-резервное-копирование). Автоматической миграции из приложения-предшественника нет.

## Переменные окружения

Указываются в разделе `environment:` файла Compose или Custom App в TrueNAS. Готовый Compose из репозитория передаёт первые семь переменных из `.env`; последняя — расширенная настройка контейнера, а не подстановка Compose. Для запуска приложения OAuth-данные не обязательны.

| Переменная | Значение | По умолчанию | Описание |
| --- | --- | --- | --- |
| `BOOKFETCH_YANDEX_ENABLED` | `0` / `1` | `0` → `1` | Включает источник Яндекс Книги. Сам по себе не авторизует аккаунт. |
| `BOOKFETCH_OAUTH_CLIENT_ID` | строка | `""` | Идентификатор зарегистрированного OAuth-клиента, которым разрешено пользоваться. Нужен для входа через OAuth. |
| `BOOKFETCH_OAUTH_CLIENT_SECRET` | строка | `""` | Секрет OAuth-клиента, если выбранный режим и провайдер требуют его. Не нужен для ручного входа через браузер. |
| `BOOKFETCH_OAUTH_CALLBACK_URL` | URL | `""` | Зарегистрированный адрес обратного вызова для автоматического входа. Для ручного входа оставьте пустым. |
| `BOOKFETCH_EXPORT_ENABLED` | `0` / `1` | `0` | Начальное назначение экспорта EPUB: при `1` — `/bookorbit-drop`. Сохранённые настройки экспорта имеют приоритет; аудио настраивается отдельно. |
| `BOOKFETCH_OPDS_CATALOGS` | JSON | `[]` | Начальный список каталогов OPDS. Импортируется при инициализации списка в БД; дальнейшие изменения выполняются в интерфейсе. |
| `BOOKFETCH_SECURE_COOKIE` | `0` / `1` | `0` | При `1` cookie сессии предназначены для HTTPS. Включайте только при доступе через HTTPS; TLS настраивается отдельно. |
| `BOOKFETCH_DATA_DIR` | путь | `/data` | Внутренний каталог базы и секретов. Оставляйте `/data` при стандартной установке; изменение требует согласования всех монтирований и настроек. |

Для переменной включения источника `0 → 1` означает, что сам образ по умолчанию отключает источник, а штатные шаблоны Compose и TrueNAS включают его. В YAML заключайте значения в кавычки. Пустая строка означает, что параметр не настроен.

### Настройки Compose (.env)

Эти пять параметров используются готовым [compose.yaml](compose.yaml) из репозитория для настройки Docker и не являются переменными самого приложения. На самостоятельный пример выше они не влияют без соответствующих подстановок. В TrueNAS YAML изменяйте непосредственно разделы `ports` и `volumes`.

| Переменная | По умолчанию | Описание |
| --- | --- | --- |
| `BOOKFETCH_BIND_IP` | `127.0.0.1` | IP хоста для публикации Web UI. |
| `BOOKFETCH_PORT` | `8788` | Внешний порт. Внутренний порт контейнера остаётся 8788. |
| `BOOKFETCH_DATA_PATH` | `/mnt/NVME/BookFetch/data` | Каталог хоста для `/data`. Измените на свой реальный путь. |
| `BOOKFETCH_STORAGE_PATH` | `bookfetch-storage` | Именованный том или каталог хоста для `/storage`. Выбор места загрузок — в интерфейсе. |
| `BOOKFETCH_EXPORT_PATH` | `bookfetch-export` | Именованный том или каталог хоста для `/bookorbit-drop`. Не включает экспорт автоматически. |

Каталоги OPDS, профили аудио, рабочие папки и шаблоны экспорта обычно настраиваются в веб-интерфейсе. Не помещайте токены аккаунтов в Compose и не передавайте секреты в логах. Примеры и приоритеты настроек — в [руководстве пользователя](docs/user-guide.md#настройка).

## Интеграция с BookOrbit

Подключите выделенный каталог импорта к `/bookorbit-drop`, разрешите экспорт через конфигурацию контейнера и выберите нужные направления в настройках BookFetch. У обоих приложений должны быть соответствующие права доступа. Подробности — в [руководстве пользователя](docs/user-guide.md).

## Документация

| Руководство | Что в нём |
| --- | --- |
| [Руководство пользователя](docs/user-guide.md) | Первый запуск, аккаунты, источники, загрузки и профили |
| [Установка и настройка](docs/user-guide.md#настройка) | Environment, хранилище, права доступа и HTTPS |
| [BookOrbit и экспорт](docs/user-guide.md#bookorbit-и-экспорт) | Каталоги и шаблоны имён |
| [Обновление и резервное копирование](docs/user-guide.md#обновление-и-резервное-копирование) | Безопасное обновление и сохранение данных |
| [Частые вопросы и ошибки](docs/user-guide.md#решение-проблем) | Причины ошибок и способы их исправить |

[Техническая документация для разработчиков](docs/DEVELOPMENT.md) · [История разработки](docs/DEVELOPMENT-HISTORY.md) · [История версий](CHANGELOG.md) · [Примечания к релизу](docs/RELEASE-NOTES-2.0.0.md)

## Авторы и лицензия

BookFetch развивается **NyxorLabs**. Благодарим авторов предшествующих проектов и сторонних компонентов — [авторы и благодарности](AUTHORS.md).

Целевая лицензия для собственного кода с подтверждёнными правами — [PolyForm Noncommercial 1.0.0](LICENSE). Условия сторонних компонентов сохраняются. См. [NOTICE](NOTICE.md), [сторонние лицензии](THIRD_PARTY_LICENSES.md) и [условия выпуска](docs/LICENSING.md).

Репозиторий публичный, стабильный релиз и образ 2.0.0 опубликованы. Правовые вопросы и остаточные риски описаны в документации. BookFetch не связан с Яндексом или Bookmate. Используйте только источники и материалы, к которым у вас есть необходимые права.
