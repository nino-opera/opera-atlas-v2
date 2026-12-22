const prefix='opera-atlas-v2-shell-', version=prefix+'39';
const base=new URL(self.registration.scope);
const core=['./','events.html','houses.html','calendar.html','singers.html','style.css?v=39','app.js?v=39',
 'programme.json','data.json','singers.json','halls/credits.json','manifest.webmanifest','identity/atlas-192.png','identity/atlas-512.png'];
self.addEventListener('install',e=>e.waitUntil(caches.open(version).then(c=>c.addAll(core.map(p=>new Request(new URL(p,base),{cache:'reload'}))))));
self.addEventListener('activate',e=>e.waitUntil((async()=>{
 for(const key of await caches.keys())if(key.startsWith(prefix)&&key!==version)await caches.delete(key);
 await self.clients.claim();
})()));
self.addEventListener('fetch',e=>{
 const req=e.request,u=new URL(req.url);
 if(req.method!=='GET'||u.origin!==base.origin||!u.pathname.startsWith(base.pathname)||req.headers.has('Range'))return;
 const path=u.pathname.slice(base.pathname.length);
 if(!/^([a-z0-9-]+\.html|app\.js|style\.css|manifest\.webmanifest|(?:halls\/credits|data|singers|programme|live-news)\.json|halls\/[a-z]+-\d+\.jpg|identity\/atlas-\d+\.png)?$/.test(path))return;
 if(!['app.js','style.css'].includes(path))u.search='';
 e.respondWith((async()=>{
  const cache=await caches.open(version);
  const old=await cache.match(u);
  if(old&&path.startsWith('halls/'))return old;
  try{
   const fresh=await fetch(req);
   if(fresh.ok&&!fresh.redirected){
    try{await cache.put(u,fresh.clone())}catch{}
   }
   return fresh.status>=500&&old?old:fresh;
  }catch(error){
   if(old)return old;
   if(req.mode==='navigate')return (await cache.match(base.href))||Response.error();
   throw error;
  }
 })());
});
