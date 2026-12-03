const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const source=fs.readFileSync(process.argv[2],'utf8');
const locale=process.argv[3]||'ru';
assert(['ru','en'].includes(locale),'Unsupported test locale');
const catalogStart=source.indexOf('const opdsUiMessages=');
const catalogEnd=source.indexOf('\n',source.indexOf('const ot=',catalogStart));
assert(catalogStart>=0&&catalogEnd>catalogStart,'Missing actual OPDS localization helpers');
const start=source.indexOf('function newCatalogView(');
const end=source.indexOf('function renderCatalogPaging(',start);
assert(start>=0&&end>start);
const context=vm.createContext({});
vm.runInContext(source.slice(catalogStart,catalogEnd),context);
vm.runInContext(source.slice(start,end),context);
const result=vm.runInContext(
  "const v=newCatalogView({id:'test'});"+
  "const a={protocol:'OPDS 1.x',refresh_token:'p1',items:[{item_key:'a'},{item_key:'b'}],pages:[{rel:'next',token:'p2'}],pagination:{total_items:5,total_pages:3}};"+
  "collectCatalogPage(v,a);"+
  "const b={...a,refresh_token:'p2',items:[{item_key:'b'},{item_key:'c'},{title:'Same'},{title:'Same'}],pages:[{rel:'next',token:'p1'}]};"+
  "const appended=collectCatalogPage(v,b,'p2');"+
  "JSON.stringify({count:v.items.length,appended:appended.length,pages:v.loadedPages,duplicates:v.duplicates,cycle:v.cycle,next:v.next,text:catalogCountText(v)})",context);
const parsed=JSON.parse(result);
assert.equal(parsed.count,5);
assert.equal(parsed.appended,3);
assert.equal(parsed.pages,2);
assert.equal(parsed.duplicates,1);
assert.equal(parsed.cycle,true);
assert.equal(parsed.next,null);
assert.match(parsed.text,locale==='ru'?/5 из 5/:/5 of 5/);
assert.match(parsed.text,locale==='ru'?/2 из 3/:/2 of 3/);
assert.match(parsed.text,locale==='ru'?/дублей скрыто: 1/:/duplicates hidden: 1/);
assert.match(parsed.text,locale==='ru'?/повторяющаяся ссылка/:/repeated link/);
assert(!parsed.text.includes('undefined'));
const missing=vm.runInContext("const u=newCatalogView({id:'test'});collectCatalogPage(u,{items:[{}],pages:[],protocol:'OPDS 2.0',pagination:{total_items:null,total_pages:null}});catalogCountText(u)",context);
assert.match(missing,locale==='ru'?/Загружено 1 записей/:/Loaded 1 entries/);
assert(!missing.includes(locale==='ru'?' из ':' of '));
assert(!missing.includes('undefined'));
console.log('OPDS pagination state regression passed ('+locale+')');
