// API katmanı. Sayfalar gerçek backend'i kullanır.
// Backend olmadan denemek için adrese ?ornek=1 (ziyaretçi) ya da ?giris=1 (öğrenci) ekleyin: örnek veri gösterilir.
// Seçim tarayıcıda kalır; sağ alttaki "Örnek veri" düğmesi, ?ornek=0, ?giris=0 ya da gerçek giriş kapatır.
// GitHub Pages demosunda backend yok: örnek veri her zaman açıktır.
const DEMO_SITESI = /\.github\.io$/i.test(location.hostname);
const USE_MOCK = (() => {
  try {
    if (DEMO_SITESI) return true;
    const q = new URLSearchParams(location.search);
    if (q.get('ornek') === '1' || q.get('giris') === '1') localStorage.setItem('unigo_ornek', '1');
    if (q.get('ornek') === '0' || q.get('giris') === '0') localStorage.removeItem('unigo_ornek');
    return localStorage.getItem('unigo_ornek') === '1';
  } catch (e) { return false; }
})();
const API_BASE = 'http://127.0.0.1:8000/api/v1';

// Örnek veri (alan adları proje dokümanındaki events tablosuna göre). Koordinatlar yaklaşık örnektir.
const MOCK_EVENTS = [
  { id: 1, baslik: 'Yapay Zeka ve Kariyer Zirvesi', kategori: 'Konferans', baslangic: '2026-12-10T14:00', konum_adi: 'Tınaztepe Kampüsü, Kültür Merkezi', enlem: 38.3695, boylam: 27.2030, durum: 'yaklaşan', topluluk: 'Yönetim Bilişim Sistemleri Topluluğu (YBST)' },
  { id: 2, baslik: 'Kış Konseri', kategori: 'Konser', baslangic: '2026-12-12T19:00', konum_adi: 'Tınaztepe Kampüsü, Açık Hava Sahnesi', enlem: 38.3669, boylam: 27.2058, durum: 'yaklaşan', topluluk: 'Müzik Topluluğu' },
  { id: 3, baslik: 'Siber Güvenlik Atölyesi', kategori: 'Atölye', baslangic: '2026-12-07T10:00', konum_adi: 'Dokuzçeşmeler Kampüsü, Laboratuvar 2', enlem: 38.3853, boylam: 27.1812, durum: 'devam ediyor', topluluk: 'Siber Güvenlik Topluluğu' },
  { id: 4, baslik: 'Girişimcilik Semineri', kategori: 'Seminer', baslangic: '2026-12-15T13:30', konum_adi: 'Dokuzçeşmeler Kampüsü, Konferans Salonu', enlem: 38.3850, boylam: 27.1815, durum: 'yaklaşan', topluluk: 'Girişimcilik Topluluğu' },
  { id: 5, baslik: 'Fotoğraf Yürüyüşü', kategori: 'Etkinlik', baslangic: '2026-12-01T11:00', konum_adi: 'Alsancak', enlem: 38.434, boylam: 27.142, durum: 'tamamlandı', topluluk: 'Fotoğrafçılık Kulübü' },
  { id: 6, baslik: 'Tiyatro Gecesi', kategori: 'Etkinlik', baslangic: '2026-12-18T20:00', konum_adi: 'Tınaztepe Kampüsü, Tiyatro Salonu', enlem: 38.3706, boylam: 27.2011, durum: 'yaklaşan', topluluk: 'Tiyatro Topluluğu' },
  { id: 7, baslik: 'Kariyer Günleri', kategori: 'Konferans', baslangic: '2026-12-11T10:00', konum_adi: 'Kültürpark, Fuar Alanı', enlem: 38.4326, boylam: 27.1456, durum: 'yaklaşan', topluluk: 'Yönetim Bilişim Sistemleri Topluluğu (YBST)' },
  { id: 8, baslik: 'Sahil Koşusu', kategori: 'Etkinlik', baslangic: '2026-12-13T09:00', konum_adi: 'Karşıyaka Sahili', enlem: 38.4589, boylam: 27.1167, durum: 'yaklaşan', topluluk: 'Spor Topluluğu' },
  { id: 9, baslik: 'Kitap Takas Günü', kategori: 'Etkinlik', baslangic: '2026-12-16T12:00', konum_adi: 'Konak, Kemeraltı', enlem: 38.4189, boylam: 27.1287, durum: 'yaklaşan', topluluk: 'Kitap Kulübü' }
];

async function apiGet(path, params = {}) {
  if (USE_MOCK) return mockGet(path, params);
  const qs = new URLSearchParams(Object.entries(params).filter(([, v]) => v)).toString();
  const res = await fetch(API_BASE + path + (qs ? '?' + qs : ''));
  if (!res.ok) throw Object.assign(new Error('İstek başarısız: ' + res.status), { durum: res.status });
  return res.json();
}

function mockGet(path, params) {
  if (path === '/events') {
    let list = MOCK_EVENTS.slice();
    if (params.kategori) list = list.filter(e => e.kategori === params.kategori);
    if (params.durum) list = list.filter(e => e.durum === params.durum);
    if (params.tarih) list = list.filter(e => e.baslangic.slice(0, 10) >= params.tarih);
    return Promise.resolve(list);
  }
  const etkinlik = path.match(/^\/events\/(\d+)$/);
  if (etkinlik) {
    const e = MOCK_EVENTS.find(x => x.id === Number(etkinlik[1]));
    return e ? Promise.resolve(e) : Promise.reject(Object.assign(new Error('Etkinlik bulunamadı.'), { durum: 404 }));
  }
  return Promise.reject(new Error('Mock yok: ' + path));
}

// Örnek veri açıkken görünen düğme: gerçek veriyle karışmasın, tek tıkla kapatılsın.
if (USE_MOCK && !DEMO_SITESI) document.addEventListener('DOMContentLoaded', () => {
  const b = document.createElement('button');
  b.type = 'button';
  b.textContent = 'Örnek veri · Kapat';
  b.style.cssText = 'position:fixed;right:12px;bottom:12px;z-index:1200;font:600 13px Inter,sans-serif;padding:.45rem .8rem;border:0;border-radius:999px;background:var(--gold);color:var(--navy);cursor:pointer;box-shadow:0 4px 14px rgba(10,22,128,.25)';
  b.addEventListener('click', () => {
    ['unigo_ornek', 'unigo_giris'].forEach(a => localStorage.removeItem(a));
    const u = new URL(location.href);
    ['ornek', 'giris'].forEach(a => u.searchParams.delete(a));
    location.replace(u.href);
  });
  document.body.appendChild(b);
});
