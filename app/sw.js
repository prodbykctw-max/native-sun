// newest copy first; the saved one is only for no signal
const C = 'native-sun';
self.addEventListener('install', () => self.skipWaiting()); self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', e => { if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return; const page = e.request.mode === 'navigate'; e.respondWith(fetch(e.request, page ? { cache: 'no-cache' } : {}).then(r => { if (r.ok) { const k = r.clone(); e.waitUntil(caches.open(C).then(c => c.put(page ? './' : e.request, k))); } return r; }).catch(() => caches.match(page ? './' : e.request))); });
