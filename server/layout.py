"""Shared workspace header and navigation for all application views."""
from html import escape
from server import brand, i18n

NAV_ITEMS = (
    ("yandex", "＋", "Добавить книги"),
    ("downloads", "⇩", "Загрузки"),
    ("users", "♙", "Пользователи"),
    ("settings", "⚙", "Настройки"),
)


NAV_ICONS = {
    "yandex": '<path d="M12 7v10M7 12h10"/><rect x="3" y="3" width="18" height="18" rx="4"/>',
    "downloads": '<path d="M12 3v12m-5-5 5 5 5-5M4 16v4h16v-4"/>',
    "users": '<circle cx="9" cy="8" r="3"/><path d="M3 20v-2a6 6 0 0 1 12 0v2m1-15a3 3 0 0 1 0 6m2 3a5 5 0 0 1 3 5"/>',
    "settings": '<path d="M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8z"/><path d="M10 3h4l.7 2.4 2 .9L19 5l2 3-1.6 2 .2 2.3L22 14l-2 3-2.5-.5-2 1.2L15 21h-5l-.7-2.5-2-.9L5 19l-2-3 1.6-2-.2-2.3L2 10l2-3 2.5.5 2-1.2z"/>',
}


def nav_icon(key):
    return '<svg class="navicon" aria-hidden="true" focusable="false" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">'+NAV_ICONS[key]+'</svg>'


def workspace_start(active=None, locale="ru"):
    standalone=active=="users"
    m=i18n.WORKSPACE_MESSAGES[locale]
    def t(key):
        return escape(m[key])
    title=m["users"] if standalone else m["add"]
    description=m["users_desc"] if standalone else m["add_desc"]
    parts=[f'<div class="workspace"><header class="appheader"><a class="brand" href="/" title="{brand.NAME} · {brand.TAGLINE}">{brand.lockup()}</a><div class="headeractions"><div class="language-switch" role="group" aria-label="{t("language")}"><a href="?lang=ru" data-ui-language="ru" lang="ru" aria-current="{str(locale=="ru").lower()}">RU</a><a href="?lang=en" data-ui-language="en" lang="en" aria-current="{str(locale=="en").lower()}">EN</a></div><details class="thememenu"><summary id="theme-trigger" aria-label="{t("theme")}" title="{t("theme")}"><svg data-theme-icon="system" aria-hidden="true" focusable="false" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="13" rx="2"/><path d="M8 21h8M12 17v4"/></svg><svg data-theme-icon="light" aria-hidden="true" focusable="false" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M4.93 4.93l1.42 1.42m11.3 11.3 1.42 1.42m0-14.14-1.42 1.42M6.35 17.65l-1.42 1.42"/></svg><svg data-theme-icon="dark" aria-hidden="true" focusable="false" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M20.9 13.35A9 9 0 0 1 10.65 3.1a9 9 0 1 0 10.25 10.25Z"/></svg></summary><div class="themepopup" aria-label="{t("choose_theme")}"><button type="button" data-theme-choice="system" aria-pressed="true"><svg data-theme-icon="system" aria-hidden="true" focusable="false" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="13" rx="2"/><path d="M8 21h8M12 17v4"/></svg><span>{t("system")}</span></button><button type="button" data-theme-choice="light" aria-pressed="false"><svg data-theme-icon="light" aria-hidden="true" focusable="false" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M4.93 4.93l1.42 1.42m11.3 11.3 1.42 1.42m0-14.14-1.42 1.42M6.35 17.65l-1.42 1.42"/></svg><span>{t("light")}</span></button><button type="button" data-theme-choice="dark" aria-pressed="false"><svg data-theme-icon="dark" aria-hidden="true" focusable="false" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M20.9 13.35A9 9 0 0 1 10.65 3.1a9 9 0 1 0 10.25 10.25Z"/></svg><span>{t("dark")}</span></button></div></details><details class="accountmenu"><summary id="account-trigger" aria-label="{t("account_menu")}"><span class="accountavatar"><svg aria-hidden="true" focusable="false" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="8" r="3.5"/><path d="M5 20v-1a7 7 0 0 1 14 0v1"/></svg></span><span id="accountname">{t("account")}</span><svg class="accountchevron" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="m6 9 6 6 6-6"/></svg></summary><div class="accountpopup"><div class="accountmeta"><strong>{t("local_account")}</strong><small id="accountrole">{t("checking")}</small></div><button id="logout" type="button"><svg aria-hidden="true" focusable="false" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M10 17l5-5-5-5M15 12H3M14 4h5a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2h-5"/></svg><span>{t("logout")}</span></button></div></details></div></header>',
           f'<div class="layout"><nav aria-label="{t("sections")}"><small class="navlabel">{t("library")}</small>']
    for key, icon, _ in NAV_ITEMS:
        label=t("add" if key=="yandex" else key)
        if key=="users":
            parts.append(f'<small class="navlabel">{t("management")}</small>')
            attrs='aria-current="page"' if standalone else 'hidden'
            parts.append(f'<a id="userslink" href="/users" {attrs}>{nav_icon(key)}<span class="navtext">{label}</span></a>')
        elif standalone:
            parts.append(f'<a href="/#{key}">{nav_icon(key)}<span class="navtext">{label}</span></a>')
        else:
            parts.append(f'<button type="button" data-tab="{key}">{nav_icon(key)}<span class="navtext">{label}</span></button>')
    parts.append(f'</nav><div class="maincolumn"><div class="toolbar"><div><h2 id="pagetitle">{escape(title)}</h2><p id="pagedesc" class="muted">{escape(description)}</p></div></div>')
    return "\n".join(parts)+"\n"


UI_CSS = """
.workspace .appheader .language-switch{display:flex;gap:2px;padding:2px;border:1px solid var(--line);border-radius:8px;align-items:center;background:var(--panel)}
.workspace .appheader .language-switch a{display:inline-flex;align-items:center;justify-content:center;min-height:38px;padding:4px 7px;box-sizing:border-box;border-radius:6px;color:inherit;text-decoration:none;font-size:.8rem;flex:none}
.workspace .appheader .language-switch a:hover{background:var(--muted)}
.workspace .appheader .language-switch a:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.workspace .appheader .language-switch a[aria-current="true"]{background:var(--accent);color:var(--app-onaccent)}
@media(max-width:390px){.workspace .appheader .language-switch a{padding:3px 4px}.workspace .appheader .headeractions{gap:4px}}

:root{
 color-scheme:light dark;
 --app-bg:light-dark(#f4f4fa,#101321);
 --app-panel:light-dark(#ffffff,#1b2032);
 --app-raised:light-dark(#ecebf9,#292d45);
 --app-field:light-dark(#faf9ff,#141827);
 --app-line:light-dark(#d4d5e4,#424965);
 --app-control-line:light-dark(#858aa2,#747e9a);
 --app-text:light-dark(#0c153f,#f1f0ff);
 --app-muted:light-dark(#46506a,#c0c3d6);
 --app-placeholder:light-dark(#555d77,#aeb4ca);
 --app-accent:light-dark(#4b28d6,#b5a4ff);
 --app-accent-hover:light-dark(#3d1db9,#c8bbff);
 --app-onaccent:light-dark(#ffffff,#17102e);
 --app-danger:light-dark(#a51c30,#ffb4bc);
 --app-success:light-dark(#166534,#86efac);
 --app-warning:light-dark(#92400e,#fcd69a);
 font-family:system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;
 font-size:16px
}
body{background:var(--app-bg);color:var(--app-text)}
body:has(.appheader){max-width:1480px;margin:0 auto;padding:0 24px}
body:has(.appheader)>h1,body:has(.appheader)>small{display:none}
.workspace{--line:var(--app-line);--panel:var(--app-panel);--muted:var(--app-raised);--accent:var(--app-accent);font-size:15px;line-height:1.55}
.workspace .appheader{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:14px 0;border-bottom:1px solid var(--line);margin-bottom:20px;min-height:44px}
.workspace .brand{display:flex;align-items:center;gap:9px;font-weight:750;font-size:21px;text-decoration:none;color:inherit;min-width:0}
.workspace .brand>img,.loginbrand>img{display:block;width:44px;height:44px;flex:none;object-fit:contain}
.brandword{display:block;white-space:nowrap;line-height:1.04;font-size:24px;letter-spacing:-.7px;font-weight:750;color:var(--app-text)}
.brandfetch{color:var(--app-accent)}
.workspace .brand .brandword small,.loginbrand .brandword small{display:block;font-size:12px;line-height:1.35;letter-spacing:.15px;font-weight:500;color:var(--app-muted);opacity:1;margin-top:3px}
.loginbrand{display:flex;align-items:center;gap:12px;margin:0 0 7px}
.loginbrand>img{width:60px;height:60px}
.loginbrand .brandword{font-size:32px}
.loginbrand .brandword small{font-size:15px}
.workspace .maincolumn{min-width:0}
.workspace .source-divider{border:0;border-top:1px solid var(--line);margin:18px 0}
.workspace .yandex-search-card{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:10px 12px;margin:6px 0;border:1px solid var(--line);border-radius:10px}.workspace .yandex-search-card>div{min-width:0;flex:1}.workspace .yandex-search-cover{position:relative;display:grid;place-items:center;flex:0 0 64px;width:64px;height:96px;border-radius:6px;overflow:hidden;background:var(--panel);border:1px solid var(--line);font-size:24px;color:var(--app-muted)}.workspace .yandex-search-cover img{position:absolute;inset:0;width:100%;height:100%;object-fit:contain;background:var(--panel)}.workspace .yandex-search-card>.yandex-search-actions{display:flex;flex:0 0 auto;align-items:center;gap:8px;flex-wrap:wrap}.workspace .yandex-search-group{margin:14px 0}.workspace .yandex-search-group h4{margin:10px 0 6px;font-size:.95rem}.workspace .yandex-search-card strong{overflow-wrap:anywhere}.workspace .yandex-search-card p{margin:4px 0}.workspace .yandex-search-card button,.workspace .yandex-search-card a{flex:none}@media(max-width:480px){.workspace .yandex-search-card{display:grid;grid-template-columns:52px minmax(0,1fr);gap:8px}.workspace .yandex-search-cover{width:52px;height:78px;grid-row:1 / 3}.workspace .yandex-search-card>.yandex-search-actions{grid-column:2;justify-content:flex-start}.workspace .yandex-search-card>.yandex-search-actions button{max-width:100%;white-space:normal}}
.workspace .toolbar{margin:0 0 16px;padding:0;border:0;min-height:54px}
.workspace .toolbar h2{font-size:28px;letter-spacing:-.45px;line-height:1.25}
.workspace .toolbar p{color:var(--app-muted);opacity:1}
.workspace nav{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:8px;gap:5px}
.workspace nav button,.workspace nav a{min-height:46px;font-weight:550;white-space:normal}
.workspace nav button:hover:not(:disabled),.workspace nav a:hover{background:var(--muted)}
.workspace nav [aria-current="page"],.workspace nav [aria-current="page"]:hover{background:var(--accent)!important;color:var(--app-onaccent)}
.workspace .sectiontabs{display:flex;gap:6px;flex-wrap:wrap;border:1px solid var(--line);background:var(--panel);padding:5px;border-radius:12px;margin:0 0 14px}
.workspace .sectiontabs button{flex:1 1 125px;margin:0;border:0;min-height:44px;border-radius:8px;background:transparent;font-weight:550}
.workspace .sectiontabs button[aria-current="page"]{background:var(--accent);color:var(--app-onaccent)}
.workspace section,.workspace .panel{border-radius:14px;padding:20px;box-shadow:0 1px 2px #00000008}
.workspace .primary,.workspace .downloadbutton{color:var(--app-onaccent)}
.workspace input,.workspace select,.workspace button{min-height:44px}
.workspace input[type=checkbox],.workspace input[type=radio]{min-height:0;accent-color:var(--accent)}
.workspace .fieldgrid .widefield{grid-column:1/-1}
.workspace fieldset{min-width:0}
.workspace #jobs .jobcard{border-radius:14px;border:1px solid var(--line);padding:16px}
.workspace .jobtitle{font-size:1.12rem;line-height:1.35}
.workspace .jobactions{flex-wrap:wrap;gap:8px}
.workspace .downloadbutton{min-height:44px;display:inline-flex;align-items:center;box-sizing:border-box}
.workspace .settings-index{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 12px}
.workspace .settings-index button{font-size:.87rem;margin:0;flex:1 1 112px}
.workspace .settings-index button[aria-pressed="true"]{background:var(--accent);color:var(--app-onaccent)}
.workspace #jobsummary{grid-template-columns:repeat(6,minmax(0,1fr))}
@media(max-width:1050px){.workspace #jobsummary{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media(max-width:390px){.workspace #jobsummary{grid-template-columns:repeat(2,minmax(0,1fr))}}
.workspace #tab-settings>section{scroll-margin-top:12px}
.workspace #tab-settings>section>details>summary{min-height:36px;display:flex;align-items:center;gap:8px;font-weight:650}
.workspace #tab-settings>section>details>summary::before{content:'›';font-size:1.25em;transition:transform .15s}
.workspace #tab-settings>section>details[open]>summary::before{transform:rotate(90deg)}
.workspace #tab-settings>section>details>summary::-webkit-details-marker{display:none}
#ya-dialog{box-sizing:border-box;width:min(460px,calc(100vw - 28px));max-height:85dvh;overflow:auto;background:var(--app-panel);color:var(--app-text);border:1px solid var(--app-line);border-radius:16px;padding:22px;box-shadow:0 18px 60px #0004}
#ya-dialog::backdrop{background:#07101db3}
#ya-dialog h2{font-size:20px;margin:0 0 12px}
#ya-dialog p{white-space:pre-wrap;overflow-wrap:anywhere;line-height:1.5;margin:0 0 20px}
#ya-dialog .dialog-actions{display:flex;justify-content:flex-end;gap:8px;flex-wrap:wrap}
#ya-dialog button,.ya-toast button{font:inherit;color:inherit;background:var(--app-panel);border:1px solid var(--app-line);border-radius:9px;min-height:44px;margin:0;padding:9px 14px;cursor:pointer}
#ya-dialog #ya-dialog-accept{background:var(--app-accent);color:var(--app-onaccent);border-color:transparent}
#ya-dialog[data-danger="true"] #ya-dialog-accept{background:#b91c1c;color:white}
#ya-dialog button:focus-visible,.ya-toast button:focus-visible{outline:2px solid var(--app-accent);outline-offset:3px}
#ya-toasts{position:fixed;right:18px;bottom:18px;width:min(380px,calc(100vw - 36px));display:grid;gap:8px;z-index:100;pointer-events:none}
.ya-toast{pointer-events:auto;background:var(--app-panel);border:1px solid var(--app-line);border-left:4px solid var(--app-accent);border-radius:12px;box-shadow:0 8px 26px #0003;padding:10px 12px;display:flex;align-items:flex-start;gap:10px;color:var(--app-text);font-size:.92rem}
.ya-toast[data-kind="success"]{border-left-color:#16a34a}.ya-toast[data-kind="error"]{border-left-color:#dc2626}
.ya-toast>span{flex:1;min-width:0;overflow-wrap:anywhere;padding-top:6px}
.ya-toast button{padding:0 10px;flex:none}
@media(max-width:740px){
 body:has(.appheader){padding:0 12px;margin:0 auto}
 .workspace .appheader{margin-bottom:10px;padding:10px 0}
 .workspace .brand .brandword{font-size:21px}
 .workspace .brand>img{width:40px;height:40px}
 .workspace .brand .brandword small{font-size:11px}
 .workspace .layout{display:block}
 .workspace nav{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));position:static;margin-bottom:16px;padding:5px;gap:4px}
 .workspace nav button,.workspace nav a{width:100%;padding:9px;justify-content:center;text-align:center;font-size:.88rem}
 .workspace .toolbar h2{font-size:22px}
 .workspace .toolbar{min-height:0;margin-bottom:12px}
 .workspace section,.workspace .panel{padding:12px}
 .workspace input:not([type=checkbox]):not([type=radio]),.workspace select{font-size:16px;min-width:0}
 .workspace .fieldgrid{grid-template-columns:minmax(0,1fr)}
 .workspace #jobs .jobcard{padding:10px;gap:10px}
 .workspace .sectiontabs button{flex:1 1 90px;font-size:.86rem;padding:8px 5px}
 .workspace .jobactions>*{flex:1 1 auto;justify-content:center;text-align:center}
 #ya-dialog{padding:16px}
 #ya-dialog .dialog-actions button{flex:1 1 110px}
 #ya-toasts{bottom:max(10px,env(safe-area-inset-bottom));right:10px;width:calc(100vw - 20px)}
}
/* Compact desktop controls; preserve comfortable touch targets. */
@media(min-width:741px) and (hover:hover) and (pointer:fine){
 .workspace button,.workspace select,.workspace input:not([type=checkbox]):not([type=radio]){min-height:38px;padding:7px 12px;font-size:.9375rem}
 .workspace nav button,.workspace nav a{min-height:42px;padding:9px 11px;font-size:.9375rem}
 .workspace nav{padding:6px;gap:3px}
 .workspace .sectiontabs{gap:4px;padding:4px;margin-bottom:10px}
 .workspace .sectiontabs button{min-height:38px;padding:7px 12px;font-size:.9375rem}
 .workspace .settings-index button{flex:1 1 98px}
 .workspace .jobactions{gap:6px}
 .workspace .downloadbutton{min-height:38px;padding:7px 12px;font-size:.9375rem}
 .workspace #jobsummary{gap:6px;margin:6px 0 10px}
 .workspace #jobsummary .stat{min-height:48px;padding:6px 9px}
 .workspace #jobsummary .stat strong{font-size:1.15rem;line-height:1.2}
 .workspace #jobsummary .stat span{font-size:.85rem}
 .workspace .folderrow{min-height:38px;padding:7px 10px}
 #ya-dialog button,.ya-toast button{min-height:38px;padding:7px 12px;font-size:.9375rem}
}
@media(max-width:740px),(pointer:coarse){
 .workspace button,.workspace select,.workspace .downloadbutton{min-height:44px}
}
/* Shared theme finishing rules: separate surfaces and controls, keep touch
   targets comfortable, never use opacity to lower readable text contrast. */
body:has(.workspace){max-width:1480px;margin:0 auto;padding:0 24px}
.workspace .layout{grid-template-columns:220px minmax(0,1fr);gap:24px}
.workspace .muted,.workspace small,.workspace .navlabel{color:var(--app-muted);opacity:1}
.workspace .muted{font-size:.9rem}
.workspace h3{font-size:1.25rem;line-height:1.35;margin:0 0 12px}
.workspace h4{font-size:1rem;line-height:1.4}
.workspace label{font-size:.9375rem;font-weight:500;margin:12px 0 6px}
.workspace .step{margin:18px 0 10px;padding-top:14px}
.workspace .inputrow,.workspace .submitrow{gap:8px}
.workspace .inputrow button,.workspace .submitrow button{margin:0}
.workspace #search .inputrow{gap:12px}
.workspace .opds-toolbar{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;margin:8px 0}
.workspace .opds-status{min-width:0;flex:1 1 200px;overflow-wrap:anywhere}
.workspace .opds-status p{margin:0;line-height:1.45}
.workspace #catalogdetail{margin-top:5px;font-size:.8rem;color:var(--app-muted)}
.workspace #catalogdetailtext{margin-top:4px;overflow-wrap:anywhere}
.workspace .opds-view,.workspace #catalogpages{display:flex;gap:8px;flex-wrap:wrap}
.workspace .opds-view button,.workspace #catalogpages button{margin:0}
.workspace .opds-count{font-size:.875rem;line-height:1.4;margin:12px 0 5px;color:var(--app-muted)}
.workspace .opds-pageprogress{display:block;width:100%;height:8px;margin:0 0 9px;accent-color:var(--app-accent)}
.workspace .opds-pageprogress[hidden],.workspace .opds-count[hidden]{display:none}
.workspace #catalogpages{margin-top:8px}
.workspace #catalogpages button{flex:0 1 auto;max-width:100%;white-space:normal}
.workspace #catalogpages .opds-stop-bottom{color:light-dark(#a33a20,#ffb5a2);border-color:currentColor}
@media(max-width:740px){.workspace #catalogpages button{flex:1 1 140px}}
.workspace #catalogstop{color:light-dark(#a33a20,#ffb5a2);border-color:currentColor}
.workspace .opds-view button[aria-pressed="true"]{background:var(--app-accent);color:var(--app-onaccent)}
.workspace #books{display:grid;grid-template-columns:minmax(0,1fr);gap:8px;margin:6px 0}
.workspace #books[data-view="grid"]{grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));align-items:stretch}
.workspace .opds-card{display:grid;grid-template-columns:56px minmax(0,1fr);align-items:start;gap:10px;padding:9px 10px;border:1px solid var(--line);border-radius:11px;background:var(--app-panel);min-width:0}
.workspace .opds-cover{position:relative;display:grid;place-items:center;width:56px;height:84px;border:1px solid var(--line);border-radius:5px;background:var(--app-field);overflow:hidden;color:var(--app-muted);font-size:23px}
.workspace .opds-cover img{position:absolute;inset:0;width:100%;height:100%;object-fit:contain;background:var(--app-field)}
.workspace .opds-info{min-width:0;overflow-wrap:anywhere;align-self:start;line-height:1.35}
.workspace .opds-info>strong{display:block;line-height:1.3}
.workspace .opds-cover-status[hidden],.workspace .opds-actions[hidden]{display:none}
.workspace .opds-cover-status{display:block;font-size:.75rem;line-height:1.25;margin-top:2px;color:var(--app-muted)}
.workspace .opds-cover-status[data-state="error"]{color:light-dark(#a33a20,#ffb5a2)}
.workspace .opds-cover[data-state="error"]{border-color:light-dark(#a33a20,#ffb5a2)}
.workspace .opds-cover[data-state="loading"]{opacity:.75}
.workspace .opds-meta{display:grid;gap:0;margin-top:3px;color:var(--app-muted);font-size:.875rem}
.workspace .opds-meta-line{display:flex;flex-wrap:wrap;align-items:center;gap:0 6px;min-width:0}
.workspace .opds-meta-line>span{line-height:1.35}
.workspace #books button.opds-nav{background:transparent;border:0;border-radius:4px;color:var(--accent);padding:3px 0;margin:0;text-align:left;white-space:normal;overflow-wrap:anywhere;min-height:28px;max-width:100%;font-size:.875rem;line-height:1.25}
.workspace #books button.opds-nav:focus-visible{outline-offset:1px}
.workspace button.opds-nav:hover:not(:disabled){text-decoration:underline}
.workspace .opds-description{margin-top:5px;font-size:.875rem;color:var(--app-muted)}
.workspace .opds-description p{margin:4px 0 0;white-space:pre-wrap}
.workspace .opds-actions{display:flex;gap:6px;justify-content:flex-start;align-items:center;flex-wrap:wrap;min-width:0;margin-top:5px}
.workspace #books .opds-actions button{margin:0;white-space:normal;min-height:36px;padding:5px 10px;font-size:.875rem;max-width:100%}
.workspace #books[data-view="grid"] .opds-card{grid-template-columns:56px minmax(0,1fr);align-content:start}
.workspace #books .opds-card[data-kind="section"] .opds-cover{height:56px}
@media(max-width:740px){
 .workspace #books .opds-card,.workspace #books[data-view="grid"] .opds-card{grid-template-columns:48px minmax(0,1fr);padding:8px;gap:8px}
 .workspace #books .opds-cover{width:48px;height:72px}
 .workspace #books .opds-card[data-kind="section"] .opds-cover{height:48px}
 .workspace #books .opds-actions button{min-height:40px}
 .workspace .opds-view button{min-height:44px}
}
.workspace input:not([type=checkbox]):not([type=radio]),.workspace select,
body:not(:has(.workspace)) input:not([type=checkbox]):not([type=radio]){
 background:var(--app-field);color:var(--app-text);border-color:var(--app-control-line);
 line-height:1.4
}
.workspace input::placeholder,body:not(:has(.workspace)) input::placeholder{color:var(--app-placeholder);opacity:1}
.workspace input[type=checkbox],.workspace input[type=radio]{
 width:18px;height:18px;margin:0 5px 0 0;vertical-align:middle;accent-color:var(--accent);cursor:pointer
}
.workspace button:not(nav button):not(.sectiontabs button):not(.primary):not(.subtle):not(.folderrow):not(.stat):not(.opds-nav):not([aria-current]):not([aria-pressed]),#ya-dialog button,.ya-toast button{
 background:var(--app-raised);border-color:var(--app-control-line)
}
.workspace button:not(nav button):not(.sectiontabs button):not(.primary):not(.subtle):not(.folderrow):not(.stat):not(.opds-nav):not([aria-current]):not([aria-pressed]):hover:not(:disabled){
 border-color:var(--accent)
}
.workspace nav button:not([aria-current]),.workspace .sectiontabs button:not([aria-current]){background:transparent}
.workspace nav button:not([aria-current]):hover:not(:disabled),.workspace .sectiontabs button:not([aria-current]):hover:not(:disabled){background:var(--app-raised)}
.workspace .primary,.workspace .downloadbutton,.workspace nav [aria-current="page"],.workspace .sectiontabs button[aria-current="page"],.workspace .settings-index button[aria-pressed="true"]{
 background:var(--app-accent);color:var(--app-onaccent);border-color:transparent;font-weight:600
}
.workspace .primary:hover:not(:disabled),.workspace .downloadbutton:hover,.workspace nav [aria-current="page"]:hover,.workspace .sectiontabs button[aria-current="page"]:hover{
 background:var(--app-accent-hover)!important;color:var(--app-onaccent)
}
.workspace button:disabled,.workspace input:disabled,.workspace select:disabled{opacity:.55;cursor:not-allowed}
.workspace :is(button,input,select,a,summary):focus-visible,body:not(:has(.workspace)) :is(button,input,a):focus-visible{
 outline:2px solid var(--app-accent);outline-offset:3px
}
.workspace .danger{color:var(--app-danger)}
.workspace a:not(.brand):not(.downloadbutton):not([aria-current="page"]):not(nav a){color:var(--accent)}
.workspace .advanced summary,.workspace .stat span,.workspace .jobtechgrid dt,.workspace .audioresultmetric small,.workspace .audioresultmetric span,.workspace .folderrow small{color:var(--app-muted);opacity:1}
.workspace .submitrow label{font-size:.9rem;line-height:1.5}
.workspace .status[data-state="completed"]{color:var(--app-success)}
.workspace .status[data-state="failed"],.workspace .status[data-state="canceled"]{color:var(--app-danger)}
.workspace .status[data-state="paused"]{color:var(--app-warning)}
.workspace .yandex-search-group{border:0;box-shadow:none;background:transparent;padding:0;margin:18px 0}
.workspace .yandex-search-group h4{font-size:1rem;color:var(--app-muted);margin:0 0 8px}
.workspace .yandex-search-card{background:var(--app-field);padding:12px;gap:12px;margin:8px 0}
.workspace .yandex-search-card strong{font-size:1.02rem;line-height:1.35}
.workspace .yandex-search-card .muted{font-size:.875rem;line-height:1.45}
.workspace .yandex-search-card button{margin:0}
.workspace .yandex-search-actions a{font-size:.875rem;padding:6px 4px;line-height:1.4}
.workspace #yandexpreview{background:var(--app-field)}
.workspace #yandexpreview ol{padding-inline-start:24px}
.workspace #yandexpreview li{padding:4px 0}
body:not(:has(.workspace))>section{background:var(--app-panel);border-color:var(--app-line)}
body:not(:has(.workspace)) button{background:var(--app-raised);color:var(--app-text);border-color:var(--app-control-line)}
#ya-dialog button#ya-dialog-accept{background:var(--app-accent);color:var(--app-onaccent)}
#ya-dialog[data-danger="true"] button#ya-dialog-accept{background:#b91c1c;color:white}
@media(min-width:741px) and (hover:hover) and (pointer:fine){
 .workspace .settings-index button{font-size:.9rem}
 .workspace .userspage button,.workspace .userspage input{min-height:38px}
 .workspace #jobsummary .stat{min-height:56px;padding:8px 10px}
 .workspace .yandex-search-cover{width:72px;height:108px;flex-basis:72px}
}
@media(max-width:740px){
 body:has(.workspace){padding:0 12px;margin:0 auto}
 .workspace .layout{display:block}
 .workspace{font-size:15px}
 .workspace .toolbar h2{font-size:23px}
 .workspace h3{font-size:1.125rem}
 .workspace nav button,.workspace nav a,.workspace .sectiontabs button{font-size:.9rem;min-height:44px}
 .workspace .inputrow input{flex-basis:100%}
 .workspace .inputrow button{flex:1 1 130px;width:auto;min-height:44px}
 .workspace .submitrow button{width:100%;min-height:44px}
 .workspace .yandex-search-card{padding:10px;gap:10px}
 .workspace .yandex-search-actions a{min-height:44px;display:inline-flex;align-items:center;box-sizing:border-box}
}
@media(max-width:480px){
 .workspace .yandex-search-card{grid-template-columns:56px minmax(0,1fr)}
 .workspace .yandex-search-cover{width:56px;height:84px}
}
/* Theme selector and account footer. */
:root[data-theme="light"]{color-scheme:light}
:root[data-theme="dark"]{color-scheme:dark}
.workspace .thememenu{position:relative;flex:none;margin:0;z-index:6}
.workspace .thememenu>summary{
 display:grid;place-items:center;list-style:none;box-sizing:border-box;
 width:44px;height:44px;padding:0;border:1px solid var(--app-control-line);
 border-radius:11px;background:var(--app-raised);color:var(--app-text);cursor:pointer
}
.workspace .thememenu>summary::-webkit-details-marker{display:none}
.workspace .thememenu>summary::marker{content:""}
.workspace .thememenu>summary:hover,.workspace .thememenu[open]>summary{border-color:var(--app-accent);color:var(--app-accent)}
.workspace .thememenu svg{display:block;width:20px;height:20px;flex:none}
.workspace #theme-trigger [data-theme-icon]{display:none}
:root:not([data-theme]) .workspace #theme-trigger [data-theme-icon="system"],
:root[data-theme="system"] .workspace #theme-trigger [data-theme-icon="system"],
:root[data-theme="light"] .workspace #theme-trigger [data-theme-icon="light"],
:root[data-theme="dark"] .workspace #theme-trigger [data-theme-icon="dark"]{display:block}
.workspace .themepopup{position:absolute;right:0;top:calc(100% + 8px);width:190px;max-width:calc(100vw - 24px);box-sizing:border-box;background:var(--app-panel);border:1px solid var(--app-control-line);border-radius:11px;box-shadow:0 12px 30px #0004;padding:5px;display:grid;gap:3px}
.workspace .thememenu:not([open]) .themepopup{display:none}
.workspace .themepopup button{display:flex;align-items:center;text-align:left;gap:10px;width:100%;margin:0;padding:9px 10px;min-height:44px;background:transparent;border:1px solid transparent;color:var(--app-text)}
.workspace .themepopup button[aria-pressed="true"]{background:var(--app-raised);border-color:var(--app-accent);color:var(--app-accent);font-weight:600}

/* UI-001: a single responsive workspace; theme and account share the header. */
.workspace .headeractions{display:flex;align-items:center;gap:8px;min-width:0;flex:0 0 auto}
.workspace .appheader{position:sticky;top:0;z-index:20;background:var(--app-bg);min-height:64px;box-sizing:border-box}
.workspace .accountmenu{position:relative;min-width:0;max-width:230px}
.workspace .accountmenu>summary{display:flex;align-items:center;gap:9px;min-height:44px;max-width:100%;box-sizing:border-box;list-style:none;padding:5px 10px 5px 5px;border:1px solid var(--app-control-line);border-radius:11px;background:var(--app-panel);cursor:pointer}
.workspace .accountmenu>summary::-webkit-details-marker{display:none}
.workspace .accountmenu>summary::marker{content:""}
.workspace .accountmenu[open]>summary,.workspace .accountmenu>summary:hover{border-color:var(--accent)}
.workspace .accountavatar{display:grid;place-items:center;flex:0 0 32px;width:32px;height:32px;background:var(--accent);color:var(--app-onaccent);border-radius:9px}
.workspace .accountavatar svg,.workspace .accountpopup svg{width:20px;height:20px;display:block;flex:none}
.workspace .accountchevron{width:16px;height:16px;flex:none;color:var(--app-muted)}
.workspace #accountname{min-width:0;max-width:138px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-weight:600}
.workspace .accountpopup{position:absolute;right:0;top:calc(100% + 8px);width:218px;max-width:calc(100vw - 24px);box-sizing:border-box;border:1px solid var(--app-control-line);border-radius:12px;padding:6px;background:var(--app-panel);box-shadow:0 12px 30px #0004}
.workspace .accountmenu:not([open]) .accountpopup{display:none}
.workspace .accountmeta{padding:10px;border-bottom:1px solid var(--line);margin-bottom:4px;display:grid;gap:3px;overflow-wrap:anywhere}
.workspace .accountpopup #logout{display:flex;align-items:center;gap:9px;width:100%;margin:0;min-height:44px;padding:9px 10px;color:var(--app-danger);background:transparent;border:1px solid transparent;text-align:left}
.workspace .accountpopup #logout:hover{background:var(--app-raised);border-color:var(--app-line)}
.workspace nav{top:84px;align-content:start;padding:9px}
.workspace nav .navicon{width:21px;height:21px;flex:none}
.workspace nav :is(a,button) .navtext{width:auto;text-align:inherit;font-size:inherit;min-width:0;overflow-wrap:normal;flex:1}
.workspace nav :is(a,button){border-radius:10px;justify-content:flex-start;gap:11px;min-height:46px}
.workspace .toolbar{padding:4px 0 12px}
.workspace .toolbar h2{font-weight:750}
.workspace .sectiontabs,.workspace .settings-index{box-shadow:0 2px 6px #00000008}
.workspace .settings-index{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:5px}
.workspace .settings-index button{width:100%;min-width:0;white-space:normal;line-height:1.25}
.workspace .yandex-search-card{background:var(--app-panel);border-radius:13px}
.workspace .yandex-search-card:hover{border-color:var(--app-control-line)}
.workspace #jobs .jobcard{background:var(--app-panel);border-radius:13px;grid-template-columns:88px minmax(0,1fr);align-items:start}
.workspace .jobart{border:1px solid var(--line);box-sizing:border-box}
.workspace .jobbody .status{font-weight:600;border-radius:20px;padding:5px 10px;background:var(--app-raised)}
.workspace .jobbody .status[data-state="running"]{color:var(--accent)}
.workspace .jobbody .status[data-state="completed"]{color:var(--app-success)}
.workspace .jobbody .status[data-state="paused"]{color:var(--app-warning)}
.workspace .jobbody .status[data-state="failed"],.workspace .jobbody .status[data-state="canceled"]{color:var(--app-danger)}
.workspace #jobsummary .stat{background:var(--app-field);border:1px solid var(--app-line);border-radius:10px;min-width:0}
.workspace #jobsummary .stat[aria-pressed="true"]{border:2px solid var(--accent)}
.workspace .stat[data-state="running"] strong{color:var(--accent)}
.workspace .stat[data-state="completed"] strong{color:var(--app-success)}
.workspace .stat[data-state="paused"] strong{color:var(--app-warning)}
.workspace .stat[data-state="failed"] strong{color:var(--app-danger)}
.workspace #oauthpanel{max-height:85dvh;overflow:auto;background:var(--app-panel);color:var(--app-text);border:1px solid var(--app-line);border-radius:16px;padding:20px;box-shadow:0 18px 60px #0004}
.workspace #oauthpanel::backdrop{background:#07101db3}
.workspace #oauthpanel .actions{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
.workspace #oauthpanel .actions a{min-height:44px;display:inline-flex;align-items:center}
.workspace #oauthpanel #oauthprogress{font-size:.9rem;color:var(--app-muted)}
@media(max-width:740px){
 body:has(.workspace){margin:0 auto;padding:0 12px calc(88px + env(safe-area-inset-bottom,0px))}
 .workspace .appheader{min-height:60px;margin-bottom:12px;gap:6px}
 .workspace .brand{gap:7px}
 .workspace .brand .brandword{font-size:20px}
 .workspace .brand>img{width:34px;height:34px}
 .workspace .headeractions{gap:6px}
 .workspace .accountmenu>summary{padding:5px;min-width:44px;justify-content:center}
 .workspace #accountname,.workspace .accountchevron{display:none}
 .workspace .accountmeta{font-size:.9rem}
 .workspace .layout{display:block}
 .workspace nav{position:fixed;z-index:19;inset:auto 0 0;display:grid;grid-auto-flow:column;grid-auto-columns:minmax(0,1fr);grid-template-columns:none;gap:3px;margin:0;padding:5px 6px calc(5px + env(safe-area-inset-bottom,0px));border-radius:0;border:0;border-top:1px solid var(--app-line);background:var(--app-panel);box-shadow:0 -4px 18px #00000014}
 .workspace nav .navlabel{display:none}
 .workspace nav :is(button,a){display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;min-height:60px;padding:5px 2px;width:100%;min-width:0;text-align:center;border-radius:9px}
 .workspace nav :is(button,a) .navtext{font-size:.69rem;line-height:1.15;flex:none;width:auto;white-space:normal}
 .workspace nav .navicon{width:21px;height:21px}
 .workspace .settings-index{grid-template-columns:repeat(2,minmax(0,1fr))}
 .workspace #jobs .jobcard{grid-template-columns:62px minmax(0,1fr);gap:10px}
 .workspace .jobart{width:62px;height:86px}
 .workspace .jobbody .status{font-size:.8rem}
 .workspace #oauthpanel{padding:15px}
 .workspace #oauthpanel .actions>*{flex:1 1 150px;justify-content:center}
 .workspace #oauthresultform button{width:100%;margin:6px 0 0}
 #ya-toasts{bottom:calc(82px + env(safe-area-inset-bottom,0px))}
}
@media(max-width:360px){.workspace .brand .brandword{font-size:18px}.workspace .brand .brandword small{font-size:10px}.workspace .brand>img{width:30px;height:30px}.workspace nav :is(button,a) .navtext{font-size:.65rem}}


/* UI-002: compact source form and queue, with independent job cards. */
.workspace .sourcepanel>.sourcehead{align-items:center;gap:8px;margin-bottom:12px}
.workspace .sourcehead h3{margin:0}
.workspace .sourceaccount{display:flex;align-items:center;gap:9px;min-width:0;flex-wrap:wrap}
.workspace .sourceaccount button{margin:0}
.workspace .sourceaccount .connectionstatus{display:inline-flex;align-items:center;gap:6px;border-radius:20px;padding:4px 9px;margin:0;font-size:.83rem;font-weight:600;background:var(--app-raised);color:var(--app-muted)}
.workspace .connectionstatus::before{content:'';width:7px;height:7px;flex:none;border-radius:50%;background:currentColor}
.workspace .connectionstatus[data-state="configured"]{color:var(--app-success)}
.workspace .connectionstatus[data-state="unavailable"]{color:var(--app-warning)}
.workspace .sourceblock{min-width:0;padding:12px;border:1px solid var(--line);border-radius:11px;background:var(--app-field)}
.workspace .sourceblock+.sourceblock{margin-top:12px}
.workspace .sourceheading{font-weight:650;font-size:1rem;margin:0 0 8px}
.workspace .sourceblock .searchhelp{margin:8px 0 0}
.workspace .sourceblock .searchhelp p{margin:6px 0 0}
.workspace .sourceblock .step{margin:12px 0 7px;padding-top:10px}
.workspace .sourceblock .submitrow{margin-top:12px}
.workspace .sourceblock .submitrow label{min-width:0}
.workspace #jobpanel{background:transparent;border:0;box-shadow:none;padding:0;margin:0}
.workspace #jobpanel>.jobtools h3{margin:0}
.workspace #jobpanel>.jobtools{margin:0 0 8px;gap:8px}
.workspace #jobsummary{gap:6px;margin:0 0 10px}
.workspace #jobsummary .stat{box-sizing:border-box;min-height:54px;padding:7px 9px;gap:2px;align-content:center;border:1px solid var(--line)}
.workspace #jobsummary .stat[aria-pressed="true"]{border:1px solid var(--accent);box-shadow:inset 0 0 0 1px var(--accent)}
.workspace #jobsummary .stat strong{font-size:1.15rem;line-height:1.1}
.workspace #jobsummary .stat span{font-size:.79rem;line-height:1.25}
.workspace #jobpanel>.filterrow{gap:8px;margin:0 0 10px}
.workspace #jobpanel #historytools{flex:1 0 100%;margin:0}
.workspace #jobpanel #historytools>summary{min-height:32px;display:list-item;padding:5px 0;box-sizing:border-box}
.workspace #jobpanel #bulkmsg:empty{display:none}
.workspace #jobs .jobcard{margin:0 0 9px}
.workspace #jobs .jobbody p{margin:4px 0}
.workspace #jobs .jobactions{margin-top:8px}
.workspace #jobs .audioresult{margin:8px 0}
.workspace #jobs .jobmore{margin-top:8px}
.workspace #jobs .liveprogress{overflow-wrap:anywhere}
.workspace #jobs .audioresultchange{white-space:normal;text-align:right}
@media(max-width:740px){
 .workspace .toolbar{margin:0 0 8px;padding:0;min-height:0}
 .workspace .sourcepanel>.sourcehead{margin-bottom:9px;gap:6px}
 .workspace .sourceaccount{gap:6px}
 .workspace .sourceaccount .connectionstatus{font-size:.76rem;padding:4px 7px}
 .workspace .sourceaccount button{min-height:44px;padding:6px 9px}
 .workspace .sourceblock{padding:9px}
 .workspace .sourceblock+.sourceblock{margin-top:9px}
 .workspace .sourceblock .inputrow{gap:6px}
 .workspace .sourceblock .inputrow button{min-height:44px}
 .workspace #jobsummary .stat{min-height:54px;padding:6px 8px}
 .workspace #jobsummary .stat strong{font-size:1.14rem}
 .workspace #jobsummary .stat span{font-size:.75rem}
 .workspace #jobs .jobcard{padding:10px;gap:9px}
 .workspace #jobpanel>.pager{margin-bottom:12px}
 .workspace .maincolumn{scroll-margin-bottom:calc(88px + env(safe-area-inset-bottom,0px))}
 .workspace main{padding-bottom:12px}
}

@media(prefers-reduced-motion:reduce){*,*::before,*::after{scroll-behavior:auto!important;transition:none!important}}
"""

UI_JS = r"""
(()=> {
 const t=key=>window.BookFetchMessages[key];
 const themeKey='bookfetch.theme',themes=['system','light','dark'];
 let currentTheme='system';
 try{const saved=localStorage.getItem(themeKey);if(themes.includes(saved))currentTheme=saved}catch{}
 function applyTheme(value,save=false){
  if(!themes.includes(value))value='system';
  currentTheme=value;document.documentElement.dataset.theme=value;
  if(save){try{localStorage.setItem(themeKey,value)}catch{}}
  const labels={system:t('system'),light:t('light'),dark:t('dark')};
  const trigger=document.getElementById('theme-trigger');
  if(trigger){trigger.title=t('theme_prefix')+labels[value];trigger.setAttribute('aria-label',t('theme_prefix')+labels[value]+t('theme_hint'))}
  for(const b of document.querySelectorAll('[data-theme-choice]'))b.setAttribute('aria-pressed',String(b.dataset.themeChoice===value));
 }
 applyTheme(currentTheme);
 document.addEventListener('DOMContentLoaded',()=>{
  applyTheme(currentTheme);
  for(const link of document.querySelectorAll('[data-ui-language]'))link.addEventListener('click',()=>{link.hash=location.hash});
  for(const b of document.querySelectorAll('[data-theme-choice]'))b.addEventListener('click',()=>{
   applyTheme(b.dataset.themeChoice,true);const menu=b.closest('.thememenu');if(menu){menu.open=false;menu.querySelector('summary')?.focus()}
  });
 });
 window.addEventListener('storage',e=>{if(e.key===themeKey||e.key===null)applyTheme(themes.includes(e.newValue)?e.newValue:'system')});
 let dialog=null,pending=false,toastRoot=null,lastToast=null;
 function element(tag,id,text){const el=document.createElement(tag);if(id)el.id=id;if(text!==undefined)el.textContent=text;return el}
 function ensureDialog(){
  if(dialog)return dialog;
  dialog=element('dialog','ya-dialog');
  dialog.setAttribute('aria-labelledby','ya-dialog-title');dialog.setAttribute('aria-describedby','ya-dialog-message');
  const title=element('h2','ya-dialog-title'),message=element('p','ya-dialog-message'),actions=element('div');
  actions.className='dialog-actions';
  const cancel=element('button','ya-dialog-cancel',t('cancel')),accept=element('button','ya-dialog-accept',t('proceed'));
  cancel.type=accept.type='button';actions.append(cancel,accept);dialog.append(title,message,actions);document.body.append(dialog);return dialog;
 }
 async function ask(message,options={}){
  if(pending)return false;
  const d=ensureDialog(),previous=document.activeElement,title=d.querySelector('#ya-dialog-title'),body=d.querySelector('#ya-dialog-message'),cancel=d.querySelector('#ya-dialog-cancel'),accept=d.querySelector('#ya-dialog-accept');
  title.textContent=options.title||t('confirm');body.textContent=String(message);accept.textContent=options.accept||t('proceed');d.dataset.danger=String(Boolean(options.danger));
  pending=true;
  return new Promise(resolve=>{
   let accepted=false;
   cancel.onclick=()=>d.close();
   accept.onclick=()=>{accepted=true;d.close()};
   function done(){pending=false;cancel.onclick=accept.onclick=null;if(previous?.isConnected)previous.focus();resolve(accepted)}
   d.addEventListener('close',done,{once:true});
   try{d.showModal();cancel.focus()}catch{d.removeEventListener('close',done);done()}
  });
 }
 function notify(message,kind='info'){
  const value=String(message||'');if(!value)return;
  if(!toastRoot){toastRoot=element('div','ya-toasts');toastRoot.setAttribute('aria-live','polite');toastRoot.setAttribute('aria-atomic','false');document.body.append(toastRoot)}
  if(lastToast?.isConnected&&lastToast.dataset.message===value&&lastToast.dataset.kind===kind)return;
  const item=element('div');item.className='ya-toast';item.dataset.kind=kind;item.dataset.message=value;
  const content=element('span',null,value),close=element('button',null,'×');close.type='button';close.setAttribute('aria-label',t('close_notification'));close.onclick=()=>item.remove();item.append(content,close);toastRoot.append(item);lastToast=item;
  while(toastRoot.children.length>3)toastRoot.firstElementChild.remove();
  if(kind!=='error')setTimeout(()=>item.remove(),5500);
 }
 function status(id,message,kind='info'){const node=document.getElementById(id);if(node)node.textContent=message;notify(message,kind)}
 window.BookFetchUI={ask,notify,status,t};
 document.addEventListener('click',e=>{for(const menu of document.querySelectorAll('.thememenu[open],.accountmenu[open]'))if(!menu.contains(e.target))menu.open=false});
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!pending){const menu=document.querySelector('.thememenu[open],.accountmenu[open]');if(menu){menu.open=false;menu.querySelector('summary')?.focus()}}});
})();
"""
