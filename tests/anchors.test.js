const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { JSDOM } = require('jsdom');

const ROOT = path.resolve(__dirname, '..');
const BRIDGE = fs.readFileSync(path.join(ROOT, 'assets/theme-bridge.js'), 'utf8');

function load(htmlFile, url) {
  const html = fs.readFileSync(path.join(ROOT, htmlFile), 'utf8');
  const dom = new JSDOM(html, {
    url: url || 'https://example.test/' + htmlFile,
    runScripts: 'outside-only',
    pretendToBeVisual: true
  });
  dom.window.eval(BRIDGE);
  return dom;
}

test('decorateLinks leaves real anchors byte-identical', () => {
  const dom = load('ethical-hacking-site/exam-guide.html');
  const doc = dom.window.document;
  const before = [...doc.querySelectorAll('a[href]')].map(a => a.getAttribute('href'));
  const anchoredBefore = before.filter(h => /\.html#/.test(h) && !/[#&][tm]=/.test(h));
  dom.window.ThemeBridge.decorateLinks('swiss', 'dark');
  const after = [...doc.querySelectorAll('a[href]')].map(a => a.getAttribute('href'));
  const anchoredAfter = after.filter(h => /\.html#/.test(h) && !/[#&][tm]=/.test(h));
  assert.deepEqual(anchoredAfter, anchoredBefore, 'no real anchor may be rewritten');

  assert.equal(anchoredBefore.length, 59, 'fixture should contain 59 anchored links');
  dom.window.close();
});

test('decorateLinks still tags links that have no fragment', () => {
  const dom = load('ethical-hacking-site/module-1.html');
  const a = dom.window.document.querySelector('a[href$=".html"]');
  assert.ok(a);
  dom.window.ThemeBridge.decorateLinks('catppuccin', 'light');
  assert.match(a.getAttribute('href'), /#t=catppuccin&m=light$/);
  dom.window.close();
});

test('stripHash keeps a real anchor and scrolls to it', () => {
  const dom = load('ethical-hacking-site/exam-guide.html',
    'https://example.test/ethical-hacking-site/exam-guide.html#t=swiss&m=dark&test-anchor-xyz');
  const el = dom.window.document.createElement('div');
  el.id = 'test-anchor-xyz';
  dom.window.document.body.appendChild(el);
  let scrolled = null;
  el.scrollIntoView = () => { scrolled = 'test-anchor-xyz'; };
  dom.window.ThemeBridge.stripHash();
  assert.equal(dom.window.location.hash, '#test-anchor-xyz');
  assert.equal(scrolled, 'test-anchor-xyz');
  dom.window.close();
});
