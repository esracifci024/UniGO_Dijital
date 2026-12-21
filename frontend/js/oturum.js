// Gerçek API ile konuşan ortak katman (UNI-27): giriş sayfası ve yönetim panelleri kullanır.
// api.js (API_BASE) ve layout.js (oturum, oturumuKapat) dosyalarından sonra yüklenir.
// Örnek veri ayarından (api.js, USE_MOCK) etkilenmez; buradaki istekler her zaman backend'e gider.

// Role göre girişten sonra gidilecek sayfa.
const ROL_SAYFASI = { ogrenci: 'ogrenci-ana.html', topluluk: 'topluluk-paneli.html', sks: 'sks-paneli.html' };

function oturumuKaydet(token, kullanici) {
  localStorage.setItem('unigo_oturum', JSON.stringify({ token, kullanici }));
  const ornekti = localStorage.getItem('unigo_ornek');
  ['unigo_giris', 'unigo_ornek'].forEach(a => localStorage.removeItem(a));   // gerçek giriş, örnek veri denemesini bitirir
  // Öğrenci sayfaları profil ve başvuruları şimdilik tarayıcıda tutuyor; aynı bilgisayarda
  // başka bir öğrenci giriş yaparsa öncekinin (ya da örnek verinin) bilgilerini görmesin.
  if (kullanici.rol === 'ogrenci' && (ornekti || localStorage.getItem('unigo_son_ogrenci') !== String(kullanici.id))) {
    ['unigo_profil', 'unigo_basvurular', 'unigo_iptaller', 'unigo_okunan'].forEach(a => localStorage.removeItem(a));
    localStorage.setItem('unigo_son_ogrenci', String(kullanici.id));
  }
}

// API hatası: ekranda gösterilecek Türkçe mesaj (message) ve alan bazlı hatalar (hatalar).
class ApiHatasi extends Error {
  constructor(durum, govde) {
    super((govde && govde.detail) || 'Bir hata oluştu. Lütfen tekrar deneyin.');
    this.durum = durum;
    this.hatalar = (govde && govde.hatalar) || [];
  }
}

// body FormData ise (dosya yükleme) olduğu gibi gönderilir, değilse JSON'a çevrilir.
// dosya: true ise yanıt JSON yerine Blob olarak döner (rapor indirme, belge açma).
async function apiIstek(method, path, body, { dosya = false } = {}) {
  const headers = {};
  const o = oturum();
  if (o) headers.Authorization = 'Bearer ' + o.token;
  const json = body !== undefined && !(body instanceof FormData);
  if (json) headers['Content-Type'] = 'application/json';
  let res;
  try {
    res = await fetch(API_BASE + path, { method, headers, body: json ? JSON.stringify(body) : body });
  } catch {
    throw new ApiHatasi(0, { detail: 'Sunucuya ulaşılamadı. Biraz sonra tekrar deneyin.' });
  }
  if (res.status === 204) return null;
  if (res.ok && dosya) return res.blob();
  const govde = await res.json().catch(() => null);
  if (!res.ok) {
    if (res.status === 401 && o) oturumuKapat();   // süresi dolan ya da geçersiz token
    throw new ApiHatasi(res.status, govde);
  }
  return govde;
}

// HTML'e yazılacak metinleri kaçırır (kullanıcı girdisi sayfada kod olarak çalışmasın).
function esc(s) {
  return String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}

// Formdaki eski hataları temizler; alan hatalarını ilgili alanın (.field) altına, alanı olmayan
// mesajı formun .alert.error kutusuna yazar. Alan adları API'deki adlarla aynı (name="...").
function formHatalariniGoster(form, hata) {
  form.querySelectorAll('.alan-hata').forEach(el => el.remove());
  form.querySelectorAll('.field.error').forEach(el => el.classList.remove('error'));
  form.querySelectorAll('[aria-invalid]').forEach(el => el.removeAttribute('aria-invalid'));
  const kutu = form.querySelector('.alert.error');
  kutu.hidden = true;
  kutu.textContent = '';
  if (!hata) return;

  const genel = [];
  for (const h of hata.hatalar) {
    const girdi = h.alan && form.elements[h.alan];
    const alan = girdi && girdi.closest && girdi.closest('.field');
    if (!alan) { genel.push(h.mesaj); continue; }
    girdi.setAttribute('aria-invalid', 'true');
    alan.classList.add('error');
    const kapali = alan.closest('details');
    if (kapali) kapali.open = true;
    const p = document.createElement('span');
    p.className = 'hint alan-hata';
    p.textContent = h.mesaj;
    alan.appendChild(p);
  }
  if (!hata.hatalar.length) genel.push(hata.message);
  if (genel.length) {
    kutu.textContent = genel.join(' ');
    kutu.hidden = false;
  }
  const ilk = form.querySelector('[aria-invalid="true"]');
  if (ilk) ilk.focus(); else kutu.scrollIntoView({ block: 'nearest' });
}

// Formu gönderirken düğmeyi kilitler, hatayı formda gösterir.
async function formuGonder(form, islem, hataYakala = () => false) {
  const buton = form.querySelector('[type="submit"]');
  formHatalariniGoster(form, null);
  buton.disabled = true;
  try {
    await islem();
  } catch (hata) {
    if (!hataYakala(hata)) formHatalariniGoster(form, hata instanceof ApiHatasi ? hata : new ApiHatasi(0, null));
  } finally {
    buton.disabled = false;
  }
}

// Kısa süreli mesaj (ekran okuyucular da duyar).
function bildir(mesaj) {
  let el = document.getElementById('bildirim');
  if (!el) {
    el = document.createElement('div');
    el.id = 'bildirim';
    el.className = 'bildirim';
    el.setAttribute('role', 'status');
    document.body.appendChild(el);
  }
  el.textContent = mesaj;
  el.classList.add('gorunur');
  clearTimeout(el._zaman);
  el._zaman = setTimeout(() => el.classList.remove('gorunur'), 3000);
}

// 401: oturumun süresi dolmuş; giriş sayfasına gönderir. Formlarda hataYakala olarak da kullanılır.
function oturumBitti(hata) {
  if (hata.durum !== 401) return false;
  location.href = 'giris.html?oturum=bitti';
  return true;
}

// ---- Panellerin ortak gösterim yardımcıları
const DURUM = { 'yaklaşan': ['Yaklaşan', 'yaklasan'], 'devam ediyor': ['Devam Ediyor', 'devam'], 'tamamlandı': ['Tamamlandı', 'tamamlandi'] };
const tarihYaz = iso => new Date(iso).toLocaleString('tr-TR', { timeZone: 'Europe/Istanbul', day: 'numeric', month: 'long', year: 'numeric', hour: '2-digit', minute: '2-digit' });
// confirm() penceresi sayfanın parçası olmadığından i18n.js onu kendiliğinden çeviremez.
const dilde = metin => (document.documentElement.lang === 'en' && window.unigoCevir ? window.unigoCevir(metin) : metin);

// role="tab" düğmelerini çalışır hale getirir (ok tuşları dahil); bir sekmeyi açan işlevi döndürür.
function sekmeleriKur() {
  const sekmeler = [...document.querySelectorAll('[role="tab"]')];
  function sekmeAc(sekme) {
    for (const s of sekmeler) {
      const secili = s === sekme;
      s.setAttribute('aria-selected', String(secili));
      s.tabIndex = secili ? 0 : -1;
      document.getElementById(s.getAttribute('aria-controls')).hidden = !secili;
    }
  }
  sekmeler.forEach((s, i) => {
    s.addEventListener('click', () => sekmeAc(s));
    s.addEventListener('keydown', e => {
      const yon = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
      if (!yon) return;
      const sonraki = sekmeler[(i + yon + sekmeler.length) % sekmeler.length];
      sekmeAc(sonraki);
      sonraki.focus();
    });
  });
  return sekmeAc;
}
