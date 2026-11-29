// Treperave zvijezde u pozadini stranica vježbi (isti ugođaj kao početna stranica).
(() => {
  const c = document.getElementById('kosmos'); if (!c) return;
  const x = c.getContext('2d'), reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const dim = c.hasAttribute('data-mirno') ? .45 : 1; // mirnije zvijezde na stranicama za čitanje
  let W, H, S = [];
  const size = () => {
    const d = Math.min(devicePixelRatio || 1, 2); W = c.width = innerWidth * d; H = c.height = innerHeight * d;
    S = Array.from({ length: Math.round(innerWidth * innerHeight / 2600) }, () => {
      const k = Math.random();
      return { x: Math.random() * W, y: Math.random() * H, r: (.4 + Math.random() * 1.3) * d, p: Math.random() * 100, s: .5 + Math.random() * 2,
        c: k < .15 ? '255,205,180' : k < .35 ? '180,205,255' : '255,255,255' };
    });
  };
  const draw = t => {
    x.clearRect(0, 0, W, H);
    for (const s of S) { const a = reduce ? .7 : .35 + .65 * (.5 + .5 * Math.sin(t / 1000 * s.s + s.p));
      x.fillStyle = `rgba(${s.c},${a * dim})`; x.beginPath(); x.arc(s.x, s.y, s.r, 0, 6.283); x.fill(); }
    if (!reduce) requestAnimationFrame(draw);
  };
  addEventListener('resize', size); size(); requestAnimationFrame(draw);
})();
