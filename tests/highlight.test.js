const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { JSDOM } = require('jsdom');

const ROOT = path.resolve(__dirname, '..');
const HOME = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8');

function helpers() {
  const dom = new JSDOM('<!doctype html><body><div id="out"></div></body>', { runScripts: 'outside-only' });
  const esc = HOME.match(/function esc\(s\)\{[\s\S]*?\n  \}/)[0];
  let hl = HOME.match(/function hl\(s,terms\)\{[\s\S]*?\n  \}/)[0];
  dom.window.eval(esc + '\n' + hl + '\nwindow.hl=hl; window.esc=esc;');
  return dom;
}

test('highlight of entity-like queries does not corrupt entities', () => {
  const dom = helpers();
  const raw = '<script> & "x" \'y\'';
  const out = dom.window.hl(raw, ['lt', 'amp', 'scr', 'quot']);
  assert.ok(!/<mark>[^<]*&l/.test(out), 'no mark may start inside &lt;');
  assert.ok(!/&[a-z]+<mark>/.test(out), 'no mark may split an entity name');
  dom.window.document.getElementById('out').innerHTML = out;
  assert.equal(dom.window.document.getElementById('out').textContent, raw,
    'rendered text must equal the raw record text');
  assert.ok(out.includes('<mark>'), 'matching text should still be highlighted');
  dom.window.close();
});

test('highlight escapes markup before inserting it', () => {
  const dom = helpers();
  const out = dom.window.hl('<img src=x onerror=alert(1)>', ['img']);
  assert.ok(!out.includes('<img'), 'raw tag must not survive');
  assert.ok(out.includes('&lt;mark&gt;img&lt;/mark&gt;') || out.includes('<mark>img</mark>'));
  dom.window.close();
});
