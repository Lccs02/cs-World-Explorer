
const scope = self.registration.scope;
const prefix = 'world-explorer:' + scope + ':';
const name = prefix + "f53eaddb91929151";
const files = ["./art/CREDITS.txt", "./art/chips.webp", "./art/cities.webp", "./art/commons.webp", "./art/globe.png", "./art/ports.webp", "./assets/index-CbXObFKg.css", "./assets/index-CsBnZVaq.js", "./compass.svg", "./data/atlas.json", "./data/map.json", "./index.html"].map(p => new URL(p, scope).href);
self.addEventListener('install', event => {
  event.waitUntil(caches.open(name).then(cache => cache.addAll(files)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', event => {
  event.waitUntil(caches.keys().then(keys => Promise.all(
    keys.filter(key => key.startsWith(prefix) && key !== name).map(key => caches.delete(key))
  )).then(() => self.clients.claim()));
});
self.addEventListener('fetch', event => {
  const request = event.request;
  if (request.method !== 'GET' || !request.url.startsWith(scope)) return;
  const key = request.mode === 'navigate' && [scope, new URL('index.html',scope).href].includes(request.url.split('?')[0])
    ? new URL('index.html',scope).href : request.url;
  if (files.includes(key)) event.respondWith(caches.open(name).then(cache => cache.match(key)).then(hit => hit || fetch(request)));
});
