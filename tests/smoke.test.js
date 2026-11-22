const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { JSDOM, VirtualConsole } = require('jsdom');

const ROOT = path.resolve(__dirname, '..');
const SUBJECTS = ['ethical-hacking-site', 'machine-learning-site',
                  'renewable-energy-site', 'industrial-safety-site'];

function pages() {
  const out = ['index.html', 'offline.html'];
  for (const sub of SUBJECTS) {
    for (const f of fs.readdirSync(path.join(ROOT, sub))) {
      if (!f.endsWith('.html')) continue;
      const src = fs.readFileSync(path.join(ROOT, sub, f), 'utf8');
      if (src.includes('data-redirect')) continue;
      out.push(`${sub}/${f}`);
    }
  }
  return out;
}

function makeDom(file) {
  const html = fs.readFileSync(path.join(ROOT, file), 'utf8');
  const errors = [];
  const vc = new VirtualConsole();
  vc.on('jsdomError', e => errors.push(e.message));
  const dom = new JSDOM(html, {
    url: 'https://example.test/ktu-s7-study-notes/' + file,
    runScripts: 'outside-only', pretendToBeVisual: true, virtualConsole: vc
  });
  const w = dom.window;
  w.matchMedia = () => ({ matches: false, addListener() {}, removeListener() {} });
  w.IntersectionObserver = class { observe() {} unobserve() {} disconnect() {} };
  w.fetch = () => Promise.resolve({ json: () => Promise.resolve({ v: 2, l: [], d: [], r: [] }) });
  w.scrollTo = () => {};
  w.Element.prototype.scrollIntoView = function () {};

  const parts = [];
  for (const m of html.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script>/gi)) {
    const attrs = m[1], body = m[2];
    const src = /src="([^"]+)"/.exec(attrs);
    if (src) {
      const p = path.resolve(path.dirname(path.join(ROOT, file)), src[1].split('?')[0]);
      if (!fs.existsSync(p)) { errors.push('missing script ' + src[1]); continue; }
      parts.push(fs.readFileSync(p, 'utf8'));
    } else if (body.trim()) {
      parts.push(body);
    }
  }
  try { w.eval(parts.join('\n;\n') + '\n;window.__smokeReady=true;'); }
  catch (e) { errors.push(String(e && e.stack || e)); }
  return { dom, errors };
}

test('every real page executes its scripts without error', () => {
  const all = pages();
  assert.ok(all.length >= 39, `expected at least 39 pages, got ${all.length}`);
  const failures = [];
  for (const file of all) {
    const { dom, errors } = makeDom(file);
    if (errors.length) failures.push([file, errors]);
    dom.window.close();
  }
  assert.deepEqual(failures, []);
});

test('home search expands the compact v2 index', async () => {
  const html = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8');
  const payload = { v: 2, l: ['ethical-hacking-site/exam-guide.html#q2'],
                    d: ['Test question'], r: [[0, 0, 'a distinctive answer tail']] };
  const dom = new JSDOM(html, {
    url: 'https://example.test/ktu-s7-study-notes/index.html',
    runScripts: 'outside-only', pretendToBeVisual: true
  });
  const w = dom.window;
  w.matchMedia = () => ({ matches: false, addListener() {}, removeListener() {} });
  w.IntersectionObserver = class { observe() {} unobserve() {} disconnect() {} };
  w.fetch = () => Promise.resolve({ json: () => Promise.resolve(payload) });
  w.scrollTo = () => {};
  const scripts = [...html.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script>/gi)]
    .filter(m => !/src="/.test(m[1])).map(m => m[2]);
  w.eval(scripts.join('\n;\n') + '\n;window.__loadIndex=loadIndex;window.__run=run;');
  w.__loadIndex();
  await new Promise(r => setTimeout(r, 60));
  w.document.getElementById('q').value = 'distinctive';
  w.document.getElementById('q').dispatchEvent(new w.Event('input', { bubbles: true }));
  await new Promise(r => setTimeout(r, 60));
  const out = w.document.getElementById('deep').innerHTML;
  assert.ok(out.includes('Test question'), 'result title missing');
  assert.ok(out.includes('exam-guide.html#q2'), 'deep link missing');
  dom.window.close();
});
