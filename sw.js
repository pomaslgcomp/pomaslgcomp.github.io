// Only the standalone app and public Tracker artwork belong in this cache.
const root = new URL(self.registration.scope)
const page = new URL('planner.html', root).href
const paths = new Set(['', 'index.html', 'planner.html'].map(name => new URL(name, root).pathname))
const name = 'gauntlet-v1:' + root.pathname
const art = /^https:\/\/(?:pomasters\.github\.io\/SyncPairsTracker|raw\.githubusercontent\.com\/pomasters\/SyncPairsTracker\/main)\/(icons|images)\/[^?]+\.png$/i

async function store(key, response) {
  try {
    await (await caches.open(name)).put(key, response)
  } catch { /* A full or disabled cache must not block the network. */ }
}
async function read(key) {
  try { return await (await caches.open(name)).match(key) } catch {}
}
async function online() {
  const response = await fetch(page, {cache:'no-cache',credentials:'omit'})
  if (!response.ok || response.redirected || !response.headers.get('content-type')?.includes('text/html'))
    throw Error('App unavailable')
  await store(page, response.clone())
  return response
}
self.addEventListener('install', event => event.waitUntil(online().then(() => self.skipWaiting())))
self.addEventListener('activate', event => event.waitUntil(self.clients.claim()))

async function navigate(request, fresh) {
  const cached = await read(page)
  // Prefer the latest release, but don't wait on a slow connection when resuming.
  if (cached && !new URL(request.url).search && request.cache !== 'reload')
    return Promise.race([fresh.catch(() => cached), new Promise(resolve => setTimeout(resolve,350,cached))])
  try { return await fresh } catch { return cached || fetch(request) }
}
async function artwork(request, cached) {
  try {
    const response = await fetch(request.url,{credentials:'omit',referrerPolicy:'no-referrer'})
    if (!response.ok || !response.headers.get('content-type')?.startsWith('image/')) throw Error()
    // CORS can hide Date, so timestamp successful downloads locally.
    const copy=new Response(await response.clone().blob(),{headers:{
      'Content-Type':response.headers.get('content-type'),
      'X-Saved':String(Date.now())
    }})
    await store(request.url,copy)
    return response
  } catch { return cached || fetch(request) }
}
self.addEventListener('fetch', event => {
  const request = event.request
  if (request.method !== 'GET') return
  const url = new URL(request.url)
  if (request.mode === 'navigate' && url.origin === root.origin && paths.has(url.pathname)) {
    const fresh = online()
    event.waitUntil(fresh.catch(() => {}))
    event.respondWith(navigate(request,fresh))
  } else if (request.destination === 'image' && art.test(url.href)) {
    const task = read(request.url).then(cached => {
      const date = Number(cached?.headers.get('X-Saved'))
      const refresh = !cached || !(Date.now()-date < 7*86400000)
      return {cached, update:refresh ? artwork(request,cached) : null}
    })
    event.waitUntil(task.then(result => result.update).catch(() => {}))
    event.respondWith(task.then(result => result.cached || result.update))
  }
})
