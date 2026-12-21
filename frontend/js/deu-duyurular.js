// Dokuz Eylül etkinlik ve duyuruları (UNI-63): öğrenci ana sayfasında da gösterilir.
// Veri backend'in GET /api/v1/duyurular uç noktasından gelir.
(function () {
  const liste = document.getElementById('deu-duyurular'), filtre = document.getElementById('deu-filtre'), daha = document.getElementById('deu-daha');
  if (!liste) return;
  const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const ETIKET = { egitim: 'Eğitim', kariyer: 'Kariyer', kultur_sanat: 'Kültür ve Sanat', spor: 'Spor', eglence: 'Eğlence' };
  const ADIM = 6;
  let hepsi = [], secili = '', gorunen = ADIM;
  const gun = d => new Date(d + 'T00:00:00Z').toLocaleDateString('tr-TR', { timeZone: 'UTC', day: 'numeric', month: 'long', year: 'numeric' });
  const tarihAraligi = d => d.bitis_tarihi && d.bitis_tarihi !== d.baslangic_tarihi ? gun(d.baslangic_tarihi) + ' – ' + gun(d.bitis_tarihi) : gun(d.baslangic_tarihi);
  const guvenliLink = u => /^https?:\/\//i.test(u || '') ? u : '';
  const bugun = new Date().toISOString().slice(0, 10);
  const bitti = d => (d.bitis_tarihi || d.baslangic_tarihi) < bugun;
  const kisalt = (t, n) => t && t.length > n ? t.slice(0, n).replace(/\s+\S*$/, '') + '…' : (t || '');

  function ciz() {
    const sec = hepsi.filter(d => !secili || d.kategori === secili);
    if (!sec.length) { liste.innerHTML = '<div class="empty">Bu kategoride duyuru yok.</div>'; daha.hidden = true; return; }
    liste.innerHTML = sec.slice(0, gorunen).map(d => {
      const link = guvenliLink(d.kaynak_link);
      return `<article class="dy-kart${bitti(d) ? ' bitti' : ''}">
        <div class="row"><span class="badge dy-kat">${esc(ETIKET[d.kategori] || d.kategori)}</span>${bitti(d) ? '<span class="badge tamamlandi">Tamamlandı</span>' : ''}</div>
        <h3>${esc(d.baslik)}</h3>
        <div class="meta">${esc(tarihAraligi(d))}</div>
        ${d.yer ? `<div class="meta">${esc(d.yer)}</div>` : ''}
        ${d.aciklama ? `<p>${esc(kisalt(d.aciklama, 140))}</p>` : ''}
        <div class="dy-ayrinti">${d.duzenleyen ? `<span class="meta">${esc(d.duzenleyen)}</span>` : '<span></span>'}${link ? `<a href="${esc(link)}" target="_blank" rel="noopener noreferrer">Kaynağa git</a>` : ''}</div>
      </article>`;
    }).join('');
    daha.hidden = sec.length <= gorunen;
  }

  function filtreCiz() {
    const kategoriler = [...new Set(hepsi.map(d => d.kategori))].filter(Boolean);
    if (kategoriler.length < 2) { filtre.hidden = true; return; }
    filtre.hidden = false;
    filtre.innerHTML = ['', ...kategoriler].map(k => `<button type="button" class="chip dy-chip" data-k="${esc(k)}" aria-pressed="${k === secili}">${k ? esc(ETIKET[k] || k) : 'Tümü'}</button>`).join('');
  }

  filtre.addEventListener('click', e => {
    const b = e.target.closest('[data-k]'); if (!b) return;
    secili = b.dataset.k; gorunen = ADIM; filtreCiz(); ciz();
  });
  daha.addEventListener('click', () => { gorunen += ADIM; ciz(); });

  (async function () {
    if (typeof USE_MOCK !== 'undefined' && USE_MOCK) { liste.innerHTML = '<div class="empty">Duyurular için backend gerekli.</div>'; return; }
    try {
      const res = await fetch(API_BASE + '/duyurular');
      if (!res.ok) throw new Error(res.status);
      const veri = await res.json();
      hepsi = veri.sort((a, b) => bitti(a) - bitti(b)
        || (bitti(a) ? b.baslangic_tarihi.localeCompare(a.baslangic_tarihi) : a.baslangic_tarihi.localeCompare(b.baslangic_tarihi)));
      if (!hepsi.length) { liste.innerHTML = '<div class="empty">Henüz duyuru yok.</div>'; return; }
      filtreCiz(); ciz();
    } catch (err) {
      liste.innerHTML = '<div class="empty">Duyurular yüklenemedi. Sayfayı yenileyip tekrar deneyin.</div>';
    }
  })();
})();
