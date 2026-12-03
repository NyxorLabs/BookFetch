"""Explicit UI message catalogs and browser locale selection.

Only trusted catalog strings are rendered; book metadata and API values are not translated.
"""
from html import escape
import json
from string import Template

SUPPORTED = ("ru", "en")
COOKIE = "bookfetch_language"

LOGIN_MESSAGES = {
    "ru": {
        "heading": "Вход", "username": "Логин", "password": "Пароль",
        "show": "Показать", "hide": "Скрыть", "submit": "Войти",
        "language": "Язык интерфейса",
        "rate_limited": "Слишком много попыток. Повторите через минуту.",
        "failed": "Не удалось войти", "unavailable": "Сервер недоступен",
    },
    "en": {
        "heading": "Sign in", "username": "Username", "password": "Password",
        "show": "Show", "hide": "Hide", "submit": "Sign in",
        "language": "Interface language",
        "rate_limited": "Too many attempts. Try again in a minute.",
        "failed": "Sign-in failed", "unavailable": "Server unavailable",
    },
}


def choose_locale(preference=None, accept_language=""):
    """An explicit supported preference wins; otherwise honor browser priorities.

    An absent header preserves the previous Russian default. Unsupported browser
    languages fall back to English. Never reflect an arbitrary locale into HTML.
    """
    if preference in SUPPORTED:
        return preference
    if not accept_language:
        return "ru"
    choices = []
    for order, entry in enumerate(accept_language.split(",")):
        tag, *params = entry.strip().split(";")
        primary = tag.strip().lower().split("-", 1)[0]
        if primary not in SUPPORTED:
            continue
        quality = 1.0
        for param in params:
            key, sep, value = param.strip().partition("=")
            if key.lower() == "q":
                try:
                    quality = float(value) if sep else 0
                except ValueError:
                    quality = 0
        if 0 < quality <= 1:
            choices.append((quality, -order, primary))
    return max(choices)[2] if choices else "en"


_LOGIN = Template("""<nav aria-label="$language"><a href="/login?lang=ru" lang="ru"$ru_current>Русский</a> · <a href="/login?lang=en" lang="en"$en_current>English</a></nav>
<h2>$heading</h2><form id="login"><label for="user">$username</label><input id="user" value="admin" autocomplete="username" required maxlength="64"><label for="pw">$password</label><div class="login-password"><input id="pw" type="password" autocomplete="current-password" required maxlength="128"><button id="show" type="button" aria-controls="pw" aria-pressed="false">$show</button></div><button>$submit</button></form><p id="msg" role="status"></p>
<script>
const messages=$messages;
const pw=document.getElementById('pw'),show=document.getElementById('show');show.onclick=()=>{const visible=pw.type==='password';pw.type=visible?'text':'password';show.textContent=visible?messages.hide:messages.show;show.setAttribute('aria-pressed',String(visible))};
document.getElementById('login').onsubmit=async e=>{e.preventDefault();const msg=document.getElementById('msg');try{const r=await fetch('/api/v1/auth/login',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({username:document.getElementById('user').value,password:pw.value})});if(r.ok){location.replace('/');return}msg.textContent=r.status===429?messages.rate_limited:messages.failed;}catch{msg.textContent=messages.unavailable;}pw.value='';};
</script>""")


def render_login(locale):
    catalog = LOGIN_MESSAGES[locale]
    return _LOGIN.substitute(
        **{key: escape(value) for key, value in catalog.items()},
        ru_current=' aria-current="true"' if locale == "ru" else "",
        en_current=' aria-current="true"' if locale == "en" else "",
        messages=json.dumps(catalog, ensure_ascii=False).replace("<", "\\u003c"),
    )


SETUP_MESSAGES = {
    "ru": {
        "heading": "Первичная настройка",
        "intro": "Создайте администратора <strong>admin</strong>. Чтобы подтвердить доступ к серверу, получите одноразовый код в терминале контейнера:",
        "warning": "Код действует 15 минут. Не передавайте его другим лицам. Для удалённой настройки используйте HTTPS.",
        "code": "Код установки",
        "new_password": "Новый пароль",
        "repeat": "Повторите пароль",
        "show": "Показать",
        "hide": "Скрыть",
        "submit": "Создать администратора",
        "language": "Язык интерфейса",
        "upper": "Заглавная буква (A–Z)",
        "lower": "Строчная буква (a–z)",
        "digit": "Цифра (0–9)",
        "special": "Спецсимвол из ",
        "matches": "Пароли совпадают",
        "length": "От {min} до {max} символов",
        "invalid_code": "Код неверен или истёк. Получите новый код.",
        "invalid_password": "Пароль не соответствует требованиям.",
        "http_error": "Ошибка HTTP ",
        "unavailable": "Сервер недоступен"
    },
    "en": {
        "heading": "Initial setup",
        "intro": "Create the <strong>admin</strong> account. To verify server access, obtain a one-time code in the container terminal:",
        "warning": "The code is valid for 15 minutes. Do not share it. Use HTTPS for remote setup.",
        "code": "Setup code",
        "new_password": "New password",
        "repeat": "Repeat password",
        "show": "Show",
        "hide": "Hide",
        "submit": "Create administrator",
        "language": "Interface language",
        "upper": "Uppercase letter (A–Z)",
        "lower": "Lowercase letter (a–z)",
        "digit": "Digit (0–9)",
        "special": "Special character from ",
        "matches": "Passwords match",
        "length": "{min} to {max} characters",
        "invalid_code": "Invalid or expired code. Obtain a new code.",
        "invalid_password": "Password does not meet the requirements.",
        "http_error": "HTTP error ",
        "unavailable": "Server unavailable"
    }
}


WORKSPACE_MESSAGES = {
    "ru": {
        "add": "Добавить книги",
        "downloads": "Загрузки",
        "users": "Пользователи",
        "settings": "Настройки",
        "users_desc": "Управление локальными аккаунтами и сеансами.",
        "add_desc": "Выберите произведение и формат.",
        "theme": "Тема оформления",
        "choose_theme": "Выбор темы",
        "system": "Системная",
        "light": "Светлая",
        "dark": "Тёмная",
        "theme_prefix": "Тема: ",
        "theme_hint": ". Выбрать тему",
        "account_menu": "Меню аккаунта",
        "account": "Аккаунт",
        "local_account": "Локальный аккаунт",
        "checking": "Проверка…",
        "logout": "Выйти",
        "sections": "Разделы",
        "library": "БИБЛИОТЕКА",
        "management": "УПРАВЛЕНИЕ",
        "language": "Язык интерфейса",
        "admin": "Администратор",
        "user": "Пользователь",
        "cancel": "Отмена",
        "proceed": "Продолжить",
        "confirm": "Подтверждение",
        "close_notification": "Закрыть уведомление",
        "search_desc": "Найдите книгу в подключённом каталоге.",
        "direct_desc": "Добавьте разрешённую прямую HTTPS-ссылку.",
        "settings_desc": "Управление источниками, профилями и интеграцией."
    },
    "en": {
        "add": "Add books",
        "downloads": "Downloads",
        "users": "Users",
        "settings": "Settings",
        "users_desc": "Manage local accounts and sessions.",
        "add_desc": "Choose a book and format.",
        "theme": "Appearance",
        "choose_theme": "Choose theme",
        "system": "System",
        "light": "Light",
        "dark": "Dark",
        "theme_prefix": "Theme: ",
        "theme_hint": ". Choose theme",
        "account_menu": "Account menu",
        "account": "Account",
        "local_account": "Local account",
        "checking": "Checking…",
        "logout": "Sign out",
        "sections": "Sections",
        "library": "LIBRARY",
        "management": "MANAGEMENT",
        "language": "Interface language",
        "admin": "Administrator",
        "user": "User",
        "cancel": "Cancel",
        "proceed": "Continue",
        "confirm": "Confirmation",
        "close_notification": "Dismiss notification",
        "search_desc": "Find a book in a connected catalog.",
        "direct_desc": "Add an authorized direct HTTPS link.",
        "settings_desc": "Manage sources, profiles and integration."
    }
}


def workspace_messages_json(locale):
    return json.dumps(WORKSPACE_MESSAGES[locale], ensure_ascii=False).replace("<", "\\u003c")


USERS_MESSAGES = {
    "ru": {
        "create": "Создать пользователя",
        "shared": "У всех аккаунтов общие очередь, файлы, источники и настройки. Только администратор управляет пользователями.",
        "username": "Логин",
        "example": "Например, reader",
        "accounts": "Аккаунты",
        "refresh": "Обновить",
        "invalid_username": "Логин: латинские буквы, цифры, точка, дефис или подчёркивание.",
        "username_exists": "Логин уже занят.",
        "invalid_password": "Пароль не соответствует требованиям.",
        "user_not_found": "Пользователь не найден.",
        "invalid_fields": "Проверьте поля формы.",
        "invalid_current_password": "Текущий пароль неверен.",
        "rate_limited": "Слишком много попыток. Повторите через минуту.",
        "session_ended": "Сессия завершена",
        "unavailable": "Сервер недоступен",
        "forbidden": "Недостаточно прав",
        "database_busy": "База данных временно занята",
        "http_error": "Ошибка HTTP ",
        "show": "Показать",
        "hide": "Скрыть",
        "length": "От {min} до {max} символов",
        "upper": "Заглавная буква (A–Z)",
        "lower": "Строчная буква (a–z)",
        "digit": "Цифра (0–9)",
        "special": "Спецсимвол из ",
        "not_met": "Не выполнено: ",
        "met": "Выполнено: ",
        "password": "Пароль",
        "blocked": "Заблокирован",
        "active": "Активен",
        "protected": "Защищённый аккаунт. После смены пароля все сеансы администратора завершатся. Сеансы остальных пользователей сохранятся.",
        "change_admin_password": "Сменить пароль администратора",
        "current_password": "Текущий пароль",
        "save_password": "Сохранить пароль",
        "new_password": "Новый пароль",
        "change_password": "Сменить пароль",
        "saved": "Изменения сохранены.",
        "unblock": "Разблокировать",
        "block": "Заблокировать",
        "revoke": "Завершить сеансы",
        "delete": "Удалить аккаунт",
        "confirm_action": "{action}? Общие загрузки и файлы останутся.",
        "manage_account": "Управление аккаунтом",
        "empty": "Дополнительных пользователей пока нет.",
        "created": "Пользователь создан."
    },
    "en": {
        "create": "Create user",
        "shared": "All accounts share the queue, files, sources and settings. Only the administrator can manage users.",
        "username": "Username",
        "example": "For example, reader",
        "accounts": "Accounts",
        "refresh": "Refresh",
        "invalid_username": "Username: use Latin letters, digits, a period, hyphen or underscore.",
        "username_exists": "Username already exists.",
        "invalid_password": "Password does not meet the requirements.",
        "user_not_found": "User not found.",
        "invalid_fields": "Check the form fields.",
        "invalid_current_password": "Current password is incorrect.",
        "rate_limited": "Too many attempts. Try again in a minute.",
        "session_ended": "Session ended",
        "unavailable": "Server unavailable",
        "forbidden": "Insufficient permissions",
        "database_busy": "Database temporarily busy",
        "http_error": "HTTP error ",
        "show": "Show",
        "hide": "Hide",
        "length": "{min} to {max} characters",
        "upper": "Uppercase letter (A–Z)",
        "lower": "Lowercase letter (a–z)",
        "digit": "Digit (0–9)",
        "special": "Special character from ",
        "not_met": "Not met: ",
        "met": "Met: ",
        "password": "Password",
        "blocked": "Blocked",
        "active": "Active",
        "protected": "Protected account. Changing the password ends all administrator sessions. Other users' sessions are preserved.",
        "change_admin_password": "Change administrator password",
        "current_password": "Current password",
        "save_password": "Save password",
        "new_password": "New password",
        "change_password": "Change password",
        "saved": "Changes saved.",
        "unblock": "Unblock",
        "block": "Block",
        "revoke": "End sessions",
        "delete": "Delete account",
        "confirm_action": "{action}? Shared downloads and files will be preserved.",
        "manage_account": "Manage account",
        "empty": "No additional users yet.",
        "created": "User created."
    }
}
