// Topluluk paneli (UNI-27): profil düzenleme; etkinlik ekleme, düzenleme, silme, başvuruları açma/kapatma.
(function () {
  const benim = oturum();
  if (!benim || benim.kullanici.rol !== 'topluluk') { location.replace('giris.html'); return; }
  renderNav('topluluk-paneli');

  const $ = id => document.getElementById(id);

  // ---- Profil
  const profil = $('profil');
  $('topluluk-adi').textContent = benim.kullanici.ad;

  async function profiliYukle() {
    try {
      const t = await apiIstek('GET', '/communities/' + benim.kullanici.id);
      profil.elements.ad.value = t.ad;
      profil.elements.aciklama.value = t.aciklama || '';
      profil.elements.basvuru_url.value = t.basvuru_url || '';
      fotoGoster(t.logo_url);
      profil.querySelector('[type="submit"]').disabled = false;   // yüklenmeden kaydedilirse bilgiler silinirdi
    } catch (hata) {
      if (!oturumBitti(hata)) formHatalariniGoster(profil, hata);
    }
  }

  profil.addEventListener('submit', e => {
    e.preventDefault();
    const alan = profil.elements;
    formuGonder(profil, async () => {
      const t = await apiIstek('PATCH', '/communities/me', {
        ad: alan.ad.value.trim(),
        aciklama: alan.aciklama.value.trim() || null,
        basvuru_url: alan.basvuru_url.value.trim() || null,
      });
      benim.kullanici.ad = t.ad;
      oturumuKaydet(benim.token, benim.kullanici);
      $('topluluk-adi').textContent = t.ad;
      renderNav('topluluk-paneli');
      const dosya = alan.gorsel.files[0];   // profil kaydedildi; fotoğraf ayrı istekle yüklenir
      if (dosya) {
        const govde = new FormData();
        govde.append('gorsel', dosya);
        fotoGoster((await apiIstek('POST', '/communities/me/image', govde)).logo_url);
        alan.gorsel.value = '';
      }
      bildir('Profil kaydedildi.');
    }, oturumBitti);
  });

  // ---- Topluluk fotoğrafı (UNI-72): tür ve boyut gönderilmeden önce kontrol edilir
  function fotoGoster(url) {
    const var_ = /^https?:\/\//i.test(url || '');
    $('p-foto').hidden = !var_;
    if (var_) $('p-foto-img').src = url;
  }
  profil.elements.gorsel.addEventListener('change', () => {
    const girdi = profil.elements.gorsel, d = girdi.files[0];
    formHatalariniGoster(profil, null);
    const mesaj = !d ? '' : !['image/jpeg', 'image/png', 'image/webp'].includes(d.type) ? 'Yalnızca JPG, PNG veya WEBP dosyası seçebilirsiniz.'
      : d.size > 3 * 1024 * 1024 ? 'Fotoğraf en fazla 3 MB olabilir. Daha küçük bir dosya seçin.' : '';
    if (!mesaj) return;
    girdi.value = '';
    formHatalariniGoster(profil, new ApiHatasi(422, { hatalar: [{ alan: 'gorsel', mesaj }] }));
  });
  $('p-foto-kaldir').addEventListener('click', async ev => {
    if (!confirm(dilde('Topluluk fotoğrafı kaldırılsın mı?'))) return;
    ev.target.disabled = true;
    try {
      fotoGoster((await apiIstek('PATCH', '/communities/me', { logo_url: null })).logo_url);
      bildir('Fotoğraf kaldırıldı.');
    } catch (hata) {
      if (!oturumBitti(hata)) bildir(hata.message);
    } finally { ev.target.disabled = false; }
  });

  // ---- Etkinlik listesi
  let etkinlikler = [];
  const liste = $('etkinlikler');

  function satir(e) {
    const [durumAd, durumSinif] = DURUM[e.durum];
    const tamamlandi = e.durum === 'tamamlandı', kaldirildi = e.onay_durumu === 'reddedildi';
    return `<article class="etkinlik-satiri">
      <div class="row">
        <span class="badge ${durumSinif}">${durumAd}</span>
        <span class="badge bilgi">${esc(e.kategori)}</span>
        ${kaldirildi ? '<span class="badge kaldirildi">SKS yayından kaldırdı</span>' : ''}
        ${e.onay_durumu === 'bekliyor' ? '<span class="badge bilgi">SKS onayı bekliyor</span>' : ''}
        ${e.basvuru_acik ? '' : '<span class="badge kontenjan">Kontenjan doldu</span>'}
        ${e.katilim_onayi_gerekli ? '<span class="badge bilgi">Katılım onaya bağlı</span>' : ''}
      </div>
      <h3>${esc(e.baslik)}</h3>
      <div class="meta">${tarihYaz(e.baslangic)} · ${esc(e.konum_adi)}</div>
      ${kaldirildi && e.red_aciklamasi ? `<div class="alert error">SKS açıklaması: ${esc(e.red_aciklamasi)}</div>` : ''}
      ${e.katilim_formu_url ? `<div class="meta">Katılım formu: <a href="${esc(e.katilim_formu_url)}" target="_blank" rel="noopener noreferrer">${esc(e.katilim_formu_url)}</a></div>` : ''}
      <div class="row">
        ${tamamlandi ? '' : `<button class="btn sm" type="button" data-islem="duzenle" data-id="${e.id}" aria-label="${esc(e.baslik)}: düzenle">Düzenle</button>
        <button class="btn sm ghost" type="button" data-islem="basvuru" data-id="${e.id}" aria-label="${esc(e.baslik)}: ${e.basvuru_acik ? 'başvuruları kapat' : 'başvuruları aç'}">${e.basvuru_acik ? 'Başvuruları kapat' : 'Başvuruları aç'}</button>`}
        <button class="btn sm tehlike" type="button" data-islem="sil" data-id="${e.id}" aria-label="${esc(e.baslik)}: sil">Sil</button>
      </div>
    </article>`;
  }

  async function etkinlikleriYukle() {
    try {
      etkinlikler = await apiIstek('GET', '/events/mine');
      // Yaklaşan ve devam edenler üstte, tamamlananlar altta (en yenisi önce).
      const bitti = e => e.durum === 'tamamlandı';
      etkinlikler.sort((a, b) => bitti(a) - bitti(b)
        || (bitti(a) ? b.baslangic.localeCompare(a.baslangic) : a.baslangic.localeCompare(b.baslangic)));
      liste.innerHTML = etkinlikler.map(satir).join('')
        || '<div class="empty">Henüz etkinliğiniz yok. "Yeni etkinlik" ile ilk etkinliğinizi ekleyin.</div>';
    } catch (hata) {
      if (!oturumBitti(hata)) liste.innerHTML = `<div class="empty">${esc(hata.message)}</div>`;
    }
  }

  liste.addEventListener('click', async ev => {
    const buton = ev.target.closest('button[data-islem]');
    const e = buton && etkinlikler.find(x => x.id === Number(buton.dataset.id));
    if (!e) return;
    const islem = buton.dataset.islem;
    if (islem === 'duzenle') { form.ac(e); return; }
    if (islem === 'sil' && !confirm(dilde(`"${e.baslik}" etkinliği silinsin mi? Bu işlem geri alınamaz.`))) return;
    buton.disabled = true;
    try {
      if (islem === 'basvuru') {
        await apiIstek('PATCH', '/events/' + e.id, { basvuru_acik: !e.basvuru_acik });
        bildir(e.basvuru_acik ? 'Başvurular kapatıldı.' : 'Başvurular açıldı.');
      } else {
        await apiIstek('DELETE', '/events/' + e.id);
        bildir('Etkinlik silindi.');
      }
      await etkinlikleriYukle();
    } catch (hata) {
      buton.disabled = false;
      if (!oturumBitti(hata)) bildir(hata.message);
    }
  });

  // ---- Ekleme / düzenleme penceresi (etkinlik-formu.js)
  const form = etkinlikFormu({ kaydedildi: etkinlikleriYukle, hataYakala: oturumBitti });
  $('yeni').addEventListener('click', () => form.ac());

  profiliYukle();
  etkinlikleriYukle();
})();
