import { readFileSync } from 'node:fs'; import vm from 'node:vm'; import test from 'node:test'; import assert from 'node:assert/strict';
const box = { module: { exports: {} } }; vm.runInNewContext(readFileSync(new URL('../public/engine.js', import.meta.url), 'utf8'), box); const E = box.module.exports;

test('CIEDE2000 matches the published reference pairs', () => {
  for (const [a, b, want] of [[[50, 2.6772, -79.7751], [50, 0, -82.7485], 2.0425], [[50, 2.5, 0], [73, 25, -18], 27.1492], [[22.7233, 20.0904, -46.694], [23.0331, 14.973, -42.5619], 2.0373], [[2.0776, .0795, -1.135], [.9033, -.0636, -.5514], .9082], [[50, 2.49, -.001], [50, -2.49, .0011], 7.2195]]) assert.ok(Math.abs(E.dE(a, b) - want) < 1e-4);
});
test('barcodes with a wrong digit are refused', () => { assert.equal(E.validCode('036000291452'), '036000291452'); assert.equal(E.validCode('036000291453'), null); });
const it = (category, name, hex, formality, x = {}) => ({ id: name, owner: 'a', category, name, colors: [{ hex, share: 100 }], formality, status: 'ready', ...x });
test('incomplete outfits and pieces in the wash are rejected', () => {
  assert.ok(E.auditPerson([it('Shirt', 'shirt', '#ffffff', 3)]).fatal.length);
  assert.ok(E.auditPerson([it('Shirt', 's', '#fff', 3, { status: 'laundry' }), it('Trousers', 't', '#222222', 3)]).fatal.length);
  assert.equal(E.auditPerson([it('Shirt', 's', '#f6f6f4', 4), it('Suit', 't', '#171d30', 4.5), it('Shoes', 'b', '#161616', 4)], [], 4).fatal.length, 0);
});
test('navy beside black is flagged as a near miss', () => assert.ok(E.auditPerson([it('Jacket', 'j', '#171d30', 4), it('Trousers', 't', '#141414', 4), it('Shirt', 's', '#f6f6f4', 4), it('Shoes', 'b', '#111111', 4)]).warn.some(w => /close in color/.test(w))));
