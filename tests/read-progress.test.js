const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { JSDOM } = require('jsdom');

const ROOT = path.resolve(__dirname, '..');
const SRC = fs.readFileSync(path.join(ROOT, 'ethical-hacking-site/assets/read-progress.js'), 'utf8');

function subjectFor(pathname) {
  const dom = new JSDOM('<!doctype html><body></body>', {
    url: 'https://example.test' + pathname,
    runScripts: 'outside-only',
    pretendToBeVisual: true
  });
  dom.window.eval(SRC + '\n;window.ReadProgress=window.ReadProgress||{};');
  return dom.window.ReadProgress.subject();
}

for (const [label, url] of [
  ['folder URL', '/ktu-s7-study-notes/ethical-hacking-site/'],
  ['index.html', '/ktu-s7-study-notes/ethical-hacking-site/index.html'],
  ['module page', '/ktu-s7-study-notes/ethical-hacking-site/module-1.html'],
  ['pretty URL', '/ktu-s7-study-notes/ethical-hacking-site/module-1']
]) {
  test(`subject() resolves ${label}`, () => {
    assert.equal(subjectFor(url), 'ethical-hacking-site');
  });
}
