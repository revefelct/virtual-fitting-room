import test, { after, before } from 'node:test'; import assert from 'node:assert/strict'; import http from 'node:http'; import { mkdtempSync } from 'node:fs'; import { tmpdir } from 'node:os'; import { join } from 'node:path';
import { BlobsServer } from '@netlify/blobs/server'; import { setEnvironmentContext } from '@netlify/blobs';
const env = { FITTING_ROOM_CODE: 'a-long-test-code' }; globalThis.Netlify = { env: { get: k => env[k], set: (k, v) => env[k] = v, has: k => k in env, delete: k => delete env[k], toObject: () => env } };
let blobs, ai, api, ask, seen = [];
before(async () => {
  blobs = new BlobsServer({ directory: mkdtempSync(join(tmpdir(), 'fr-')), token: 't' }); const { port } = await blobs.start(); setEnvironmentContext({ edgeURL: `http://localhost:${port}`, uncachedEdgeURL: `http://localhost:${port}`, token: 't', siteID: 's' });
  ai = http.createServer((q, r) => { let b = ''; q.on('data', d => b += d).on('end', () => { seen.push(JSON.parse(b)); r.setHeader('content-type', 'application/json'); r.end(JSON.stringify({ id: 'm', type: 'message', role: 'assistant', model: 'x', content: [{ type: 'text', text: '{"ok":true}' }], usage: { input_tokens: 10000, output_tokens: 2000 } })); }); }).listen(0); await new Promise(r => ai.once('listening', r));
  process.env.ANTHROPIC_API_KEY = 'test'; process.env.ANTHROPIC_BASE_URL = `http://localhost:${ai.address().port}`;
  api = (await import('../netlify/functions/api.mts')).default; ask = (await import('../netlify/functions/ask.mts')).default;
});
after(async () => { ai?.closeAllConnections(); ai?.close(); await blobs.stop(); });
const jar = {}, cookies = { get: k => jar[k], set: c => jar[c.name] = c.value, delete: c => delete jar[c.name] };
const call = (path, o = {}, f = api) => f(new Request('https://x.test' + path, o), { cookies });

test('nothing opens without the household code', async () => {
  for (const [p, o] of [['/api/closet'], ['/_blob/abcdefgh'], ['/api/doc/items/a', { method: 'PUT', body: '{}' }], ['/api/photo', { method: 'POST', body: 'x' }]]) assert.equal((await call(p, o)).status, 401);
  assert.equal((await call('/api/login', { method: 'POST', body: '{"code":"wrong"}' })).status, 401); jar.fr = 'forged'; assert.equal((await call('/api/closet')).status, 401); delete jar.fr;
  const code = env.FITTING_ROOM_CODE; env.FITTING_ROOM_CODE = ''; assert.equal((await call('/api/login', { method: 'POST', body: '{"code":""}' })).status, 401); env.FITTING_ROOM_CODE = code;
  await call('/api/ask', { method: 'POST', body: JSON.stringify({ id: 'job-000001', prompt: 'hi' }) }, ask); assert.equal(seen.length, 0);
});
test('with the code: save, read, photo, ask, delete', async () => {
  assert.equal((await call('/api/login', { method: 'POST', body: '{"code":"a-long-test-code"}' })).status, 200);
  assert.equal((await call('/api/doc/items/one', { method: 'PUT', body: '{"name":"Shirt"}' })).status, 200); assert.deepEqual(await (await call('/api/closet')).json(), { 'items/one': { name: 'Shirt' } });
  assert.equal((await call('/api/doc/other/one', { method: 'PUT', body: '{}' })).status, 400); assert.equal((await call('/api/doc/items/one', { method: 'PUT', body: '{}', headers: { 'sec-fetch-site': 'cross-site' } })).status, 403);
  assert.equal((await call('/api/photo', { method: 'POST', body: '<svg/>', headers: { 'content-type': 'image/svg+xml' } })).status, 415);
  const { id } = await (await call('/api/photo?once', { method: 'POST', body: new Uint8Array([1, 2, 3]), headers: { 'content-type': 'image/jpeg' } })).json(); assert.equal((await call('/_blob/' + id)).headers.get('content-type'), 'image/jpeg');
  await call('/api/ask', { method: 'POST', body: JSON.stringify({ id: 'job-000002', prompt: 'hi', images: [id] }) }, ask); assert.equal(seen[0].messages[0].content[0].type, 'image'); assert.equal((await (await call('/api/job/job-000002')).json()).text, '{"ok":true}');
  assert.equal((await call('/_blob/' + id)).status, 404, 'one-time photo removed after the answer');
  assert.equal((await call('/api/doc/items/one', { method: 'DELETE' })).status, 200); assert.deepEqual(await (await call('/api/closet')).json(), {});
});
test('the monthly AI budget is a hard stop', async () => { env.AI_MONTHLY_BUDGET_USD = '0.01'; const n = seen.length; await call('/api/ask', { method: 'POST', body: JSON.stringify({ id: 'job-000003', prompt: 'hi' }) }, ask); assert.equal(seen.length, n); assert.equal((await (await call('/api/job/job-000003')).json()).code, 'budget'); });
