// Bildirimler (UNI-25): topluluk duyuruları + kayıtlı etkinlikler için hatırlatmalar.
// Okundu bilgisi şimdilik tarayıcıda tutulur; backend hazır olunca GET/PATCH /notifications'a bağlanır.
(async function () {
  if (!girisYapildiMi()) { location.replace('../index.html'); return; }
  const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const KEY = 'unigo_okunan';
  const okunanlar = new Set(((() => { try { return JSON.parse(localStorage.getItem(KEY)); } catch (_) { return []; } })()) || []);
  const kaydet = () => { try { localStorage.setItem(KEY, JSON.stringify([...okunanlar])); } catch (_) {} };

  let etkinlikler = [];
  try { etkinlikler = await apiGet('/events'); } catch (_) {}
  let kayitli = await takvimIdleri();   // gerçek veride GET /students/me/calendar
  try { kayitli = kayitli.concat(JSON.parse(localStorage.getItem('unigo_basvurular')) || []); } catch (_) {}

  const simdi = Date.now();
  const hatirlatmalar = etkinlikler
    .filter(e => kayitli.includes(e.id) && e.durum !== 'tamamlandı')
    .map(e => ({ id: 'h' + e.id, tur: 'hatirlatma', baslik: e.baslik, metin: `${e.konum_adi} · ${new Date(e.baslangic).toLocaleString('tr-TR', { day: 'numeric', month: 'long', hour: '2-digit', minute: '2-digit' })}`, tarih: e.baslangic, link: 'etkinlik-detay.html?id=' + e.id, ek: 'Kayıtlı olduğun etkinlik yaklaşıyor' }));
  const duyurular = MOCK_DUYURULAR.map(d => ({ id: 'd' + d.id, tur: 'duyuru', baslik: d.topluluk, metin: d.baslik, tarih: d.tarih, link: null, ek: null }));
  const hepsi = duyurular.concat(hatirlatmalar).sort((a, b) => new Date(b.tarih) - new Date(a.tarih));

  let sekme = 'hepsi';
  const kutu = document.getElementById('bd-liste');
  const gecenSure = iso => { const fark = (new Date(iso) - simdi) / 864e5; if (fark > 0) return fark < 1 ? 'Bugün' : Math.ceil(fark) + ' gün sonra'; const g = Math.floor(-fark); return g <= 0 ? 'Bugün' : g === 1 ? 'Dün' : g + ' gün önce'; };

  function ciz() {
    const liste = hepsi.filter(b => sekme === 'hepsi' || b.tur === sekme);
    const okunmamis = hepsi.filter(b => !okunanlar.has(b.id)).length;
    document.getElementById('bd-ozet').textContent = okunmamis ? `${okunmamis} okunmamış bildirimin var.` : 'Tüm bildirimleri okudun.';
    kutu.innerHTML = liste.length ? liste.map(b => {
      const ic = `<span class="bd-simge" aria-hidden="true">${b.tur === 'duyuru' ? '📣' : '⏰'}</span>
        <div class="bd-govde"><b>${esc(b.baslik)}</b><p>${esc(b.metin)}</p><small>${b.ek ? esc(b.ek) + ' · ' : ''}${gecenSure(b.tarih)}</small></div>`;
      const sinif = `bd-oge ${b.tur}${okunanlar.has(b.id) ? '' : ' okunmamis'}`;
      const dugme = okunanlar.has(b.id) ? '' : `<button type="button" class="bd-okundu" data-id="${b.id}">Okundu</button>`;
      return b.link ? `<div class="${sinif}"><a class="bd-govde-link" href="${b.link}" style="display:flex;gap:1rem;flex:1;text-decoration:none;color:inherit">${ic}</a>${dugme}</div>` : `<div class="${sinif}">${ic}${dugme}</div>`;
    }).join('') : '<p class="bd-bos">Bu başlıkta bildirim yok.</p>';
  }
  kutu.addEventListener('click', e => { const b = e.target.closest('.bd-okundu'); if (!b) return; okunanlar.add(b.dataset.id); kaydet(); ciz(); });
  document.getElementById('bd-hepsi').addEventListener('click', () => { hepsi.forEach(b => okunanlar.add(b.id)); kaydet(); ciz(); });
  document.querySelector('.bd-sekme').addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    sekme = b.dataset.t;
    document.querySelectorAll('.bd-sekme button').forEach(x => x.setAttribute('aria-selected', String(x === b)));
    ciz();
  });
  ciz();
})();
