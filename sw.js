/* ===========================================================================
   sw.js — offline service worker for the KTU S7 study notes
   ---------------------------------------------------------------------------
   WHY: "works offline" was only true for the local folder. Served from GitHub
   Pages, every visit needed the network, so the site was useless on a phone
   with no signal. This caches the whole site on first visit.

   STRATEGY
     HTML  → network-first, fall back to cache.  Always get fresh content when
             online; still readable when offline.
     ASSET → cache-first (css/js/fonts are versioned by CACHE name, so a bump
             of VERSION invalidates everything at once).

   Bump VERSION on every deploy or clients keep the old bundle forever.
   =========================================================================== */

const VERSION = "s7-v54";
const CORE = VERSION + "-core";
const OFFLINE_URL = "./offline.html";
const NET_TIMEOUT = 3500;

/* Never let a slow/lying network hold the cache fallback hostage. */
function withTimeout(promise, ms) {
  var timer;
  var timeout = new Promise(function (_, reject) {
    timer = setTimeout(function () { reject(new Error("network timeout")); }, ms);
  });
  return Promise.race([promise, timeout]).then(
    function (value) { clearTimeout(timer); return value; },
    function (err) { clearTimeout(timer); throw err; }
  );
}
function usable(response) {
  return !!(response && response.ok && response.type === "basic");
}

/* Everything needed to read any page with no network.
   Only the 4 KaTeX woff2 faces the pages actually request are precached;
   the other 56 font files load on demand and are cached opportunistically. */
const SUBJECTS = [
  "ethical-hacking-site",
  "renewable-energy-site",
  "industrial-safety-site",
  "machine-learning-site"
];

const PAGES = {
  "ethical-hacking-site": ["index", "exam-guide", "question-bank", "solved-papers", "module-1", "module-2", "module-3", "module-4", "module-5",
    "exam-a", "exam-b", "exam-cheatsheet", "exam-c", "exam-coverage", "exam-d", "exam-hub", "exam-syllabus",
    "m1-1", "m1-2", "m1-3", "m2-1", "m2-2", "m2-3", "m3-1", "m4-1", "m5-1", "m-t1", "papers"],
  "renewable-energy-site":
    ["index", "m-t1", "m1-1", "m1-2", "m1-3", "m2-1", "m2-2", "m3-1", "m4-1", "m5-1", "papers"],
  "industrial-safety-site":
    ["index", "m-t1", "m1-1", "m2-1", "m3-1", "m3-2", "m4-1", "m5-1", "papers"],
  "machine-learning-site": ["index", "exam-guide", "question-bank", "solved-papers", "module-1", "module-2", "module-3", "module-4", "module-5",
    "exam-a", "exam-b", "exam-cheatsheet", "exam-c", "exam-hub",
    "m1-1", "m1-2", "m2-1", "m2-2", "m3-1", "m3-2", "m4-1", "m4-2", "m5-1", "m5-2", "m-t1", "papers"]
};

const FONTS = [
  "KaTeX_Main-Regular.woff2",
  "KaTeX_Math-Italic.woff2",
  "KaTeX_Size1-Regular.woff2",
  "KaTeX_Size2-Regular.woff2"
];

function buildList() {
  const out = ["./", "./index.html", "./offline.html", "./manifest.json",
               "./favicon.svg", "./icon-192.png", "./icon-512.png",
               "./search-index.json",
               "./assets/styles.css",
               "./assets/theme-config.js",
               "./assets/theme-handler.js", "./assets/theme-bridge.js", "./assets/editorial.css?v=53"];
  for (const s of SUBJECTS) {
    for (const p of PAGES[s]) out.push(`./${s}/${p}.html`);
    out.push(`./${s}/assets/styles.css`);
    out.push(`./${s}/assets/layout.css`);
    out.push(`./${s}/assets/app.js`);
    out.push(`./${s}/assets/read-progress.js`);
    out.push(`./${s}/assets/theme-config.js`);
    out.push(`./${s}/assets/theme-handler.js`);
    out.push(`./${s}/assets/theme-bridge.js`);
    out.push(`./${s}/assets/vendor/katex/dist/katex.min.css`);
    out.push(`./${s}/assets/vendor/katex/dist/katex.min.js`);
    out.push(`./${s}/assets/vendor/katex/dist/contrib/auto-render.min.js`);
    for (const f of FONTS) out.push(`./${s}/assets/vendor/katex/dist/fonts/${f}`);
  }
  return out;
}

self.addEventListener("install", (e) => {
  e.waitUntil((async () => {
    const cache = await caches.open(CORE);
    const urls = buildList();
    const results = await Promise.all(urls.map((u) =>
      cache.add(new Request(u, { cache: "reload" })).then(
        () => null,
        (err) => { console.warn("[sw] precache failed: " + u); return u; }
      )
    ));
    const failed = results.filter((r) => r !== null);
    if (failed.length) {
      console.warn("[sw] " + failed.length + " of " + urls.length +
        " precache URLs failed: " + failed.join(", "));
    }
    self.skipWaiting();
  })());
});

self.addEventListener("activate", (e) => {
  e.waitUntil((async () => {
    const keys = await caches.keys();
    await Promise.all(keys.filter((k) => k !== CORE).map((k) => caches.delete(k)));
    await self.clients.claim();
    try {
      const windows = await self.clients.matchAll({ type: "window" });
      windows.forEach(function (c) {
        try { c.postMessage({ type: "s7-update", version: VERSION }); } catch (err) {}
      });
    } catch (err) {}
  })());
});

self.addEventListener("fetch", (e) => {
  const req = e.request;
  if (req.method !== "GET") return;

  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;   // never touch third parties

  const isDoc = req.mode === "navigate" ||
                (req.headers.get("accept") || "").includes("text/html");

  if (isDoc) {
    /* network-first with a hard timeout: fresh when online, cache/offline
       page when not. Never overwrite a good cached page with an error. */
    var network = withTimeout(fetch(req), NET_TIMEOUT);
    var write = network.then(function (fresh) {
      if (!usable(fresh)) return undefined;
      var copy = fresh.clone();
      return caches.open(CORE).then(function (cache) { return cache.put(req, copy); });
    }).catch(function () {});
    e.waitUntil(write);
    e.respondWith(network.then(function (fresh) {
      if (!usable(fresh)) throw new Error("bad response");
      return fresh;
    }).catch(function () {
      return caches.match(req, { ignoreSearch: true }).then(function (hit) {
        if (hit) return hit;
        return caches.match(OFFLINE_URL).then(function (off) {
          return off || new Response("Offline", { status: 503, statusText: "offline" });
        });
      });
    }));
    return;
  }

  /* assets: cache-first, then fill the cache on a miss */
  e.respondWith((async () => {
    const hit = await caches.match(req, { ignoreSearch: true });
    if (hit) return hit;
    try {
      const fresh = await fetch(req);
      if (fresh && fresh.status === 200 && fresh.type === "basic") {
        const cache = await caches.open(CORE);
        await cache.put(req, fresh.clone());
      }
      return fresh;
    } catch (err) {
      return new Response("", { status: 504, statusText: "offline" });
    }
  })());
});
