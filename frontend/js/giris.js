// Giriş, öğrenci kaydı ve topluluk başvurusu (UNI-27).
(function () {
  renderNav('');
  const adres = new URLSearchParams(location.search);

  // Öğrenci etkinlik detayından geldiyse oraya geri döner; yalnızca bu sayfaya izin verilir.
  function girisSonrasi(rol) {
    const donus = adres.get('donus') || '';
    if (rol === 'ogrenci' && /^etkinlik-detay\.html\?id=\d+$/.test(donus)) return donus;
    return ROL_SAYFASI[rol] || '../index.html';
  }

  const mevcut = oturum();
  if (mevcut) { location.replace(girisSonrasi(mevcut.kullanici.rol)); return; }

  const $ = id => document.getElementById(id);
  function bilgiVer(metin) { $('giris-bilgi').textContent = metin; $('giris-bilgi').hidden = false; }

  // ---- Sekmeler
  const sekmeAc = sekmeleriKur();
  // giris.html?kayit=ogrenci ya da ?kayit=topluluk doğrudan o kayıt formunu açar.
  sekmeAc($({ ogrenci: 'sekme-ogrenci', topluluk: 'sekme-topluluk' }[adres.get('kayit')] || 'sekme-giris'));
  $('kayda-git').addEventListener('click', () => { sekmeAc($('sekme-ogrenci')); $('o-ad').focus(); });
  if (adres.get('oturum') === 'bitti') bilgiVer('Oturumunuzun süresi doldu. Lütfen tekrar giriş yapın.');

  // ---- Formlar: boş alanlar gönderilmez, zorunlu olanlar için API Türkçe hata döndürür
  function veri(form) {
    const sonuc = {};
    for (const [ad, deger] of new FormData(form)) {
      if (deger instanceof File) { if (deger.name) sonuc[ad] = deger; continue; }
      const temiz = ad === 'sifre' ? deger : deger.trim();
      if (temiz !== '') sonuc[ad] = temiz;
    }
    return sonuc;
  }

  async function girisYap(v) {
    const yanit = await apiIstek('POST', '/auth/login', { eposta: v.eposta, sifre: v.sifre });
    oturumuKaydet(yanit.access_token, yanit.kullanici);
    location.href = girisSonrasi(yanit.kullanici.rol);
  }

  function formuBagla(id, islem) {
    const form = $(id);
    form.addEventListener('submit', e => {
      e.preventDefault();
      formuGonder(form, () => islem(veri(form), form));
    });
  }

  formuBagla('giris', girisYap);
  formuBagla('ogrenci', async v => {
    await apiIstek('POST', '/auth/register/student', v);
    await girisYap(v);   // kayıttan sonra doğrudan giriş
  });
  formuBagla('topluluk', async (v, form) => {
    if (v.belge && v.belge.size > 5 * 1024 * 1024) {   // büyük dosyayı boşuna göndermeyelim; aynı kural API'de de var
      const mesaj = 'Topluluk belgesi en fazla 5 MB olabilir.';
      throw new ApiHatasi(422, { detail: mesaj, hatalar: [{ alan: 'belge', mesaj }] });
    }
    const govde = new FormData();   // dosya içerdiği için JSON yerine form verisi
    Object.entries(v).forEach(([ad, deger]) => govde.append(ad, deger));
    await apiIstek('POST', '/auth/register/community', govde);
    form.reset();
    sekmeAc($('sekme-giris'));
    $('g-eposta').value = v.eposta;
    bilgiVer('Başvurunuz SKS\'ye iletildi. Onaylandığında bu sayfadan giriş yapabilirsiniz.');
  });
})();
