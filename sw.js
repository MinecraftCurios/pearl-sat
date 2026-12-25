const version='@CACHE@'
const base=new URL(self.registration.scope)
const at=s=>new URL(s,base).href
self.addEventListener('install',ev=>ev.waitUntil((async()=>{
  const cache=await caches.open(version)
  await cache.addAll(['./','register.js','downloads/','downloads/downloads.js','downloads/downloads.css','app.webmanifest','pearl.png','pearl-192.png','pearl-512.png','tide.css','offline.json'].map(at))
  await self.skipWaiting()
})()))
self.addEventListener('activate',ev=>ev.waitUntil((async()=>{
  for(const key of await caches.keys()) if(key.startsWith('pearl-sat-')&&key!==version) await caches.delete(key)
  await self.clients.claim()
})()))
self.addEventListener('fetch',ev=>{
  const request=ev.request,url=new URL(request.url)
  if(request.method!=='GET'||url.origin!==base.origin||!url.pathname.startsWith(base.pathname)||url.search||request.headers.has('range'))return
  const path=url.pathname.slice(base.pathname.length).replace(/index\.html$/,'')
  if(!/^(?:|downloads\/|downloads\/downloads\.(?:js|css)|media\/[\w.-]+\.js|register\.js|app\.webmanifest|pearl(?:-\d+)?\.png|tide\.css|offline\.json)$/.test(path))return
  ev.respondWith((async()=>{
    const cache=await caches.open(version)
    const cached=await cache.match(at(path))
    if(cached)return cached
    const res=await fetch(request)
    if(res.ok&&res.status===200&&!res.redirected){
      try{await cache.put(at(path),res.clone())}catch{}
    }
    return res
  })())
})
