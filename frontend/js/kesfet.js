// Keşfet – etkinlik haritası (UNI-26). Proje dokümanı 5.3.6: Leaflet.js + markercluster, UniGo tasarımına uygun özgün görünüm.
// Veri: apiGet('/events'). Konumu (enlem, boylam) girilmemiş etkinlikler haritada görünmez.
// Harita altlığı (CARTO) ve Leaflet internetten yüklenir; yüklenemezse sayfa kullanıcıya bilgi verir.

const RENKLER = { kayitli: '#0A1680', devam: '#F1B94C', yaklasan: '#FB2943' };
const IZMIR = { merkez: [38.41, 27.12], zoom: 11, sinir: [[38.22, 26.75], [38.62, 27.45]] };

const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const tarihYaz = iso => new Date(iso).toLocaleString('tr-TR', { day: 'numeric', month: 'long', hour: '2-digit', minute: '2-digit' });

// Etkinliğin işaretçi türü: öğrencinin kayıtlı olduğu > devam eden > yaklaşan (tamamlananlar haritada gösterilmez)
function isaretTuru(e, kayitliIdler) {
  if (kayitliIdler.includes(e.id)) return 'kayitli';
  if (e.durum === 'devam ediyor') return 'devam';
  return 'yaklasan';
}

// Tarih filtresi (bugün / bu hafta / bu ay)
function tarihUygunMu(e, secim, simdi = new Date()) {
  if (!secim) return true;
  const t = new Date(e.baslangic);
  const gunBasi = new Date(simdi.getFullYear(), simdi.getMonth(), simdi.getDate());
  const bitis = new Date(gunBasi);
  if (secim === 'bugun') bitis.setDate(bitis.getDate() + 1);
  else if (secim === 'hafta') bitis.setDate(bitis.getDate() + 7);
  else if (secim === 'ay') bitis.setMonth(bitis.getMonth() + 1);
  if (e.durum === 'devam ediyor') return true;          // şu an sürüyorsa her aralıkta görünür
  return t >= gunBasi && t < bitis;
}

function isaretSvg(renk) {
  return `<svg viewBox="-18 -46 36 50" width="36" height="50" aria-hidden="true">
    <path d="M0 0C-9 -12 -16 -18 -16 -28A16 16 0 0 1 16 -28C16 -18 9 -12 0 0Z" fill="${renk}" stroke="#fff" stroke-width="3" stroke-linejoin="round"/>
    <circle cy="-28" r="6.5" fill="#fff"/><path d="M0 -34L3 -25L0 -27L-3 -25Z" fill="${renk}"/></svg>`;
}

function popupHtml(e, kayitli) {
  const kisa = e.aciklama || `${e.topluluk} tarafından düzenleniyor.`;
  return `<div class="uk-popup"><span class="uk-etiket">${esc(e.kategori)}</span>
    <h3>${esc(e.baslik)}</h3>
    <p>${tarihYaz(e.baslangic)}</p><p>${esc(e.konum_adi)}</p>
    <p class="uk-kisa">${esc(kisa)}</p>
    <a class="uk-detay${kayitli ? ' uk-kayitli' : ''}" href="etkinlik-detay.html?id=${encodeURIComponent(e.id)}">${kayitli ? 'Kayıtlısın ✓' : 'Başvur / Detay'}</a></div>`;
}

(async function kesfetBaslat() {
  const hata = document.getElementById('kf-hata'), bos = document.getElementById('kf-bos');
  if (typeof L === 'undefined' || typeof L.markerClusterGroup !== 'function') { hata.hidden = false; return; }

  // Giriş durumu: öğrencinin kayıtlı olduğu etkinlikler farklı renkle işaretlenir
  const girisli = typeof girisYapildiMi === 'function' && girisYapildiMi();
  const kayitliIdler = girisli ? await takvimIdleri() : [];
  if (girisli) document.body.classList.add('kf-ogrenci');

  // Nav yüksekliği değişse de harita kalan alanı doldurur (flex); yeniden boyutlandırmada haritayı güncelle
  const harita = L.map('harita', { center: IZMIR.merkez, zoom: IZMIR.zoom, minZoom: 11, maxZoom: 18, maxBounds: IZMIR.sinir, maxBoundsViscosity: 1, zoomControl: false });
  L.control.zoom({ position: 'topright' }).addTo(harita);
  L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> katkıda bulunanlar',
    maxZoom: 19
  }).addTo(harita);

  const kume = L.markerClusterGroup({
    showCoverageOnHover: false, maxClusterRadius: 50,
    iconCreateFunction: c => { const n = c.getChildCount(), b = n < 10 ? 38 : 46;
      return L.divIcon({ html: `<div>${n}</div>`, className: 'uk-kume', iconSize: [b, b] }); }
  });
  harita.addLayer(kume);

  let tumu = [];
  try { tumu = (await apiGet('/events')).filter(e => e.durum !== 'tamamlandı' && e.enlem != null && e.boylam != null); }
  catch (err) { hata.textContent = 'Etkinlikler yüklenemedi. Sayfayı yenileyip tekrar dene.'; hata.hidden = false; return; }

  const katSecici = document.getElementById('kf-kategori'), tarihSecici = document.getElementById('kf-tarih');
  tarihSecici.value = '';
  [...new Set(tumu.map(e => e.kategori))].sort((a, b) => a.localeCompare(b, 'tr')).forEach(k => katSecici.add(new Option(k, k)));

  function ciz(ilk) {
    kume.clearLayers();
    const liste = tumu.filter(e => (!katSecici.value || e.kategori === katSecici.value) && tarihUygunMu(e, tarihSecici.value));
    liste.forEach(e => {
      const tur = isaretTuru(e, kayitliIdler);
      const ikon = L.divIcon({ className: 'uk-isaret', iconSize: [36, 50], iconAnchor: [18, 46], popupAnchor: [0, -42],
        html: (tur === 'devam' ? '<span class="uk-dalga"></span>' : '') + isaretSvg(RENKLER[tur]) });
      L.marker([e.enlem, e.boylam], { icon: ikon, title: e.baslik, alt: e.baslik }).bindPopup(popupHtml(e, tur === 'kayitli'), { closeButton: true, autoPanPadding: [20, 70] }).addTo(kume);
    });
    document.getElementById('kf-sayi').textContent = liste.length;
    bos.hidden = liste.length > 0;
    if (liste.length && (ilk || katSecici.value || tarihSecici.value))
      harita.fitBounds(L.latLngBounds(liste.map(e => [e.enlem, e.boylam])), { padding: [90, 90], maxZoom: 15 });
  }
  katSecici.addEventListener('change', () => ciz(false));
  tarihSecici.addEventListener('change', () => ciz(false));
  document.getElementById('kf-temizle').addEventListener('click', () => { katSecici.value = ''; tarihSecici.value = ''; ciz(false); harita.setView(IZMIR.merkez, IZMIR.zoom); });
  ciz(true);
  window.addEventListener('resize', () => harita.invalidateSize());
})();
