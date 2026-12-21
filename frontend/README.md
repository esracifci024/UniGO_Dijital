# UniGo Dijital – Ön Yüz

## Teknoloji
- HTML, CSS, JavaScript (framework yok)
- Harita: Leaflet.js (UNI-26)
- Fontlar: Poppins (başlık), Inter (metin) – Google Fonts
- Backend: FastAPI (`/api/v1`). Sayfalar gerçek veriyi gösterir; backend olmadan denemek için adrese `?ornek=1` ekleyin

## Klasör yapısı
```
frontend/
├── pages/    # her ekran bir .html dosyası (etkinlikler.html, tasarim.html ...)
├── css/      # style.css: renkler, tipografi, bileşenler, responsive
├── js/       # api.js (API/mock katmanı), layout.js (üst menü)
├── i18n/     # TR/EN dil dosyaları (P3, sunum sonrası)
└── assets/   # logo, ikonlar
```

## Çalıştırma
VS Code'da `frontend/pages/etkinlikler.html` → sağ tık → **Open with Live Server**.

Live Server yoksa depo kökünde aşağıdaki komutu çalıştırıp `http://localhost:5500/pages/etkinlikler.html` adresine gidin:

```powershell
py -3 -m http.server 5500 --directory frontend
```

Tüm bileşenleri görmek için `pages/tasarim.html` dosyasını açın. Renk, yazı ve boşluk kuralları `docs/tasarim-rehberi.md` dosyasında.

## Backend bağlantısı
Backend `http://127.0.0.1:8000/api/v1` adresinde çalışır. CORS ayarları varsayılan olarak 5500 (Live Server) ve 5173 (Vite) portlarına izin verir. Uç noktaların listesi ana README'de.

## Giriş ve oturum
- `pages/giris.html`: giriş, öğrenci kaydı ve topluluk başvurusu. `?kayit=ogrenci` ve `?kayit=topluluk` ilgili kayıt formunu doğrudan açar. Öğrenci `ogrenci-ana.html`, topluluk `topluluk-paneli.html`, SKS `sks-paneli.html` sayfasına yönlenir.
- `pages/topluluk-paneli.html`: topluluk profili ile etkinlik ekleme, düzenleme, silme ve başvuruları açma/kapatma.
- `pages/sks-paneli.html`: topluluk onayı/reddi ve silme, etkinlikleri yayından kaldırma, düzenleme ve silme, göstergeler, CSV raporu. Yalnızca SKS hesabı açabilir.
- `js/etkinlik-formu.js`: iki panelin ortak etkinlik ekleme/düzenleme penceresi.
- `js/layout.js`: `oturum()` giriş yapan kullanıcıyı (`{ token, kullanici }`) ya da `null` döndürür, `girisYapildiMi()` yalnızca öğrenci girişinde `true` olur. Backend'i çalıştırmadan denemek için adrese `?ornek=1` (ziyaretçi) ya da `?giris=1` (öğrenci) ekleyin. Örnek veri açıkken sağ altta "Örnek veri · Kapat" düğmesi görünür; `?ornek=0`, `?giris=0` ve gerçek giriş de kapatır.
- `js/oturum.js`: gerçek API istekleri (`apiIstek('POST', '/events', govde)`), form hataları ve kısa bildirimler. `css/panel.css` giriş ve panel stillerini içerir.
- Giriş ve panel her zaman gerçek backend'i kullanır. Panelden eklenen etkinlik; Etkinlikler, Keşfet (konumu girildiyse), Takvim ve ana sayfalarda görünür. Üyelik, etkinlik kaydı ve topluluk duyurusu backend'de henüz olmadığı için gerçek veride boştur.

## Kurallar
- Renkler ve boşluklar `style.css` içindeki `:root` değişkenlerinden alınır, sayfalarda sabit renk kodu yazılmaz.
- Veri çekme işlemleri yalnızca `api.js` ya da (giriş gerektirenler) `oturum.js` üzerinden yapılır.
- Mobil kırılım noktası: 720px.
- Dal: `feature/UNI-xx-aciklama`, commit: `feat(kapsam): açıklama [UNI-xx]`
