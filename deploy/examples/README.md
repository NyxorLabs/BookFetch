# Ready-to-use Docker Compose examples

[Русский](#русский)

| File | Scenario |
| --- | --- |
| [standard.yaml](standard.yaml) | Fresh installation with the optional Yandex Books source enabled, no credentials configured |
| [opds.yaml](opds.yaml) | OPDS and authorized direct links, Yandex Books disabled |
| [bookorbit.yaml](bookorbit.yaml) | Fresh installation with initial EPUB export destination set |

Each file is standalone: no repository clone, build, .env or external Docker network required. Use one file per fresh installation. Linux/amd64, Docker Compose and sudo (or equivalent administration privileges) are required.

Create a new installation directory:

```bash
mkdir bookfetch
cd bookfetch
sudo install -d -m 770 -o 568 -g 3000 data storage export
```

Save the selected YAML file as `compose.yaml` here. If integrating BookOrbit, replace `./export` with the actual dedicated import directory on the host and verify permissions for both apps; do not recursively change an existing library. The export flag sets the initial EPUB destination only. Configure audio export separately under Settings → Export.

```bash
docker compose config --quiet
docker compose pull
docker compose up -d --wait --wait-timeout 180
docker compose exec bookfetch python -m server.admin setup-code
```

Open http://localhost:8788 on the host and create the administrator. To use a phone on your LAN, replace 127.0.0.1 in the port mapping with the server's trusted LAN IP. For an existing HTTPS reverse proxy, choose a bind address the proxy can reach, restrict access to the backend port, and set BOOKFETCH_SECURE_COOKIE to "1". The examples do not install a proxy or TLS. No credentials are required to start; connect authorized sources later.

The database and default results are in `./data`; mounting `./storage` does not automatically select it. Use Settings → Storage. Do not mount the same directory as both results and export. Never run two instances using the same data directory. Back up data before upgrades.

[User guide](../../docs/user-guide.en.md) · [Environment reference](../../README.en.md#environment-variables) · [TrueNAS YAML](https://github.com/NyxorLabs/BookFetch/blob/v2.0.11/deploy/truenas.yaml)

## Русский

| Файл | Сценарий |
| --- | --- |
| [standard.yaml](standard.yaml) | Обычная установка, источник Яндекс Книги включён, OAuth не настроен |
| [opds.yaml](opds.yaml) | OPDS и разрешённые прямые ссылки, Яндекс Книги отключены |
| [bookorbit.yaml](bookorbit.yaml) | Новая установка с начальным каталогом экспорта EPUB |

Каждый файл самодостаточен: не требует клонирования репозитория, сборки, .env или внешней сети Docker. Используйте один файл на новую установку. Требуются Linux/amd64, Docker Compose и sudo либо аналогичные права администратора.

Создайте новый каталог (команды приведены выше), сохраните выбранный YAML как `compose.yaml` и выполните команды запуска и получения кода. Откройте http://localhost:8788 на сервере.

Для BookOrbit замените `./export` на выделенный каталог импорта и проверьте права обоих приложений. Не меняйте рекурсивно права существующей библиотеки. Переменная экспорта задаёт начальное назначение EPUB; аудио настраивается отдельно в Настройки → Экспорт.

Для доступа из локальной сети вместо 127.0.0.1 укажите LAN-IP сервера. При использовании существующего HTTPS reverse proxy выберите доступный ему адрес привязки, ограничьте доступ к порту приложения и включите BOOKFETCH_SECURE_COOKIE. Шаблоны сами не устанавливают TLS или прокси. Учётные данные не нужны для запуска; подключайте разрешённые источники через интерфейс.

База и стандартные результаты находятся в `./data`. Подключённый `./storage` выбирается в Настройки → Хранение. Не используйте одну папку для результатов и экспорта. Не запускайте два экземпляра с общей БД. Перед обновлением сделайте резервную копию.

[Руководство пользователя](../../docs/user-guide.md) · [Переменные окружения](../../README.md#переменные-окружения) · [TrueNAS YAML](https://github.com/NyxorLabs/BookFetch/blob/v2.0.11/deploy/truenas.yaml)
