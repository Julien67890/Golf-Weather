// Toujours la version en ligne d'abord ; la copie gardée ne sert que hors connexion.
self.addEventListener("install",()=>self.skipWaiting());
self.addEventListener("activate",e=>e.waitUntil(self.clients.claim()));
self.addEventListener("fetch",e=>{
  const u=new URL(e.request.url);
  if(e.request.method!=="GET"||u.origin!==location.origin||u.pathname.endsWith("version.json"))return;
  e.respondWith((async()=>{
    const c=await caches.open("golfweather"),key=u.origin+u.pathname;
    try{const r=await fetch(u.href,{cache:"no-store"});if(r.ok)c.put(key,r.clone());return r}
    catch(err){return await c.match(key)||Response.error()}
  })());
});
