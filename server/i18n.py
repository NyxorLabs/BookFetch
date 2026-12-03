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
