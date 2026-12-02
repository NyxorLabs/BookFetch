# Security policy / Политика безопасности

## Supported versions

BookFetch 2.0.0 is the current stable application version. Older alpha, beta and release candidates are not supported. Documentation-only changes do not replace the published image.

## Reporting a vulnerability

Do not report vulnerabilities, passwords, OAuth tokens, private keys or other sensitive material in public Issues or Discussions. If GitHub private vulnerability reporting is enabled, use the repository's [Security advisories](https://github.com/NyxorLabs/BookFetch/security/advisories) to report privately. If it is unavailable, contact the maintainer through an established private channel. Never include a real credential in a reproduction. Provide the affected version, a minimal reproduction, impact and sanitized diagnostics. There is no guaranteed response deadline.

If a credential has been exposed, revoke or rotate it first. Removing it from the latest Git revision alone does not remove it from history.

BookFetch is intended for authorized sources and trusted deployments. Use HTTPS for remote access, keep backups protected, and do not expose the HTTP backend directly to the internet. Known release limitations are documented in [release evidence](docs/RELEASE-004.md).

## Русский

Поддерживается актуальная стабильная версия 2.0.0. Не публикуйте сведения об уязвимостях, пароли, токены, ключи или конфиденциальные данные в Issues и Discussions. Если включена приватная отправка отчётов GitHub, используйте [Security advisories](https://github.com/NyxorLabs/BookFetch/security/advisories); иначе свяжитесь с сопровождающим по уже известному приватному каналу. Укажите версию, минимальный сценарий воспроизведения, влияние и очищенную диагностику. Гарантированный срок ответа не установлен.

При утечке учётных данных сначала отзовите или замените их. Удаление файла из последнего коммита не удаляет его из истории Git.

Для удалённого доступа используйте HTTPS, защищайте резервные копии и не открывайте HTTP-порт приложения напрямую в Интернет. Остаточные риски описаны в [примечаниях к релизу](docs/RELEASE-004.md).
