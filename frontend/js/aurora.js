/* Fare takipçisi: koyu, büyük ve yumuşak renk geçişleri; her katman farklı gecikmeyle akar */
(function () {
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var SEC = '.hero-inner, .card .cover, .kf-panel', st = new WeakMap();
  function durum(el) { var d = st.get(el); if (!d) { d = { t: [0, 0], p: [[0, 0], [0, 0], [0, 0]], raf: 0 }; st.set(el, d); } return d; }
  var HIZ = [0.07, 0.04, 0.022];   // mavi en hızlı, altın en geriden gelir
  var AD = ['', '2', '3'];
  function tick(el) {
    var d = durum(el), uzak = 0;
    for (var i = 0; i < 3; i++) {
      d.p[i][0] += (d.t[0] - d.p[i][0]) * HIZ[i]; d.p[i][1] += (d.t[1] - d.p[i][1]) * HIZ[i];
      el.style.setProperty('--mx' + AD[i], d.p[i][0] + 'px'); el.style.setProperty('--my' + AD[i], d.p[i][1] + 'px');
      uzak = Math.max(uzak, Math.abs(d.t[0] - d.p[i][0]) + Math.abs(d.t[1] - d.p[i][1]));
    }
    d.raf = uzak > 1 ? requestAnimationFrame(function () { tick(el); }) : 0;
  }
  document.addEventListener('pointermove', function (e) {
    var el = e.target.closest && e.target.closest(SEC); if (!el) return;
    var r = el.getBoundingClientRect(), d = durum(el);
    d.t = [e.clientX - r.left, e.clientY - r.top];
    if (el.style.getPropertyValue('--glow') !== '1') { for (var i = 0; i < 3; i++) d.p[i] = d.t.slice(); el.style.setProperty('--glow', '1'); }
    if (!d.raf) d.raf = requestAnimationFrame(function () { tick(el); });
  });
  document.addEventListener('pointerout', function (e) {
    var el = e.target.closest && e.target.closest(SEC); if (!el || (e.relatedTarget && el.contains(e.relatedTarget))) return;
    el.style.setProperty('--glow', '0');
  });
})();
