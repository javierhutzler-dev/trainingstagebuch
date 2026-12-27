// Hält die App offline bereit: sofort aus dem Zwischenspeicher, neue Fassung im Hintergrund, aktiv ab dem nächsten Start.
const NAME = 'training-046bb56dbf';
const FILES = ["./", "./barlow-400.woff2", "./barlow-500.woff2", "./barlow-600.woff2", "./barlow-condensed-600.woff2", "./barlow-condensed-700.woff2", "./index.html", "./manifest.webmanifest", "./symbol-180.png", "./symbol-192.png", "./symbol-512.png"];
self.addEventListener('install', e => e.waitUntil(caches.open(NAME).then(c => c.addAll(FILES.map(f => new Request(f, {cache: 'reload'})))).then(() => self.skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('training-') && k !== NAME).map(k => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
  e.respondWith(caches.open(NAME).then(c => c.match(e.request, {ignoreSearch: true})).then(r => r || fetch(e.request)));
});
