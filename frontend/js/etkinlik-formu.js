// Etkinlik ekleme/düzenleme penceresi: topluluk paneli (UNI-27) ve SKS paneli (UNI-28) kullanır.
// Kullanım: const form = etkinlikFormu({ kaydedildi, hataYakala }); form.ac() yeni, form.ac(etkinlik) düzenleme açar.
// oturum.js'ten sonra yüklenir; harita için sayfada Leaflet de olmalı.
function etkinlikFormu({ kaydedildi, hataYakala }) {
  document.body.insertAdjacentHTML('beforeend', `
  <dialog class="pencere" id="pencere" aria-labelledby="pencere-baslik">
    <form id="etkinlik" novalidate>
      <h2 id="pencere-baslik">Yeni etkinlik</h2>
      <p class="alert error" role="alert" hidden></p>
      <div class="field"><label for="e-baslik">Başlık</label>
        <input class="input" id="e-baslik" name="baslik" maxlength="150"></div>
      <div class="alan-cifti">
        <div class="field"><label for="e-kategori">Kategori</label>
          <select class="input" id="e-kategori" name="kategori">
            <option value="">Seçin</option>
            <option>Konferans</option><option>Seminer</option><option>Konser</option><option>Atölye</option><option>Etkinlik</option>
          </select></div>
        <div class="field"><label for="e-konum">Konum</label>
          <input class="input" id="e-konum" name="konum_adi" maxlength="200" placeholder="ör. Tınaztepe, Kültür Merkezi"></div>
      </div>
      <div class="alan-cifti">
        <div class="field"><label for="e-baslangic">Başlangıç zamanı</label>
          <input class="input" id="e-baslangic" name="baslangic" type="datetime-local"></div>
        <div class="field"><label for="e-bitis">Bitiş (boşsa 2 saat sürer)</label>
          <input class="input" id="e-bitis" name="bitis" type="datetime-local"></div>
      </div>
      <div class="field"><label for="e-aciklama">Açıklama</label>
        <textarea class="input" id="e-aciklama" name="aciklama" maxlength="2000"></textarea></div>
      <div class="field"><label for="e-gorsel">Fotoğraf (isteğe bağlı)</label>
        <input class="input" id="e-gorsel" name="gorsel" type="file" accept="image/jpeg,image/png,image/webp">
        <p class="hint" id="e-gorsel-not">JPG, PNG veya WEBP, en fazla 3 MB. Seçmezseniz kategoriye uygun varsayılan görsel kullanılır.</p></div>
      <div class="field"><label for="e-form">Katılım formu bağlantısı (isteğe bağlı)</label>
        <input class="input" id="e-form" name="katilim_formu_url" type="url" placeholder="https://" maxlength="500"></div>
      <label class="secim"><input name="katilim_onayi_gerekli" type="checkbox"><span>Katılım için topluluk onayı gereksin</span></label>
      <label class="secim"><input name="basvuru_acik" type="checkbox" checked><span>Başvurular açık<small>Kapalıysa sitede "Kontenjan doldu" yazar ve form bağlantısı gizlenir.</small></span></label>
      <details>
        <summary>Harita konumu (isteğe bağlı)</summary>
        <p class="hint">Konum girerseniz etkinlik Keşfet haritasında da görünür.</p>
        <div id="konum-secici">
          <div class="field"><label for="e-yerleske">Yerleşke</label>
            <select class="input" id="e-yerleske"></select></div>
          <p class="hint" id="harita-ipucu">Tam yeri işaretlemek için haritaya tıklayın ya da işareti sürükleyin.</p>
          <div id="e-harita" role="application" aria-label="Etkinlik konumu haritası" aria-describedby="harita-ipucu"></div>
        </div>
        <div class="alan-cifti">
          <div class="field"><label for="e-enlem">Enlem</label>
            <input class="input" id="e-enlem" name="enlem" type="number" step="any" min="-90" max="90" placeholder="38.371"></div>
          <div class="field"><label for="e-boylam">Boylam</label>
            <input class="input" id="e-boylam" name="boylam" type="number" step="any" min="-180" max="180" placeholder="27.203"></div>
        </div>
        <button class="btn sm ghost" type="button" id="konum-sil">Konumu kaldır</button>
      </details>
      <div class="row">
        <button class="btn" type="submit">Kaydet</button>
        <button class="btn ghost" type="button" id="vazgec">Vazgeç</button>
      </div>
    </form>
  </dialog>`);

  const $ = id => document.getElementById(id);
  // API Türkiye saatiyle döner (…+03:00); datetime-local alanı için ilk 16 karakter yeterli.
  const yerelSaat = iso => (iso ? iso.slice(0, 16) : '');
  const pencere = $('pencere'), form = $('etkinlik'), alan = form.elements;
  let duzenlenen = null;

  // Formdaki değerleri API'nin beklediği biçime çevirir; boş alanlar null olur.
  function formDegerleri() {
    const metin = ad => alan[ad].value.trim() || null;
    const sayi = ad => (alan[ad].value === '' ? null : Number(alan[ad].value));
    return {
      baslik: metin('baslik'), kategori: metin('kategori'), konum_adi: metin('konum_adi'),
      baslangic: metin('baslangic'), bitis: metin('bitis'), aciklama: metin('aciklama'),
      katilim_formu_url: metin('katilim_formu_url'),
      katilim_onayi_gerekli: alan.katilim_onayi_gerekli.checked, basvuru_acik: alan.basvuru_acik.checked,
      enlem: sayi('enlem'), boylam: sayi('boylam'),
    };
  }

  // Etkinliği formdaki biçime çevirir. Bitiş girilmemişse API başlangıç + 2 saat döndürür; alan boş gösterilir.
  function etkinlikDegerleri(e) {
    const varsayilanBitis = new Date(e.bitis) - new Date(e.baslangic) === 2 * 36e5;
    return {
      baslik: e.baslik, kategori: e.kategori, konum_adi: e.konum_adi,
      baslangic: yerelSaat(e.baslangic), bitis: varsayilanBitis ? null : yerelSaat(e.bitis), aciklama: e.aciklama || null,
      katilim_formu_url: e.katilim_formu_url || null,
      katilim_onayi_gerekli: e.katilim_onayi_gerekli, basvuru_acik: e.basvuru_acik,
      enlem: e.enlem ?? null, boylam: e.boylam ?? null,
    };
  }

  // ---- Harita konumu: yerleşke seçimi ya da haritaya tıklama enlem ve boylamı doldurur.
  // Leaflet yüklenemezse (internet yok) harita gizlenir; yerleşke listesi ve sayı alanları çalışmaya devam eder.
  const YERLESKELER = [   // OpenStreetMap'ten alınan konumlar
    ['Tınaztepe Yerleşkesi', 38.3697, 27.2073],
    ['Dokuzçeşmeler Yerleşkesi', 38.3853, 27.1815],
    ['Buca Eğitim Fakültesi', 38.3872, 27.1668],
    ['Sağlık Yerleşkesi (İnciraltı)', 38.3945, 27.0341],
    ['Sabancı Kültür Sarayı', 38.4145, 27.1232],
  ];
  const yerleske = $('e-yerleske'), detay = form.querySelector('details');
  yerleske.add(new Option('Seçin', ''));
  YERLESKELER.forEach(([ad], i) => yerleske.add(new Option(ad, i)));
  let harita = null, isaret = null;

  function konumYaz(enlem, boylam) {
    alan.enlem.value = Number(enlem).toFixed(5);
    alan.boylam.value = Number(boylam).toFixed(5);
    haritayiEsle();
  }

  // Haritadaki işareti enlem/boylam alanlarıyla eşitler.
  function haritayiEsle(yakinlas) {
    if (!harita) return;
    const enlem = parseFloat(alan.enlem.value), boylam = parseFloat(alan.boylam.value);
    if (!(Math.abs(enlem) <= 90 && Math.abs(boylam) <= 180)) {
      if (isaret) { isaret.remove(); isaret = null; }
      if (yakinlas) harita.setView([38.41, 27.12], 11);
      return;
    }
    const yer = [enlem, boylam];
    if (isaret) isaret.setLatLng(yer);
    else {
      const ikon = L.divIcon({ className: 'konum-isareti', iconSize: [26, 26], iconAnchor: [13, 13] });
      isaret = L.marker(yer, { icon: ikon, draggable: true, title: 'Etkinlik konumu' }).addTo(harita);
      isaret.on('dragend', () => { const k = isaret.getLatLng(); yerleske.value = ''; konumYaz(k.lat, k.lng); });
    }
    if (yakinlas) harita.setView(yer, 16);
    else if (!harita.getBounds().contains(yer)) harita.panTo(yer);
  }

  // Harita yalnızca bölüm açılınca kurulur; kapalıyken boyutu hesaplanamaz.
  function haritayiHazirla() {
    if (!detay.open || !pencere.open) return;
    if (typeof L === 'undefined') { $('e-harita').hidden = true; $('harita-ipucu').hidden = true; return; }
    if (!harita) {
      harita = L.map('e-harita', { center: [38.41, 27.12], zoom: 11, scrollWheelZoom: false });
      L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>', maxZoom: 19,
      }).addTo(harita);
      harita.on('click', k => { yerleske.value = ''; konumYaz(k.latlng.lat, k.latlng.lng); });
    }
    harita.invalidateSize();
    haritayiEsle(true);
  }
  detay.addEventListener('toggle', haritayiHazirla);
  yerleske.addEventListener('change', () => {
    const y = YERLESKELER[yerleske.value];
    if (y && yerleske.value !== '') { konumYaz(y[1], y[2]); haritayiEsle(true); }
  });
  ['enlem', 'boylam'].forEach(ad => alan[ad].addEventListener('input', () => { yerleske.value = ''; haritayiEsle(); }));
  $('konum-sil').addEventListener('click', () => { yerleske.value = alan.enlem.value = alan.boylam.value = ''; haritayiEsle(true); });

  // ---- Fotoğraf: tür ve boyut gönderilmeden önce kontrol edilir (JPG/PNG/WEBP, en fazla 3 MB)
  const FOTO_NOT = 'JPG, PNG veya WEBP, en fazla 3 MB. Seçmezseniz kategoriye uygun varsayılan görsel kullanılır.';
  function fotoUyari(m) { const n = $('e-gorsel-not'); n.textContent = m || FOTO_NOT; n.style.color = m ? '#B3102B' : ''; n.setAttribute('role', m ? 'alert' : 'note'); }
  alan.gorsel.addEventListener('change', () => {
    const d = alan.gorsel.files[0];
    if (!d) { fotoUyari(''); return; }
    if (!['image/jpeg', 'image/png', 'image/webp'].includes(d.type)) { alan.gorsel.value = ''; fotoUyari('Yalnızca JPG, PNG veya WEBP dosyası seçebilirsiniz.'); return; }
    if (d.size > 3 * 1024 * 1024) { alan.gorsel.value = ''; fotoUyari('Fotoğraf en fazla 3 MB olabilir. Daha küçük bir dosya seçin.'); return; }
    fotoUyari('');
  });
  // Seçilen fotoğrafı yükler. Etkinlik zaten kaydedildiği için hata olursa pencere açık kalmaz, mesaj gösterilir.
  async function fotoYukle(etkinlikId) {
    const dosya = alan.gorsel.files[0];
    if (!dosya || etkinlikId == null) return;
    const govde = new FormData();
    govde.append('gorsel', dosya);
    try { await apiIstek('POST', `/events/${etkinlikId}/image`, govde); }
    catch (err) {
      bildir(err && err.durum === 503 ? 'Etkinlik kaydedildi ama fotoğraf yüklenemedi: sunucuda fotoğraf depolama ayarı eksik.'
        : 'Etkinlik kaydedildi ama fotoğraf yüklenemedi: ' + ((err && err.message) || 'bilinmeyen hata') + ' Düzenleyerek tekrar deneyebilirsiniz.');
      return false;
    }
    return true;
  }

  function pencereyiAc(e = null) {
    duzenlenen = e;
    form.reset();
    formHatalariniGoster(form, null);
    fotoUyari(e && e.gorsel_url ? 'Etkinliğin bir fotoğrafı var. Yenisini seçerseniz değişir. JPG, PNG veya WEBP, en fazla 3 MB.' : '');
    $('pencere-baslik').textContent = e ? 'Etkinliği düzenle' : 'Yeni etkinlik';
    if (e) {
      for (const [ad, deger] of Object.entries(etkinlikDegerleri(e))) {
        if (alan[ad].type === 'checkbox') alan[ad].checked = deger;
        else alan[ad].value = deger ?? '';
      }
    }
    detay.open = !!e && e.enlem != null;
    pencere.showModal();
    haritayiHazirla();   // bölüm zaten açıksa toggle olayı gelmez
    alan.baslik.focus();
  }

  $('vazgec').addEventListener('click', () => pencere.close());

  form.addEventListener('submit', ev => {
    ev.preventDefault();
    formuGonder(form, async () => {
      const yeni = formDegerleri();
      if (duzenlenen) {
        // Yalnızca değişen alanlar gönderilir; başlamış etkinliğin tarihine dokunmadan diğer bilgileri düzenlenebilir.
        const eski = etkinlikDegerleri(duzenlenen);
        const degisen = Object.fromEntries(Object.entries(yeni).filter(([ad, deger]) => deger !== eski[ad]));
        if (Object.keys(degisen).length) await apiIstek('PATCH', '/events/' + duzenlenen.id, degisen);
        const fotoTamam = await fotoYukle(duzenlenen.id);
        if (fotoTamam !== false) bildir('Etkinlik güncellendi.');
      } else {
        const olusan = await apiIstek('POST', '/events', Object.fromEntries(Object.entries(yeni).filter(([, deger]) => deger !== null)));
        const fotoTamam = await fotoYukle(olusan && olusan.id);
        if (fotoTamam !== false) bildir('Etkinlik eklendi ve yayına girdi.');
      }
      pencere.close();
      await kaydedildi();
    }, hataYakala);
  });

  return { ac: pencereyiAc };
}
