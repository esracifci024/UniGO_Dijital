// Ortak üst menü (tek kaynak) – doküman 5.1.1 (ziyaretçi) ve 5.3.1 (öğrenci)
// Kullanım (her sayfada): <header id="nav"></header> + <script src=".../js/layout.js"></script> + renderNav('etkinlikler')
// Giriş durumuna göre menü kendiliğinden değişir; yollar sayfanın konumundan (kök / pages) bulunur.

// Giriş yapan kullanıcı: giris.html'nin kaydettiği { token, kullanici }. Yoksa ya da süresi dolduysa null.
function oturum() {
  try {
    const o = JSON.parse(localStorage.getItem('unigo_oturum'));
    const icerik = JSON.parse(atob(o.token.split('.')[1].replace(/-/g, '+').replace(/_/g, '/')));
    return icerik.exp * 1000 > Date.now() ? o : null;
  } catch (e) { return null; }
}
function oturumuKapat() {
  localStorage.removeItem('unigo_oturum');
  localStorage.removeItem('unigo_giris');
}

// Backend olmadan deneme: adrese ?giris=1 eklemek örnek veriyi (api.js) ve öğrenci görünümünü açar, ?giris=0 kapatır.
function denemeGirisi() {
  if (typeof USE_MOCK === 'undefined' || !USE_MOCK) return false;
  try {
    const q = new URLSearchParams(location.search).get('giris');
    if (q === '1') localStorage.setItem('unigo_giris', '1');
    if (q === '0') localStorage.removeItem('unigo_giris');
    return localStorage.getItem('unigo_giris') === '1';
  } catch (e) { return false; }
}

// Öğrenci olarak giriş yapıldı mı? Öğrenci sayfaları (ana sayfa, takvim, profil, bildirimler) buna bakar.
function girisYapildiMi() {
  const o = oturum();
  return o ? o.kullanici.rol === 'ogrenci' : denemeGirisi();
}

function renderNav(active) {
  const o = oturum();
  const girisli = girisYapildiMi();
  const sayfadaMi = location.pathname.includes('/pages/');
  const kok = sayfadaMi ? '../' : '';
  const sayfalar = sayfadaMi ? '' : 'pages/';
    const items = girisli
    ? [['ana', 'Ana Sayfa', sayfalar + 'ogrenci-ana.html'], ['etkinlikler', 'Etkinlikler'], ['topluluklar', 'Topluluklar'],
       ['takvim', 'Takvim'], ['kesfet', 'Keşfet'], ['rehber', 'Rehber']]
    : o && (o.kullanici.rol === 'topluluk' || o.kullanici.rol === 'sks')
    ? [o.kullanici.rol === 'sks' ? ['sks-paneli', 'SKS Paneli'] : ['topluluk-paneli', 'Topluluk Paneli'], ['etkinlikler', 'Etkinlikler'], ['topluluklar', 'Topluluklar'],
       ['kesfet', 'Keşfet'], ['rehber', 'Rehber']]
    : [['ana', 'Ana Sayfa', kok + 'index.html'], ['hakkimizda', 'Hakkımızda'], ['etkinlikler', 'Etkinlikler'],
       ['topluluklar', 'Topluluklar'], ['kesfet', 'Keşfet'], ['rehber', 'Rehber']];
  const links = items.map(([key, ad, href]) =>
    `<li><a class="link ${key === active ? 'active' : ''}" href="${href || sayfalar + key + '.html'}">${ad}</a></li>`).join('');

  const zil = '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M18 8a6 6 0 0 0-12 0c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.7 21a2 2 0 0 1-3.4 0"/></svg>';
  const kisi = '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="8" r="4"/><path d="M4 21c0-4.4 3.6-7 8-7s8 2.6 8 7"/></svg>';

  let avatarFoto = ''; try { avatarFoto = (JSON.parse(localStorage.getItem('unigo_profil')) || {}).avatar || ''; } catch (_) {}
  const kisiIc = avatarFoto ? `<img src="${avatarFoto}" alt="" style="width:100%;height:100%;border-radius:50%;object-fit:cover;display:block">` : kisi;
  const cikis = '<button class="cikis" type="button" id="nav-cikis">Çıkış</button>';
  const dilDugmesi = '<button class="lang" type="button" aria-label="Dil seçimi (şimdilik yalnızca Türkçe)"><span class="on">TR</span> / <span>EN</span></button>';
  const sag = girisli
    ? `<a class="icon-btn ${active === 'bildirimler' ? 'active' : ''}" href="${sayfalar}bildirimler.html" aria-label="Bildirimler" title="Bildirimler">${zil}</a>` +
      `<a class="icon-btn avatar ${active === 'profil' ? 'active' : ''}" href="${sayfalar}profil.html" aria-label="Profil" title="Profil">${kisiIc}</a>` + cikis
    : o ? `<span class="hesap-ad"></span>` + dilDugmesi + cikis   // soldan sağa: birim adı, TR/EN, Çıkış
    : `<a class="btn accent" href="${sayfalar}giris.html">Giriş Yap / Kayıt Ol</a>` + dilDugmesi;

  // Logo ve sekme simgeleri (assets/logo/ klasöründen)
  const logoYolu = kok + 'assets/logo/';
  // Açılış animasyonu oturumda bir kez oynar; sonraki sayfalarda sabit logo gelir (?logo=1 ile yeniden oynatılır).
  let animasyonlu = true;
  try {
    if (new URLSearchParams(location.search).get('logo') === '1') sessionStorage.removeItem('unigo_logo');
    if (sessionStorage.getItem('unigo_logo')) animasyonlu = false; else sessionStorage.setItem('unigo_logo', '1');
  } catch (e) {}
  const logoDosya = animasyonlu ? 'logo-light.svg?v=9' : 'logo-light-static.svg?v=9';
  if (!document.querySelector('link[rel="icon"]')) {
    [['icon', 'image/svg+xml', 'favicon-32.svg', null], ['icon', 'image/svg+xml', 'favicon-16.svg', '16x16'],
     ['apple-touch-icon', null, 'apple-touch-icon.png', '180x180']].forEach(([rel, type, dosya, sizes]) => {
      const l = document.createElement('link');
      l.rel = rel; l.href = logoYolu + dosya;
      if (type) l.type = type;
      if (sizes) l.sizes = sizes;
      document.head.appendChild(l);
    });
  }

  if (!document.getElementById('nav-stil')) {
    const st = document.createElement('style');
    st.id = 'nav-stil';
    st.textContent = `
.nav .nav-right { display: flex; align-items: center; gap: .75rem; margin-left: auto; }
.nav .lang, .nav .cikis { background: none; border: 1px solid var(--blue); color: var(--white); font: inherit; border-radius: 8px; padding: .3rem .6rem; cursor: pointer; }
.nav .lang span { opacity: .6; }
.nav .hesap-ad { max-width: 14rem; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; font-size: .9rem; font-weight: 600; color: var(--cream); border: 1.5px solid var(--gold); background: rgba(241, 185, 76, .12); border-radius: 999px; padding: .3rem .9rem; }
.nav .lang span.on { opacity: 1; font-weight: 600; }
.nav .btn.accent { padding: .4rem .9rem; text-decoration: none; background: var(--gold); color: var(--navy); font-weight: 600; }
.nav .icon-btn { width: 40px; height: 40px; border-radius: 50%; display: inline-flex; align-items: center; justify-content: center; color: var(--white); border: 1px solid var(--blue); text-decoration: none; }
.nav .icon-btn:hover, .nav .icon-btn.active { border-color: var(--gold); color: var(--gold); }
.nav .icon-btn.avatar { background: var(--gold); border-color: var(--gold); color: var(--navy); overflow: hidden; }
.nav-visitor ul { flex: 0 1 auto; }
.nav .logo { display: inline-flex; align-items: center; line-height: 0; }
:root { --gutter: clamp(1.25rem, 3vw, 3.5rem); }
.nav { padding-left: var(--gutter) !important; padding-right: var(--gutter) !important; }
.page { max-width: none !important; padding-left: var(--gutter) !important; padding-right: var(--gutter) !important; }
.nav .logo img { display: block; height: 64px; width: auto; margin: -7px -7px; }
@media (min-width: 721px) { .nav .logo img { height: 84px; margin: -10px -10px; } }
@media (min-width: 721px) { .nav .nav-toggle { display: none; } }
@media (max-width: 720px) {
  .nav .hesap-ad { max-width: 6.5rem; font-size: .74rem; padding: .25rem .55rem; }   /* dar ekranda kısa tutulur */
  .nav .nav-right { margin-left: 0; width: 100%; justify-content: space-between; }
  .nav-visitor .nav-toggle { margin-left: auto; }
}`;
    document.head.appendChild(st);
  }

  document.getElementById('nav').innerHTML =
    `<nav class="nav nav-visitor" aria-label="Ana menü">` +
    `<a class="logo" href="${kok}index.html" aria-label="UniGo ana sayfa"><img src="${logoYolu}${logoDosya}" alt="UniGo"></a>` +
    `<button class="nav-toggle" type="button" aria-expanded="false" aria-controls="nav-links">Menü</button>` +
    `<ul id="nav-links">${links}</ul>` +
    `<div class="nav-right">${sag}</div></nav>`;

  const hesapAd = document.querySelector('.nav .hesap-ad');
  if (hesapAd) hesapAd.textContent = o.kullanici.ad;
  const cikisBtn = document.getElementById('nav-cikis');
  if (cikisBtn) cikisBtn.addEventListener('click', () => { oturumuKapat(); location.href = kok + 'index.html'; });

  // Ortak akan renkli görünüm (etkinlik kapakları vb.): sayfa kendi eklemediyse ekle
  if (!document.querySelector('link[href*="aurora.css"]')) {
    const l = document.createElement('link'); l.rel = 'stylesheet'; l.href = kok + 'css/aurora.css'; document.head.appendChild(l);
  }
  if (!document.querySelector('script[src*="aurora.js"]')) {
    const j = document.createElement('script'); j.src = kok + 'js/aurora.js'; document.body.appendChild(j);
  }

  const btn = document.querySelector('.nav-toggle');
  const list = document.getElementById('nav-links');
  btn.addEventListener('click', () => {
    const open = list.classList.toggle('open');
    btn.setAttribute('aria-expanded', String(open));
  });
}

// Eski ad uyumluluğu (index.html bu adla çağırıyordu)
function renderVisitorNav(active) { renderNav(active); }
// TR/EN dil desteği: js/i18n.js dosyasını yükler
(function () {
  var yol = (document.currentScript && document.currentScript.src) ? document.currentScript.src.replace(/layout\.js.*$/, 'i18n.js') : (location.pathname.indexOf('/pages/') > -1 ? '../' : '') + 'js/i18n.js';
  if (document.readyState === 'loading') document.write('<script src="' + yol + '"><\/script>');
  else { var s = document.createElement('script'); s.src = yol; document.head.appendChild(s); }
})();
// Alt bilgi şeridi: her sayfanın en altına eklenir (Keşfet haritası hariç). Sayfada zaten .footer varsa onu kullanır.
(function () {
  if (/kesfet\.html$/.test(location.pathname)) return;
  var kok = (document.currentScript && document.currentScript.src) ? document.currentScript.src.replace(/js\/layout\.js.*$/, '') : (location.pathname.indexOf('/pages/') > -1 ? '../' : '');
  function kur() {
    var f = document.querySelector('footer.footer');
    if (!f) {
      f = document.createElement('footer');
      f.className = 'footer';
      f.innerHTML = '<img class="footer-logo" src="' + kok + 'assets/logo/footer-logo.svg" alt="UniGo"><span>© 2026 UniGo Dijital · Kampüsteki tüm etkinlikler tek yerde</span>';
      document.body.appendChild(f);
    }
    // İçerik kısaysa şerit ekranın en altında dursun
    function doldur() {
      f.style.marginTop = '';
      var bosluk = window.innerHeight - (f.getBoundingClientRect().bottom + window.pageYOffset);
      if (bosluk > 0) f.style.marginTop = 'calc(4rem + ' + bosluk + 'px)';
    }
    doldur();
    window.addEventListener('resize', doldur);
    window.addEventListener('load', doldur);
    if (window.ResizeObserver) new ResizeObserver(doldur).observe(document.body);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', kur); else kur();
})();