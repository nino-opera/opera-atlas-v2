const prefix='opera-atlas-v2-shell-', version=prefix+'62';
const base=new URL(self.registration.scope);
const core=['./','archive/sources.json','nino-surguladze.html','nino-films.html','nino-interviews.html','nino-reviews.html','nino-articles.html','nino-media.css?v=1','nino-media.js?v=1','nino-media.css?v=2','nino-media.css?v=3','nino-media.js?v=2','honours.html','events.html','houses.html','calendar.html','singers.html','style.css?v=41','style.css?v=42','app.js?v=41','app.js?v=42','app.js?v=43','app.js?v=44','app.js?v=45','app.js?v=46','app.js?v=47','app.js?v=48','app.js?v=49','app.js?v=50','app.js?v=51','globe-return.css?v=1','globe-return.js?v=1','style.css?v=45','videos.html','creative.js?v=5','style.css?v=43','style.css?v=44','conductors.html','directors.html','creative.css?v=2','creative.js?v=2','creative.js?v=3','creative.js?v=4','productions.html','productions.css?v=1','productions.js?v=1','productions.css?v=2','productions.js?v=2','partners.html','partners.css?v=1','partners.js?v=1','partners.js?v=2','partners.js?v=3','productions.js?v=4','photo-chronology.html','photo-chronology.css?v=1','photo-chronology.js?v=1','photo-chronology.css?v=2','photo-chronology.js?v=2','archive/nino-portrait-2024.jpg','archive/creative-otto-schenk.jpg','archive/creative-peter-sellars.png','archive/creative-luca-ronconi.jpg','archive/creative-vladimir-jurowski.jpg','archive/creative-marin-alsop.jpg','archive/creative-andrew-davis.jpg','archive/creative-ramon-tebar.jpg','archive/creative-gianluigi-gelmetti.png','archive/creative-gustavo-gimeno.jpg','productions.js?v=3','partners.json?v=50','productions.json?v=50','partners.json','productions.json','creative-people.json','globe/archive.html','globe/places.js?v=2','globe/performances.json',
 'programme.json','data.json','singers.json','halls/credits.json','manifest.webmanifest','identity/atlas-192.png','identity/atlas-512.png'];
self.addEventListener('install',e=>e.waitUntil((async()=>{
 const c=await caches.open(version);
 await c.addAll(core.map(p=>new Request(new URL(p,base),{cache:'reload'})));
 const manifest=await (await c.match(new URL('archive/sources.json',base))).json();
 const halls=await (await c.match(new URL('halls/credits.json',base))).json();
 const photos=Object.values(manifest).filter(p=>/^archive\/[a-z0-9-]+\.(jpg|png|webp)$/.test(p));
 // Optional photographs should never block use of the catalogue on slow networks.
 if(self.navigator.connection&&self.navigator.connection.saveData)return;
 for(const group of Object.values(halls))for(const item of group){
  if(/^halls\/[a-z]+-\d+\.jpg$/.test(item.file))photos.push(item.file);
 }
 await Promise.allSettled(photos.map(async p=>{
  const controller=new AbortController();
  const timer=setTimeout(()=>controller.abort(),15000);
  try{await c.add(new Request(new URL(p,base),{signal:controller.signal}))}
  finally{clearTimeout(timer)}
 }));
})()));
self.addEventListener('activate',e=>e.waitUntil((async()=>{
 for(const key of await caches.keys())if(key.startsWith(prefix)&&key!==version)await caches.delete(key);
 await self.clients.claim();
})()));
self.addEventListener('fetch',e=>{
 const req=e.request,u=new URL(req.url);
 if(req.method!=='GET'||u.origin!==base.origin||!u.pathname.startsWith(base.pathname)||req.headers.has('Range'))return;
 const path=u.pathname.slice(base.pathname.length);
 if(!/^(globe\/(?:archive\.html|places\.js|performances\.json)|[a-z0-9-]+\.html|app\.js|style\.css|(?:creative|productions|partners|photo-chronology|nino-media|globe-return)\.(?:css|js)|productions\.json|partners\.json|creative-people\.json|manifest\.webmanifest|(?:halls\/credits|data|singers|programme|live-news)\.json|archive\/(?:sources\.json|[a-z0-9-]+\.(?:jpg|png|webp))|halls\/[a-z]+-\d+\.jpg|identity\/atlas-\d+\.png)?$/.test(path))return;
 if(!['app.js','style.css','creative.css','creative.js','productions.css','productions.js','partners.css','partners.js','photo-chronology.css','photo-chronology.js','nino-media.css','nino-media.js','globe-return.css','globe-return.js','partners.json','productions.json'].includes(path))u.search='';
 e.respondWith((async()=>{
  const cache=await caches.open(version);
  const old=await cache.match(u);
  if(old&&(path.startsWith('halls/')||(path.startsWith('archive/')&&!path.endsWith('.json'))))return old;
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
