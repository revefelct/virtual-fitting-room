/* The opening film: one continuous studio camera move, rendered as 28 frames and scrubbed by scroll.
   Scroll position p runs 0 to 3. Frames load coarse to fine, and a sharp still settles in wherever the scroll rests. */
{
  const $ = i => document.getElementById(i), sec = $('v-intro'), main = $('main'), film = $('film'), still = $('still'), cx = film.getContext('2d'), N = 28, SEG = 9;
  const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), calm = matchMedia('(prefers-reduced-motion:reduce)'), sets = {}, LEVEL = [4, 4, 3, 3];
  const caps = [...sec.querySelectorAll('.cap4')], words = ['Lounge', 'Casual', 'Smart', 'Cocktail', 'Black tie'];
  $('level').innerHTML = words.map((w, i) => `<span style="bottom:${i * 25}%;transform:translateY(50%)">${w}</span>`).join('') + '<i></i>';
  let W = 1, H = 1, raf = 0, wide = null, rest = -1, timer;
  function use(w) {
    if (wide === w) return; wide = w; rest = -1; still.style.opacity = 0; $('stage').style.backgroundImage = `url(${w ? 'k1' : 'k0'}-0.webp)`; if (sets[w]) return; const im = sets[w] = Array(N), order = [...new Set([9, 3, 1].flatMap(s => Array.from({ length: N }, (_, i) => i).filter(i => i % s === 0)))]; let k = 0;
    const next = () => { if (k >= order.length) return; const i = order[k++], g = new Image(); g.onload = () => { im[i] = g; ask(); next(); }; g.onerror = next; g.src = `f${w ? 1 : 0}-${i}.webp`; }; next(); next(); next();
  }
  const near = (im, f, dir) => { for (let i = f; i >= 0 && i < N; i += dir) if (im[i]) return i; return -1; };
  function paint(g, a) { const s = Math.max(film.width / g.naturalWidth, film.height / g.naturalHeight), w = g.naturalWidth * s, h = g.naturalHeight * s; cx.globalAlpha = a; cx.drawImage(g, (film.width - w) / 2, 0, w, h); }
  function draw() {
    raf = 0; if (!sec.classList.contains('on') || H < 50) return; const raw = clamp(main.scrollTop / H, 0, 3), p = calm.matches ? Math.round(raw) : raw, f = p * SEG, im = sets[wide];
    const a = near(im, Math.floor(f), -1), b = near(im, Math.ceil(f), 1); if (a >= 0) paint(im[a], 1); if (b >= 0 && b !== a) paint(im[b], a < 0 ? 1 : clamp((f - a) / (b - a)));
    const r = Math.round(p); if (Math.abs(p - r) > .012) { still.style.opacity = 0; rest = -1; clearTimeout(timer); } else if (rest !== r) { rest = r; clearTimeout(timer); timer = setTimeout(() => { const u = `k${wide ? 1 : 0}-${r}.webp`; still.onload = () => { if (rest === r) still.style.opacity = 1; }; if (still.getAttribute('src') === u && still.complete) still.style.opacity = 1; else still.src = u; }, 90); }
    caps.forEach((c, i) => { const d = p - i, o = clamp(1.4 - Math.abs(d) * 3.2); c.style.opacity = o; c.style.transform = `translate3d(0,${-d * 46}px,0)`; c.style.visibility = o > .02 ? 'visible' : 'hidden'; });
    $('label').style.opacity = clamp(1.4 - Math.abs(p - 1) * 4); const n = Math.min(2, Math.floor(p)), t = p - n, lv = LEVEL[n] + (LEVEL[n + 1] - LEVEL[n]) * t * t * (3 - 2 * t); $('level').querySelector('i').style.bottom = `calc(${lv * 25}% - 4.5px)`; $('level').querySelectorAll('span').forEach((s, i) => s.style.opacity = clamp(1 - Math.abs(i - lv) * .6, .5)); $('level').style.opacity = clamp((p - 1.35) * 3);
  }
  const ask = () => raf ||= requestAnimationFrame(draw);
  function size() { if (!sec.classList.contains('on')) return; W = main.clientWidth; H = main.clientHeight; sec.style.setProperty('--h', H + 'px'); const d = Math.min(2, devicePixelRatio || 1); film.width = W * d; film.height = H * d; use(W / H > 1.05); ask(); }
  const introSize = new ResizeObserver(size); introSize.observe(main); main.addEventListener('scroll', ask, { passive: true }); calm.addEventListener?.('change', ask);
  window.introShow = size;
}
