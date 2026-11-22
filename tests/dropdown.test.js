const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { JSDOM } = require('jsdom');

const ROOT = path.resolve(__dirname, '..');
const SUB = 'ethical-hacking-site';
const PAGE = `${SUB}/module-1.html`;

function load() {
  const html = fs.readFileSync(path.join(ROOT, PAGE), 'utf8');
  const dom = new JSDOM(html, {
    url: 'https://example.test/' + PAGE,
    runScripts: 'outside-only',
    pretendToBeVisual: true
  });
  const sources = ['theme-bridge.js', 'theme-config.js', 'theme-handler.js', 'app.js', 'read-progress.js']
    .map(f => fs.readFileSync(path.join(ROOT, SUB, 'assets', f), 'utf8'));
  dom.window.eval(sources.join('\n;\n'));
  return dom;
}

function state(dom) {
  return dom.window.document.querySelector('.moddd').classList.contains('open');
}
function hover(dom) {
  dom.window.document.querySelector('.moddd')
    .dispatchEvent(new dom.window.MouseEvent('mouseenter', { bubbles: false }));
}
function clickButton(dom) {
  dom.window.document.querySelector('.moddd-btn').click();
}

test('hover then click keeps the menu open; second click closes it', () => {
  const dom = load();
  hover(dom);
  assert.equal(state(dom), true, 'hover should open');
  clickButton(dom);
  assert.equal(state(dom), true, 'click on a hover-opened menu must pin it open');
  clickButton(dom);
  assert.equal(state(dom), false, 'second click closes');
  dom.window.close();
});

test('click-only toggle still works (touch device)', () => {
  const dom = load();
  clickButton(dom);
  assert.equal(state(dom), true, 'first click opens');
  clickButton(dom);
  assert.equal(state(dom), false, 'second click closes');
  dom.window.close();
});

test('Escape closes an open menu', () => {
  const dom = load();
  hover(dom);
  dom.window.document.dispatchEvent(new dom.window.KeyboardEvent('keydown', { key: 'Escape', bubbles: true }));
  assert.equal(state(dom), false);
  dom.window.close();
});

test('keyboard focus opens the menu and panel links remain reachable', () => {
  const dom = load();
  const btn = dom.window.document.querySelector('.moddd-btn');
  btn.dispatchEvent(new dom.window.FocusEvent('focusin', { bubbles: true }));
  assert.equal(state(dom), true);
  const links = dom.window.document.querySelectorAll('.moddd-panel a');
  assert.ok(links.length >= 8);
  for (const a of links) assert.equal(a.tagName, 'A');
  dom.window.close();
});
