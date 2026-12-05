// つあろぐ読み物 写真カルーセル（案1 両端の丸い矢印・2026-12-06 本番化）。元: mina-tsuarogu-carousel-01/car.js
// 共通エンジン: .car > .trk > figure を横スクロール。[data-go=±1] で1枚送り、[data-to=i] で i 枚目へ。
// .car に data-start / data-end を付け、.cnt .dots .thumbs .bar があれば更新する。
document.querySelectorAll('.car').forEach(car => {
  const trk = car.querySelector('.trk'), it = [...trk.children], n = it.length;
  const L = i => it[i].offsetLeft - it[0].offsetLeft;
  const idx = () => { if (trk.scrollLeft + trk.clientWidth >= trk.scrollWidth - 2) return n - 1;
    let k = 0; it.forEach((e, i) => { if (L(i) <= trk.scrollLeft + 4) k = i; }); return k; };
  const to = i => { i = Math.max(0, Math.min(n - 1, i));
    trk.scrollTo({ left: car.dataset.center ? L(i) - (trk.clientWidth - it[i].offsetWidth) / 2 : L(i), behavior: 'smooth' }); };
  const fill = (sel, f) => { const b = car.querySelector(sel); if (b) it.forEach((e, i) => b.insertAdjacentHTML('beforeend', f(e, i))); };
  fill('.dots', (e, i) => `<button data-to="${i}" aria-label="${i + 1}枚目"></button>`);
  fill('.thumbs', (e, i) => `<button data-to="${i}" aria-label="${i + 1}枚目"><img src="${e.querySelector('img').src}" alt=""></button>`);
  car.addEventListener('click', e => { const b = e.target.closest('[data-go],[data-to]'); if (!b) return;
    if (b.dataset.to != null) to(+b.dataset.to);
    else if (car.dataset.center) to(idx() + +b.dataset.go);
    else { const k = idx(); to(+b.dataset.go > 0 ? (L(k) < trk.scrollLeft - 4 ? k : k + 1) : (L(k) < trk.scrollLeft - 4 ? k : k - 1)); } });
  trk.tabIndex = 0;
  trk.addEventListener('keydown', e => { if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { e.preventDefault(); car.querySelector(`[data-go="${e.key === 'ArrowRight' ? 1 : -1}"]`)?.click(); } });
  const up = () => { const k = car.dataset.center ? Math.round(trk.scrollLeft / Math.max(1, trk.scrollWidth - trk.clientWidth) * (n - 1)) : idx();
    car.dataset.start = trk.scrollLeft < 4; car.dataset.end = trk.scrollLeft + trk.clientWidth >= trk.scrollWidth - 4;
    car.style.setProperty('--p', trk.scrollLeft / Math.max(1, trk.scrollWidth - trk.clientWidth));
    car.style.setProperty('--v', Math.min(1, trk.clientWidth / trk.scrollWidth));
    const c = car.querySelector('.cnt'); if (c) c.innerHTML = `<b>${String(k + 1).padStart(2, '0')}</b> / ${String(n).padStart(2, '0')}`;
    const r = car.querySelector('.rest'); if (r) { let v = 0; it.forEach(e => { if (e.offsetLeft - it[0].offsetLeft + e.offsetWidth > trk.scrollLeft + trk.clientWidth + 8) v++; }); r.textContent = v ? `あと${v}枚` : ''; }
    car.querySelectorAll('[data-to]').forEach(b => b.toggleAttribute('aria-current', +b.dataset.to === k));
    const t = car.querySelector('.thumbs [aria-current]'); if (t && t.parentNode.scrollWidth > t.parentNode.clientWidth) t.parentNode.scrollTo({ left: t.offsetLeft - t.parentNode.clientWidth / 2 + t.offsetWidth / 2, behavior: 'smooth' }); };
  trk.addEventListener('scroll', () => requestAnimationFrame(up), { passive: true });
  addEventListener('resize', up); addEventListener('load', up); up();
});
