// Takvim (UNI-25). Etkinlikleri aylık ızgarada gösterir; tıklanan günün etkinlikleri sağda listelenir.
const GUN_MS = 86400000;
(async function () {
  if (!girisYapildiMi()) { location.replace('../index.html'); return; }
  const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const anahtar = d => d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');

  let etkinlikler = [], yuklenemedi = false;
  try { etkinlikler = await apiGet('/events'); } catch (e) { yuklenemedi = true; }
  // Takvime kaydedilen etkinlikler (UNI-65): gerçek veride GET /students/me/calendar, örnek veride tarayıcıdan.
  let kayitli = MOCK_OGRENCI.kayitli;
  const takvimIdleri = liste => (Array.isArray(liste) ? liste : [])
    .map(x => typeof x === 'number' ? x : x && (x.id ?? x.etkinlik_id ?? x.event_id ?? (x.etkinlik && x.etkinlik.id)))
    .filter(x => x != null).map(Number);
  if (USE_MOCK) { try { kayitli = kayitli.concat(JSON.parse(localStorage.getItem('unigo_takvim_ornek')) || []); } catch (_) {} }
  else {
    try {
      const yanit = await fetch(API_BASE + '/students/me/calendar', { headers: { Authorization: 'Bearer ' + oturum().token } });
      if (yanit.status === 401) oturumuKapat();
      else if (yanit.ok) kayitli = takvimIdleri(await yanit.json());
    } catch (_) {}
  }

  const tur = e => e.durum === 'tamamlandı' ? 'bitti' : kayitli.includes(e.id) ? 'kayitli' : e.durum === 'devam ediyor' ? 'devam' : 'yaklasan';
  const RENK = { bitti: '#9AA3C7', kayitli: '#0A1680', devam: '#F1B94C', yaklasan: '#FB2943' };
  const gunlere = {};
  etkinlikler.forEach(e => (gunlere[anahtar(new Date(e.baslangic))] = gunlere[anahtar(new Date(e.baslangic))] || []).push(e));

  const bugun = new Date();
  let gorunen = new Date(bugun.getFullYear(), bugun.getMonth(), 1);
  let secili = anahtar(bugun);
  const izgara = document.getElementById('tk-izgara');

  function ciz() {
    document.getElementById('tk-baslik').textContent = gorunen.toLocaleDateString('tr-TR', { month: 'long', year: 'numeric' });
    const ilk = new Date(gorunen), kayma = (ilk.getDay() + 6) % 7;          // hafta Pazartesi başlar
    const bas = new Date(ilk.getTime() - kayma * GUN_MS + 3600000);
    let html = '';
    for (let i = 0; i < 42; i++) {
      const g = new Date(bas.getFullYear(), bas.getMonth(), bas.getDate() + i), k = anahtar(g), liste = gunlere[k] || [];
      if (i >= 35 && g.getMonth() !== gorunen.getMonth()) break;
      html += `<button type="button" class="tk-hucre${g.getMonth() !== gorunen.getMonth() ? ' baska' : ''}${k === anahtar(bugun) ? ' bugun' : ''}${k === secili ? ' secili' : ''}" data-g="${k}" aria-label="${g.getDate()} ${g.toLocaleDateString('tr-TR', { month: 'long' })}, ${liste.length} etkinlik">
        <span class="no">${g.getDate()}</span>
        <span class="tk-noktalar">${liste.map(e => `<i class="tk-nokta" style="background:${RENK[tur(e)]}"></i>`).join('')}</span>
        ${liste.length ? `<span class="tk-sayi">${liste.length} etkinlik</span>` : ''}</button>`;
    }
    izgara.innerHTML = html;
    yan();
  }
  function yan() {
    const [y, m, d] = secili.split('-').map(Number), g = new Date(y, m - 1, d), liste = gunlere[secili] || [];
    document.getElementById('tk-gun-baslik').textContent = g.toLocaleDateString('tr-TR', { weekday: 'long', day: 'numeric', month: 'long' });
    document.getElementById('tk-gun-liste').innerHTML = liste.length
      ? liste.sort((a, b) => a.baslangic.localeCompare(b.baslangic)).map(e => `<a class="tk-olay ${tur(e)}" href="etkinlik-detay.html?id=${e.id}"><b>${esc(e.baslik)}${tur(e) === 'kayitli' ? ' <em class="tk-kayit">Kayıtlısın ✓</em>' : ''}</b>
          <span>${new Date(e.baslangic).toLocaleTimeString('tr-TR', { hour: '2-digit', minute: '2-digit' })} · ${esc(e.konum_adi)}</span><span>${esc(e.topluluk)}</span></a>`).join('')
      : `<p class="tk-yok">${yuklenemedi ? 'Etkinlikler yüklenemedi. Sayfayı yenileyip tekrar deneyin.' : 'Bu gün için etkinlik yok.'}</p>`;
  }
  izgara.addEventListener('click', e => { const b = e.target.closest('.tk-hucre'); if (!b) return; secili = b.dataset.g; const [y, m] = secili.split('-').map(Number); if (m - 1 !== gorunen.getMonth()) gorunen = new Date(y, m - 1, 1); ciz(); });
  document.getElementById('tk-onceki').onclick = () => { gorunen = new Date(gorunen.getFullYear(), gorunen.getMonth() - 1, 1); ciz(); };
  document.getElementById('tk-sonraki').onclick = () => { gorunen = new Date(gorunen.getFullYear(), gorunen.getMonth() + 1, 1); ciz(); };
  document.getElementById('tk-bugun').onclick = () => { gorunen = new Date(bugun.getFullYear(), bugun.getMonth(), 1); secili = anahtar(bugun); ciz(); };
  ciz();
})();
