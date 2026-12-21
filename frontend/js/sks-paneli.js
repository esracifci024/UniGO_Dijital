// SKS paneli (UNI-28): topluluk başvuruları, topluluk ve etkinlik yönetimi, göstergeler ve CSV raporu.
(function () {
  const benim = oturum();
  if (!benim || benim.kullanici.rol !== 'sks') { location.replace('giris.html'); return; }
  renderNav('sks-paneli');

  const $ = id => document.getElementById(id);
  const sekmeAc = sekmeleriKur();
  sekmeAc($('sekme-basvurular'));

  const HESAP = { onaylandi: ['Onaylı', 'bilgi'], bekliyor: ['Onay bekliyor', 'devam'], reddedildi: ['Reddedildi', 'kaldirildi'] };
  const YAYIN = { onaylandi: ['Yayında', 'bilgi'], bekliyor: ['Onay bekliyor', 'devam'], reddedildi: ['Yayından kaldırıldı', 'kaldirildi'] };
  const gunYaz = iso => new Date(iso).toLocaleDateString('tr-TR', { timeZone: 'Europe/Istanbul', day: 'numeric', month: 'long', year: 'numeric' });
  const sade = s => String(s || '').toLocaleLowerCase('tr');
  const rozet = ([ad, sinif]) => `<span class="badge ${sinif}">${ad}</span>`;
  const dugme = (islem, id, ad, konu, sinif = 'ghost') =>
    `<button class="btn sm ${sinif}" type="button" data-islem="${islem}" data-id="${id}" aria-label="${esc(konu)}: ${ad.toLocaleLowerCase('tr')}">${ad}</button>`;
  const bos = metin => `<div class="empty">${metin}</div>`;

  let ozet = null, topluluklar = [], etkinlikler = [];

  async function yukle() {
    try {
      [ozet, topluluklar, etkinlikler] = await Promise.all([
        apiIstek('GET', '/sks/summary'), apiIstek('GET', '/sks/communities?tumu=true'), apiIstek('GET', '/events'),
      ]);
    } catch (hata) {
      if (oturumBitti(hata)) return;
      if (ozet) bildir(hata.message);   // eski liste ekranda kalsın
      else ['basvuru-liste', 'topluluk-liste', 'etkinlik-liste'].forEach(id => { $(id).innerHTML = bos(esc(hata.message)); });
      return;
    }
    secenekleriYaz();
    gostergeleriCiz();
    basvurulariCiz();
    topluluklariCiz();
    etkinlikleriCiz();
    raporlariCiz();
  }

  // Topluluk seçicileri; yenilemede seçili değer korunur.
  function secenekleriYaz() {
    const sirali = [...topluluklar].sort((a, b) => a.ad.localeCompare(b.ad, 'tr'));
    for (const secici of [$('e-topluluk'), $('r-topluluk')]) {
      const secili = secici.value;
      secici.length = 1;
      sirali.forEach(t => secici.add(new Option(t.ad, t.id)));
      secici.value = secili;
      if (secici.selectedIndex < 0) secici.value = '';   // seçili topluluk silinmiş
    }
  }

  function gostergeleriCiz() {
    $('gostergeler').innerHTML = [
      ['Bekleyen başvuru', ozet.bekleyen_topluluk], ['Onaylı topluluk', ozet.onayli_topluluk],
      ['Yayındaki etkinlik', ozet.onayli_etkinlik], ['Yaklaşan etkinlik', ozet.yaklasan_etkinlik],
      ['Yayından kaldırılan', ozet.reddedilen_etkinlik],
    ].map(([ad, sayi]) => `<div class="gosterge"><span>${ad}</span><b>${sayi}</b></div>`).join('');
    $('basvuru-sayisi').textContent = ozet.bekleyen_topluluk;
    $('basvuru-sayisi').hidden = !ozet.bekleyen_topluluk;
  }

  // ---- Topluluklar
  function toplulukSatiri(t) {
    return `<article class="etkinlik-satiri">
      <div class="row">${rozet(HESAP[t.onay_durumu])}<span class="badge bilgi">${t.etkinlik_sayisi} etkinlik</span></div>
      <h3>${esc(t.ad)}</h3>
      <div class="meta"><a href="mailto:${esc(t.eposta)}">${esc(t.eposta)}</a> · <span>Başvuru tarihi: ${gunYaz(t.basvuru_tarihi)}</span></div>
      ${t.aciklama ? `<div>${esc(t.aciklama)}</div>` : ''}
      <div class="meta">${t.belge_adi ? `<span>Topluluk belgesi:</span> <span>${esc(t.belge_adi)}</span>` : 'Topluluk belgesi yüklenmemiş.'}</div>
      ${t.basvuru_url ? `<div class="meta"><span>Üyelik bağlantısı:</span> <a href="${esc(t.basvuru_url)}" target="_blank" rel="noopener noreferrer">${esc(t.basvuru_url)}</a></div>` : ''}
      ${t.onay_durumu === 'reddedildi' && t.red_aciklamasi ? `<div class="alert error">Açıklama: ${esc(t.red_aciklamasi)}</div>` : ''}
      <div class="row">
        ${t.belge_adi ? dugme('belge', t.id, 'Belgeyi aç', t.ad) : ''}
        ${t.onay_durumu === 'onaylandi' ? '' : dugme('onayla', t.id, 'Onayla', t.ad, '')}
        ${t.etkinlik_sayisi ? dugme('etkinlikleri', t.id, 'Etkinliklerini gör', t.ad) : ''}
        ${t.onay_durumu === 'bekliyor' ? dugme('reddet', t.id, 'Reddet', t.ad, 'tehlike') : ''}
        ${t.onay_durumu === 'onaylandi' ? dugme('reddet', t.id, 'Onayı geri al', t.ad, 'tehlike') : ''}
        ${dugme('sil', t.id, 'Sil', t.ad, 'tehlike')}
      </div>
    </article>`;
  }

  function basvurulariCiz() {
    $('basvuru-liste').innerHTML = topluluklar.filter(t => t.onay_durumu === 'bekliyor').map(toplulukSatiri).join('')
      || bos('Onay bekleyen topluluk yok.');
  }

  function topluluklariCiz() {
    const ara = sade($('t-ara').value.trim()), durum = $('t-durum').value;
    $('topluluk-liste').innerHTML = topluluklar
      .filter(t => (!durum || t.onay_durumu === durum) && (sade(t.ad).includes(ara) || sade(t.eposta).includes(ara)))
      .sort((a, b) => a.ad.localeCompare(b.ad, 'tr'))
      .map(toplulukSatiri).join('') || bos('Bu filtrelere uygun topluluk yok.');
  }

  // ---- Etkinlikler
  function etkinlikSatiri(e) {
    const yayinda = e.onay_durumu === 'onaylandi';
    return `<article class="etkinlik-satiri">
      <div class="row">
        ${rozet(YAYIN[e.onay_durumu])}${rozet(DURUM[e.durum])}<span class="badge bilgi">${esc(e.kategori)}</span>
        ${e.basvuru_acik ? '' : '<span class="badge kontenjan">Kontenjan doldu</span>'}
      </div>
      <h3>${esc(e.baslik)}</h3>
      <div class="meta">${esc(e.topluluk)} · ${tarihYaz(e.baslangic)} · ${esc(e.konum_adi)}</div>
      ${e.aciklama ? `<div>${esc(e.aciklama)}</div>` : ''}
      ${e.onay_durumu === 'reddedildi' && e.red_aciklamasi ? `<div class="alert error">Açıklama: ${esc(e.red_aciklamasi)}</div>` : ''}
      <div class="row">
        ${dugme('duzenle', e.id, 'Düzenle', e.baslik, '')}
        ${yayinda ? dugme('kaldir', e.id, 'Yayından kaldır', e.baslik) : ''}
        ${!yayinda && e.durum !== 'tamamlandı' ? dugme('yayinla', e.id, 'Yeniden yayınla', e.baslik) : ''}
        ${dugme('sil', e.id, 'Sil', e.baslik, 'tehlike')}
      </div>
    </article>`;
  }

  function etkinlikleriCiz() {
    const ara = sade($('e-ara').value.trim()), topluluk = $('e-topluluk').value, yayin = $('e-yayin').value, zaman = $('e-zaman').value;
    const bitti = e => e.durum === 'tamamlandı';
    $('etkinlik-liste').innerHTML = etkinlikler
      .filter(e => (!topluluk || e.topluluk_id === Number(topluluk)) && (!yayin || e.onay_durumu === yayin) && (!zaman || e.durum === zaman)
        && (sade(e.baslik).includes(ara) || sade(e.konum_adi).includes(ara)))
      // Yaklaşan ve devam edenler üstte, tamamlananlar altta (en yenisi önce)
      .sort((a, b) => bitti(a) - bitti(b)
        || (bitti(a) ? b.baslangic.localeCompare(a.baslangic) : a.baslangic.localeCompare(b.baslangic)))
      .map(etkinlikSatiri).join('') || bos('Bu filtrelere uygun etkinlik yok.');
  }

  ['t-ara', 't-durum'].forEach(id => $(id).addEventListener('input', topluluklariCiz));
  ['e-ara', 'e-topluluk', 'e-yayin', 'e-zaman'].forEach(id => $(id).addEventListener('input', etkinlikleriCiz));

  // ---- Raporlar
  function raporlariCiz() {
    $('faaliyet').innerHTML = ozet.topluluklar.filter(t => t.onay_durumu === 'onaylandi').map(t => `<tr>
        <th scope="row">${esc(t.ad)}</th><td class="sayi">${t.onayli_etkinlik}</td><td class="sayi">${t.yaklasan_etkinlik}</td>
        <td>${t.son_etkinlik ? gunYaz(t.son_etkinlik) : '–'}</td>
        <td>${t.aktif ? rozet(['Aktif', 'devam']) : rozet(['Pasif', 'bilgi'])}</td></tr>`).join('')
      || '<tr><td colspan="5">Onaylı topluluk yok.</td></tr>';
    const enCok = Math.max(1, ...ozet.kategoriler.map(k => k.etkinlik_sayisi));
    $('kategoriler').innerHTML = ozet.kategoriler.map(k => `<li><span>${esc(k.kategori)}</span>
      <span class="cubuk" aria-hidden="true"><i style="width:${100 * k.etkinlik_sayisi / enCok}%"></i></span><b>${k.etkinlik_sayisi}</b></li>`).join('');
  }

  async function raporIndir(yol, ad) {
    const dosya = await apiIstek('GET', '/sks/reports/' + yol, undefined, { dosya: true });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(dosya);
    a.download = `${ad}-${new Date().toLocaleDateString('sv-SE')}.csv`;   // sv-SE: YYYY-AA-GG
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
    bildir('Rapor indirildi.');
  }

  $('faaliyet-indir').addEventListener('click', async ev => {
    const buton = ev.currentTarget;
    buton.disabled = true;
    try {
      await raporIndir('communities.csv', 'topluluk-faaliyet-raporu');
    } catch (hata) {
      if (!oturumBitti(hata)) bildir(hata.message);
    } finally {
      buton.disabled = false;
    }
  });

  $('rapor').addEventListener('submit', ev => {
    ev.preventDefault();
    const form = ev.currentTarget;
    formuGonder(form, async () => {
      const sorgu = new URLSearchParams([...new FormData(form)].filter(([, deger]) => deger)).toString();
      await raporIndir('events.csv' + (sorgu ? '?' + sorgu : ''), 'etkinlik-raporu');
    }, oturumBitti);
  });

  // ---- Reddetme / yayından kaldırma penceresi (açıklama zorunlu)
  const retForm = $('ret'), retPencere = $('ret-pencere');
  let ret = null;   // { yol, mesaj }

  function retAc({ baslik, ad, bilgi, gonder, yol, mesaj }) {
    ret = { yol, mesaj };
    retForm.reset();
    formHatalariniGoster(retForm, null);
    $('ret-baslik').textContent = baslik;
    $('ret-ad').textContent = ad;
    $('ret-bilgi').textContent = bilgi;
    $('ret-gonder').textContent = gonder;
    retPencere.showModal();
    $('ret-aciklama').focus();
  }
  $('ret-vazgec').addEventListener('click', () => retPencere.close());
  retForm.addEventListener('submit', ev => {
    ev.preventDefault();
    formuGonder(retForm, async () => {
      await apiIstek('POST', ret.yol, { aciklama: $('ret-aciklama').value.trim() });
      retPencere.close();
      bildir(ret.mesaj);
      await yukle();
    }, oturumBitti);
  });

  const form = etkinlikFormu({ kaydedildi: yukle, hataYakala: oturumBitti });

  // ---- Satırlardaki düğmeler
  const toplulukIslemleri = {
    belge: async t => {
      // Sekme tıklama anında açılır; belge geldikten sonra açılsaydı tarayıcı engelleyebilirdi.
      const sekme = window.open('', '_blank');
      try {
        const adres = URL.createObjectURL(await apiIstek('GET', `/sks/communities/${t.id}/document`, undefined, { dosya: true }));
        if (sekme) {
          sekme.opener = null;
          sekme.location.href = adres;
        } else {   // yeni sekme engelliyse indir
          const a = document.createElement('a');
          a.href = adres;
          a.download = t.belge_adi;
          a.click();
        }
        setTimeout(() => URL.revokeObjectURL(adres), 60000);
      } catch (hata) {
        if (sekme) sekme.close();
        throw hata;
      }
    },
    onayla: async t => { await apiIstek('POST', `/sks/communities/${t.id}/approve`); bildir('Topluluk onaylandı.'); await yukle(); },
    reddet: t => {
      const onayli = t.onay_durumu === 'onaylandi';
      retAc({
        baslik: onayli ? 'Topluluğun onayını geri al' : 'Başvuruyu reddet', ad: t.ad,
        bilgi: onayli
          ? 'Topluluk giriş yapamaz ve etkinlikleri sitede görünmez. Açıklama, giriş yapmaya çalıştığında gösterilir.'
          : 'Açıklama, topluluk giriş yapmaya çalıştığında gösterilir.',
        gonder: onayli ? 'Onayı geri al' : 'Reddet',
        yol: `/sks/communities/${t.id}/reject`, mesaj: onayli ? 'Topluluğun onayı geri alındı.' : 'Başvuru reddedildi.',
      });
    },
    sil: async t => {
      const soru = t.etkinlik_sayisi
        ? `"${t.ad}" topluluğu ve ${t.etkinlik_sayisi} etkinliği silinsin mi? Bu işlem geri alınamaz.`
        : `"${t.ad}" topluluğu silinsin mi? Bu işlem geri alınamaz.`;
      if (!confirm(dilde(soru))) return;
      await apiIstek('DELETE', '/sks/communities/' + t.id);
      bildir('Topluluk silindi.');
      await yukle();
    },
    etkinlikleri: t => {
      ['e-ara', 'e-yayin', 'e-zaman'].forEach(id => { $(id).value = ''; });
      $('e-topluluk').value = t.id;
      etkinlikleriCiz();
      sekmeAc($('sekme-etkinlikler'));
      $('sekme-etkinlikler').focus();
    },
  };
  const etkinlikIslemleri = {
    duzenle: e => form.ac(e),
    yayinla: async e => { await apiIstek('POST', `/sks/events/${e.id}/approve`); bildir('Etkinlik yeniden yayınlandı.'); await yukle(); },
    kaldir: e => retAc({
      baslik: 'Etkinliği yayından kaldır', ad: e.baslik, bilgi: 'Etkinlik sitede görünmez. Açıklama, topluluğun panelinde gösterilir.',
      gonder: 'Yayından kaldır', yol: `/sks/events/${e.id}/reject`, mesaj: 'Etkinlik yayından kaldırıldı.',
    }),
    sil: async e => {
      if (!confirm(dilde(`"${e.baslik}" etkinliği silinsin mi? Bu işlem geri alınamaz.`))) return;
      await apiIstek('DELETE', '/events/' + e.id);
      bildir('Etkinlik silindi.');
      await yukle();
    },
  };

  function dugmeleriBagla(kutu, kayitlar, islemler) {
    kutu.addEventListener('click', async ev => {
      const buton = ev.target.closest('button[data-islem]');
      const kayit = buton && kayitlar().find(x => x.id === Number(buton.dataset.id));
      if (!kayit) return;
      buton.disabled = true;
      try {
        await islemler[buton.dataset.islem](kayit);
      } catch (hata) {
        if (!oturumBitti(hata)) bildir(hata.message);
      } finally {
        buton.disabled = false;
      }
    });
  }
  dugmeleriBagla($('basvuru-liste'), () => topluluklar, toplulukIslemleri);
  dugmeleriBagla($('topluluk-liste'), () => topluluklar, toplulukIslemleri);
  dugmeleriBagla($('etkinlik-liste'), () => etkinlikler, etkinlikIslemleri);

  yukle();
})();
