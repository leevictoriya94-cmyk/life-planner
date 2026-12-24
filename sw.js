const V='life-9eee89d7';
const CORE=["./", "index.html", "manifest.webmanifest", "icon-192.png", "icon-512.png", "apple-touch-icon.png", "favicon.png"];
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
