const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

const HOME = fs.readFileSync(path.resolve(__dirname, '..', 'index.html'), 'utf8');

test('home page has no click-to-fade navigation handler', () => {
  assert.ok(!HOME.includes('classList.add("page-out")'));
  assert.ok(!HOME.includes('window.location.href=link.href'));
  assert.ok(!HOME.includes('body.page-out'));
});

test('home links are not intercepted with a 170ms navigation delay', () => {
  assert.ok(!/setTimeout\([^)]*170\)\s*;?\s*\}/.test(HOME));
});
