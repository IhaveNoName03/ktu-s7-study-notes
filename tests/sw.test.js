const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const ROOT = path.resolve(__dirname, '..');
const SW = fs.readFileSync(path.join(ROOT, 'sw.js'), 'utf8');

function basic(body, init) {
  const r = new Response(body, init);
  Object.defineProperty(r, 'type', { value: 'basic' });
  return r;
}

function harness(fetchImpl, initial) {
  const listeners = {};
  const stores = new Map();
  const root = new Map();
  stores.set('@root', root);
  const key = r => typeof r === 'string' ? new URL(r, 'https://example.test/').href : r.url;

  if (initial) for (const [url, res] of Object.entries(initial)) root.set(new URL(url, 'https://example.test/').href, res.clone());

  const caches = {
    open: async name => {
      if (!stores.has('@' + name)) stores.set('@' + name, new Map());
      const bucket = stores.get('@' + name);
      return {
        put: async (req, res) => { bucket.set(key(req), res.clone()); },
        match: async req => bucket.get(key(req)) || null
      };
    },
    match: async req => {
      const k = key(req);
      for (const [name, bucket] of stores) {
        if (!(bucket instanceof Map)) continue;
        if (bucket.has(k)) return bucket.get(k).clone();
      }
      return null;
    },
    keys: async () => [...stores.keys()].filter(k => k.indexOf('@') !== 0),
    delete: async k => stores.delete(k)
  };

  const self = {
    location: { origin: 'https://example.test', href: 'https://example.test/sw.js' },
    addEventListener: (t, fn) => { (listeners[t] = listeners[t] || []).push(fn); },
    skipWaiting: () => {},
    clients: { claim: async () => {}, matchAll: async () => [] }
  };

  const sandbox = {
    self, caches, fetch: fetchImpl, Response, Request, URL,
    setTimeout, clearTimeout, Promise, console, Date
  };
  vm.runInNewContext(SW, sandbox, { filename: 'sw.js' });
  return { listeners, stores, caches, key };
}

async function fireNav(h, url) {
  const request = new Request(url, { headers: { accept: 'text/html' } });
  const waits = [];
  const event = {
    request,
    waitUntil: p => waits.push(p),
    respondWith: p => { event.response = p; }
  };
  h.listeners.fetch[0](event);
  const response = await event.response;
  await Promise.all(waits);
  return response;
}

test('a 404 HTML response is not cached and the good cached copy is served', async () => {
  const url = 'https://example.test/ethical-hacking-site/index.html';
  const good = basic('GOOD', { status: 200 });
  const h = harness(async () => basic('NOT FOUND', { status: 404 }), { [url]: good });
  const res = await fireNav(h, url);
  assert.equal(await res.text(), 'GOOD');
  const bucket = h.stores.get('@s7-v53-core') || new Map();
  assert.equal(bucket.has(url), false, 'a 404 must never be written to the cache');
  const cached = await h.caches.match(url);
  assert.equal(await cached.clone().text(), 'GOOD');
});

test('a stalled network falls back to cache in about 3.5s', async () => {
  const url = 'https://example.test/ethical-hacking-site/module-1.html';
  const good = basic('CACHED', { status: 200 });
  const h = harness(() => new Promise((_, rej) => setTimeout(() => rej(new Error('stalled')), 5000)),
                    { [url]: good });
  const t0 = Date.now();
  const res = await fireNav(h, url);
  const elapsed = Date.now() - t0;
  assert.equal(await res.text(), 'CACHED');
  assert.ok(elapsed < 4500, 'fallback must happen before ~4s, took ' + elapsed + 'ms');
});

test('uncached navigation falls back to offline.html, not the home page', async () => {
  const h = harness(() => Promise.reject(new Error('offline')),
    { 'https://example.test/offline.html': basic('OFFLINE', { status: 200 }) });
  const res = await fireNav(h, 'https://example.test/ethical-hacking-site/missing.html');
  assert.equal(await res.text(), 'OFFLINE');
});

test('offline.html is precached in the install list', () => {
  assert.match(SW, /["']\.\/offline\.html["']/);
});
