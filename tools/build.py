import re,sys,os,shutil
MODE=sys.argv[1] if len(sys.argv)>1 else 'drawn'   # 'tiles' or 'drawn'
OUT='/home/user/life-planner'
w=open('/home/user/planner/work.html').read();css=w[w.index('<style>')+7:w.index('</style>')]
s=open('/home/user/planner/life-src.html').read().replace('/*WORKCSS*/',css,1)
def r(a,b,cnt=1):
    global s
    assert s.count(a)==cnt,(a[:90],s.count(a))
    s=s.replace(a,b)
def cut(a,b,new):
    global s
    i=s.index(a);j=s.index(b,i)+len(b);s=s[:i]+new+s[j:]
s=re.sub(r'<meta name="claude:search"[^>]*>\n','',s)
r('<meta name="viewport" content="width=device-width,initial-scale=1">','''<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="favicon.png">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<meta name="theme-color" content="#f4f0fb">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Life">''')
# styles
r('</style>','''#setb{position:relative}#setb.due::after{content:"";position:absolute;top:6px;right:6px;width:10px;height:10px;border-radius:50%;background:#e07a8a;border:2px solid var(--card)}
.freeimg.drawn{position:relative;background:var(--paper);background-image:linear-gradient(color-mix(in srgb,var(--sage) 35%,transparent) 1px,transparent 1px),linear-gradient(90deg,color-mix(in srgb,var(--sage) 35%,transparent) 1px,transparent 1px);background-size:16px 16px;overflow:hidden}
.freeimg.drawn svg{position:absolute}
.freeimg.drawn .f1{width:46%;left:27%;top:22%}.freeimg.drawn .f2{width:24%;left:6%;top:6%}.freeimg.drawn .f3{width:20%;right:7%;bottom:8%}
.freeimg.drawn .s1{width:12%;right:14%;top:12%}.freeimg.drawn .s2{width:9%;left:12%;bottom:14%}
.ddrop{display:flex;flex-wrap:wrap;gap:8px;margin-top:8px}
.frl{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:6px;margin-top:8px}
.frl figure{margin:0;position:relative;aspect-ratio:3/4;border-radius:10px;background:center/cover no-repeat var(--soft)}
.frl button{position:absolute;top:3px;right:3px;width:28px;height:28px;border-radius:50%;background:#fffd;color:var(--warn);font-weight:800;display:grid;place-items:center}
</style>''')
r('<button class="ib" data-act="settings" aria-label="Настройки">','<button class="ib" id="setb" data-act="settings" aria-label="Настройки">')
# blob urls
r("const bu=id=>'/_blob/'+encodeURIComponent(id).replace(/['()]/g,c=>'%'+c.charCodeAt(0).toString(16));","const URLS=new Map();const bu=id=>URLS.get(id)||'';")
# free-day picture
if MODE=='drawn':
    i=s.index('<div class="freeimg" role="img"');j=s.index('</div>',i)+6
    s=s[:i]+'''${freeHtml(ds)}'''+s[j:]
# settings: replace transfer + sync blocks with "Мои данные"
i=s.index(' <div class="f">Перенос из старого планнера');j=s.index('</div></div>`);',i)
s=s[:i]+''' <div class="f">Картинки свободного дня<p class="hint">Добавьте до 10 своих картинок: в дни без дел они будут сменяться по очереди. Хранятся только на этом устройстве.</p><div class="frl" id="frl">${freeList()}</div>${freeIds().length<10?'<div class="ddrop"><label class="btn">Добавить картинки<input type="file" id="freein" accept="image/*" multiple hidden></label></div>':''}</div>
 <div class="f">Мои данные<p class="hint" id="dinfo">${dataInfo()}</p>
 <div class="ddrop"><button class="btn pri" data-e="bkfile">Скачать файл</button><label class="btn">Выбрать файл<input type="file" id="bkin" accept=".json,application/json,text/plain" hidden></label><button class="btn" data-e="bkcopy">Скопировать текстом</button></div>
 <textarea class="in" id="bktext" rows="3" placeholder="Или вставьте сюда скопированный текст" style="margin-top:8px"></textarea><div class="acts" style="margin-top:8px"><button class="btn" data-e="bkpaste">Загрузить из текста</button></div><div id="bkbox"></div>
 <p class="hint">Перенос из Claude: в планнере в Claude откройте Настройки → «Перенос в приложение на GitHub», затем загрузите файл или текст здесь.</p></div>
 <div class="f">Где хранятся записи<p class="hint">Всё хранится только на этом устройстве и работает без интернета. Чтобы перенести записи на другое устройство, скачайте файл здесь и выберите его там. Раз в пару недель делайте копию: если очистить данные браузера, записи пропадут.</p>${inst?'<div class="acts" style="margin-top:8px"><button class="btn" data-e="install">Установить на экран</button></div>':'<p class="hint">Чтобы открывать как приложение, в меню браузера выберите «Добавить на главный экран».</p>'}</div>'''+s[j:]
r("  case 'imp':doImport();break;\n  case 'appfile':appExport('file');break;\n  case 'appcopy':appExport('copy');break;",
  "  case 'bkfile':bkFile();break;\n  case 'bkcopy':bkCopy();break;\n  case 'bkpaste':{const t=$('#bktext').value.trim();if(t)bkImport(t);else $('#bktext').focus();break}\n  case 'install':if(inst){inst.prompt();inst=null}break;")
# file input change: hook in delegated change handler via separate listener
# connect block -> local IndexedDB
i=s.index('/* ---------- connect ---------- */');j=s.index('</script>',i)
s=s[:i]+r'''/* ---------- local storage (IndexedDB) ---------- */
const DBN='lichnyj-planner';let idbP=null;
const getDB=()=>idbP||(idbP=new Promise((res,rej)=>{const q=indexedDB.open(DBN,1);q.onupgradeneeded=()=>{q.result.createObjectStore('items');q.result.createObjectStore('photos')};q.onsuccess=()=>res(q.result);q.onerror=()=>rej(q.error)}));
const tx=(st,mode,fn)=>getDB().then(d=>new Promise((res,rej)=>{const t=d.transaction(st,mode);const out=fn(t.objectStore(st));t.oncomplete=()=>res(out&&out.result);t.onerror=()=>rej(t.error);t.onabort=()=>rej(t.error||{code:'quota_exceeded'})}));
const idbPut=(st,k,v)=>tx(st,'readwrite',o=>o.put(v,k));
const idbDel=(st,k)=>tx(st,'readwrite',o=>o.delete(k));
const idbAll=st=>getDB().then(d=>new Promise((res,rej)=>{const m=new Map(),q=d.transaction(st).objectStore(st).openCursor();q.onsuccess=()=>{const c=q.result;if(c){m.set(c.key,c.value);c.continue()}else res(m)};q.onerror=()=>rej(q.error)}));
col={doc:id=>({set:d=>idbPut('items',id,d),delete:()=>idbDel('items',id)})};
A={upload:async blob=>{const id='p'+Date.now().toString(36)+Math.random().toString(36).slice(2,7);await idbPut('photos',id,blob);URLS.set(id,URL.createObjectURL(blob));return {id}},
   delete:async id=>{const u=URLS.get(id);if(u)URL.revokeObjectURL(u);URLS.delete(id);await idbDel('photos',id)}};
function freeIds(){return (S.items.get('settings')?.free||[]).filter(id=>URLS.has(id))}
function freeHtml(ds){const L=freeIds();if(L.length){const n=Math.round(pd(ds)/864e5),id=L[((n%L.length)+L.length)%L.length];return `<div class="freeimg" role="img" aria-label="Картинка свободного дня" style="background-image:url('${URLS.get(id)}')"></div>`}
 return `<div class="freeimg drawn" role="img" aria-label="Свободный день">${FLW('#f2d062','f1')}${FLW('#fff','f2')}${FLW('#b8a6ea','f3')}${SPK('s1')}${SPK('s2')}</div>`}
function freeList(){return freeIds().map(id=>`<figure style="background-image:url('${URLS.get(id)}')"><button type="button" data-fr="${id}" aria-label="Убрать картинку">×</button></figure>`).join('')}
function setFree(L){const st=S.items.get('settings')||{type:'settings'};save('settings',{...st,type:'settings',free:L,updated:Date.now()},true);if($('#frl')){const sh=$('#ov .sheet'),y=sh?sh.scrollTop:0;openSettings();const s2=$('#ov .sheet');if(s2)s2.scrollTop=y}render()}
async function addFree(files){let L=freeIds();const room=10-L.length;if(files.length>room)note(`Поместится ещё ${room}, лишние не добавлены.`);
 for(const f of files.slice(0,room)){try{const r=await A.upload(await shrink(f));L=[...L,r.id]}catch(e){note('Картинка не добавилась.')}}setFree(L)}
document.addEventListener('click',e=>{const b=e.target.closest('[data-fr]');if(!b)return;e.stopPropagation();const id=b.dataset.fr;setFree(freeIds().filter(x=>x!==id));A.delete(id).catch(()=>{})},true);
document.addEventListener('change',e=>{if(e.target.id==='freein'){const fs=[...e.target.files];e.target.value='';if(fs.length)addFree(fs)}});
/* ---------- backup ---------- */
let inst=null;
const noInst=()=>{try{return localStorage.getItem('life.noInstall')==='1'}catch(e){return false}};
const standalone=matchMedia('(display-mode: standalone)').matches||navigator.standalone===true;
function instBar(txt,btn){if(standalone||noInst())return;$('#instbar')?.remove();
 const d=document.createElement('div');d.id='instbar';d.className='toast';d.innerHTML=`<div></div>${btn?'<button class="btn pri" id="ib-y">Установить</button>':''}<button id="ib-n">Понятно</button>`;d.querySelector('div').textContent=txt;$('#toasts').append(d);
 if(btn)$('#ib-y').onclick=async()=>{d.remove();if(!inst)return;inst.prompt();try{await inst.userChoice}catch(e){}inst=null};
 $('#ib-n').onclick=()=>{d.remove();try{localStorage.setItem('life.noInstall','1')}catch(e){}}}
addEventListener('beforeinstallprompt',e=>{e.preventDefault();inst=e;instBar('Поставьте планнер на главный экран: он будет открываться как приложение, даже без интернета.',true)});
setTimeout(()=>{if(!inst&&!$('#instbar')){const ios=/iPhone|iPad|iPod/.test(navigator.userAgent);instBar(ios?'Чтобы планнер открывался как приложение: в Safari нажмите «Поделиться», затем «На экран „Домой“».':'Чтобы планнер открывался как приложение: откройте меню браузера ⋮ и выберите «Установить приложение». Если там только «Добавить на главный экран», сначала удалите старый значок планнера.',false)}},5000);
addEventListener('appinstalled',()=>{$('#instbar')?.remove();inst=null});
function dataInfo(){const n=[...S.items.values()].filter(x=>x.type!=='settings').length,np=URLS.size-freeIds().length,lb=S.items.get('settings')?.lastBackup;return `На этом устройстве ${n} ${pl(n,['запись','записи','записей'])} и ${np} фото.${lb?' Последняя копия: '+fs(lb)+'.':' Копию ещё не делали.'}`}
function backupDue(){const lb=S.items.get('settings')?.lastBackup,n=[...S.items.values()].filter(x=>x.type!=='settings').length;const due=n>0&&(!lb||(pd(today())-pd(lb))/864e5>14);$('#setb').classList.toggle('due',due);$('#setb').title=due?'Давно не было резервной копии':''}
function markBackup(){const st=S.items.get('settings')||{type:'settings'};save('settings',{...st,type:'settings',lastBackup:today()},true);const d=$('#dinfo');if(d)d.textContent=dataInfo();backupDue()}
const b2d=bl=>new Promise((res,rej)=>{const fr=new FileReader();fr.onload=()=>res(fr.result);fr.onerror=rej;fr.readAsDataURL(bl)});
async function payload(){const items=Object.fromEntries(S.items),photos={},all=await idbAll('photos');for(const [k,v] of all)photos[k]=await b2d(v);return JSON.stringify({planner:'life-app',v:1,exported:new Date().toISOString(),items,photos})}
async function bkFile(){const name='lichnyj-planner-'+today()+'.json',blob=new Blob([await payload()],{type:'application/json'});
 try{const f=new File([blob],name,{type:'application/json'});if(/iPhone|iPad|iPod|Android/.test(navigator.userAgent)&&navigator.canShare&&navigator.canShare({files:[f]})){await navigator.share({files:[f],title:'Копия личного планнера'});markBackup();return}}catch(e){if(e&&e.name==='AbortError')return}
 const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=name;document.body.append(a);a.click();setTimeout(()=>{URL.revokeObjectURL(a.href);a.remove()},1500);note('Файл сохранён в «Загрузки».');markBackup()}
async function bkCopy(){const t=await payload();try{await navigator.clipboard.writeText(t);note('Скопировано.');markBackup()}catch(e){$('#bkbox').innerHTML='<p class="hint">Выделите весь текст ниже и скопируйте его.</p><textarea class="in" rows="4" readonly></textarea>';const x=$('#bkbox textarea');x.value=t;x.select();markBackup()}}
async function bkImport(txt){
 let o;try{o=JSON.parse(txt)}catch(e){note('Не получилось прочитать копию. Возьмите файл или текст целиком.');return}
 if(!o||o.planner!=='life-app'||typeof o.items!=='object'){note('Это не похоже на копию личного планнера.');return}
 const okId=v=>typeof v==='string'&&/^[\w.~:@+-]{1,200}$/.test(v);
 let n=0,np=0;
 for(const [k,v] of Object.entries(o.photos||{})){if(!okId(k)||URLS.has(k)||typeof v!=='string'||!v.startsWith('data:image/'))continue;try{const bl=await (await fetch(v)).blob();await idbPut('photos',k,bl);URLS.set(k,URL.createObjectURL(bl));np++}catch(e){}}
 for(const [id,x] of Object.entries(o.items)){
  if(!okId(id)||!x||typeof x!=='object')continue;
  if(id==='settings'){const st=S.items.get('settings')||{};save('settings',{...x,...st,type:'settings',free:[...new Set([...(st.free||[]),...(Array.isArray(x.free)?x.free:[])])].filter(okId).slice(0,10)},true);continue}
  const cur=S.items.get(id);if(cur&&(cur.updated||0)>=(x.updated||0))continue;
  save(id,x,true);n++;
 }
 closeOv();render();backupDue();note(n||np?`Загружено: ${n} ${pl(n,['запись','записи','записей'])} и ${np} фото.`:'Новых записей нет: всё уже есть на этом устройстве.');
}
document.addEventListener('change',e=>{if(e.target.id==='bkin'){const f=e.target.files[0];if(!f)return;const fr=new FileReader();fr.onload=()=>bkImport(String(fr.result));fr.readAsText(f);e.target.value=''}});
(async()=>{
 try{
  const [m,ph]=await Promise.all([idbAll('items'),idbAll('photos')]);
  for(const [k,v] of ph)URLS.set(k,URL.createObjectURL(v));
  S.items=m;
  const th=m.get('settings')?.theme;if(th&&th!==S.theme){S.theme=th;applyTheme()}
  setSync('ok','хранится на этом устройстве');
 }catch(e){setSync('err','не сохраняется');banner('Браузер не даёт сохранять данные (например, в режиме инкогнито). Изменения пропадут после закрытия.')}
 S.loaded=true;render();checkRem();backupDue();
 try{if(navigator.storage&&navigator.storage.persist)await navigator.storage.persist()}catch(e){}
})();
if('serviceWorker' in navigator)addEventListener('load',()=>navigator.serviceWorker.register('sw.js').catch(()=>{}));
}
'''+s[j:]
r("function fail(e){const q=e&&e.code==='quota_exceeded';","function fail(e){const q=e&&(e.code==='quota_exceeded'||e.name==='QuotaExceededError');")
os.makedirs(OUT,exist_ok=True)
open(OUT+'/index.html','w').write(s)
imgs=[]
if MODE=='tiles':
    os.makedirs(OUT+'/img',exist_ok=True)
    for f in sorted(os.listdir('/home/user/planner/img')):
        shutil.copy('/home/user/planner/img/'+f,OUT+'/img/'+f);imgs.append('img/'+f)
elif os.path.isdir(OUT+'/img'): shutil.rmtree(OUT+'/img')
core=['./','index.html','manifest.webmanifest','icon-192.png','icon-512.png','apple-touch-icon.png','favicon.png']+imgs
import hashlib
ver=hashlib.sha1(s.encode()).hexdigest()[:8]
open(OUT+'/sw.js','w').write(r'''const V='life-'''+ver+r'''';
const CORE='''+repr(core).replace("'",'"')+r''';
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(CORE)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==V).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{
  const req=e.request;if(req.method!=='GET')return;
  const url=new URL(req.url),same=url.origin===location.origin,font=/fonts\.(googleapis|gstatic)\.com$/.test(url.hostname);
  if(!same&&!font)return;
  e.respondWith(caches.open(V).then(async c=>{
    const key=req.mode==='navigate'?'index.html':req;
    if(req.mode==='navigate'||(same&&/\/(index\.html)?$|\.webmanifest$/.test(url.pathname))){
      try{const res=await fetch(req,{cache:'no-store'});if(res&&res.ok)c.put(key,res.clone());return res}catch(e){return (await c.match(key,{ignoreSearch:true}))||new Response('',{status:504})}
    }
    const hit=await c.match(key,{ignoreSearch:same});
    const net=fetch(req).then(res=>{if(res&&(res.ok||res.type==='opaque'))c.put(key,res.clone());return res}).catch(()=>null);
    if(hit){e.waitUntil(net);return hit}
    return (await net)||new Response('',{status:504});
  }));
});
''')
print('built',MODE,len(s),ver)
