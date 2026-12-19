/* Service worker for the installed app.
   - Pages, code and word lists: network first (always the latest from GitHub when
     online), cached copy when offline.
   - Recordings (mp3): cached after the first play, so they work offline too. */
const SHELL = "adb-shell-v2", AUDIO = "adb-audio-v1";
const PRECACHE = ["./", "./wortschatz.html", "./index.html", "./manifest.webmanifest", "./icon-192.png", "./icon-512.png", "./b1c1_corpus.tsv", "./sentence_corpus.tsv", "./plural_nouns.tsv", "./prep_corpus.tsv", "./adjective_corpus.tsv"];

self.addEventListener("install", e => {
  self.skipWaiting();
  e.waitUntil(caches.open(SHELL).then(c => Promise.all(PRECACHE.map(u => c.add(new Request(u, {cache: "reload"})).catch(() => {})))));
});
self.addEventListener("activate", e => {
  e.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k => ![SHELL, AUDIO].includes(k)).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});

async function networkFirst(req) {
  const cache = await caches.open(SHELL);
  try {
    const fresh = req.mode === "navigate" ? await fetch(req, {cache: "no-store"}).catch(() => fetch(req)) : await fetch(req.url, {cache: "no-store"});
    if (fresh && fresh.ok) cache.put(req.url.split("#")[0], fresh.clone());
    return fresh;
  } catch (e) {
    const hit = await cache.match(req.url.split("#")[0], {ignoreSearch: true});
    if (hit) return hit;
    if (req.mode === "navigate") { const home = await cache.match("./wortschatz.html"); if (home) return home; }
    throw e;
  }
}
async function audioCacheFirst(req) {
  const cache = await caches.open(AUDIO), key = req.url.split("?")[0];
  const hit = await cache.match(key);
  if (hit) return hit;
  const res = await fetch(key);               // full file (no Range), so it can be cached
  if (res.ok) cache.put(key, res.clone());
  return res;
}

self.addEventListener("fetch", e => {
  const req = e.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  const ours = url.origin === self.location.origin || url.hostname === "raw.githubusercontent.com";
  if (!ours) return;                           // fonts etc.: browser default
  if (url.pathname.endsWith(".mp3")) { e.respondWith(audioCacheFirst(req)); return; }
  e.respondWith(networkFirst(req));
});
