/* On you: lays a look over a person's own full-length photo. Garments are moved onto the body with a
   moving-least-squares warp between matching points (shoulders, waist, knees and so on). It is a layered
   preview of the real pieces, not a generated picture: it never alters the person, only lays clothes over them. */
const Fit = (() => {
  const CW = 480,
    CH = 960,
    E = Engine;
  const KEYS = ['neck', 'crotch', ...['sh', 'el', 'wr', 'wa', 'hi', 'kn', 'an'].flatMap((k) => [k + 'L', k + 'R'])],
    LABEL = {
      neck: 'Neck',
      sh: 'Shoulder',
      el: 'Elbow',
      wr: 'Wrist',
      wa: 'Waist',
      hi: 'Hip',
      kn: 'Knee',
      an: 'Ankle',
      crotch: 'Inseam',
    };
  const load = (src) =>
    new Promise((ok, no) => {
      const i = new Image();
      i.onload = () => ok(i);
      i.onerror = no;
      i.src = src;
    });
  const cache = new Map(),
    img = (s) => {
      if (!cache.has(s))
        cache.set(
          s,
          load(s).catch((e) => {
            cache.delete(s);
            throw e;
          }),
        );
      return cache.get(s);
    };

  // affine moving least squares (Schaefer et al. 2006)
  function mls(src, dst) {
    return (x, y) => {
      let W = 0,
        px = 0,
        py = 0,
        qx = 0,
        qy = 0;
      const w = src.map(([a, b]) => {
        const d = (a - x) ** 2 + ((b - y) * 2) ** 2;
        return 1 / (d * d + 1e-7);
      });
      for (let i = 0; i < w.length; i++) {
        W += w[i];
        px += w[i] * src[i][0];
        py += w[i] * src[i][1];
        qx += w[i] * dst[i][0];
        qy += w[i] * dst[i][1];
      }
      px /= W;
      py /= W;
      qx /= W;
      qy /= W;
      let a = 0,
        b = 0,
        d = 0,
        e = 0,
        f = 0,
        g = 0,
        h = 0;
      for (let i = 0; i < w.length; i++) {
        const u = src[i][0] - px,
          v = src[i][1] - py,
          s = dst[i][0] - qx,
          t = dst[i][1] - qy;
        a += w[i] * u * u;
        b += w[i] * u * v;
        d += w[i] * v * v;
        e += w[i] * u * s;
        f += w[i] * v * s;
        g += w[i] * u * t;
        h += w[i] * v * t;
      }
      const k = 1e-5 * W;
      a += k;
      d += k;
      const D = a * d - b * b,
        X = x - px,
        Y = y - py;
      return [qx + ((d * e - b * f) * X + (a * f - b * e) * Y) / D, qy + ((d * g - b * h) * X + (a * h - b * g) * Y) / D];
    };
  }
  function warp(cx, im, src, dst, box = [0, 0, 1, 1], nx = 16, ny = 30) {
    const f = mls(src, dst),
      iw = im.naturalWidth || im.width,
      ih = im.naturalHeight || im.height,
      g = [];
    for (let j = 0; j <= ny; j++)
      for (let i = 0; i <= nx; i++) {
        const u = box[0] + ((box[2] - box[0]) * i) / nx,
          v = box[1] + ((box[3] - box[1]) * j) / ny,
          [x, y] = f(u, v);
        g.push([u * iw, v * ih, x * CW, y * CH]);
      }
    const tri = (a, b, c) => {
      const D = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]);
      if (Math.abs(D) < 1e-6) return;
      const m = (k) => [
          ((b[k] - a[k]) * (c[1] - a[1]) - (c[k] - a[k]) * (b[1] - a[1])) / D,
          ((c[k] - a[k]) * (b[0] - a[0]) - (b[k] - a[k]) * (c[0] - a[0])) / D,
        ],
        [A, C] = m(2),
        [B, F] = m(3),
        gx = (a[2] + b[2] + c[2]) / 3,
        gy = (a[3] + b[3] + c[3]) / 3,
        o = (p) => {
          const u = p[2] - gx,
            v = p[3] - gy,
            l = Math.hypot(u, v) || 1;
          return [p[2] + (u / l) * 2.6, p[3] + (v / l) * 2.6];
        };
      cx.save();
      cx.beginPath();
      cx.moveTo(...o(a));
      cx.lineTo(...o(b));
      cx.lineTo(...o(c));
      cx.clip();
      cx.transform(A, B, C, F, a[2] - A * a[0] - C * a[1], a[3] - B * a[0] - F * a[1]);
      cx.drawImage(im, 0, 0);
      cx.restore();
    };
    for (let j = 0; j < ny; j++)
      for (let i = 0; i < nx; i++) {
        const a = g[j * (nx + 1) + i],
          b = g[j * (nx + 1) + i + 1],
          c = g[(j + 1) * (nx + 1) + i],
          d = g[(j + 1) * (nx + 1) + i + 1];
        tri(a, b, c);
        tri(b, d, c);
      }
  }

  // Lift a garment off a plain background: anything connected to the frame's edge and close to its color goes.
  const cuts = new Map();
  async function cutout(key, src) {
    if (cuts.has(key)) return cuts.get(key);
    const im = await load(src),
      k = Math.min(1, 640 / Math.max(im.naturalWidth, im.naturalHeight)),
      w = Math.round(im.naturalWidth * k),
      h = Math.round(im.naturalHeight * k),
      c = document.createElement('canvas');
    c.width = w;
    c.height = h;
    const x = c.getContext('2d', { willReadFrequently: true });
    x.drawImage(im, 0, 0, w, h);
    const D = x.getImageData(0, 0, w, h),
      d = D.data,
      n = w * h,
      L = new Float32Array(n * 3),
      lut = new Float32Array(256).map((_, i) => E.lin(i)),
      f = (t) => (t > 0.008856 ? Math.cbrt(t) : t * 7.787 + 0.13793);
    for (let i = 0; i < n; i++) {
      const r = lut[d[4 * i]],
        g = lut[d[4 * i + 1]],
        b = lut[d[4 * i + 2]],
        X = f((0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047),
        Y = f(0.2126 * r + 0.7152 * g + 0.0722 * b),
        Z = f((0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.0888);
      L[3 * i] = 116 * Y - 16;
      L[3 * i + 1] = 500 * (X - Y);
      L[3 * i + 2] = 200 * (Y - Z);
    }
    const bg = new Uint8Array(n),
      q = new Int32Array(n);
    let a = 0,
      z = 0;
    const add = (i) => {
      if (!bg[i]) {
        bg[i] = 1;
        q[z++] = i;
      }
    };
    for (let i = 0; i < w; i++) {
      add(i);
      add(n - 1 - i);
    }
    for (let j = 0; j < h; j++) {
      add(j * w);
      add(j * w + w - 1);
    }
    const near = (i, j) => {
      const u = L[3 * i] - L[3 * j],
        v = L[3 * i + 1] - L[3 * j + 1],
        t = L[3 * i + 2] - L[3 * j + 2];
      return u * u * 0.5 + v * v + t * t < 7;
    };
    while (a < z) {
      const i = q[a++],
        X = i % w;
      if (X > 0 && near(i, i - 1)) add(i - 1);
      if (X < w - 1 && near(i, i + 1)) add(i + 1);
      if (i >= w && near(i, i - w)) add(i - w);
      if (i < n - w && near(i, i + w)) add(i + w);
    }
    let l = w,
      r = 0,
      t = h,
      b = 0,
      m = 0;
    for (let i = 0; i < n; i++)
      if (!bg[i]) {
        const X = i % w,
          Y = (i / w) | 0;
        let near = 0;
        for (let v = -1; v < 2; v++)
          for (let u = -1; u < 2; u++) {
            const s = i + v * w + u;
            if (s >= 0 && s < n && !bg[s]) near++;
          }
        d[4 * i + 3] = near >= 9 ? 255 : near * 24;
        if (near > 5) {
          m++;
          l = Math.min(l, X);
          r = Math.max(r, X);
          t = Math.min(t, Y);
          b = Math.max(b, Y);
        }
      } else d[4 * i + 3] = 0;
    x.putImageData(D, 0, 0);
    const ok = m > n * 0.03 && m < n * 0.93,
      out = { im: c, ok, box: ok ? [l / w, t / h, r / w, b / h] : [0, 0, 1, 1] };
    cuts.set(key, out);
    return out;
  }
  // Matching points inside a garment photo when Claude has not marked them: where they usually are in a flat lay.
  function guess(i, b) {
    const s = E.slot(i),
      at = (x, y) => [b[0] + (b[2] - b[0]) * x, b[1] + (b[3] - b[1]) * y];
    if (s === 'top' || s === 'layer') {
      const w = (b[2] - b[0]) / (b[3] - b[1]);
      return w > 0.95
        ? {
            neck: at(0.5, 0.05),
            shL: at(0.27, 0.1),
            shR: at(0.73, 0.1),
            wrL: at(0.03, 0.8),
            wrR: at(0.97, 0.8),
            hemL: at(0.27, 1),
            hemR: at(0.73, 1),
          }
        : { neck: at(0.5, 0.05), shL: at(0.14, 0.1), shR: at(0.86, 0.1), hemL: at(0.16, 1), hemR: at(0.84, 1) };
    }
    if (s === 'bottom')
      return i.category === 'Skirt'
        ? { waL: at(0.22, 0.01), waR: at(0.78, 0.01), hemL: at(0.03, 1), hemR: at(0.97, 1) }
        : { waL: at(0.14, 0.01), waR: at(0.86, 0.01), crotch: at(0.5, 0.3), hemL: at(0.12, 1), hemR: at(0.88, 1) };
    if (s === 'full')
      return {
        shL: at(0.25, 0.03),
        shR: at(0.75, 0.03),
        waL: at(0.25, 0.36),
        waR: at(0.75, 0.36),
        hemL: at(0.05, 1),
        hemR: at(0.95, 1),
      };
    return null;
  }
  const mid = (a, b) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2],
    len = (a, b) => Math.hypot((a[0] - b[0]) * CW, (a[1] - b[1]) * CH),
    lerp = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
  function targets(i, g, B, ar) {
    const s = E.slot(i),
      T = {},
      out = (p, c, k) => [c[0] + (p[0] - c[0]) * k, p[1]],
      size = (a, b) => Math.hypot((a[0] - b[0]) * ar, a[1] - b[1]) * CH,
      C = mid(B.shL, B.shR);
    if (s === 'top' || s === 'layer') {
      const e = s === 'layer' ? 1.09 : 1.03;
      T.shL = out(B.shL, C, e);
      T.shR = out(B.shR, C, e);
      T.neck = B.neck;
      const k = len(T.shL, T.shR) / size(g.shL, g.shR),
        drop = (size(mid(g.shL, g.shR), mid(g.hemL, g.hemR)) * k) / CH,
        y = Math.min(C[1] + drop, B.crotch[1] + (B.knL[1] - B.crotch[1]) * 0.35),
        h = mid(B.hiL, B.hiR);
      T.hemL = [h[0] + (B.hiL[0] - h[0]) * (e + 0.04), y];
      T.hemR = [h[0] + (B.hiR[0] - h[0]) * (e + 0.04), y];
      if (g.wrL && g.wrR) {
        const long = size(g.shL, g.wrL) * k > len(B.shL, B.wrL) * 0.62;
        T.wrL = long ? B.wrL : lerp(B.shL, B.elL, 0.8);
        T.wrR = long ? B.wrR : lerp(B.shR, B.elR, 0.8);
        if (long && g.elL && g.elR) {
          T.elL = B.elL;
          T.elR = B.elR;
        }
      }
    }
    if (s === 'bottom') {
      const w = mid(B.waL, B.waR),
        up = i.category === 'Skirt' ? 0 : 0.35;
      T.waL = lerp(out(B.waL, w, 1.06), B.hiL, up);
      T.waR = lerp(out(B.waR, w, 1.06), B.hiR, up);
      const k = len(T.waL, T.waR) / size(g.waL, g.waR),
        c = mid(T.waL, T.waR);
      if (i.category === 'Skirt') {
        const dy = (size(mid(g.waL, g.waR), mid(g.hemL, g.hemR)) * k) / CH,
          hw = (size(g.hemL, g.hemR) * k) / CW / 2;
        T.hemL = [c[0] - hw, c[1] + dy];
        T.hemR = [c[0] + hw, c[1] + dy];
      } else {
        T.crotch = B.crotch;
        const short = i.category === 'Shorts',
          o = 0.035;
        T.hemL = short ? [B.knL[0] - o * 1.6, B.knL[1] - 0.02] : [B.anL[0] - o, B.anL[1] + 0.01];
        T.hemR = short ? [B.knR[0] + o * 1.6, B.knR[1] - 0.02] : [B.anR[0] + o, B.anR[1] + 0.01];
      }
    }
    if (s === 'full') {
      T.shL = lerp(B.shL, C, 0.12);
      T.shR = lerp(B.shR, C, 0.12);
      T.waL = B.waL;
      T.waR = B.waR;
      const a = mid(g.shL, g.shR),
        b = mid(g.waL, g.waR),
        k = len(C, mid(B.waL, B.waR)) / size(a, b),
        w = mid(B.waL, B.waR),
        dy = Math.min((size(b, mid(g.hemL, g.hemR)) * k) / CH, B.anL[1] - w[1]),
        hw = (size(g.hemL, g.hemR) * k) / CW / 2;
      T.hemL = [w[0] - hw, w[1] + dy];
      T.hemR = [w[0] + hw, w[1] + dy];
    }
    return T;
  }
  const LAYER = (i) => {
    const s = E.slot(i);
    return (
      { shoes: 0, bag: 9, jewelry: 8, hat: 10, belt: 4, tie: 5, scarf: 8 }[s] ??
      (i.category === 'Knitwear'
        ? 4.5
        : s === 'top'
          ? 1
          : s === 'bottom'
            ? 2
            : s === 'full'
              ? 3
              : i.category === 'Outerwear'
                ? 7
                : 6)
    );
  };
  const can = (i) => ['top', 'layer', 'bottom', 'full', 'shoes', 'bag'].includes(E.slot(i)) && !!(i.photo || i.src);

  /* draw one person. me = {src, points} for a real photo; srcOf(item) gives a loadable url for a closet photo */
  let run = 0;
  async function draw(cv, items, me, srcOf) {
    const id = (cv._run = ++run),
      off = document.createElement('canvas');
    off.width = CW;
    off.height = CH;
    const cx = off.getContext('2d'),
      left = [],
      B = me.points;
    cx.drawImage(await img(me.src), 0, 0, CW, CH);
    for (const i of items.slice().sort((a, b) => LAYER(a) - LAYER(b))) {
      try {
        if (!can(i)) {
          left.push(i);
          continue;
        }
        const c = await cutout(i.id + (i.photo || ''), await srcOf(i));
        if (!c.ok) {
          left.push(i);
          continue;
        }
        const s = E.slot(i),
          b = c.box,
          ar = c.im.width / c.im.height;
        if (s === 'shoes' || s === 'bag') {
          const bw = (b[2] - b[0]) * c.im.width,
            bh = (b[3] - b[1]) * c.im.height,
            hip = len(B.hiL, B.hiR),
            w = s === 'shoes' ? Math.max(len(B.anL, B.anR) * 1.7, hip * 0.9) : hip * 0.95,
            h = (w * bh) / bw,
            m = s === 'shoes' ? mid(B.anL, B.anR) : B.wrR,
            y = m[1] * CH + (s === 'shoes' ? 26 - h : 12);
          cx.drawImage(
            c.im,
            b[0] * c.im.width,
            b[1] * c.im.height,
            bw,
            bh,
            m[0] * CW - w / 2,
            s === 'shoes' ? Math.min(y, CH - h - 4) : y,
            w,
            h,
          );
          continue;
        }
        const g = { ...guess(i, b), ...(i.points || {}) },
          T = targets(i, g, B, ar),
          ks = Object.keys(T).filter((k) => g[k]);
        warp(
          cx,
          c.im,
          ks.map((k) => g[k]),
          ks.map((k) => T[k]),
          [Math.max(0, b[0] - 0.01), Math.max(0, b[1] - 0.01), Math.min(1, b[2] + 0.01), Math.min(1, b[3] + 0.01)],
        );
      } catch {
        left.push(i);
      }
    }
    if (cv._run !== id) return left;
    cv.width = CW;
    cv.height = CH;
    cv.getContext('2d').drawImage(off, 0, 0);
    return left;
  }
  // Fit any photo to the 1:2 frame without stretching the person
  async function frame(file) {
    const u = URL.createObjectURL(file);
    try {
      const im = await load(u),
        W = im.naturalWidth,
        H = im.naturalHeight,
        c = document.createElement('canvas'),
        h = Math.min(1600, Math.max(H, W * 2)),
        k = h / Math.max(H, W * 2);
      c.height = h;
      c.width = h / 2;
      const x = c.getContext('2d');
      let sw = Math.min(W, H / 2),
        sx = (W - sw) / 2;
      x.fillStyle = '#d6d6d6';
      x.fillRect(0, 0, c.width, c.height);
      if (W * 2 <= H) {
        const w = (W * h) / H;
        x.filter = 'blur(24px)';
        x.drawImage(im, -40, -40, c.width + 80, h + 80);
        x.filter = 'none';
        x.drawImage(im, (c.width - w) / 2, 0, w, h);
      } else x.drawImage(im, sx, 0, sw, H, 0, 0, c.width, h);
      void k;
      return await new Promise((r) => c.toBlob(r, 'image/jpeg', 0.9));
    } finally {
      URL.revokeObjectURL(u);
    }
  }
  const PROMPT = `The image is a photo someone chose for trying clothes on, framed 1 wide by 2 tall. First judge whether it may be used, then mark the body.
"ok" is true only if: exactly one real person is the clear subject; they are plainly an adult (if there is any real chance they are under 18, ok is false, reason "age"); they are wearing ordinary clothes, not underwear, swimwear or nothing (reason "clothes"); head to ankles are visible, standing, roughly facing the camera (reason "pose"); it is not a celebrity or other well-known person (reason "public"); nobody or several people (reason "person").
If ok, give points as [x, y] in thousandths of the image width and height, from the top left. L means the LEFT SIDE OF THE IMAGE, R the right side. Judge where the body is under the clothing.
neck: base of the throat. shL shR: outer edge of each shoulder. elL elR: elbows. wrL wrR: wrists. waL waR: the body's outline at the natural waist. hiL hiR: outline at the widest part of the hips. crotch: top of the inseam. knL knR: center of each knee. anL anR: center of each ankle.
Reply with only JSON: {"ok":true,"reason":"","points":{"neck":[500,190],"shL":[..],"shR":[..],"elL":[..],"elR":[..],"wrL":[..],"wrR":[..],"waL":[..],"waR":[..],"hiL":[..],"hiR":[..],"crotch":[..],"knL":[..],"knR":[..],"anL":[..],"anR":[..]}}`;
  const REASON = {
    age: 'This only works with photos of adults.',
    clothes: 'Use a photo in everyday clothes.',
    pose: 'Use a standing, front-facing photo that shows you head to toe.',
    public: 'Use a photo of yourself, not a well-known person.',
    person: 'Use a photo with just one person in it.',
  };
  function points(raw, need) {
    const o = {};
    for (const k of need) {
      const p = raw?.[k];
      if (!Array.isArray(p) || !p.every((v) => Number.isFinite(+v))) return null;
      o[k] = [Math.min(1, Math.max(0, p[0] / 1000)), Math.min(1, Math.max(0, p[1] / 1000))];
    }
    return o;
  }
  const garmentPrompt = (
    i,
  ) => `The image is a photo of one garment: ${i.name} (${i.category}). Mark points on the garment itself as [x, y] in thousandths of the image width and height, from the top left. L means the left side of the image.
${{ top: 'neck: center of the neckline. shL shR: shoulder seams. elL elR: middle of each sleeve (leave out if sleeveless). wrL wrR: center of each cuff (leave out if sleeveless). hemL hemR: bottom corners of the body.', layer: 'neck: center of the neckline. shL shR: shoulder seams. elL elR: middle of each sleeve. wrL wrR: center of each cuff. hemL hemR: bottom corners of the body.', bottom: 'waL waR: ends of the waistband. crotch: top of the inseam (leave out for a skirt). hemL hemR: outer bottom corners.', full: 'shL shR: top of each shoulder or strap. waL waR: waist edges. hemL hemR: bottom corners.' }[E.slot(i)] || ''}
Reply with only JSON: {"points":{"name":[x,y]}}`;
  // photos of people stay in this browser only
  const idb = () =>
    new Promise((ok, no) => {
      const r = indexedDB.open('fitting', 1);
      r.onupgradeneeded = () => r.result.createObjectStore('me');
      r.onsuccess = () => ok(r.result);
      r.onerror = () => no(r.error);
    });
  const tx = async (m, f) => {
    const d = await idb();
    return new Promise((ok, no) => {
      const t = d.transaction('me', m),
        r = f(t.objectStore('me'));
      t.oncomplete = () => ok(r?.result);
      t.onerror = () => no(t.error);
    });
  };
  return {
    draw,
    frame,
    points,
    PROMPT,
    REASON,
    KEYS,
    LABEL,
    garmentPrompt,
    cutout,
    can,
    get: (w) => tx('readonly', (s) => s.get(w)),
    set: (w, v) => tx('readwrite', (s) => s.put(v, w)),
    del: (w) => tx('readwrite', (s) => s.delete(w)),
    CW,
    CH,
  };
})();
