// Topluluk verisi (UNI-38). api.js'e dokunmadan çalışır: örnek veri açıkken MOCK_COMMUNITIES, normalde GET /communities.
// Alan adları proje dokümanı Bölüm 6'daki communities / community_categories tablosuna göre.
const MOCK_COMMUNITIES = [
  { id: 1, ad: 'Yönetim Bilişim Sistemleri Topluluğu (YBST)', fakulte: 'İşletme Fakültesi', aciklama: 'Bilişim sistemleri, veri ve kariyer üzerine seminer ve atölyeler düzenler.', faaliyet_alanlari: ['Teknoloji', 'Kariyer'], basvuru_url: 'https://example.com/uyelik-formu', logo_url: '../assets/topluluk/ybs.webp' },
  { id: 2, ad: 'Müzik Topluluğu', fakulte: 'Güzel Sanatlar Fakültesi', aciklama: 'Konserler, açık mikrofon geceleri ve müzik atölyeleri.', faaliyet_alanlari: ['Sanat', 'Müzik'] },
  { id: 3, ad: 'Siber Güvenlik Topluluğu', fakulte: 'Mühendislik Fakültesi', aciklama: 'CTF yarışmaları, güvenlik eğitimleri ve sektör buluşmaları.', faaliyet_alanlari: ['Teknoloji'] },
  { id: 4, ad: 'Girişimcilik Topluluğu', fakulte: 'İktisadi ve İdari Bilimler Fakültesi', aciklama: 'Girişimci konuşmaları, fikir yarışmaları ve mentorluk programları.', faaliyet_alanlari: ['Kariyer', 'İş Dünyası'] },
  { id: 5, ad: 'Fotoğrafçılık Kulübü', fakulte: 'Güzel Sanatlar Fakültesi', aciklama: 'Fotoğraf yürüyüşleri, sergiler ve teknik eğitimler.', faaliyet_alanlari: ['Sanat'] },
  { id: 6, ad: 'Tiyatro Topluluğu', fakulte: 'Edebiyat Fakültesi', aciklama: 'Sezon boyunca oyunlar sahneler, yeni üyelere oyunculuk atölyesi verir.', faaliyet_alanlari: ['Sanat', 'Sahne'] },
  { id: 7, ad: 'Doğa Sporları Kulübü', fakulte: 'Spor Bilimleri Fakültesi', aciklama: 'Doğa yürüyüşleri, kamp ve tırmanış etkinlikleri.', faaliyet_alanlari: ['Spor', 'Doğa'] },
  { id: 8, ad: 'Sürdürülebilirlik Topluluğu', fakulte: 'Mühendislik Fakültesi', aciklama: 'Kampüste geri dönüşüm ve enerji tasarrufu projeleri yürütür.', faaliyet_alanlari: ['Çevre', 'Sosyal Sorumluluk'] }
];

async function getCommunities(params = {}) {
  if (USE_MOCK) {
    let list = MOCK_COMMUNITIES.slice();
    if (params.faaliyet_alani) list = list.filter(c => c.faaliyet_alanlari.includes(params.faaliyet_alani));
    return list;
  }
  // Fakülte ve faaliyet alanı backend'de henüz yok; sayfa boş değerlerle çalışır.
  return (await apiGet('/communities')).map(c => ({ ...c, aciklama: c.aciklama || '', fakulte: '', faaliyet_alanlari: [] }));
}

// Topluluk bilgi sayfası (UNI-72): profil ve yayındaki etkinlikleri. Bulunamazsa durum: 404 hatası verir.
async function getCommunity(id) {
  if (!USE_MOCK) return apiGet('/communities/' + id);
  const c = MOCK_COMMUNITIES.find(x => x.id === id);
  if (!c) throw Object.assign(new Error('Topluluk bulunamadı.'), { durum: 404 });
  return { ...c, etkinlikler: MOCK_EVENTS.filter(e => e.topluluk === c.ad) };
}

// Ekibin hazırladığı rozetlerin adresi veritabanında yerel adres olarak durur (http://localhost:5500/assets/topluluk/ybs.webp).
// Bu adres yalnızca Live Server'ı frontend klasöründen açan bilgisayarda çalışır; burada sayfaya göre doğru dosya yoluna çevrilir.
function logoAdresi(u) {
  u = String(u || '');
  const m = u.match(/^https?:\/\/(?:localhost|127\.0\.0\.1)(?::\d+)?\/(?:frontend\/)?(assets\/topluluk\/[^?#]+)/i);
  return m ? '../' + m[1] : u;
}
const logoGecerli = u => /^https?:\/\//i.test(u) || /^\.\.\/assets\/topluluk\//.test(u);
