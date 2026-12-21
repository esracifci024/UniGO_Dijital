// Öğrenci profili (UNI-25): ad, fotoğraf, kapak, bölüm, sınıf ve ilgi alanlarını gösterir ve düzenletir.
// Gerçek veride ad, bölüm, sınıf ve ilgi alanları PATCH /students/me ile kaydedilir (UNI-67).
// Profil/kapak fotoğrafı veritabanında yok: bu tarayıcıda (localStorage) saklanır. Hakkımda alanı gizlidir.
const BOLUMLER = ['Yönetim Bilişim Sistemleri', 'İşletme', 'İktisat', 'Bilgisayar Mühendisliği', 'Elektrik-Elektronik Mühendisliği', 'Endüstri Mühendisliği', 'Makine Mühendisliği', 'İnşaat Mühendisliği', 'Tıp', 'Hukuk', 'Mimarlık', 'Güzel Sanatlar', 'Eğitim Bilimleri', 'Fen Fakültesi', 'Edebiyat Fakültesi', 'Diğer'];
const ILGI_ALANLARI = ['Yapay Zeka', 'Girişimcilik', 'Siber Güvenlik', 'Yazılım', 'Veri Bilimi', 'Müzik', 'Tiyatro', 'Fotoğraf', 'Spor', 'Kariyer', 'Sanat', 'Gönüllülük', 'Kitap', 'Oyun'];
const SINIF = { 'Hazırlık': 'Hazırlık', 1: '1. sınıf', 2: '2. sınıf', 3: '3. sınıf', 4: '4. sınıf', 5: '5. sınıf', 6: '6. sınıf', 'Yüksek Lisans': 'Yüksek Lisans' };

// Seçilen fotoğrafı küçültüp JPEG'e çevirir (tarayıcı depolaması küçük olduğu için). kare=true ise ortadan kare kırpar.
function fotoKucult(dosya, enBuyuk, kare) {
  return new Promise((coz, red) => {
    const fr = new FileReader();
    fr.onerror = () => red(new Error('okunamadi'));
    fr.onload = () => {
      const img = new Image();
      img.onerror = () => red(new Error('gorsel-degil'));
      img.onload = () => {
        let w = img.width, h = img.height, sx = 0, sy = 0;
        if (kare) { const m = Math.min(w, h); sx = (w - m) / 2; sy = (h - m) / 2; w = h = m; }
        const o = Math.min(1, enBuyuk / Math.max(w, h)), c = document.createElement('canvas');
        c.width = Math.round(w * o); c.height = Math.round(h * o);
        c.getContext('2d').drawImage(img, sx, sy, w, h, 0, 0, c.width, c.height);
        coz(c.toDataURL('image/jpeg', 0.85));
      };
      img.src = fr.result;
    };
    fr.readAsDataURL(dosya);
  });
}

(async function () {
  if (!girisYapildiMi()) { location.replace('../index.html'); return; }
  const $ = id => document.getElementById(id);
  const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const ogr = MOCK_OGRENCI;
  ogr.kayitli = await takvimIdleri();   // gerçek veride GET /students/me/calendar

  // Hakkımda veritabanında yok: gizli tutulur (fotoğraf ve kapak tarayıcıda saklanmaya devam eder)
  $('pf-bio').closest('label').style.display = 'none';
  $('pf-bio-goster').style.display = 'none';

  function profilKaydet(kismi) {
    let eski = {}; try { eski = JSON.parse(localStorage.getItem('unigo_profil')) || {}; } catch (_) {}
    const yeni = Object.assign(eski, kismi);
    try { localStorage.setItem('unigo_profil', JSON.stringify(yeni)); return true; } catch (_) { return false; }
  }
  function hataGoster(m) { const h = $('pf-hata'); h.textContent = m; h.hidden = !m; if (m) setTimeout(() => { h.hidden = true; }, 5000); }

  function ustYaz() {
    $('pf-avatar-ic').innerHTML = ogr.avatar ? `<img src="${ogr.avatar}" alt="Profil fotoğrafı">` : esc(ogr.ad.slice(0, 1).toLocaleUpperCase('tr-TR'));
    $('pf-ad').textContent = ogr.ad;
    $('pf-alt').textContent = `${ogr.bolum} · ${SINIF[ogr.sinif] || ''} · Dokuz Eylül Üniversitesi`;
    $('pf-bio-goster').textContent = ogr.bio || '';
    $('pf-kapak').style.backgroundImage = ogr.kapak ? `linear-gradient(rgba(4,10,61,.45), rgba(4,10,61,.7)), url(${ogr.kapak})` : '';
    $('pf-hero').classList.toggle('has-kapak', !!ogr.kapak);
    $('pf-kapak-sil').hidden = !ogr.kapak; $('pf-avatar-sil').hidden = !ogr.avatar;
    $('pf-kapak-btn').textContent = ogr.kapak ? '🖼 Kapağı değiştir' : '🖼 Kapak fotoğrafı ekle';
  }

  // ---- Fotoğraf ve kapak
  async function fotoSec(girdi, alan, enBuyuk, kare) {
    const dosya = girdi.files[0]; girdi.value = ''; if (!dosya) return;
    if (!dosya.type.startsWith('image/')) { hataGoster('Lütfen bir görsel dosyası seç.'); return; }
    try {
      const veri = await fotoKucult(dosya, enBuyuk, kare);
      if (!profilKaydet({ [alan]: veri })) { hataGoster('Fotoğraf kaydedilemedi, daha küçük bir görsel dene.'); return; }
      ogr[alan] = veri; ustYaz();
    } catch (_) { hataGoster('Bu dosya okunamadı, başka bir görsel dene.'); }
  }
  $('pf-avatar').addEventListener('click', () => $('pf-dosya-avatar').click());
  $('pf-kapak-btn').addEventListener('click', () => $('pf-dosya-kapak').click());
  $('pf-dosya-avatar').addEventListener('change', e => fotoSec(e.target, 'avatar', 256, true));
  $('pf-dosya-kapak').addEventListener('change', e => fotoSec(e.target, 'kapak', 1400, false));
  $('pf-avatar-sil').addEventListener('click', () => { profilKaydet({ avatar: '' }); ogr.avatar = ''; ustYaz(); });
  $('pf-kapak-sil').addEventListener('click', () => { profilKaydet({ kapak: '' }); ogr.kapak = ''; ustYaz(); });

  // ---- Form
  $('pf-ad-giris').value = ogr.ad;
  $('pf-bio').value = ogr.bio || '';
  const sayac = () => { $('pf-sayac').textContent = `${$('pf-bio').value.length}/160`; };
  $('pf-bio').addEventListener('input', sayac); sayac();
  $('pf-bolum').innerHTML = BOLUMLER.concat(BOLUMLER.includes(ogr.bolum) ? [] : [ogr.bolum]).map(b => `<option${b === ogr.bolum ? ' selected' : ''}>${esc(b)}</option>`).join('');
  $('pf-sinif').value = String(ogr.sinif);

  const secili = new Set(ogr.ilgi);
  const ilgiKutu = $('pf-ilgi');
  ilgiKutu.innerHTML = ILGI_ALANLARI.concat([...secili].filter(x => !ILGI_ALANLARI.includes(x))).map(i => `<button type="button" data-i="${esc(i)}" aria-pressed="${secili.has(i)}">${esc(i)}</button>`).join('');
  ilgiKutu.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    const ad = b.dataset.i, acik = !secili.has(ad);   // Türkçe değer data-i'de; görünen metin dile göre değişebilir
    acik ? secili.add(ad) : secili.delete(ad);
    b.setAttribute('aria-pressed', String(acik));
  });

  $('pf-form').addEventListener('submit', async e => {
    e.preventDefault();
    const ad = $('pf-ad-giris').value.trim();
    if (!ad) { $('pf-not').textContent = 'Ad boş olamaz.'; $('pf-ad-giris').focus(); return; }
    const yeni = { ad, bio: $('pf-bio').value.trim(), bolum: $('pf-bolum').value, sinif: $('pf-sinif').value, ilgi: [...secili] };
    if (!USE_MOCK) {
      try {
        const k = await apiIstek('PATCH', '/students/me', { ad, bolum: yeni.bolum, sinif: yeni.sinif, ilgi_alanlari: yeni.ilgi });
        const o = oturum();   // oturumdaki bilgiler de güncellensin (menü, karşılama, sonraki sayfalar)
        if (o) oturumuKaydet(o.token, { ...o.kullanici, ad, bolum: yeni.bolum, sinif: yeni.sinif, ilgi_alanlari: yeni.ilgi, ...(k && typeof k === 'object' ? k : {}) });
      } catch (err) { $('pf-not').textContent = err.message || 'Profil kaydedilemedi, tekrar dene.'; return; }
      Object.assign(ogr, yeni);
    } else { Object.assign(ogr, yeni); profilKaydet(yeni); }
    ustYaz(); ozetYaz(); $('pf-not').textContent = 'Profilin güncellendi ✓';
    setTimeout(() => { $('pf-not').textContent = ''; }, 3000);
  });

  // ---- Topluluk / etkinlik listeleri, özet ve rozetler
  const liste = (el, dizi, bos) => { el.innerHTML = dizi.length ? dizi.join('') : `<li class="bos">${bos}</li>`; };
  liste($('pf-uyelik'), ogr.uyelikler.map(t => `<li>${esc(t)}</li>`), 'Henüz bir topluluğa üye değilsin.');
  $('pf-topluluk').hidden = !USE_MOCK && !ogr.uyelikler.length && !ogr.bekleyen.length;   // gerçek veride üyelik henüz yok
  liste($('pf-bekleyen'), ogr.bekleyen.map(t => `<li>${esc(t)}<small>Onay bekliyor</small></li>`), 'Bekleyen başvurun yok.');

  let etkinlikler = [];
  try { etkinlikler = await apiGet('/events'); } catch (_) {}
  const kayitEtk = etkinlikler.filter(e => ogr.kayitli.includes(e.id)).sort((a, b) => a.baslangic.localeCompare(b.baslangic));
  liste($('pf-etkinlik'), kayitEtk.map(e => `<li><a href="etkinlik-detay.html?id=${e.id}">${esc(e.baslik)}<small>${new Date(e.baslangic).toLocaleDateString('tr-TR', { day: 'numeric', month: 'long' })} · ${esc(e.konum_adi)}</small></a></li>`), 'Henüz kayıtlı olduğun etkinlik yok.');

  function ozetYaz() {
    const simdi = Date.now(), gelecek = kayitEtk.filter(e => e.durum !== 'tamamlandı');
    $('pf-istatistik').innerHTML = [
      ...(USE_MOCK || ogr.uyelikler.length ? [['🎓', ogr.uyelikler.length, 'üye olduğum topluluk']] : []), ['🎟', ogr.kayitli.length, 'kayıtlı etkinlik'],
      ['✨', ogr.ilgi.length, 'ilgi alanı'], ['📅', etkinlikler.filter(e => e.durum !== 'tamamlandı' && new Date(e.baslangic) - simdi < 7 * 864e5).length, 'etkinlik bu hafta']
    ].map(([ic, n, ad]) => `<div class="pf-stat"><span class="ic" aria-hidden="true">${ic}</span><div><b>${n}</b><span>${ad}</span></div></div>`).join('');

    const s = $('pf-siradaki');
    if (gelecek.length) {
      const e = gelecek[0], gun = Math.ceil((new Date(e.baslangic) - simdi) / 864e5);
      s.hidden = false;
      s.innerHTML = `<h2>Sıradaki etkinliğin</h2><b>${esc(e.baslik)}</b><p>${esc(e.konum_adi)}</p><span class="gun">${e.durum === 'devam ediyor' ? 'Şu an devam ediyor' : gun <= 0 ? 'Bugün' : gun + ' gün sonra'}</span><a href="etkinlik-detay.html?id=${e.id}">Detay →</a>`;
    } else s.hidden = true;
  }
  ustYaz(); ozetYaz();
})();
