# UniGo Dijital

Dokuz Eylül Üniversitesi öğrencilerinin üniversite ve öğrenci topluluklarına ait etkinlikleri tek bir platformdan keşfetmesini sağlayan web uygulaması. Üç kullanıcı rolü vardır: öğrenci, topluluk ve SKS.

## Klasör yapısı

```
backend/            FastAPI uygulaması
  app/
    main.py         Uygulama, CORS ve router kaydı
    core/config.py  Ortam değişkenlerinden okunan ayarlar
    core/security.py Parola hashleme (Argon2) ve JWT
    api/router.py   Ana router; yeni modüller buraya eklenir
    api/deps.py     Oturumdaki kullanıcı ve rol kontrolü
    api/routes/     Uç noktalar (health, auth)
    models/         Veri modelleri
    schemas/        İstek ve yanıt şemaları
    repositories/   Veri erişimi (şimdilik bellekte, UNI-37 ile Supabase)
  tests/            pytest testleri
frontend/           Ön yüz (HTML, CSS, JS)
docs/               Proje dokümanları
```

## Backend'i yerelde çalıştırma

Gereksinim: Python 3.11 veya üstü.

```powershell
cd backend
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload
```

Sunucu açıldıktan sonra:

- Sağlık kontrolü: http://127.0.0.1:8000/api/v1/health
- API dokümantasyonu (Swagger): http://127.0.0.1:8000/docs

## API

Tüm uç noktalar `/api/v1` altındadır. Alan adları Türkçedir.

| Yöntem | Yol | Açıklama |
|---|---|---|
| GET | `/health` | Sunucu ayakta mı |
| POST | `/auth/register/student` | Öğrenci kaydı (`ad_soyad`, `eposta`, `sifre`, `bolum`, `sinif` zorunlu; `ilgi_alanlari` isteğe bağlı). `sinif`: `Hazırlık`, `1`, `2`, `3`, `4`, `5`, `6` ya da `Yüksek Lisans` |
| POST | `/auth/register/community` | Topluluk kaydı; JSON değil form verisi (`multipart/form-data`): `topluluk_adi`, `eposta`, `sifre`, `belge` (PDF, JPG ya da PNG, en fazla 5 MB), hepsi zorunlu. SKS onayına kadar giriş yapılamaz |
| POST | `/auth/login` | `eposta` ve `sifre` ile giriş; `access_token` ve kullanıcı bilgisi döner |
| GET | `/auth/me` | Oturumdaki kullanıcı |
| POST | `/auth/logout` | Çıkış; ön yüz belirteci siler |
| GET | `/events` | Yayındaki etkinlikler, tarih sırasıyla. Filtreler: `kategori`, `durum`, `tarih`, `konum`, `q`, `topluluk_id`; SKS ayrıca `onay_durumu` |
| GET | `/events/mine` | Topluluğun kendi etkinlikleri (SKS'nin yayından kaldırdıkları dahil) |
| GET | `/events/{id}` | Etkinlik detayı |
| POST | `/events` | Etkinlik oluştur (onaylı topluluk); hemen yayına girer |
| PATCH | `/events/{id}` | Sahibi topluluk ya da SKS düzenler; onay durumu değişmez |
| POST | `/events/{id}/image` | Etkinliğe fotoğraf yükle (sahibi topluluk ya da SKS). Form verisi, alan adı `gorsel`: JPG, PNG ya da WEBP, en fazla 3 MB. Güncel etkinliği döndürür; adres `gorsel_url` alanındadır |
| DELETE | `/events/{id}` | Etkinliği sil (sahibi topluluk ya da SKS) |
| POST | `/events/{id}/save` | Etkinliği öğrencinin takvimine kaydet. Yeni kayıtta 201, zaten kayıtlıysa 200; yanıtta `yeni_kayit` ve gösterilecek `mesaj` |
| DELETE | `/events/{id}/save` | Etkinliği takvimden çıkar (204; kayıt yoksa da) |
| PATCH | `/students/me` | Öğrenci kendi `ad`, `bolum`, `sinif` ve `ilgi_alanlari` bilgilerini günceller; yalnızca gönderilen alanlar değişir. Okumak için `GET /auth/me` |
| GET | `/students/me/calendar` | Öğrencinin takvimindeki etkinlikler; biçimi `/events` ile aynı, yayından kaldırılanlar görünmez |
| GET | `/communities` | Onaylanmış topluluklar ve etkinlik sayıları; SKS `onay_durumu` ile bekleyenleri görür |
| POST | `/communities/me/image` | Topluluk kendi fotoğrafını yükler. Form verisi, alan adı `gorsel`: JPG, PNG ya da WEBP, en fazla 3 MB. Adres `logo_url` alanındadır; kaldırmak için `PATCH /communities/me` ile `logo_url: null` gönderilir |
| GET | `/communities/{id}` | Topluluk profili ve onaylanmış etkinlikleri |
| PATCH | `/communities/me` | Topluluk kendi adını, açıklamasını ve başvuru bağlantısını (`basvuru_url`) günceller |
| GET | `/duyurular` | DEÜ'nün resmi etkinlik duyuruları, tarih sırasıyla (giriş gerekmez). Filtreler: `one_cikan` (üst menü için `true`), `kategori` (`egitim`, `kariyer`, `kultur_sanat`, `spor`, `eglence`), `tarih` |
| GET | `/sks/communities` | Topluluk başvuruları (varsayılan: onay bekleyenler; `tumu=true` bütün topluluklar), en eskisi üstte |
| GET | `/sks/communities/{id}` | Başvuru detayı (e-posta dahil) |
| GET | `/sks/communities/{id}/document` | Topluluğun başvururken yüklediği belge (yalnızca SKS); belge yoksa 404. Listelerde dosya adı `belge_adi` alanındadır |
| POST | `/sks/communities/{id}/approve` | Topluluğu onayla |
| POST | `/sks/communities/{id}/reject` | Topluluğu reddet; gövde `{"aciklama": "..."}` zorunlu |
| DELETE | `/sks/communities/{id}` | Topluluğu bütün etkinlikleriyle birlikte kalıcı olarak sil |
| POST | `/sks/events/{id}/approve` | Yayından kaldırılmış etkinliği yeniden yayınla |
| POST | `/sks/events/{id}/reject` | Etkinliği yayından kaldır; gövde `{"aciklama": "..."}` zorunlu |
| GET | `/sks/summary` | Panel sayıları, kategorilere göre etkinlikler ve toplulukların faaliyet durumu |
| GET | `/sks/reports/events.csv` | Etkinlik raporu (CSV); `baslangic`, `bitis`, `onay_durumu`, `topluluk_id` ile filtrelenir |
| GET | `/sks/reports/communities.csv` | Onaylı toplulukların faaliyet raporu (CSV): etkinlik sayıları, son etkinlik, Aktif/Pasif |

Korumalı uç noktalara istek atarken başlığa `Authorization: Bearer <access_token>` eklenir. Kurallar:

- Parola en az 8 karakter, en az bir harf ve bir rakam.
- E-posta `ALLOWED_EMAIL_DOMAINS` içindeki alan adlarından olmalı (varsayılan `ogr.deu.edu.tr`, `deu.edu.tr`, `gmail.com`).
- Hatalı girişte 401, onay bekleyen ya da reddedilen toplulukta 403, eksik/hatalı alanda 422 döner.
- Bütün veriler `.env` içinde `DATABASE_URL` doluysa Supabase'de, boşsa bellekte tutulur; bellekteki veriler sunucu yeniden başlayınca silinir.

**Etkinlikler:** Alan adları ön yüzdeki `api.js` ile aynıdır (`baslik`, `kategori`, `baslangic`, `konum_adi`, `enlem`, `boylam`, `topluluk`, `durum`). Kategoriler: Konferans, Seminer, Konser, Atölye, Etkinlik. `durum` tarihe göre hesaplanır (`yaklaşan`, `devam ediyor`, `tamamlandı`); `onay_durumu` yayın durumunu gösterir (`onaylandi`: yayında, `reddedildi`: SKS yayından kaldırdı, `bekliyor`: yalnızca eski kayıtlar). Katılım alanları: `katilim_formu_url` (http/https ile başlamalı), `katilim_onayi_gerekli` ve `basvuru_acik`; başvurular kapalıyken ön yüz "Kontenjan doldu" gösterir ve form bağlantısı yalnızca etkinliğin sahibine ve SKS'ye döner. Saat dilimi verilmeyen tarihler Türkiye saati sayılır; bitiş saati girilmezse etkinlik 2 saat sürer. 

**SKS onay akışı:** `/sks` altındaki uç noktalar yalnızca SKS hesabına açıktır. Topluluk hesapları SKS onayından geçer; etkinlikler ise onay beklemeden yayına girer (UNI-27 kararı). SKS her etkinliği düzenleyebilir, silebilir ya da açıklamayla yayından kaldırabilir. Açıklama topluluğa gösterilir: reddedilen topluluk giriş yapmaya çalışınca hata mesajında, yayından kaldırılan etkinlik `GET /events/mine` yanıtındaki `red_aciklamasi` alanında. Topluluğun düzenlemesi kaldırılan etkinliği kendiliğinden yayına almaz; SKS yeniden yayınlar. Onayı geri alınan topluluğun etkinlikleri herkese açık listelerden kalkar. Faaliyet özetinde, yaklaşan ya da son 90 gün içinde yapılmış onaylı etkinliği olan topluluk "aktif" sayılır. CSV raporu Türkçe Excel'de doğrudan açılsın diye `;` ayırıcı ve UTF-8 BOM kullanır.

**Demo verisi:** `.env` içinde `DEMO_VERISI=true` ise sunucu açılırken 6 örnek topluluk ve tarihleri bugüne göre hesaplanan 7 etkinlik eklenir; üçünde örnek katılım formu ayarları vardır (biri "Kontenjan doldu"). Ön yüzü gerçek API ile denemek için `frontend/js/api.js` içinde `USE_MOCK = false` yapmak yeterlidir.

**SKS hesabı:** Kayıt ekranından açılamaz. Sunucu açılırken `backend/.env` içindeki `SKS_EMAIL` ve `SKS_PASSWORD` ile hesap yoksa oluşturulur, varsa dokunulmaz. Parola git'e girmez; ekip içinde özelden paylaşılır. `SKS_PASSWORD` boşsa hesap oluşturulmaz ve sunucu uyarı yazar.

**Hata yanıtları:** Tüm hatalarda `detail` alanı ekranda doğrudan gösterilebilecek Türkçe bir mesajdır. 422 yanıtlarında ayrıca alan bazlı liste gelir:

```json
{
  "detail": "Geçerli bir e-posta adresi girin.",
  "hatalar": [{ "alan": "eposta", "mesaj": "Geçerli bir e-posta adresi girin." }]
}
```

Testler:

```powershell
cd backend
pytest
```

## Ekip

- Esra Çifçi: veritabanı, proje yönetimi, test
- İkbal Çınar: ön yüz
- Şükrü Yaman: backend, kimlik doğrulama, paneller

İşler Jira'daki UNI projesinde takip edilir.
