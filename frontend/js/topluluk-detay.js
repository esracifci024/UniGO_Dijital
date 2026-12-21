// Topluluk bilgi sayfası (UNI-72). Adres: topluluk-detay.html?id=7
// Üstte fotoğraf, altında açıklama, üyelik başvurusu ve topluluğun yayındaki etkinlikleri. Giriş gerekmez.
(async function () {
  renderNav('topluluklar');
  const $ = id => document.getElementById(id);
  const id = Number(new URLSearchParams(location.search).get('id'));

  let t;
  try {
    if (!id) throw { durum: 404 };
    t = await getCommunity(id);
  } catch (hata) {
    $('td-yok').textContent = hata.durum === 404 || hata.durum === 422
      ? 'Topluluk bulunamadı.' : 'Topluluk yüklenemedi. Sayfayı yenileyip tekrar deneyin.';
    return;
  }

  document.title = t.ad + ' – UniGo';
  $('td-ad').textContent = t.ad;

  // ---- Fotoğraf: yoksa ya da açılmazsa baş harfler
  const foto = $('td-foto');
  function harfler() {
    foto.innerHTML = '<span class="td-harf" aria-hidden="true"></span>';
    foto.firstChild.textContent = t.ad.split(' ').filter(Boolean).slice(0, 2).map(k => k[0].toLocaleUpperCase('tr-TR')).join('');
  }
  const logoUrl = logoAdresi(t.logo_url);
  if (logoGecerli(logoUrl)) {
    const arka = new Image(), img = new Image();
    arka.className = 'td-arka'; arka.alt = '';
    img.alt = t.ad;
    img.onerror = () => { foto.classList.remove('logolu'); harfler(); };
    arka.src = img.src = logoUrl;
    foto.classList.add('logolu');
    foto.append(arka, img);
  } else harfler();

  // ---- Açıklama: "İletişim: ..." kısmı ayrılır, web adresleri ve e-posta tıklanabilir olur
  const metin = (t.aciklama || '').trim();
  const kes = metin.search(/İletişim\s*:/i);
  const ana = (kes >= 0 ? metin.slice(0, kes) : metin).trim();
  const iletisim = kes >= 0 ? metin.slice(kes).replace(/^İletişim\s*:\s*/i, '').trim() : '';
  const baglanti = d => {
    const v = d.trim();
    if (/^https?:\/\//i.test(v)) return `<a href="${esc(v)}" target="_blank" rel="noopener noreferrer">${esc(v)}</a>`;
    if (/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v)) return `<a href="mailto:${esc(v)}">${esc(v)}</a>`;
    return esc(v);
  };
  $('td-aciklama').textContent = ana || (iletisim ? '' : 'Topluluk henüz bir açıklama eklememiş.');
  $('td-aciklama').hidden = !$('td-aciklama').textContent;
  if (iletisim) {
    const satirlar = iletisim.split(/\s*[·|]\s*/).filter(Boolean).map((parca, i) => {
      const m = parca.match(/^(Instagram|Web|Twitter|X|LinkedIn|Facebook|YouTube|E-?posta|Telefon)\s*:\s*(.+)$/i);
      const etiket = m ? m[1] : (parca.includes('@') ? 'E-posta' : 'İletişim');
      return `<li><span>${esc(etiket)}</span>${baglanti(m ? m[2] : parca)}</li>`;
    });
    $('td-iletisim').innerHTML = '<h2>İletişim</h2><ul>' + satirlar.join('') + '</ul>';
    $('td-iletisim').hidden = false;
  }

  // ---- Üyelik: topluluğun kendi formu (basvuru_url)
  const form = /^https?:\/\//i.test(t.basvuru_url || '') ? t.basvuru_url : '';
  $('td-uyelik-metin').textContent = form
    ? 'Topluluğun üyelik formu yeni sekmede açılır. Başvurunu topluluk değerlendirir.'
    : 'Topluluk henüz üyelik formu eklememiş.';
  if (form) { $('td-uyelik').href = form; $('td-uyelik').hidden = false; }

  // ---- Etkinlikler: yaklaşan ve devam edenler üstte, tamamlananlar altta (en yenisi önce)
  const bitti = e => e.durum === 'tamamlandı';
  const etkinlikler = [...t.etkinlikler].sort((a, b) => bitti(a) - bitti(b)
    || (bitti(a) ? b.baslangic.localeCompare(a.baslangic) : a.baslangic.localeCompare(b.baslangic)));
  $('td-etkinlikler').innerHTML = etkinlikler.map(e => `<article class="card">
      <div class="cover has-img">${gorselImg(e, 'cover-img')}<span>${esc(e.kategori)}</span></div>
      <div class="body">
        <span class="badge ${DURUM[e.durum][1]}">${DURUM[e.durum][0]}</span>
        <h3>${esc(e.baslik)}</h3>
        <div class="meta">${tarihYaz(e.baslangic)}</div>
        <div class="meta">${esc(e.konum_adi)}</div>
        <a class="detay" href="etkinlik-detay.html?id=${encodeURIComponent(e.id)}">Detay →</a>
      </div>
    </article>`).join('') || '<div class="empty">Topluluğun yayında etkinliği yok.</div>';

  $('td-yok').hidden = true;
  $('td-icerik').hidden = false;
})();
