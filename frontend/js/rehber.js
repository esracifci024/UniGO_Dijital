// Rehber / SSS (UNI-55). Sorular şimdilik burada sabit; backend'e taşınınca apiGet('/faq') ile gelir.
const SORULAR = [
  { k: 'Başlangıç', s: 'UniGo nedir?', c: 'UniGo, Dokuz Eylül Üniversitesi öğrencilerine özel bir etkinlik ve topluluk keşif platformudur. Kampüsteki etkinlikleri, toplulukları ve etkinliklerin nerede olduğunu tek yerden görürsün.' },
  { k: 'Başlangıç', s: 'UniGo\'yu kimler kullanabilir?', c: 'Platform DEÜ öğrencilerine özeldir. Etkinlikleri ve toplulukları ziyaretçi olarak da görebilirsin, ama başvuru ve üyelik için öğrenci hesabınla giriş yapman gerekir.' },
  { k: 'Başlangıç', s: 'Giriş yapmazsam neleri görebilirim?', c: 'Ziyaretçiler etkinlik listesini, toplulukları ve haritayı gezebilir. Etkinliklere başvurmak, etkinlikleri takvimine kaydetmek ve kişisel öneriler almak için giriş gerekir.' },
  { k: 'Etkinlikler', s: 'Bir etkinliğe nasıl başvururum?', c: 'Etkinlikler sayfasından ya da haritadan etkinliği seç, açılan sayfada "Başvur" butonuna bas. Başvurunu aynı sayfadan iptal edebilirsin.' },
  { k: 'Etkinlikler', s: 'Etkinlik durumları ne anlama geliyor?', c: '"Yaklaşan" etkinlik henüz başlamamıştır. "Devam ediyor" etkinlik şu an sürmektedir. "Tamamlandı" etkinlik sona ermiştir ve yeni başvuru alınmaz.' },
  { k: 'Etkinlikler', s: 'Etkinlikleri nasıl filtrelerim?', c: 'Etkinlikler sayfasında kategori, durum ve tarihe göre filtreleyebilirsin. Harita sayfasında kategori ve tarih (bugün, bu hafta, bu ay) filtreleri vardır.' },
  { k: 'Topluluklar', s: 'Bir topluluğa nasıl üye olurum?', c: 'Topluluklar sayfasında ilgini çeken topluluğa tıkla, açılan sayfada "Üyelik başvurusu" düğmesine bas ve formu doldur. Başvurunu topluluk değerlendirir.' },
  { k: 'Topluluklar', s: 'Bazı topluluklarda neden "Üyelik başvurusu" düğmesi yok?', c: 'Düğme, topluluk üyelik formunun bağlantısını eklediğinde görünür. Bağlantı yoksa toplulukla doğrudan iletişime geçebilirsin.' },
  { k: 'Harita', s: 'Haritadaki renkler ne anlama geliyor?', c: 'Lacivert işaret kayıtlı olduğun etkinlik, altın sarısı devam eden etkinlik, kırmızı ise yaklaşan etkinliktir. Birbirine yakın etkinlikler numaralı kümelerde toplanır, yakınlaştırdıkça ayrılır.' },
  { k: 'Harita', s: 'Haritada neden bazı etkinlikler yok?', c: 'Tamamlanan etkinlikler ve konumu belirtilmemiş etkinlikler haritada gösterilmez. Seçili bir filtre de etkinlikleri gizleyebilir, "Filtreleri temizle" ile hepsini görebilirsin.' },
  { k: 'Hesap', s: 'Şifremi unuttum, ne yapmalıyım?', c: 'Giriş ekranındaki "Şifremi unuttum" bağlantısını kullan. Kayıtlı DEÜ e-posta adresine yenileme bağlantısı gönderilir.' },
  { k: 'Hesap', s: 'Bildirimleri nasıl yönetirim?', c: 'Sağ üstteki zil simgesinden duyuruları ve etkinlik hatırlatmalarını görebilirsin. Bildirim tercihleri profil ayarlarında yer alacak.' }
];

(function () {
  const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const norm = s => s.toLocaleLowerCase('tr-TR');
  const liste = document.getElementById('rh-liste'), bos = document.getElementById('rh-bos'), kat = document.getElementById('rh-kat'), ara = document.getElementById('rh-ara');
  const kategoriler = ['Tümü', ...new Set(SORULAR.map(x => x.k))];
  let aktif = 'Tümü';

  kat.innerHTML = kategoriler.map(k => `<button type="button" role="tab" aria-selected="${k === aktif}" data-k="${esc(k)}">${esc(k)}</button>`).join('');

  function ciz() {
    const q = norm(ara.value.trim());
    const sonuc = SORULAR.filter(x => (aktif === 'Tümü' || x.k === aktif) && (!q || norm(x.s + ' ' + x.c).includes(q)));
    liste.innerHTML = sonuc.map((x, i) => `<article class="rh-soru">
      <h3><button type="button" aria-expanded="false" aria-controls="c${i}"><span>${esc(x.s)}</span><span class="rh-isaret" aria-hidden="true"></span></button></h3>
      <div class="rh-cevap" id="c${i}" role="region"><span class="rh-etiket">${esc(x.k)}</span><br>${esc(x.c)}</div></article>`).join('');
    bos.hidden = sonuc.length > 0;
  }
  liste.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    const kart = b.closest('.rh-soru'), acik = kart.classList.toggle('acik');
    b.setAttribute('aria-expanded', String(acik));
  });
  kat.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    aktif = b.dataset.k;
    kat.querySelectorAll('button').forEach(x => x.setAttribute('aria-selected', String(x === b)));
    ciz();
  });
  ara.addEventListener('input', ciz);
  ciz();
})();
