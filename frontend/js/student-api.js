// Öğrenci ana sayfası veri katmanı (UNI-25). Etkinlikler ve öğrenci bilgileri backend'den gelir.
// Üyelik, bekleyen başvuru, etkinlik kaydı ve topluluk duyurusu backend'de henüz yok: örnek veri kapalıyken boş döner.
// Uç noktalar eklenince (proje dokümanı 8.4: GET /students/me, /events/recommended, /students/me/calendar) buraya bağlanır.
// Bu dosya api.js'ten sonra yüklenmelidir (MOCK_EVENTS ve USE_MOCK oradan gelir).

const MOCK_OGRENCI = {
  ad: 'Örnek Öğrenci',
  bolum: 'Yönetim Bilişim Sistemleri',
  sinif: 3,
  ilgi: ['Yapay Zeka', 'Girişimcilik', 'Siber Güvenlik', 'Müzik', 'Tiyatro'],
  uyelikler: ['Yönetim Bilişim Sistemleri Topluluğu (YBST)', 'Girişimcilik Topluluğu'],
  bekleyen: ['Siber Güvenlik Topluluğu'],
  kayitli: [1]
};

if (!USE_MOCK) {
  Object.assign(MOCK_OGRENCI, { ilgi: [], uyelikler: [], bekleyen: [], kayitli: [] });
  try { ['unigo_basvurular', 'unigo_iptaller'].forEach(a => localStorage.removeItem(a)); } catch (_) {}   // örnek veriden kalan kayıtlar
}

// Giriş yapan öğrencinin adı, bölümü ve sınıfı (giris.html'nin kaydettiği oturumdan)
try {
  const k = JSON.parse(localStorage.getItem('unigo_oturum')).kullanici;
  if (k.rol === 'ogrenci') Object.assign(MOCK_OGRENCI, { ad: k.ad, bolum: k.bolum || 'Bölüm seçilmedi', sinif: k.sinif ?? '', ...(USE_MOCK ? {} : { ilgi: k.ilgi_alanlari || [] }) });
} catch (_) {}

// Öğrencinin profilde kaydettiği bölüm, sınıf ve ilgi alanları (backend gelene kadar tarayıcıda tutulur)
try { Object.assign(MOCK_OGRENCI, JSON.parse(localStorage.getItem('unigo_profil')) || {}); } catch (_) {}

// Etkinlik kayıtları: örnek veri + öğrencinin sonradan yaptığı başvurular - iptaller. Her sayfa MOCK_OGRENCI.kayitli'yı güncel görür.
const MOCK_KAYITLI_ILK = MOCK_OGRENCI.kayitli.slice();
function kayitOku(anahtar) { try { return JSON.parse(localStorage.getItem(anahtar)) || []; } catch (_) { return []; } }
function kayitHesapla() {
  const iptal = kayitOku('unigo_iptaller');
  MOCK_OGRENCI.kayitli = [...new Set(MOCK_KAYITLI_ILK.concat(kayitOku('unigo_basvurular')))].filter(id => !iptal.includes(id));
}
function kayitDegistir(id, kayitOl) {   // backend hazır olunca POST/DELETE /events/{id}/register
  let ekle = kayitOku('unigo_basvurular').filter(x => x !== id), iptal = kayitOku('unigo_iptaller').filter(x => x !== id);
  if (kayitOl) { if (!MOCK_KAYITLI_ILK.includes(id)) ekle.push(id); } else if (MOCK_KAYITLI_ILK.includes(id)) iptal.push(id);
  try { localStorage.setItem('unigo_basvurular', JSON.stringify(ekle)); localStorage.setItem('unigo_iptaller', JSON.stringify(iptal)); } catch (_) {}
  kayitHesapla();
}
kayitHesapla();

// Etkinliğin ilgi alanı etiketi (öneri nedeni için). Gerçek veride events tablosundan gelecek.
const MOCK_ILGI_ETIKET = { 1: 'Yapay Zeka', 3: 'Siber Güvenlik', 4: 'Girişimcilik', 2: 'Müzik', 6: 'Tiyatro' };

const MOCK_DUYURULAR = !USE_MOCK ? [] : [
  { id: 1, topluluk: 'Yönetim Bilişim Sistemleri Topluluğu (YBST)', baslik: 'Yapay Zeka ve Kariyer Zirvesi için kontenjan sınırlıdır, erken kayıt önerilir.', tarih: '2026-12-06T09:30' },
  { id: 2, topluluk: 'Girişimcilik Topluluğu', baslik: 'Girişimcilik Semineri konuşmacıları açıklandı. Program yakında paylaşılacak.', tarih: '2026-12-05T17:00' },
  { id: 3, topluluk: 'Yönetim Bilişim Sistemleri Topluluğu (YBST)', baslik: 'Dönem sonu buluşması için anket açıldı, görüşlerinizi bekliyoruz.', tarih: '2026-12-03T12:15' }
];

// Önerinin nedeni: gerçek veride öğrencinin ilgi alanı etkinliğin başlığında, açıklamasında, türünde ya da topluluk adında geçiyorsa.
function ilgiBul(e, ilgiler) {
  if (USE_MOCK) return ilgiler.includes(MOCK_ILGI_ETIKET[e.id]) ? MOCK_ILGI_ETIKET[e.id] : undefined;
  const metin = [e.baslik, e.aciklama, e.kategori, e.topluluk].join(' ').toLocaleLowerCase('tr');
  return ilgiler.find(i => metin.includes(i.toLocaleLowerCase('tr')));
}

// Gerçek veri (UNI-67): öğrencinin takvime kaydettiği etkinliklerin numaraları (GET /students/me/calendar).
// Örnek veri açıkken eski örnek listeyi döndürür. Yanıt etkinlik nesneleri ya da düz numaralar olabilir.
async function takvimIdleri() {
  if (USE_MOCK) return MOCK_OGRENCI.kayitli.slice();
  const o = typeof oturum === 'function' ? oturum() : null;
  if (!o || o.kullanici.rol !== 'ogrenci') return [];
  try {
    const yanit = await fetch(API_BASE + '/students/me/calendar', { headers: { Authorization: 'Bearer ' + o.token } });
    if (!yanit.ok) return [];
    const liste = await yanit.json();
    return (Array.isArray(liste) ? liste : [])
      .map(x => typeof x === 'number' ? x : x && (x.id ?? x.etkinlik_id ?? x.event_id ?? (x.etkinlik && x.etkinlik.id)))
      .filter(x => x != null).map(Number);
  } catch (_) { return []; }
}

async function ogrenciAnaVeri() {
  const tum = await apiGet('/events');
  const simdi = Date.now();
  const gelecek = tum.filter(e => e.durum !== 'tamamlandı').sort((a, b) => new Date(a.baslangic) - new Date(b.baslangic));
  const ogr = MOCK_OGRENCI;
  ogr.kayitli = await takvimIdleri();
  const toplulukEtkinlikleri = gelecek.filter(e => ogr.uyelikler.includes(e.topluluk));
  const onerilen = gelecek
    .filter(e => !ogr.uyelikler.includes(e.topluluk))
    .map(e => ({ ...e, neden: ilgiBul(e, ogr.ilgi) }))
    .filter(e => e.neden);
  const yaklasan = gelecek.filter(e => e.durum === 'devam ediyor' || new Date(e.baslangic).getTime() >= simdi - 36e5);
  const haftaSonu = simdi + 7 * 864e5;
  const buHafta = gelecek.filter(e => new Date(e.baslangic).getTime() <= haftaSonu).length;
  return { ogrenci: ogr, toplulukEtkinlikleri, onerilen, yaklasan, duyurular: MOCK_DUYURULAR, buHafta };
}
