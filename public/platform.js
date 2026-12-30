/* On claude.ai the page is given storage, uploads and Claude by its host. On its own website those come from
   the functions in netlify/. This file makes the second look like the first, so the rest of the code is the same. */
if (!window.claude && !/(^|\.)claude\.ai$|claudeusercontent\.com$/.test(location.hostname)) {
  const api = async (p, o) => {
    const r = await fetch(p, { credentials: 'same-origin', ...o });
    if (!r.ok)
      throw {
        code: r.status === 401 ? 'session_expired' : r.status === 429 ? 'rate_limited' : 'upstream_error',
        status: r.status,
      };
    return r;
  };
  const json = (p, o) => api(p, o).then((r) => r.json());
  const session = json('/api/session').catch(() => ({ in: false, offline: true }));
  let docs = {};
  const subs = new Set(),
    tell = () => subs.forEach((f) => f());
  const snap = (k) => ({ id: k.split('/')[1], exists: k in docs, data: () => docs[k], metadata: { fromCache: false } });
  let first;
  const pull = () =>
    json('/api/closet').then((d) => {
      docs = d;
      tell();
    });
  const watch = (f, bad) => {
    let on = true;
    const g = () => on && f();
    (first ||= pull()).then(
      () => {
        subs.add(g);
        g();
      },
      (e) => bad?.(e),
    );
    return () => {
      on = false;
      subs.delete(g);
    };
  };
  const db = {
    collection: (c) => ({
      onSnapshot: (f, bad) =>
        watch(
          () =>
            f({
              docs: Object.keys(docs)
                .filter((k) => k.startsWith(c + '/'))
                .map(snap),
            }),
          bad,
        ),
    }),
    doc: (k) => ({
      onSnapshot: (f, bad) => watch(() => f(snap(k)), bad),
      set: async (v) => {
        await api('/api/doc/' + k, { method: 'PUT', body: JSON.stringify(v) });
        docs = { ...docs, [k]: v };
        tell();
      },
      delete: async () => {
        await api('/api/doc/' + k, { method: 'DELETE' });
        docs = { ...docs };
        delete docs[k];
        tell();
      },
    }),
  };
  const up = (b, once) =>
    json('/api/photo' + (once ? '?once' : ''), { method: 'POST', headers: { 'content-type': b.type }, body: b });
  const assets = { upload: (b) => up(b), delete: (id) => api('/_blob/' + id, { method: 'DELETE' }) };
  const parse = (t) => {
    for (const s of [
      t,
      t.match(/```(?:json)?\s*([\s\S]*?)```/)?.[1],
      t.slice(t.search(/[{[]/), Math.max(t.lastIndexOf('}'), t.lastIndexOf(']')) + 1),
    ])
      try {
        return JSON.parse(s);
      } catch {}
    throw { code: 'invalid_json', text: t };
  };
  const sample = async () => {
    throw { code: 'invalid_request' };
  };
  sample.limits = async () => ({ images: { maxCount: 5 }, onePass: true });
  sample.json = async (prompt, o = {}) => {
    const stop = () => {
        if (o.signal?.aborted) throw { code: 'cancelled' };
      },
      id = crypto.randomUUID(),
      images = [];
    for (const b of o.images || []) {
      stop();
      images.push((await up(b, true)).id);
    }
    stop();
    await api('/api/ask', {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify({ id, prompt, images }),
    });
    for (let i = 0; i < 240; i++) {
      await new Promise((r) => setTimeout(r, i < 10 ? 1000 : 2000));
      stop();
      const j = await json('/api/job/' + id);
      if (j.state === 'done') return parse(j.text);
      if (j.state === 'error') throw { code: j.code };
    }
    throw { code: 'upstream_error' };
  };
  let seen = Date.now();
  document.addEventListener('visibilitychange', () => {
    if (!document.hidden && first && Date.now() - seen > 30000) {
      seen = Date.now();
      pull().catch(() => {});
    }
  });
  window.claude = {
    use: async (n) => {
      const s = await session;
      return s.in ? { db, assets, sample: s.ai ? sample : null }[n] || null : null;
    },
  };
  window.siteDoor = {
    session,
    async enter(code) {
      const r = await fetch('/api/login', {
        method: 'POST',
        headers: { 'content-type': 'application/json' },
        body: JSON.stringify({ code }),
      });
      if (r.status === 429) throw { code: 'rate_limited' };
      return r.ok;
    },
    leave: () => api('/api/logout', { method: 'POST' }).then(() => location.reload()),
  };
}
