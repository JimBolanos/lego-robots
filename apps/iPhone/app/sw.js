// Uses the network first. Without internet it shows what was already seen:
// the app, the catalogue, pictures and programs. PDFs and videos are not kept.
const CACHE = 'encyclopedia-1', MAX = 600;
const SHELL = ['./', 'manifest.webmanifest', 'icon-192.png', 'nxt10.webp', 'catalog.json', 'pdf.min.mjs', 'pdf.worker.min.mjs'];
const KEEP = /\.(png|jpe?g|gif|webp|svg|json|md|nqc|nxc|py|lsc|txt)$/i;

self.addEventListener('install', e => e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL)).then(() => skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(clients.claim()));

async function save(url, answer) {
  const cache = await caches.open(CACHE);
  await cache.put(url, answer);
  const extra = (await cache.keys()).filter(r => !r.url.startsWith(registration.scope));
  for (const r of extra.slice(0, Math.max(0, extra.length - MAX))) await cache.delete(r);
}

self.addEventListener('fetch', e => {
  const r = e.request, u = new URL(r.url);
  const mine = u.href.startsWith(registration.scope);
  const repo = u.hostname === 'raw.githubusercontent.com' && KEEP.test(u.pathname) || u.hostname === 'api.github.com';
  if (r.method !== 'GET' || r.headers.has('range') || !(mine || repo)) return;
  e.respondWith((async () => {
    try {
      const answer = await fetch(repo ? new Request(r.url, {mode: 'cors', credentials: 'omit', cache: r.cache === 'no-cache' ? 'no-cache' : 'default'}) : r);
      if (answer.ok) e.waitUntil(save(r.url, answer.clone()).catch(() => {}));
      return answer;
    } catch (err) {
      const old = await caches.match(r.url);
      if (old) return old;
      throw err;
    }
  })());
});
