// UniGo – mobil destek: (1) telefonda açılış ekranı (logo belirir, sonra uygulama başlar), (2) mobil menü düzeni (css/mobil.css).
// - Yalnızca dar ekranda (<= 720px) ve oturum başına bir kez gösterilir.
// - Dokununca hemen geçilir. Hareket azaltma açıksa hiç gösterilmez.
// - Masaüstünde denemek için adrese ?acilis=1 ekleyin (her açışta gösterir).
(function () {
  if (window.__unigoMobil) return;
  window.__unigoMobil = true;

  var betik = document.currentScript && document.currentScript.src;
  var kok = betik ? betik.replace(/js\/mobil\.js.*$/, '') : (location.pathname.indexOf('/pages/') > -1 ? '../' : '');
  // Mobil düzen stilleri (yalnızca dar ekranda etkili)
  var css = document.createElement('link'); css.rel = 'stylesheet'; css.href = kok + 'css/mobil.css?v=1'; document.head.appendChild(css);

  var zorla = /[?&]acilis=1/.test(location.search);
  var mobil = window.matchMedia && window.matchMedia('(max-width: 720px)').matches;
  if (!mobil && !zorla) return;
  if (!zorla) {
    try { if (sessionStorage.getItem('unigo_acilis')) return; sessionStorage.setItem('unigo_acilis', '1'); } catch (e) {}
    if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  }
  // Üst menüdeki logo animasyonu tekrar oynamasın (açılış ekranı oynattı)
  try { sessionStorage.setItem('unigo_logo', '1'); } catch (e) {}

  var logo = kok + 'assets/logo/logo-light.svg?v=9';

  var st = document.createElement('style');
  st.textContent =
    '#unigo-acilis{position:fixed;inset:0;z-index:2147483000;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1.25rem;' +
    'background:radial-gradient(120% 80% at 20% 15%,#2a47b5 0%,rgba(42,71,181,0) 55%),radial-gradient(100% 70% at 85% 90%,rgba(241,185,76,.28) 0%,rgba(241,185,76,0) 60%),#0A1680;' +
    'opacity:1;transition:opacity .55s ease;touch-action:manipulation}' +
    '#unigo-acilis.kapan{opacity:0;pointer-events:none}' +
    '#unigo-acilis img{width:min(78vw,340px);height:auto;display:block}' +
    '#unigo-acilis p{margin:0;padding:0 2rem;text-align:center;color:#FBEDB0;font:600 1rem/1.4 Poppins,Inter,system-ui,sans-serif;letter-spacing:.01em;opacity:0;animation:unigo-ac-yaz .7s ease .9s forwards}' +
    '#unigo-acilis .cubuk{width:min(46vw,180px);height:3px;border-radius:3px;background:rgba(147,178,248,.3);overflow:hidden}' +
    '#unigo-acilis .cubuk i{display:block;height:100%;width:100%;background:#F1B94C;border-radius:3px;transform:translateX(-100%);animation:unigo-ac-dol 2s ease-out .2s forwards}' +
    '@keyframes unigo-ac-yaz{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}' +
    '@keyframes unigo-ac-dol{to{transform:translateX(0)}}' +
    'html.unigo-acilis-acik,html.unigo-acilis-acik body{overflow:hidden!important}';
  document.head.appendChild(st);

  var kutu = document.createElement('div');
  kutu.id = 'unigo-acilis';
  kutu.setAttribute('role', 'presentation');
  kutu.innerHTML = '<img src="' + logo + '" alt="UniGo">' +
    '<p>Kampüste ne olup bittiğini kaçırma.</p><div class="cubuk" aria-hidden="true"><i></i></div>';
  document.documentElement.classList.add('unigo-acilis-acik');
  (document.body || document.documentElement).appendChild(kutu);

  var bitti = false;
  function kapat() {
    if (bitti) return; bitti = true;
    kutu.classList.add('kapan');
    setTimeout(function () {
      if (kutu.parentNode) kutu.parentNode.removeChild(kutu);
      document.documentElement.classList.remove('unigo-acilis-acik');
    }, 600);
  }
  kutu.addEventListener('click', kapat);
  setTimeout(kapat, 2400);
})();
