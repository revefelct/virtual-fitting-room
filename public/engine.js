/* Measuring and checking. No AI in this file: everything here is arithmetic, so it gives the same answer every time. */
const Engine = (() => {
  // ---------- colour ----------
  const hexRgb = (h) => {
    const n = parseInt(String(h).replace('#', ''), 16);
    return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
  };
  const okHex = (h) => /^#[0-9a-f]{6}$/i.test(String(h || ''));
  const rgbHex = (c) =>
    '#' +
    c
      .map((v) =>
        Math.max(0, Math.min(255, Math.round(v)))
          .toString(16)
          .padStart(2, '0'),
      )
      .join('');
  const lin = (v) => ((v /= 255) <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4);
  const unlin = (v) => 255 * (v <= 0.0031308 ? v * 12.92 : 1.055 * Math.max(0, v) ** (1 / 2.4) - 0.055);
  const f = (t) => (t > 0.008856452 ? Math.cbrt(t) : t * 7.787037 + 16 / 116);
  function rgbLab([r, g, b]) {
    r = lin(r);
    g = lin(g);
    b = lin(b);
    const x = f((0.4124564 * r + 0.3575761 * g + 0.1804375 * b) / 0.95047),
      y = f(0.2126729 * r + 0.7151522 * g + 0.072175 * b),
      z = f((0.0193339 * r + 0.119192 * g + 0.9503041 * b) / 1.08883);
    return [116 * y - 16, 500 * (x - y), 200 * (y - z)];
  }
  const lab = (h) => rgbLab(hexRgb(h));
  const chroma = (l) => Math.hypot(l[1], l[2]);
  const hue = (l) => ((Math.atan2(l[2], l[1]) * 180) / Math.PI + 360) % 360;
  // CIEDE2000: the textile and print industry's perceptual colour difference
  function dE(p, q) {
    const R = Math.PI / 180,
      [L1, a1, b1] = p,
      [L2, a2, b2] = q;
    const C = (Math.hypot(a1, b1) + Math.hypot(a2, b2)) / 2,
      G = 0.5 * (1 - Math.sqrt(C ** 7 / (C ** 7 + 25 ** 7)));
    const A1 = a1 * (1 + G),
      A2 = a2 * (1 + G),
      C1 = Math.hypot(A1, b1),
      C2 = Math.hypot(A2, b2);
    const H = (a, b) => (a || b ? (Math.atan2(b, a) / R + 360) % 360 : 0),
      h1 = H(A1, b1),
      h2 = H(A2, b2);
    let dh = h2 - h1;
    if (!(C1 * C2)) dh = 0;
    else if (dh > 180) dh -= 360;
    else if (dh < -180) dh += 360;
    const dL = L2 - L1,
      dC = C2 - C1,
      dH = 2 * Math.sqrt(C1 * C2) * Math.sin((dh / 2) * R),
      Lm = (L1 + L2) / 2,
      Cm = (C1 + C2) / 2;
    let hm = h1 + h2;
    if (C1 * C2) hm = Math.abs(h1 - h2) <= 180 ? hm / 2 : hm < 360 ? (hm + 360) / 2 : (hm - 360) / 2;
    const T =
      1 -
      0.17 * Math.cos((hm - 30) * R) +
      0.24 * Math.cos(2 * hm * R) +
      0.32 * Math.cos((3 * hm + 6) * R) -
      0.2 * Math.cos((4 * hm - 63) * R);
    const SL = 1 + (0.015 * (Lm - 50) ** 2) / Math.sqrt(20 + (Lm - 50) ** 2),
      SC = 1 + 0.045 * Cm,
      SH = 1 + 0.015 * Cm * T;
    const RT = -Math.sin(60 * Math.exp(-(((hm - 275) / 25) ** 2)) * R) * 2 * Math.sqrt(Cm ** 7 / (Cm ** 7 + 25 ** 7));
    return Math.sqrt((dL / SL) ** 2 + (dC / SC) ** 2 + (dH / SH) ** 2 + RT * (dC / SC) * (dH / SH));
  }
  const NAMES = Object.entries({
    black: '#141414',
    charcoal: '#36383b',
    'mid grey': '#7f8184',
    'light grey': '#c4c5c7',
    white: '#f7f7f5',
    ivory: '#f3ecd9',
    cream: '#ece0c3',
    beige: '#d6c3a3',
    sand: '#c6ac84',
    camel: '#b98b55',
    tan: '#a87545',
    cognac: '#8f4f25',
    brown: '#5c3b26',
    'dark brown': '#35241b',
    taupe: '#8b7c6d',
    khaki: '#a39a72',
    olive: '#5b5c35',
    'forest green': '#22402d',
    emerald: '#0f7450',
    sage: '#9aa88c',
    mint: '#b5dcc6',
    teal: '#17636b',
    midnight: '#141a2c',
    navy: '#1f2a4a',
    cobalt: '#1f4bb4',
    'mid blue': '#4a76b5',
    denim: '#4c6484',
    'light blue': '#a9c5e4',
    'powder blue': '#cfdeee',
    lavender: '#b9acd8',
    purple: '#5a3680',
    plum: '#4e2341',
    burgundy: '#5e1a2b',
    oxblood: '#4a1719',
    red: '#bf1e2c',
    coral: '#ee7763',
    rust: '#a2482a',
    orange: '#e87a24',
    mustard: '#c9982c',
    yellow: '#f2d13f',
    'pale yellow': '#f5eaa6',
    blush: '#edcdc8',
    'dusty pink': '#cd979a',
    'hot pink': '#dc2f85',
    gold: '#c5a14e',
    silver: '#b9bcc0',
  }).map(([n, h]) => [n, lab(h)]);
  const nameOf = (h) => {
    const l = lab(h);
    return NAMES.reduce(
      (a, n) => {
        const d = dE(l, n[1]);
        return d < a[1] ? [n[0], d] : a;
      },
      ['', 1e9],
    )[0];
  };

  // Find the garment's colours from pixels. data: RGBA, w*h. Border colours are treated as background.
  function measure(data, w, h, gain = [1, 1, 1]) {
    const px = [];
    for (let y = 0; y < h; y++)
      for (let x = 0; x < w; x++) {
        const i = 4 * (y * w + x);
        if (data[i + 3] < 128) continue;
        px.push({ x, y, l: rgbLab([0, 1, 2].map((k) => Math.min(255, unlin(lin(data[i + k]) * gain[k])))) });
      }
    const edge = px.filter((p) => p.x < w * 0.05 || p.x >= w * 0.95 || p.y < h * 0.05 || p.y >= h * 0.95);
    const bg = edge.length
      ? kmeans(
          edge.map((p) => p.l),
          3,
        ).filter((c) => c.share > 0.15)
      : [];
    let fg = px.filter((p) => !bg.some((b) => dE(p.l, b.l) < 9));
    let separated = fg.length > px.length * 0.08;
    if (!separated) fg = px.filter((p) => ((p.x / w - 0.5) / 0.28) ** 2 + ((p.y / h - 0.5) / 0.32) ** 2 < 1);
    // leave out blown highlights and noise by weighting the middle of the frame
    const mid = fg.filter((p) => Math.abs(p.x / w - 0.5) < 0.42 && Math.abs(p.y / h - 0.5) < 0.42);
    const cl = merge(
      kmeans(
        (mid.length > 60 ? mid : fg).map((p) => p.l),
        6,
      ),
    ).slice(0, 5);
    return { separated, colors: cl.map((c) => ({ hex: labHex(c.l), share: Math.round(c.share * 100) })) };
  }
  function labHex([L, a, b]) {
    const y = (L + 16) / 116,
      x = y + a / 500,
      z = y - b / 200,
      g = (t) => (t ** 3 > 0.008856452 ? t ** 3 : (t - 16 / 116) / 7.787037);
    const X = 0.95047 * g(x),
      Y = g(y),
      Z = 1.08883 * g(z);
    return rgbHex(
      [
        3.2404542 * X - 1.5371385 * Y - 0.4985314 * Z,
        -0.969266 * X + 1.8760108 * Y + 0.041556 * Z,
        0.0556434 * X - 0.2040259 * Y + 1.0572252 * Z,
      ].map(unlin),
    );
  }
  function kmeans(pts, k) {
    if (!pts.length) return [];
    const step = Math.max(1, Math.floor(pts.length / 5000)),
      s = pts.filter((_, i) => i % step === 0),
      d2 = (a, b) => (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2;
    const cs = [s[s.length >> 1]];
    while (cs.length < Math.min(k, s.length)) {
      let far = s[0],
        m = -1;
      for (const p of s) {
        const d = Math.min(...cs.map((c) => d2(p, c)));
        if (d > m) {
          m = d;
          far = p;
        }
      }
      if (m < 9) break;
      cs.push(far);
    }
    let n = [];
    for (let it = 0; it < 14; it++) {
      const sum = cs.map(() => [0, 0, 0]);
      n = cs.map(() => 0);
      for (const p of s) {
        let b = 0,
          m = 1e9;
        cs.forEach((c, i) => {
          const d = d2(p, c);
          if (d < m) {
            m = d;
            b = i;
          }
        });
        n[b]++;
        for (let j = 0; j < 3; j++) sum[b][j] += p[j];
      }
      cs.forEach((c, i) => {
        if (n[i]) cs[i] = sum[i].map((v) => v / n[i]);
      });
    }
    return cs
      .map((l, i) => ({ l, share: n[i] / s.length }))
      .filter((c) => c.share > 0.02)
      .sort((a, b) => b.share - a.share);
  }
  function merge(cl) {
    const out = [];
    for (const c of cl) {
      const m = out.find((o) => dE(o.l, c.l) < 8);
      if (m) {
        const t = m.share + c.share;
        m.l = m.l.map((v, i) => (v * m.share + c.l[i] * c.share) / t);
        m.share = t;
      } else out.push({ ...c });
    }
    return out.sort((a, b) => b.share - a.share);
  }
  // Something the person says is white tells us the colour of the light.
  function whiteGain(rgb) {
    const l = rgb.map(lin),
      t = Math.max(...l);
    if (t < 0.12) return null;
    return l.map((v) => Math.max(0.4, Math.min(2.5, 0.87 / Math.max(v, 0.02))));
  }
  const applyGain = (rgb, g) => rgb.map((v, i) => Math.min(255, unlin(lin(v) * g[i])));

  // ---------- tags ----------
  function validCode(raw) {
    const s = String(raw || '').replace(/\D/g, '');
    if (![8, 12, 13, 14].includes(s.length)) return null;
    const d = [...s].map(Number),
      c = d.pop();
    let sum = 0;
    d.reverse().forEach((v, i) => (sum += v * (i % 2 ? 1 : 3)));
    return (10 - (sum % 10)) % 10 === c ? s : null;
  }

  // ---------- clothes ----------
  const SLOT = {
    Shirt: 'top',
    'T-shirt': 'top',
    Top: 'top',
    Knitwear: 'top',
    Jacket: 'layer',
    Outerwear: 'layer',
    Suit: 'suit',
    Dress: 'full',
    Jumpsuit: 'full',
    Trousers: 'bottom',
    Jeans: 'bottom',
    Shorts: 'bottom',
    Skirt: 'bottom',
    Shoes: 'shoes',
    Bag: 'bag',
    Belt: 'belt',
    Tie: 'tie',
    Scarf: 'scarf',
    Hat: 'hat',
    Jewelry: 'jewelry',
    Watch: 'watch',
    Eyewear: 'eyewear',
    Other: 'other',
  };
  const CATS = Object.keys(SLOT),
    slot = (i) => SLOT[i.category] || 'other';
  const BIG = ['top', 'layer', 'suit', 'full', 'bottom'];
  const main = (i) => (i.colors || []).find((c) => okHex(c.hex));
  const patterned = (i) => i.pattern && !/^(solid|plain|none)$/i.test(i.pattern);

  function relate(a, b) {
    const A = lab(a),
      B = lab(b),
      d = dE(A, B),
      v = Math.abs(A[0] - B[0]),
      n = (l) => chroma(l) < 9,
      dark = A[0] < 24 && B[0] < 24;
    let dh = Math.abs(hue(A) - hue(B));
    if (dh > 180) dh = 360 - dh;
    let kind =
      d < 2.5
        ? 'match'
        : d < 9 || (dark && d < 14)
          ? 'near'
          : n(A) && n(B)
            ? 'neutral'
            : n(A) || n(B)
              ? 'anchor'
              : dh < 32
                ? 'tonal'
                : dh > 145
                  ? 'opposite'
                  : dh < 75
                    ? 'neighbour'
                    : 'mixed';
    const say = {
      match: 'a true match',
      near: 'close but not the same',
      neutral: v > 40 ? 'neutrals in strong contrast' : 'neutrals, quiet contrast',
      anchor: v > 40 ? 'a neutral anchoring a color, strong contrast' : 'a neutral anchoring a color',
      tonal: 'the same family, light against dark',
      opposite: 'opposite hues, high energy',
      neighbour: 'neighboring hues',
      mixed: 'unrelated hues, so proportion matters',
    }[kind];
    return { kind, say, dE: Math.round(d * 10) / 10, light: Math.round(v) };
  }

  // Check one person's outfit. items: real pieces; missing: [{slot}] pieces that would have to be bought.
  function auditPerson(items, missing = [], target) {
    const fatal = [],
      warn = [],
      pairs = [],
      by = {};
    for (const i of items) (by[slot(i)] ||= []).push(i);
    const has = (s) => by[s] || missing.some((m) => (SLOT[m.category] || m.category) === s);
    for (const s of ['bottom', 'full', 'suit', 'shoes', 'belt', 'tie', 'bag'])
      if ((by[s] || []).length > 1)
        fatal.push(
          `Two ${{ bottom: 'bottoms', full: 'one-piece outfits', suit: 'suits', shoes: 'pairs of shoes', belt: 'belts', tie: 'ties', bag: 'bags' }[s]} in one outfit`,
        );
    if (by.full && (by.bottom || by.suit)) fatal.push('A one-piece worn with a separate bottom');
    if (by.suit && by.bottom) fatal.push('A suit worn with other trousers');
    if (!has('full') && !((has('top') || has('suit') || (has('layer') && has('bottom'))) && (has('bottom') || has('suit'))))
      fatal.push('Not a complete outfit: a top or bottom is missing');
    for (const i of items)
      if (i.status && i.status !== 'ready') fatal.push(`${i.name} is ${i.status === 'laundry' ? 'in the wash' : 'not here'}`);
    if (!has('shoes')) warn.push('No shoes chosen');
    const fs = items.map((i) => +i.formality).filter(Boolean),
      min = Math.min(...fs),
      max = Math.max(...fs);
    const core = items
      .filter((i) => BIG.includes(slot(i)) || slot(i) === 'shoes')
      .map((i) => +i.formality)
      .filter(Boolean);
    if (core.length > 1 && Math.max(...core) - Math.min(...core) > 1.5) {
      const lo = items.find((i) => +i.formality === Math.min(...core)),
        hi = items.find((i) => +i.formality === Math.max(...core));
      warn.push(`${lo.name} is much more casual than ${hi.name}`);
    }
    const avg = core.length ? core.reduce((a, b) => a + b, 0) / core.length : null;
    if (target && avg && Math.abs(avg - target) > 0.9)
      warn.push(avg < target ? 'Reads underdressed for this' : 'Reads overdressed for this');
    const big = items.filter((i) => BIG.includes(slot(i)) && main(i));
    for (let x = 0; x < big.length; x++)
      for (let y = x + 1; y < big.length; y++) {
        const a = big[x],
          b = big[y],
          r = relate(main(a).hex, main(b).hex);
        pairs.push({ a, b, ...r });
        const w = (l) => lab(l)[0] > 88;
        if (r.kind === 'near' && a.category !== 'Jeans' && b.category !== 'Jeans' && !(w(main(a).hex) && w(main(b).hex)))
          warn.push(
            `${a.name} and ${b.name} are close in color but not a match, which can look like a mistake${a.calibrated && b.calibrated ? '' : '. Compare them in daylight'}`,
          );
      }
    const pats = items.filter(patterned);
    if (pats.length > 2) warn.push('Three or more patterns at once');
    else if (pats.length === 2 && pats[0].patternScale && pats[0].patternScale === pats[1].patternScale)
      warn.push('Two patterns of the same scale compete');
    const lea = items.filter((i) => ['shoes', 'belt'].includes(slot(i)) && /leather|suede/i.test(i.material || '') && main(i));
    if (lea.length > 1 && avg >= 3) {
      const d = dE(lab(main(lea[0]).hex), lab(main(lea[1]).hex));
      if (d > 18) warn.push(`${lea[0].name} and ${lea[1].name} are different leathers`);
    }
    const met = [...new Set(items.map((i) => i.metal).filter((m) => m && !/none/i.test(m)))];
    if (met.length > 1) warn.push(`Mixed metals: ${met.join(' and ').toLowerCase()}`);
    const wt = items.filter((i) => BIG.includes(slot(i)) && slot(i) !== 'layer' && i.weight).map((i) => +i.weight);
    if (wt.length > 1 && Math.max(...wt) - Math.min(...wt) > 2) warn.push('Heavy winter cloth with summer-weight cloth');
    return { fatal, warn, pairs, min: fs.length ? min : null, max: fs.length ? max : null, avg };
  }
  function auditPair(a, b, A, B) {
    const warn = [],
      good = [];
    if (A.avg && B.avg && Math.abs(A.avg - B.avg) > 0.9) warn.push('One of you is dressed noticeably smarter than the other');
    let best = null;
    for (const x of a)
      for (const y of b)
        for (const p of x.colors || [])
          for (const q of y.colors || [])
            if (okHex(p.hex) && okHex(q.hex) && (p.share ?? 100) >= 8 && (q.share ?? 100) >= 8) {
              const d = dE(lab(p.hex), lab(q.hex)),
                neutral = chroma(lab(p.hex)) < 9;
              const s = d + (neutral ? 6 : 0);
              if (!best || s < best.s) best = { s, d, x, y, p, q, neutral };
            }
    if (best && best.d < 10) good.push({ ...best });
    else warn.push('No shared color links the two outfits');
    const ma = a.filter((i) => BIG.includes(slot(i)) && main(i)),
      mb = b.filter((i) => BIG.includes(slot(i)) && main(i));
    if (ma.length > 1 && ma.length === mb.length && ma.every((i) => mb.some((j) => dE(lab(main(i).hex), lab(main(j).hex)) < 4)))
      warn.push('Every main piece matches, which looks like a uniform');
    return { warn, good };
  }
  // Rank what could replace one piece, by re-checking the whole outfit with each candidate
  function swaps(items, out, closet, target) {
    const rest = items.filter((i) => i !== out),
      s = slot(out),
      o = main(out);
    return closet
      .filter((i) => i.owner === out.owner && slot(i) === s && i.id !== out.id && (i.status || 'ready') === 'ready')
      .map((i) => {
        const a = auditPerson([...rest, i], [], target),
          m = main(i);
        return {
          item: i,
          audit: a,
          score:
            a.fatal.length * 20 +
            a.warn.length * 4 +
            Math.abs((+i.formality || 3) - (target || +out.formality || 3)) * 3 +
            (o && m ? dE(lab(o.hex), lab(m.hex)) / 25 : 1),
        };
      })
      .sort((a, b) => a.score - b.score);
  }
  return {
    hexRgb,
    rgbHex,
    okHex,
    lab,
    dE,
    chroma,
    nameOf,
    measure,
    whiteGain,
    applyGain,
    validCode,
    SLOT,
    CATS,
    slot,
    main,
    patterned,
    relate,
    auditPerson,
    auditPair,
    swaps,
    lin,
    unlin,
  };
})();
if (typeof module !== 'undefined') module.exports = Engine;
