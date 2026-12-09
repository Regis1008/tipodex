const V='tipodex-v16';
const SHELL=['./','index.html','data.json','maps.json','items.json','trainers/index.json','manifest.webmanifest','icon-192.png','icon-512.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(SHELL)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==V&&k!=='tipodex-img').map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{
  const u=new URL(e.request.url);
  if(e.request.method!=='GET')return;
  if(['raw.githubusercontent.com','images.wikidexcdn.net','static.wikia.nocookie.net'].includes(u.hostname)){ // sprites y mapas: caché primero, se guardan al verlos
    e.respondWith(caches.open('tipodex-img').then(c=>c.match(e.request).then(r=>r||fetch(e.request).then(res=>{if(res.ok||res.type==='opaque')c.put(e.request,res.clone());return res}))));
    return;
  }
  if(u.origin===location.origin){ // app: red primero para recibir actualizaciones, caché sin conexión
    e.respondWith(fetch(e.request,{cache:'no-cache'}).then(res=>{const cp=res.clone();caches.open(V).then(c=>c.put(e.request,cp));return res}).catch(()=>caches.match(e.request,{ignoreSearch:true})));
  }
});
