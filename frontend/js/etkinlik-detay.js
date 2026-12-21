// Etkinlik detay / başvuru sayfası (UNI-26). Adres: etkinlik-detay.html?id=7
// Başvuru, topluluğun eklediği katılım formundan yapılır. Örnek veride (api.js, USE_MOCK) başvurular tarayıcıda tutulur.
(async function () {
  const $ = id => document.getElementById(id);
  // Geri bağlantısı: haritadan ya da takvimden gelindiyse oraya, yoksa etkinlik listesine döner.
  const geri = $('ed-geri');
  if (geri && /kesfet\.html/.test(document.referrer)) { geri.href = 'kesfet.html'; geri.textContent = '← Haritaya dön'; }
  else if (geri && /takvim\.html/.test(document.referrer)) { geri.href = 'takvim.html'; geri.textContent = '← Takvime dön'; }
  const id = Number(new URLSearchParams(location.search).get('id'));
  let e;
  try {
    if (!id) throw { durum: 404 };
    e = await apiGet('/events/' + id);
  } catch (hata) {
    if (hata.durum !== 404 && hata.durum !== 422) $('ed-yok').textContent = 'Etkinlikler yüklenemedi. Sayfayı yenileyip tekrar deneyin.';
    $('ed-yok').hidden = false;
    return;
  }

  document.title = e.baslik + ' – UniGo';
  $('ed-kategori').textContent = e.kategori;
  gorselAyarla($('ed-hero-img'), e);
  $('ed-baslik').textContent = e.baslik;
  $('ed-topluluk').textContent = e.topluluk;
  $('ed-tarih').textContent = new Date(e.baslangic).toLocaleString('tr-TR', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric', hour: '2-digit', minute: '2-digit' });
  $('ed-konum').textContent = e.konum_adi;
  $('ed-durum').textContent = { 'yaklaşan': 'Yaklaşıyor', 'devam ediyor': 'Şu an devam ediyor', 'tamamlandı': 'Tamamlandı' }[e.durum] || e.durum;
  $('ed-duzenleyen').textContent = e.topluluk;
  $('ed-aciklama').textContent = e.aciklama || `${e.topluluk} tarafından düzenlenen bu etkinliğe DEÜ öğrencileri katılabilir.`;
  if (e.enlem != null) $('ed-harita').href = 'kesfet.html';
  else $('ed-harita').hidden = true;
  $('ed-hero').hidden = false; $('ed-govde').hidden = false;

  const girisli = typeof girisYapildiMi === 'function' && girisYapildiMi();
  const btn = $('ed-btn'), metin = $('ed-basvuru-metin'), not = $('ed-not'), iptal = $('ed-iptal'), kutu = document.querySelector('.ed-basvuru');

  function guncelle() {
    const kayitli = girisli && MOCK_OGRENCI.kayitli.includes(e.id);
    btn.disabled = false; btn.className = 'btn accent ed-btn'; iptal.hidden = true; $('ed-rozet').hidden = !kayitli; kutu.classList.toggle('kayitli', kayitli);
    if (e.durum === 'tamamlandı') { metin.textContent = 'Bu etkinlik sona erdi.'; btn.textContent = 'Başvurular kapandı'; btn.disabled = true; return; }
    if (!girisli) { metin.textContent = 'Başvurmak için DEÜ öğrenci hesabınla giriş yapmalısın.'; btn.textContent = 'Giriş yap'; return; }
    if (kayitli) { metin.textContent = 'Bu etkinliğe kayıtlısın. Görüşmek üzere!'; btn.textContent = 'Başvuruldu ✓'; btn.classList.add('basvuruldu'); iptal.hidden = false; }
    else { metin.textContent = 'Katılmak için tek tıkla başvur. Başvurun etkinlik düzenleyicisine iletilir.'; btn.textContent = 'Başvur'; }
  }
  // Gerçek veri: başvuru topluluğun formunda yapılır, sitede kayıt tutulmaz.
  function formuGuncelle() {
    const goster = (aciklama, dugme, kapali) => { metin.textContent = aciklama; btn.textContent = dugme || ''; btn.hidden = !dugme; btn.disabled = !!kapali; };
    if (e.durum === 'tamamlandı') goster('Bu etkinlik sona erdi.', 'Başvurular kapandı', true);
    else if (!e.basvuru_acik) goster('Bu etkinliğin kontenjanı doldu, yeni başvuru alınmıyor.', 'Kontenjan doldu', true);
    else if (!e.katilim_formu_url) goster('Topluluk bu etkinlik için başvuru formu eklememiş. Ayrıntılar için toplulukla iletişime geçebilirsin.');
    else if (!girisli && oturum()) goster('Başvuru yalnızca öğrenci hesabıyla yapılır.');
    else if (!girisli) goster('Başvurmak için DEÜ öğrenci hesabınla giriş yapmalısın.', 'Giriş yap');
    else goster(e.katilim_onayi_gerekli
      ? 'Topluluğun başvuru formu yeni sekmede açılır. Katılımın topluluk onayından sonra kesinleşir.'
      : 'Topluluğun başvuru formu yeni sekmede açılır.', 'Başvur');
  }
  btn.addEventListener('click', () => {
    if (girisli && !USE_MOCK) { window.open(e.katilim_formu_url, '_blank', 'noopener,noreferrer'); return; }
    if (!girisli) { location.href = 'giris.html?donus=' + encodeURIComponent('etkinlik-detay.html?id=' + id); return; }
    if (MOCK_OGRENCI.kayitli.includes(e.id)) return;           // zaten kayıtlı: buton durum göstergesidir
    kayitDegistir(e.id, true); guncelle(); not.textContent = 'Başvurun alındı ✓';
  });
  iptal.addEventListener('click', () => { kayitDegistir(e.id, false); guncelle(); not.textContent = 'Başvurun iptal edildi.'; });
  if (USE_MOCK) guncelle(); else formuGuncelle();

  // ---- Takvime kaydet (UNI-65): POST ve DELETE /events/{id}/save; kayıtlı etkinlikler GET /students/me/calendar.
  // "Takvime kaydedildi" yalnızca backend başarılı yanıt verince gösterilir. Örnek veride (USE_MOCK) kayıt tarayıcıda tutulur.
  (async function takvimeKaydet() {
    const kutu = $('ed-takvim'), dugme = $('ed-takvim-btn'), kaldir = $('ed-takvim-kaldir'), mesaj = $('ed-takvim-not');
    if (e.durum === 'tamamlandı') return;                 // biten etkinlik takvime eklenmez
    if (oturum() && !girisli) return;                     // topluluk ve SKS hesaplarının takvimi yok
    kutu.hidden = false;
    if (!oturum()) mesaj.textContent = 'Takvime kaydetmek için öğrenci hesabınla giriş yapmalısın.';

    const ORNEK = 'unigo_takvim_ornek';
    const ornekOku = () => { try { return JSON.parse(localStorage.getItem(ORNEK)) || []; } catch (_) { return []; } };
    // Takvim yanıtı etkinlik nesneleri ya da yalnızca numaralar olabilir; ikisinden de numaraları çıkarır.
    const idler = liste => (Array.isArray(liste) ? liste : [])
      .map(x => typeof x === 'number' ? x : x && (x.id ?? x.etkinlik_id ?? x.event_id ?? (x.etkinlik && x.etkinlik.id)))
      .filter(x => x != null).map(Number);
    async function istek(yontem, yol) {
      let yanit;
      try { yanit = await fetch(API_BASE + yol, { method: yontem, headers: { Authorization: 'Bearer ' + oturum().token } }); }
      catch (_) { throw new Error('Sunucuya ulaşılamadı. Biraz sonra tekrar deneyin.'); }
      if (yanit.status === 401) { oturumuKapat(); throw new Error('Oturumunun süresi doldu. Lütfen tekrar giriş yap.'); }
      if (yanit.status === 204) return null;
      const govde = await yanit.json().catch(() => null);
      if (!yanit.ok) throw new Error(govde && typeof govde.detail === 'string' ? govde.detail : 'Takvime kaydedilemedi. Lütfen tekrar deneyin.');
      return govde;
    }

    let kayitli = false;
    if (USE_MOCK) kayitli = ornekOku().includes(e.id);
    else if (girisli) { try { kayitli = idler(await istek('GET', '/students/me/calendar')).includes(e.id); } catch (_) {} }

    function ciz() {
      dugme.textContent = kayitli ? 'Takvime kaydedildi ✓' : 'Takvime kaydet';
      dugme.classList.toggle('kaydedildi', kayitli);
      dugme.setAttribute('aria-pressed', String(kayitli));
      kaldir.hidden = !kayitli;
    }
    async function degistir(ekle) {
      if (!girisli) { location.href = 'giris.html?donus=' + encodeURIComponent('etkinlik-detay.html?id=' + id); return; }
      dugme.disabled = true; kaldir.disabled = true; mesaj.textContent = '';
      try {
        if (USE_MOCK) { const l = ornekOku().filter(x => x !== e.id); if (ekle) l.push(e.id); localStorage.setItem(ORNEK, JSON.stringify(l)); }
        else await istek(ekle ? 'POST' : 'DELETE', '/events/' + e.id + '/save');
        kayitli = ekle; ciz();
        mesaj.textContent = ekle ? 'Takvime kaydedildi. Takvim sayfasında görebilirsin.' : 'Takvimden kaldırıldı.';
      } catch (hata) { mesaj.textContent = hata.message; }
      finally { dugme.disabled = false; kaldir.disabled = false; }
    }
    dugme.addEventListener('click', () => { if (!kayitli) degistir(true); });
    kaldir.addEventListener('click', () => degistir(false));
    ciz();
  })();
})();
