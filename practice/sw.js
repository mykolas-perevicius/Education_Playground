// Only the practice directory is in scope. Never cache learner input or book traffic.
const prefix = 'python-practice:' + self.registration.scope;
const version = prefix + 'BUILD_ID';
const shell = ['index.html', 'style.css', 'exercises.js', 'path.js', 'offline.js', 'practice.js', 'bot.svg', 'worker.js'];
const runtime = ['pyodide.js', 'pyodide.asm.js', 'pyodide.asm.wasm', 'pyodide-lock.json', 'python_stdlib.zip']
  .map(file => 'runtime/' + file);
const absolute = path => new URL(path, self.registration.scope).href;
const files = new Set([...shell, ...runtime].map(absolute));

self.addEventListener('install', event => {
  event.waitUntil(caches.open(version).then(cache => cache.addAll(shell)));
});

self.addEventListener('activate', event => {
  event.waitUntil((async () => {
    await self.clients.claim();
    for (const name of await caches.keys()) {
      if (name.startsWith(prefix) && name !== version) await caches.delete(name);
    }
  })());
});

self.addEventListener('fetch', event => {
  const path = event.request.url.split('#')[0];
  const url = path === self.registration.scope ? absolute('index.html') : path;
  if (!files.has(url) || event.request.method !== 'GET') return;
  event.respondWith((async () => {
    const cache = await caches.open(version);
    const hit = await cache.match(url);
    if (hit) return hit;
    const response = await fetch(event.request);
    if (response.ok) {
      try { await cache.put(url, response.clone()); } catch { /* Allow online use without storage. */ }
    }
    return response;
  })());
});

self.addEventListener('message', event => {
  if (event.data !== 'offline-status') return;
  event.waitUntil((async () => {
    const cache = await caches.open(version);
    const urls = new Set((await cache.keys()).map(request => request.url));
    event.ports[0].postMessage([...files].every(url => urls.has(url)));
  })());
});
