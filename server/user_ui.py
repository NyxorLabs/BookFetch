"""Administrator-only management of local access accounts."""
from server.layout import workspace_start
from server.auth import PASSWORD_MIN, PASSWORD_MAX, PASSWORD_SPECIAL
from html import escape
import json
from string import Template
from server import i18n

_USERS = Template("""<main class="userspage">
<section><h3>${create}</h3><p class="muted">${shared}</p>
<form id="usercreate"><div class="fieldgrid"><label>${username}<input id="username" required maxlength="64" autocomplete="off" autocapitalize="none" spellcheck="false" placeholder="${example}"></label><div id="createpassword"></div></div><div class="submitrow"><button id="createbutton" class="primary" type="submit" disabled>${create}</button></div></form></section>
<p id="msg" role="status" aria-live="polite"></p>
<section><div class="jobtools"><h3>${accounts}</h3><button id="reloadusers" type="button">${refresh}</button></div><div id="users"></div></section>
</main></div></div></div>
<script>
const $$=id=>document.getElementById(id);
const passwordPolicy=${policy};
const messages=${messages};
const labels=Object.fromEntries(['invalid_username','username_exists','invalid_password','user_not_found','invalid_fields','invalid_current_password','rate_limited'].map(key=>[key,messages[key]]));
function report(message,kind='error'){BookFetchUI.status('msg',message,kind)}
async function api(path,body){let r;try{r=await fetch(path,body===undefined?{}:{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})}catch{throw Error(messages.unavailable)};if(r.status===401){location.replace('/login');throw Error(messages.session_ended)}let d;try{d=await r.json()}catch{throw Error(messages.unavailable+' (HTTP '+r.status+')')}if(!r.ok)throw Error((Object.hasOwn(labels,d.detail)?labels[d.detail]:null)||(r.status===403?messages.forbidden:r.status===503?messages.database_busy:messages.http_error+r.status));return d}
function el(tag,cls,txt){const node=document.createElement(tag);if(cls)node.className=cls;if(txt!==undefined)node.textContent=txt;return node}
function button(label,cls){const b=el('button',cls,label);b.type='button';return b}
function passwordChecks(value){const n=Array.from(value).length;return [n>=passwordPolicy.min&&n<=passwordPolicy.max,/[A-Z]/.test(value),/[a-z]/.test(value),/[0-9]/.test(value),Array.from(value).some(c=>passwordPolicy.special.includes(c))]}
let passwordId=0;
function passwordField(parent,caption,onChange){
 const id='user-password-'+(++passwordId),label=el('label','',caption);label.htmlFor=id;
 const row=el('div','passwordrow'),input=el('input');input.id=id;input.type='password';input.autocomplete='new-password';input.required=true;input.minLength=passwordPolicy.min;input.maxLength=passwordPolicy.max;input.setAttribute('aria-describedby',id+'-rules');input.autocapitalize='none';input.spellcheck=false;
 const toggle=button(messages.show,'passwordtoggle');toggle.setAttribute('aria-controls',id);toggle.setAttribute('aria-pressed','false');
 toggle.onclick=()=>{const show=input.type==='password';input.type=show?'text':'password';toggle.textContent=show?messages.hide:messages.show;toggle.setAttribute('aria-pressed',String(show))};
 row.append(input,toggle);const rules=el('ul','passwordrules');rules.id=id+'-rules';
 const texts=[messages.length.replace('{min}',passwordPolicy.min).replace('{max}',passwordPolicy.max),messages.upper,messages.lower,messages.digit,messages.special+passwordPolicy.special];
 const items=texts.map(text=>{const li=el('li');const mark=el('span','rulemark','○');mark.setAttribute('aria-hidden','true');const state=el('span','sr-only',messages.not_met);li.append(mark,state,document.createTextNode(text));rules.append(li);return {li,mark,state}});
 parent.append(label,row,rules);
 function update(){const checks=passwordChecks(input.value);checks.forEach((ok,i)=>{items[i].li.dataset.ok=String(ok);items[i].mark.textContent=ok?'✓':'○';items[i].state.textContent=ok?messages.met:messages.not_met});const valid=checks.every(Boolean);onChange(valid);return valid}
 input.addEventListener('input',update);update();return {input,update,clear(){input.value='';input.type='password';toggle.textContent=messages.show;toggle.setAttribute('aria-pressed','false');update()}};
}
const createButton=$$('createbutton');const createdPassword=passwordField($$('createpassword'),messages.password,ok=>{createButton.disabled=!ok});
let busy=false;
function setBusy(value){busy=value;$$('reloadusers').disabled=value;createButton.disabled=value||!passwordChecks(createdPassword.input.value).every(Boolean)}
function userCard(u){const card=el('article','usercard'),head=el('div','userhead'),title=el('div','username');title.append(el('strong','',u.username),el('small','muted',u.role==='admin'?BookFetchUI.t('admin'):BookFetchUI.t('user')));const state=el('span','status',u.blocked?messages.blocked:messages.active);state.dataset.state=u.blocked?'failed':'completed';head.append(title,state);card.append(head);
 if(u.role==='admin'){
  card.append(el('p','muted',messages.protected));
  const details=el('details','advanced'),summary=el('summary','',messages.change_admin_password);details.append(summary);const form=el('form','userpasswordform');const currentLabel=el('label','',messages.current_password);currentLabel.htmlFor='admin-current';const row=el('div','passwordrow'),current=el('input');current.id='admin-current';current.type='password';current.autocomplete='current-password';current.required=true;current.maxLength=128;const toggle=button(messages.show,'passwordtoggle');toggle.setAttribute('aria-controls',current.id);toggle.setAttribute('aria-pressed','false');toggle.onclick=()=>{const show=current.type==='password';current.type=show?'text':'password';toggle.textContent=show?messages.hide:messages.show;toggle.setAttribute('aria-pressed',String(show))};row.append(current,toggle);form.append(currentLabel,row);
  const save=button(messages.save_password,'primary');save.type='submit';save.disabled=true;const pw=passwordField(form,messages.new_password,ok=>save.disabled=!ok||busy);form.append(save);details.append(form);card.append(details);
  form.onsubmit=async e=>{e.preventDefault();if(busy||!pw.update()||!current.value)return;const body={current_password:current.value,password:pw.input.value};current.value='';current.type='password';toggle.textContent=messages.show;toggle.setAttribute('aria-pressed','false');pw.clear();setBusy(true);try{await api('/api/v1/auth/admin/password',body);location.replace('/login')}catch(e){report(e.message)}finally{setBusy(false);pw.update()}};
  return card
 }
 const details=el('details','advanced'),summary=el('summary','',messages.change_password);details.append(summary);const form=el('form','userpasswordform'),save=button(messages.save_password,'primary');save.type='submit';save.disabled=true;const pw=passwordField(form,messages.new_password,ok=>save.disabled=!ok||busy);form.append(save);details.append(form);card.append(details);
 async function change(action,body){if(busy)return;setBusy(true);try{await api('/api/v1/users/'+encodeURIComponent(u.id)+'/'+action,body);report(messages.saved,'success');await load()}catch(e){report(e.message)}finally{setBusy(false);pw.update()}}
 form.onsubmit=async e=>{e.preventDefault();if(!pw.update()||busy)return;const value=pw.input.value;pw.clear();await change('password',{password:value})};
 const actions=el('div','useractions');for(const [action,label] of [[u.blocked?'unblock':'block',u.blocked?messages.unblock:messages.block],['revoke',messages.revoke],['delete',messages.delete]]){const b=button(label,action==='delete'?'danger':'');b.onclick=async()=>{if(busy||!await BookFetchUI.ask(messages.confirm_action.replace('{action}',()=>label),{title:messages.manage_account,accept:label,danger:action==='delete'||action==='block'}))return;await change(action,action==='delete'?{confirm:true}:{})};actions.append(b)}card.append(actions);return card
}
async function load(){const d=await api('/api/v1/users');const list=$$('users');list.replaceChildren(userCard({username:'admin',role:'admin',blocked:false}),...d.items.map(userCard));if(!d.items.length)list.append(el('p','muted',messages.empty))}
$$('usercreate').onsubmit=async e=>{e.preventDefault();if(busy||!createdPassword.update())return;const body={username:$$('username').value,password:createdPassword.input.value};createdPassword.clear();setBusy(true);try{await api('/api/v1/users',body);$$('username').value='';report(messages.created,'success');await load()}catch(e){report(e.message)}finally{setBusy(false)}};
$$('reloadusers').onclick=async()=>{if(busy)return;setBusy(true);try{await load()}catch(e){report(e.message)}finally{setBusy(false)}};
$$('logout').onclick=async()=>{try{await api('/api/v1/auth/logout',{});location.replace('/login')}catch(e){report(e.message)}};
api('/api/v1/auth/me').then(d=>{$$('accountname').textContent=d.username;$$('account-trigger').title=d.username;$$('account-trigger').setAttribute('aria-label',BookFetchUI.t('account_menu')+': '+d.username);$$('accountrole').textContent=d.username+' · '+BookFetchUI.t('admin')}).catch(e=>report(e.message));load().catch(e=>report(e.message));
</script>""")

_SETUP = Template("""<nav aria-label="${language}"><a href="/login?lang=ru" lang="ru"${ru_current}>Русский</a> · <a href="/login?lang=en" lang="en"${en_current}>English</a></nav><div class="workspace"><main class="userspage"><section><h2>${heading}</h2><p>${intro_before}<strong>admin</strong>${intro_after}</p><pre style="white-space:pre-wrap;overflow-wrap:anywhere">docker compose exec bookfetch python -m server.admin setup-code</pre><p class="muted">${warning}</p>
<form id="setup"><label for="code">${code}</label><div class="passwordrow"><input id="code" type="password" maxlength="43" required autocomplete="off" spellcheck="false" autocapitalize="none"><button id="showcode" type="button" aria-controls="code" aria-pressed="false">${show}</button></div><label for="pw">${new_password}</label><div class="passwordrow"><input id="pw" type="password" autocomplete="new-password" maxlength="128" minlength="6" required><button id="showpw" type="button" aria-controls="pw" aria-pressed="false">${show}</button></div><ul id="rules" class="passwordrules"></ul><label for="repeat">${repeat}</label><div class="passwordrow"><input id="repeat" type="password" autocomplete="new-password" maxlength="128" required><button id="showrepeat" type="button" aria-controls="repeat" aria-pressed="false">${show}</button></div><div class="submitrow"><button id="submitsetup" class="primary" type="submit" disabled>${submit}</button></div></form><p id="msg" role="status" aria-live="polite"></p></section></main></div>
<script>
const messages=${messages};
const $$=id=>document.getElementById(id);
const policy=${policy};
for(const [field,control] of [['code','showcode'],['pw','showpw'],['repeat','showrepeat']]){$$(control).onclick=()=>{const visible=$$(field).type==='password';$$(field).type=visible?'text':'password';$$(control).textContent=visible?messages.hide:messages.show;$$(control).setAttribute('aria-pressed',String(visible))}}
let busy=false;
function refresh(){const p=$$('pw').value,n=Array.from(p).length,checks=[[n>=policy.min&&n<=policy.max,messages.length.replace('{min}',policy.min).replace('{max}',policy.max)],[/[A-Z]/.test(p),messages.upper],[/[a-z]/.test(p),messages.lower],[/[0-9]/.test(p),messages.digit],[Array.from(p).some(c=>policy.special.includes(c)),messages.special+policy.special],[p.length>0&&p===$$('repeat').value,messages.matches]];$$('rules').replaceChildren(...checks.map(([ok,label])=>{const li=document.createElement('li');li.dataset.ok=String(ok);li.textContent=(ok?'✓ ':'○ ')+label;return li}));$$('submitsetup').disabled=busy||!checks.every(([ok])=>ok)||$$('code').value.trim().length!==43;return !$$('submitsetup').disabled}
for(const id of ['pw','repeat','code'])$$(id).addEventListener('input',refresh);refresh();
$$('setup').onsubmit=async e=>{e.preventDefault();if(!refresh())return;const body={code:$$('code').value.trim(),password:$$('pw').value};busy=true;for(const id of ['pw','repeat','code'])$$(id).value='';refresh();try{const r=await fetch('/api/v1/auth/setup',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});if(r.ok||r.status===409){location.replace('/login');return}const d=await r.json();$$('msg').textContent=({setup_code_invalid:messages.invalid_code,invalid_password:messages.invalid_password})[d.detail]||messages.http_error+r.status}catch{$$('msg').textContent=messages.unavailable}finally{busy=false;refresh()}};
</script>""")


def render_admin_setup(locale):
    messages = i18n.SETUP_MESSAGES[locale]
    before, after = messages["intro"].split("<strong>admin</strong>")
    return _SETUP.substitute(
        **{key: escape(value) for key,value in messages.items()},
        intro_before=escape(before), intro_after=escape(after),
        ru_current=' aria-current="true"' if locale=="ru" else "",
        en_current=' aria-current="true"' if locale=="en" else "",
        policy=json.dumps({"min": PASSWORD_MIN, "max": PASSWORD_MAX, "special": PASSWORD_SPECIAL}, ensure_ascii=False),
        messages=json.dumps(messages,ensure_ascii=False).replace("<","\\u003c"),
    )


ADMIN_SETUP = render_admin_setup("ru")


def render_users(locale):
    messages = i18n.USERS_MESSAGES[locale]
    return workspace_start("users", locale) + _USERS.substitute(
        **{key: escape(value) for key, value in messages.items()},
        policy=json.dumps({"min": PASSWORD_MIN, "max": PASSWORD_MAX, "special": PASSWORD_SPECIAL}, ensure_ascii=False),
        messages=json.dumps(messages, ensure_ascii=False).replace("<", "\\u003c"),
    )


USERS_ADMIN = render_users("ru")
