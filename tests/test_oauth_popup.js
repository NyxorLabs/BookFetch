// Execute the actual dashboard handlers in a minimal DOM harness; no real OAuth requests.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const source=fs.readFileSync(process.argv[2],'utf8');
const start=source.indexOf('function oauthMessage(');
const end=source.indexOf('refreshOAuth().catch',start);
assert(start>=0&&end>start);
const handlers=source.slice(start,end);
const catalogStart=source.indexOf('const settingsUiMessages=');
const catalogEnd=source.indexOf('\n',source.indexOf('const st=',catalogStart));
assert(catalogStart>=0&&catalogEnd>catalogStart,'Missing actual settings localization helpers');
const catalog=source.slice(catalogStart,catalogEnd);
function harness({blocked=false,invalid=false,fail=false}={}){
 const nodes=new Map();
 function $(id){
  if(!nodes.has(id))nodes.set(id,{open:false,value:'',textContent:'',disabled:false,href:'',showModal(){this.open=true},close(){this.open=false},removeAttribute(n){delete this[n]},addEventListener(){},focus(){},select(){this.selected=true}});
  return nodes.get(id);
 }
 let release, reject, opened=0, requests=0,navigated=null,closed=0;
 const tab={opener:{},closed:false,close(){this.closed=true;closed++},location:{replace(url){assert.equal(tab.opener,null);navigated=url}}};
 const authURL='https://oauth.yandex.ru/authorize?response_type=token&client_id=synthetic-client';
 const context=vm.createContext({$,URL,window:{open(url,target){assert.equal(url,'about:blank');assert.equal(target,'_blank');assert.equal(requests,0);opened++;return blocked?null:tab}},navigator:{},resetDevice(){},refreshYandexState(){},api(path){
  if(path.endsWith('/start')){requests++;return new Promise((resolve,rej)=>{release=()=>resolve({authorization_url:invalid?'https://evil.example/authorize':authURL});reject=()=>rej(Error('network'))})}
  return Promise.resolve({});
 }});
 vm.runInContext(catalog+'\nlet oauthAvailable=true,oauthGeneration=0,oauthPendingTab=null;'+handlers,context);
 return {$,context,start:()=> $('oauthstart').onclick(),release:()=>release(),reject:()=>reject(),state:()=>({opened,requests,navigated,closed}),authURL};
}
(async()=>{
 let h=harness();let p=h.start();assert.equal(h.state().opened,1);assert.equal(h.state().requests,1);h.release();await p;assert.equal(h.state().navigated,h.authURL);assert(h.$('oauthpanel').open);assert.equal(h.$('oauthurl').value,h.authURL);await h.$('oauthcopy').onclick();assert(h.$('oauthurl').selected);
 h=harness({blocked:true});p=h.start();h.release();await p;assert(h.$('oauthpanel').open);assert.equal(h.$('oauthlink').href,h.authURL);assert.equal(h.state().navigated,null);
 h=harness({invalid:true});p=h.start();h.release();await p;assert.equal(h.state().closed,1);assert.equal(h.state().navigated,null);assert(!h.$('oauthpanel').open);
 h=harness();p=h.start();vm.runInContext('resetOAuth()',h.context);h.release();await p;assert.equal(h.state().closed,1);assert.equal(h.state().navigated,null);
 h=harness();p=h.start();h.reject();await p;assert.equal(h.state().closed,1);assert(!h.$('oauthpanel').open);
 console.log('Manual OAuth popup tests passed (5 scenarios).');
})().catch(e=>{console.error(e);process.exitCode=1});
