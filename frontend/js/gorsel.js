// Etkinlik görselleri (UNI-71): API'den gelen gorsel_url gösterilir; yoksa ya da yüklenemezse kategoriye göre varsayılan görsel.
// Varsayılan görseller assets/etkinlik/ altındadır; /pages/ içindeki sayfalardan ../ ile, ana sayfadan doğrudan erişilir.
const GORSEL_KOK = location.pathname.indexOf('/pages/') > -1 ? '../' : '';
const GORSEL_VARSAYILAN = { 'konferans': 'konferans', 'seminer': 'seminer', 'konser': 'konser', 'atölye': 'atolye', 'etkinlik': 'etkinlik' };

function gorselVarsayilan(e) {
  const kategori = String((e && e.kategori) || '').toLocaleLowerCase('tr');
  return GORSEL_KOK + 'assets/etkinlik/' + (GORSEL_VARSAYILAN[kategori] || 'etkinlik') + '.svg';
}

// Yalnızca http(s) adresleri kabul edilir.
function gorselAdresi(e) {
  const u = e && e.gorsel_url;
  return typeof u === 'string' && /^https?:\/\//i.test(u) ? u : gorselVarsayilan(e);
}

// Var olan bir <img> öğesine görseli verir; yüklenemezse varsayılana döner.
function gorselAyarla(img, e) {
  const varsayilan = gorselVarsayilan(e);
  img.onerror = () => { img.onerror = null; img.src = varsayilan; };
  img.src = gorselAdresi(e);
}

// Kart kapağı için <img> metni (liste sayfaları innerHTML ile çizer).
function gorselImg(e, sinif) {
  const v = gorselVarsayilan(e);
  return `<img class="${sinif}" src="${gorselAdresi(e).replace(/"/g, '&quot;')}" alt="" loading="lazy" onerror="this.onerror=null;this.src='${v}'">`;
}
