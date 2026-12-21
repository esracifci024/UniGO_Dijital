# UniGo Dijital – Proje Dokümanı

> Dokuz Eylül Üniversitesi etkinliklerini tek bir platformda bir araya getiren web uygulaması.

---

## 1. Proje Özeti

### 1.1 Amaç
UniGo Dijital, Dokuz Eylül Üniversitesi'ndeki etkinlikleri (konferanslar, seminerler, konserler, atölyeler, topluluk etkinlikleri vb.) tek bir yerde toplamayı amaçlar.

### 1.2 Problem
Etkinlik duyuruları şu an öğrenci topluluklarının sosyal medya sayfalarına ve topluluk gruplarına dağılmış durumda. Öğrenciler etkinlikleri takip etmekte zorlanıyor, topluluklar da hedef kitlelerine ulaşmakta güçlük çekiyor.

### 1.3 Hedef Kullanıcılar
| Kullanıcı Tipi | Açıklama |
|---|---|
| Ziyaretçi | Giriş yapmamış kullanıcı; genel etkinlikleri ve tanıtım içeriklerini görür |
| Öğrenci | Etkinlikleri keşfeder, katılır, topluluklara üye olur (üyesi olduğu toplulukları takip eder) |
| Öğrenci Topluluğu | Etkinlik oluşturur, yönetir, katılım istatistiklerini izler |
| SKS Yöneticisi | Toplulukları ve etkinlikleri denetler, raporları görüntüler |

---

## 2. Ekip ve Proje Yönetimi

- **Ekip:** 3 kişi
- **Planlama:** Jira
- **Versiyon kontrolü:** Git + GitHub

---

## 3. Teknoloji Yığını

| Katman | Teknoloji |
|---|---|
| Backend | Python, FastAPI |
| Frontend | HTML, CSS, JavaScript |
| Veritabanı | **PostgreSQL – Supabase** (ücretsiz plan, bulut) · SQLAlchemy + `psycopg` sürücüsü |
| Platform | Web (masaüstü ve mobil tarayıcılarda aynı şekilde çalışacak, responsive) |

> Şu an için ayrı bir mobil uygulamaya ihtiyaç yoktur.

### 3.1 Supabase Kullanımı
- Supabase **yalnızca PostgreSQL veritabanı olarak** kullanılır. Kimlik doğrulama Supabase Auth ile değil, projenin kendi FastAPI + JWT yapısıyla yapılır (bkz. Bölüm 7 ve 9.2). Tablolar Supabase panelinden değil, SQLAlchemy modelleri üzerinden oluşturulur.
- Ekip için **tek bir Supabase projesi** açılır, diğer iki üye projeye üye olarak eklenir. Herkes aynı veritabanına bağlanır.
- Backend, Supabase panelindeki **"Connect" → Session pooler** bağlantı dizesini kullanır. Doğrudan bağlantı adresi IPv6 gerektirebildiği için ev ve okul ağlarında sorun çıkarabilir.
- Bağlantı dizesi `.env` dosyasında `DATABASE_URL` olarak tutulur, GitHub'a gönderilmez:
  ```
  DATABASE_URL=postgresql+psycopg://postgres.<proje-ref>:<şifre>@<pooler-adresi>:5432/postgres
  ```
- **Ücretsiz plan sınırları (Aralık 2026):** proje başına 500 MB veritabanı. Bu proje ve seed verisi için fazlasıyla yeterli.
- **Dikkat – otomatik duraklatma:** Ücretsiz projeler 1 hafta boyunca etkinlik görmezse duraklatılır. Geliştirme haftasında sorun olmaz. Sunumdan önce Supabase panelinde projenin aktif olduğu mutlaka kontrol edilmelidir. Duraklatılmışsa "Resume project" ile veriler kaybolmadan geri açılır.

---

## 4. Arayüz Tasarımı

### 4.1 Logo
Logo ekip tarafından hazırlanacak ve geliştirme aşamasında teslim edilecektir.

### 4.2 Renk Paleti
| # | Renk Kodu | Önizleme |
|---|---|---|
| 1 | `#0A1680` | Lacivert |
| 2 | `#93B2F8` | Açık mavi |
| 3 | `#FBEDB0` | Krem / açık sarı |
| 4 | `#F1B94C` | Hardal sarısı |
| 5 | `#FCFDFF` | Kırık beyaz |

### 4.3 Yazı Tipleri
| Kullanım | Font |
|---|---|
| Başlıklar | Poppins |
| Açıklama metinleri | Inter |

---

## 5. Sayfa Düzeni ve Tasarımı

### 5.1 Giriş Yapılmamış Ana Sayfa
UniGo'ya girildiğinde kullanıcıları karşılayan ilk sayfa.

#### 5.1.1 Üst Menü
- Sol üstte **UniGo logosu**
- Logodan sonra sırasıyla:
  1. Ana Sayfa
  2. Hakkımızda
  3. Etkinlikler
  4. Topluluklar
  5. Keşfet
  6. Rehber
- Sağ tarafta:
  - **Giriş Yap / Kayıt Ol**
  - **Türkçe / İngilizce** dil seçeneği

#### 5.1.2 Karşılama Animasyonu
- Sayfa açılırken **UniGo** ismini gösteren kayan bir animasyon.

#### 5.1.3 Etkinlik Kartları
- Etkinlikler **yatay kaydırılabilir kartlar** halinde gösterilir.
- Her kartta: etkinlik görseli, etkinlik adı, konum, tarih.
- Karta tıklanınca etkinlik detay sayfası açılır.
- Her kartta durum etiketi: **Devam Ediyor**, **Yaklaşan**, **Tamamlandı**. Bu etiketi etkinliği oluşturan topluluk kendi panelinden elle günceller.
- Hedef kitle belirlenmiş etkinlikler de ziyaretçilere gösterilir.

#### 5.1.4 UniGo Açıklama Bölümü
UniGo'nun amacını kısa cümlelerle anlatan bölüm:
- Üniversite etkinliklerini keşfetme
- Öğrenci topluluklarını tanıma
- İlgi alanlarına uygun etkinlik önerileri
- Etkinlik konumlarını harita üzerinden görüntüleme
- Kayıtlı olunan etkinliklerin takvimi
- Üniversite yaşamına yönelik rehber içerikleri

---

### 5.2 Giriş Yapma ve Kayıt Olma

#### 5.2.1 Kayıt Ol
Kullanıcıya iki seçenek sunulur:
- **Öğrenci olarak kayıt ol**
- **Öğrenci topluluğu olarak kayıt ol**

**Öğrenci Kayıt Formu**
| Alan |
|---|
| Ad |
| Soyad |
| Telefon numarası |
| Öğrenci e-posta adresi |
| Şifre |
| Üniversite adı |
| Fakülte |
| Bölüm |
| Sınıf |
| İlgi alanları |

**Topluluk Kayıt Formu**
| Alan |
|---|
| Üniversite adı |
| Fakülte adı |
| Topluluk adı |
| Topluluk e-posta adresi |
| Şifre |
| Topluluğun doğrulanmasını sağlayacak belge |

**Doğrulama Kuralları**
- Öğrenci kaydında yalnızca **`@ogr.deu.edu.tr`** uzantılı e-posta adresleri kabul edilir (hem frontend'de hem backend'de kontrol edilir). Farklı uzantıyla kayıt denendiğinde "Lütfen DEÜ öğrenci e-posta adresinizi kullanın" uyarısı gösterilir.
- Topluluk hesapları, gönderilen doğrulama belgeleri incelendikten sonra aktif hâle getirilir (SKS paneli üzerinden).
  - Onay bekleyen bir topluluk hesabıyla **giriş yapılamaz**. Giriş denendiğinde "Hesabınız SKS onayı bekliyor" uyarısı gösterilir.
  - SKS hesabı onayladığında topluluğun e-posta adresine **"Hesabınız onaylanmıştır"** e-postası gönderilir. Topluluk bundan sonra giriş yapabilir.
  - Onaylanan topluluk ilk girişinde **profil oluşturma ekranıyla** karşılaşır (bkz. [5.4.0](#540-ilk-giriş--profil-oluşturma)).
- E-posta doğrulaması için kullanıcıya **doğrulama bağlantısı** gönderilir veya **doğrulama kodu** istenir.

#### 5.2.2 Giriş Yapma Ekranı
- Öğrenci, topluluk ve SKS kullanıcıları **aynı giriş ekranını** kullanır.
- Sistem hesap türüne göre uygun paneli açar.

Alanlar:
- E-posta adresi
- Şifre
- Beni hatırla seçeneği
- Şifremi unuttum bağlantısı
- Giriş yap butonu

#### 5.2.3 Şifre Sıfırlama Ekranı
1. Kullanıcı "Şifremi unuttum" bağlantısına tıklar.
2. E-posta adresini girer.
3. Bu adrese şifre sıfırlama bağlantısı gönderilir.
4. Kullanıcı bağlantıya tıklayarak yeni şifresini belirler.

---

### 5.3 Giriş Yapmış Öğrenci Arayüzü

#### 5.3.1 Üst Menü
- UniGo logosu
- Ana Sayfa
- Etkinlikler
- Topluluklar
- Takvim
- Keşfet
- Rehber
- Bildirimler
- Profil menüsü

#### 5.3.2 Ana Sayfa
- Öğrenciye özel karşılama alanı
- Kendi kendine kayan etkinlik kartları (**öğrencinin üyesi olduğu toplulukların etkinlikleri**)
- İlgi alanlarına göre önerilen etkinlikler
- Yaklaşan etkinlikler
- Üyesi olunan (takip edilen) toplulukların duyuruları
- Yaklaşan etkinlikler için hatırlatmalar

#### 5.3.3 Etkinlikler
- Üniversitelerdeki etkinliklerin listelenmesi
- Tarih, kategori, üniversite ve konuma göre filtreleme
- Etkinlik detay sayfası
- Etkinliğe katılım veya başvuru işlemi
- Etkinliği kaydetme ve takip etme

#### 5.3.4 Topluluklar
- Üniversitelerdeki öğrenci topluluklarının listelenmesi
- Faaliyet alanlarına göre filtreleme
- Topluluk tanıtım sayfaları
- Toplulukların geçmiş ve yaklaşan etkinlikleri
- Topluluk üyelik başvuru formlarına erişim ve başvuru yapma

> **Takip = Üyelik:** Ayrı bir "takip et" özelliği yoktur. Öğrenci topluluğa yalnızca **üyelik başvurusu** yapar. Topluluk başvuruyu onayladığında öğrenci o topluluğun üyesi olur ve arayüzde topluluğu **takip ediyor** olarak görünür. Topluluğun duyuruları ve etkinlikleri öğrencinin ana sayfasına gelir. Başvurusu beklemede olan öğrenci "Başvuru gönderildi" durumunu görür.

#### 5.3.5 Takvim
- Öğrencinin kayıt olduğu etkinliklerin takvimde gösterilmesi
- Etkinliklerin tarih ve saat bilgileri
- Yaklaşan etkinlikler için hatırlatmalar
- Takvim üzerinden etkinlik detaylarına erişim

#### 5.3.6 Keşfet – Etkinlik Haritası
- İzmir haritası üst menü hariç tüm alanı kaplayacak şekilde gösterilir.
- Harita'da sadece İzmir haritası olur ve Google Maps'e benzer ama standart görünümünden farklı, **UniGo tasarımına uygun özgün** bir görünüme sahip olur.
- Aktif ve yaklaşan etkinlikler harita üzerinde işaretlenir.
- Etkinlik konumları farklı renkli işaretçilerle gösterilir.
- Öğrencinin kayıt yaptırdığı etkinlikler **farklı bir renkle** belirtilir.
- Harita yakınlaştırılıp uzaklaştırılabilir.
- İşaretçiye tıklanınca: etkinlik adı, tarihi, konumu ve kısa bilgisi gösterilir.
- Kategori ve tarihe göre filtreleme yapılabilir.

**Teknik Tercih – Leaflet.js**
- Harita için Google Maps yerine **Leaflet.js** kullanılır (açık kaynak, ücretsiz, API anahtarı ve kullanım kotası yok).
- Özgün görünüm için sade bir harita altlığı (ör. CARTO Positron / Voyager) kullanılır, CSS ile UniGo renklerine uyarlanır.
- İşaretçiler UniGo paletine göre özel SVG ikonlarla çizilir:

| İşaretçi | Renk |
|---|---|
- İşaretçi şekli logonun konum ve pusula gibi görünmüş hali olacaktır.
| Öğrencinin kayıtlı olduğu etkinlik | `#0A1680` (lacivert)|
| Devam eden etkinlik | `#F1B94C` (hardal) |
| Yaklaşan etkinlik | `#FB2943` (strawberry) |

- Aynı bölgedeki çok sayıda işaretçi için `Leaflet.markercluster` eklentisiyle gruplama yapılır.
- Etkinliğin enlem/boylam bilgisi, topluluk etkinlik oluştururken haritadan konum seçerek girilir.

#### 5.3.7 Rehber
- CV hazırlama rehberi
- Staj arama ve başvuru rehberi
- Management Trainee programları
- Mülakat hazırlığı
- Sık sorulan mülakat soruları
- Kariyer ve kişisel gelişim içerikleri

#### 5.3.8 Profilim
- Kişisel bilgiler
- Üniversite, fakülte ve bölüm bilgileri
- Sınıf bilgisi
- İlgi alanları
- Üyesi olunan (takip edilen) topluluklar ve bekleyen üyelik başvuruları
- Kaydedilen etkinlikler
- Katılım sağlanacak etkinlikler
- Hesap ve şifre ayarları

---

### 5.4 Giriş Yapmış Topluluk Arayüzü
Topluluk kullanıcıları giriş yaptığında öğrenci arayüzünden farklı bir **yönetim paneli** açılır. Bu panele yalnızca SKS tarafından onaylanmış topluluk hesapları erişebilir.

#### 5.4.0 İlk Giriş – Profil Oluşturma
- SKS onayından sonra yapılan **ilk girişte** topluluğu panel yerine profil oluşturma ekranı karşılar.
- Doldurulacak alanlar: topluluk adı (kayıttaki ad gelir, düzenlenebilir), açıklama, logo, kapak görseli, iletişim bilgileri, faaliyet alanları, sosyal medya bağlantıları, üyelik başvuru formu.
- Zorunlu alanlar (ad, açıklama, logo, en az bir faaliyet alanı) doldurulup kaydedilince `profil_tamamlandi` işaretlenir ve topluluk paneline yönlendirilir.
- Profil tamamlanmadan panelin diğer sayfalarına geçilemez. Sonraki girişlerde doğrudan panel açılır.

#### 5.4.1 Topluluk Paneli
- Topluluk bilgileri
- Takipçi (üye) sayısı
- Düzenlenen etkinlik sayısı
- Etkinliklere başvuru ve katılım bilgileri
- Bekleyen üyelik başvuruları
- Son duyurular

#### 5.4.2 Etkinlik Yönetimi
- Yeni etkinlik oluşturma (SKS ön onayı gerekmez, etkinlik kaydedildiği anda yayına girer)
- Etkinlik bilgilerini düzenleme
- Etkinlik görseli ekleme
- Tarih, saat ve konum belirleme
- Kayıt / başvuru formu oluşturma
- **Hedef kitleye yönelik paylaşım** (ör. sadece 1. sınıflar, sadece YBS öğrencileri). Hedef kitle, etkinliğin öneri ve bildirimlerde kimlere öne çıkarılacağını belirler. Etkinlik yine herkese (ziyaretçiler dahil) görünür.
- Katılımcı listesini görüntüleme
- Etkinlik durumunu elle güncelleme (Yaklaşan / Devam Ediyor / Tamamlandı)
- Kontenjan belirlenmez; etkinlikler kontenjansızdır.

#### 5.4.2.1 Üyelik Başvuruları
- Topluluğa gelen üyelik başvurularını ve form cevaplarını listeleme
- Başvuruyu onaylama veya reddetme (onaylanan öğrenci üye olur ve topluluğu takip ediyor olarak görünür)
- Mevcut üye listesini görüntüleme

#### 5.4.3 Topluluk Bilgileri
- Logo ve kapak görseli
- Topluluk adı ve açıklaması
- İletişim bilgileri
- Faaliyet alanları
- Sosyal medya bağlantıları
- Topluluk başvuru formu

#### 5.4.4 Faaliyet ve Katılım İstatistikleri
- Düzenlenen etkinlik sayısı
- Etkinlik başvuru sayıları
- Etkinliklere gerçekleşen katılım
- En çok ilgi gören etkinlikler
- Dönemsel faaliyet raporları

---

### 5.5 SKS Yönetim Paneli
Üniversitenin Sağlık, Kültür ve Spor (SKS) birimi için ayrı bir yönetim arayüzü.

**Erişim:**
- SKS hesapları veritabanında **ayrı bir tabloda** tutulur.
- Belirlenen e-posta adresi ve şifre önceden veritabanına kaydedilir (kayıt formu yoktur).
- Normal giriş ekranında bu bilgilerle giriş yapılınca SKS paneli açılır.
- Bu arayüz proje sunumunda ekip tarafından da kullanılacaktır.

**Özellikler:**
- Üniversite bünyesindeki toplulukların listesi
- Toplulukların doğrulanması ve hesap onayları
- Tüm etkinliklerin listelenmesi ve incelenmesi (etkinlikler SKS ön onayı olmadan yayınlanır)
- Toplulukların faaliyet sıklığı
- Düzenlenen etkinlik sayıları
- Etkinliklere başvuru ve gerçekleşen katılım oranları
- Toplulukların dönemsel aktiflik ve verimlilik raporları
- Üniversite genelindeki etkinlik yoğunluğu
- Etkinlik kategorilerine göre ilgi analizleri
- Raporların görüntülenmesi ve dışa aktarılması

---

## 6. Veritabanı Taslağı

> Gereksinimlerden türetilmiş taslaktır. Supabase üzerindeki PostgreSQL için SQLAlchemy modelleri bu tabloya göre yazılır. Çoktan seçmeli alanlar (`rol`, `durum` vb.) PostgreSQL `ENUM` ya da `CHECK` kısıtıyla tanımlanır.

**Hesap yapısı (2 hesap tablosu):** Giriş bilgileri iki tabloda tutulur:
- `users`: öğrenci ve topluluk hesapları. `rol` alanı (`student` / `community`) hesap türünü belirtir. `e-posta` alanı **benzersizdir (UNIQUE)**, bu sayede aynı e-postayla hem öğrenci hem topluluk hesabı açılamaz.
- `sks_admins`: SKS hesapları (önceden kayıtlı, ayrı tablo).

Öğrenciye ve topluluğa özgü bilgiler `users` tablosuna `user_id` ile bağlı `students` ve `communities` profil tablolarında tutulur. Bu tablolarda e-posta ve şifre bulunmaz.

| Tablo | Açıklama | Temel Alanlar |
|---|---|---|
| `users` | Öğrenci ve topluluk hesapları (giriş bilgileri) | id, e-posta (UNIQUE), şifre_hash, rol (student / community), e-posta_doğrulandı, oluşturma_tarihi |
| `sks_admins` | SKS yönetici hesapları (önceden kayıtlı) | id, ad, e-posta (UNIQUE), şifre_hash |
| `students` | Öğrenci profil bilgileri | user_id (PK, FK → users), ad, soyad, telefon, üniversite, fakülte, bölüm, sınıf |
| `communities` | Topluluk profil bilgileri | user_id (PK, FK → users), üniversite, fakülte, ad, açıklama, logo, kapak_görseli, iletişim, sosyal_medya, doğrulama_belgesi, durum (beklemede / onaylandı / reddedildi), profil_tamamlandı |
| `interests` | İlgi alanları listesi | id, ad |
| `student_interests` | Öğrenci – ilgi alanı ilişkisi | student_id, interest_id |
| `community_categories` | Topluluk faaliyet alanları | community_id, kategori |
| `events` | Etkinlikler | id, community_id, başlık, açıklama, kategori, görsel, başlangıç, bitiş, konum_adı, enlem, boylam, durum (yaklaşan / devam ediyor / tamamlandı; topluluk elle günceller), oluşturma_tarihi |
| `event_audiences` | Etkinlik hedef kitlesi | event_id, fakülte, bölüm, sınıf |
| `event_registrations` | Etkinlik başvuru / katılımları | id, event_id, student_id, form_cevapları, başvuru_tarihi, katıldı_mı |
| `event_forms` | Etkinlik kayıt formu alanları | id, event_id, alan_adı, alan_tipi, zorunlu |
| `saved_events` | Kaydedilen etkinlikler | student_id, event_id |
| `community_memberships` | Üyelik başvuruları ve üyelikler. `durum = onaylandı` olan kayıtlar öğrencinin topluluğu **takip ettiği** anlamına gelir. | id, community_id, student_id, cevaplar, durum (beklemede / onaylandı / reddedildi), başvuru_tarihi, karar_tarihi |
| `announcements` | Topluluk duyuruları | id, community_id, başlık, içerik, tarih |
| `notifications` | Bildirimler ve hatırlatmalar | id, kullanıcı_id, kullanıcı_tipi (user / sks), mesaj, okundu, tarih |
| `guides` | Rehber içerikleri | id, kategori, başlık, içerik |
| `email_tokens` | E-posta doğrulama ve şifre sıfırlama | id, user_id, token, tip, son_geçerlilik |

**Kaldırılan alan ve tablolar:**
- `community_follows`: takip ayrı bir özellik olmaktan çıktı. Takip, onaylı üyelikten türetilir.
- `events.onay_durumu`: etkinlikler için SKS ön onayı yok.
- `events.kontenjan`: etkinlikler kontenjansız.

---

## 7. Kimlik Doğrulama Akışı

1. Kullanıcı e-posta ve şifre ile giriş yapar.
2. Sistem e-postayı önce `sks_admins`, bulamazsa `users` tablosunda arar. `users` tablosundaki `rol` alanı hesap türünü belirler.
3. Hesap türüne göre:
   - **SKS** → SKS Yönetim Paneli
   - **Topluluk**:
     - `durum = beklemede` → giriş reddedilir, "Hesabınız SKS onayı bekliyor" mesajı gösterilir.
     - `durum = reddedildi` → giriş reddedilir, "Topluluk başvurunuz onaylanmadı" mesajı gösterilir.
     - `durum = onaylandı` ve `profil_tamamlandı = false` → **Profil Oluşturma** ekranı (ilk giriş)
     - `durum = onaylandı` ve `profil_tamamlandı = true` → Topluluk Paneli
   - **Öğrenci** → Öğrenci Ana Sayfası
4. "Beni hatırla" seçiliyse oturum süresi uzatılır.

**Topluluk onay akışı:** Kayıt → e-posta doğrulama → SKS belge incelemesi → onay → "Hesabınız onaylanmıştır" e-postası → ilk giriş → profil oluşturma → topluluk paneli.

---

## 8. API Uç Noktaları (FastAPI)

> Tüm uç noktalar `/api/v1` önekiyle sunulur. FastAPI'nin otomatik ürettiği Swagger dokümantasyonu `/docs` adresinden erişilebilir. 🔒 = giriş gerekli.

### 8.1 Kimlik Doğrulama – `/auth`
| Metot | Uç Nokta | Açıklama |
|---|---|---|
| POST | `/auth/register/student` | Öğrenci kaydı |
| POST | `/auth/register/community` | Topluluk kaydı (belge yüklemeli, `multipart/form-data`) |
| POST | `/auth/login` | Giriş; JWT ve hesap türünü döner. Topluluklar için `profil_tamamlandi` bilgisini de döner. Onay bekleyen veya reddedilen topluluklara 403 döner. |
| POST | `/auth/logout` | 🔒 Çıkış |
| POST | `/auth/verify-email` | E-posta doğrulama (bağlantı veya kod) |
| POST | `/auth/forgot-password` | Şifre sıfırlama e-postası gönderir |
| POST | `/auth/reset-password` | Token ile yeni şifre belirleme |
| GET | `/auth/me` | 🔒 Oturumdaki kullanıcının bilgileri |

### 8.2 Etkinlikler – `/events`
| Metot | Uç Nokta | Açıklama |
|---|---|---|
| GET | `/events` | Etkinlik listesi (filtreler: `tarih`, `kategori`, `universite`, `konum`, `durum`). |
| GET | `/events/{id}` | Etkinlik detayı |
| GET | `/events/map` | Harita için konumlu aktif/yaklaşan etkinlikler |
| GET | `/events/recommended` | 🔒 İlgi alanlarına göre öneriler |
| POST | `/events/{id}/register` | 🔒 Etkinliğe başvuru/katılım |
| DELETE | `/events/{id}/register` | 🔒 Başvuruyu iptal etme |
| POST | `/events/{id}/save` | 🔒 Etkinliği kaydetme |
| DELETE | `/events/{id}/save` | 🔒 Kaydı kaldırma |

### 8.3 Topluluklar – `/communities`
| Metot | Uç Nokta | Açıklama |
|---|---|---|
| GET | `/communities` | Topluluk listesi (filtre: `faaliyet_alani`) |
| GET | `/communities/{id}` | Topluluk tanıtım sayfası |
| GET | `/communities/{id}/events` | Geçmiş ve yaklaşan etkinlikler |
| POST | `/communities/{id}/apply` | 🔒 Topluluğa üyelik başvurusu (onaylanınca öğrenci topluluğu takip ediyor görünür) |

### 8.4 Öğrenci – `/students/me`
| Metot | Uç Nokta | Açıklama |
|---|---|---|
| GET / PUT | `/students/me` | 🔒 Profil görüntüleme / güncelleme |
| GET | `/students/me/calendar` | 🔒 Takvim için kayıtlı etkinlikler |
| GET | `/students/me/saved` | 🔒 Kaydedilen etkinlikler |
| GET | `/students/me/following` | 🔒 Üyesi olunan (takip edilen) topluluklar ve bekleyen başvurular |
| GET | `/students/me/feed` | 🔒 Üyesi olunan toplulukların duyuruları |
| PUT | `/students/me/password` | 🔒 Şifre değiştirme |

### 8.5 Topluluk Paneli – `/community-panel`
| Metot | Uç Nokta | Açıklama |
|---|---|---|
| GET | `/community-panel/dashboard` | 🔒 Takipçi (üye), etkinlik, katılım özetleri |
| GET / PUT | `/community-panel/profile` | 🔒 Topluluk bilgileri. İlk girişteki profil oluşturma da bu uç noktayla yapılır; zorunlu alanlar dolunca `profil_tamamlandi = true` olur. |
| POST | `/community-panel/profile/images` | 🔒 Logo ve kapak görseli yükleme |
| POST | `/community-panel/events` | 🔒 Yeni etkinlik (hedef kitle ve form dahil; ön onay olmadan yayınlanır) |
| PUT | `/community-panel/events/{id}` | 🔒 Etkinlik düzenleme |
| PATCH | `/community-panel/events/{id}/status` | 🔒 Etkinlik durumunu elle güncelleme |
| POST | `/community-panel/events/{id}/image` | 🔒 Görsel yükleme |
| GET | `/community-panel/memberships` | 🔒 Üyelik başvuruları ve üyeler (filtre: `durum`) |
| PATCH | `/community-panel/memberships/{id}` | 🔒 Üyelik başvurusunu onaylama/reddetme |
| GET | `/community-panel/events/{id}/participants` | 🔒 Katılımcı listesi |
| POST | `/community-panel/announcements` | 🔒 Duyuru yayınlama |
| GET | `/community-panel/stats` | 🔒 Faaliyet ve katılım istatistikleri |

### 8.6 SKS Paneli – `/sks`
| Metot | Uç Nokta | Açıklama |
|---|---|---|
| GET | `/sks/communities` | 🔒 Topluluk listesi (filtre: `durum`) |
| PATCH | `/sks/communities/{id}/verify` | 🔒 Topluluk hesabını onaylama/reddetme. Onayda topluluğa "Hesabınız onaylanmıştır" e-postası gönderilir. |
| GET | `/sks/communities/{id}/document` | 🔒 Doğrulama belgesini görüntüleme |
| GET | `/sks/events` | 🔒 Tüm etkinlikleri listeleme ve inceleme (filtreler: `topluluk`, `kategori`, `durum`, `tarih`) |
| GET | `/sks/reports/overview` | 🔒 Genel etkinlik yoğunluğu ve katılım oranları |
| GET | `/sks/reports/communities` | 🔒 Topluluk aktiflik ve verimlilik raporları |
| GET | `/sks/reports/categories` | 🔒 Kategori bazlı ilgi analizleri |
| GET | `/sks/reports/export?format=xlsx\|pdf` | 🔒 Raporu dışa aktarma |

### 8.7 Diğer
| Metot | Uç Nokta | Açıklama |
|---|---|---|
| GET | `/notifications` | 🔒 Bildirimler |
| PATCH | `/notifications/{id}/read` | 🔒 Okundu işaretleme |
| GET | `/guides` | Rehber içerikleri (filtre: `kategori`) |
| GET | `/guides/{id}` | Rehber detayı |
| GET | `/interests` | İlgi alanları listesi (kayıt formu için) |

---

## 9. Güvenlik

### 9.1 Şifreler
- Şifreler **bcrypt** ile hash'lenerek saklanır (`passlib[bcrypt]`); düz metin şifre hiçbir yerde tutulmaz.
- Şifre kuralı: en az 8 karakter, en az bir harf ve bir rakam.
- SKS hesaplarının şifreleri de veritabanına hash'lenmiş olarak eklenir (bunun için küçük bir seed script'i kullanılır).

### 9.2 Oturum Yönetimi – JWT
- Girişte bir **JWT access token** üretilir (`python-jose` veya `PyJWT`).
- Token içinde: `kullanici_id`, `hesap_turu` (`student` / `community` / `sks`), `exp`.
- Süre: normal girişte 1 gün, **"Beni hatırla"** seçiliyse 30 gün.
- Token, frontend'de `HttpOnly` çerezde saklanır (JavaScript erişemez, XSS'e karşı koruma).
- Proje canlıya alınmayacağı ve yerel ortamda sunulacağı için **CSRF koruması şimdilik kapsam dışıdır**. İleride canlıya alınırsa çereze `Secure` + `SameSite` ayarı ve CSRF token eklenmelidir.
- Her korumalı uç noktada FastAPI `Depends` ile token ve **hesap türü** kontrol edilir; ör. öğrenci token'ı ile `/sks/*` uç noktalarına erişilemez (403).

### 9.3 Doğrulama ve Sıfırlama Token'ları
- E-posta doğrulama ve şifre sıfırlama token'ları rastgele üretilir (`secrets.token_urlsafe`), tek kullanımlıktır.
- Geçerlilik süreleri: e-posta doğrulama 24 saat, şifre sıfırlama 1 saat.
- "Şifremi unuttum" ekranı, e-posta kayıtlı olsa da olmasa da aynı mesajı gösterir (hesap varlığı sızdırılmaz).

### 9.4 Dosya Yükleme
| Dosya | İzin Verilen Türler | Maks. Boyut |
|---|---|---|
| Topluluk doğrulama belgesi | PDF, JPG, PNG | 5 MB |
| Etkinlik görseli, logo, kapak | JPG, PNG, WEBP | 3 MB |

- Dosya türü yalnızca uzantıdan değil, içerikten (MIME / dosya imzası) de kontrol edilir.
- Yüklenen dosyalar rastgele isimle kaydedilir; kullanıcının verdiği dosya adı kullanılmaz.
- Doğrulama belgeleri herkese açık klasörde tutulmaz, yalnızca SKS kullanıcıları erişebilir.

### 9.5 Diğer Önlemler
- Tüm veritabanı sorguları ORM (SQLAlchemy) veya parametreli sorgularla yazılır (SQL injection koruması).
- Giriş ve şifre sıfırlama uç noktalarında istek sınırlaması uygulanır (ör. `slowapi` ile dakikada 5 deneme).
- CORS yalnızca frontend'in çalıştığı yerel adrese (ör. `http://localhost:5500`) izin verecek şekilde ayarlanır.
- Gizli bilgiler (veritabanı bağlantısı, JWT anahtarı, e-posta şifresi) `.env` dosyasında tutulur; `.env` dosyası **GitHub'a gönderilmez** (`.gitignore`), yerine `.env.example` paylaşılır.
- Proje canlıya alınmayacak; uygulama sunumda yerel ortamda çalıştırılır. İleride canlıya alınırsa yalnızca HTTPS kullanılmalıdır.

---

## 10. Git ve GitHub Çalışma Düzeni

### 10.1 Dal (Branch) Yapısı
| Dal | Amaç |
|---|---|
| `main` | Her zaman çalışan, sunuma hazır sürüm. Doğrudan commit yapılmaz. |
| `develop` | Geliştirmelerin birleştiği ana çalışma dalı. |
| `feature/<jira-kodu>-<kisa-aciklama>` | Her Jira görevi için ayrı dal. Ör. `feature/UNI-12-ogrenci-kayit-formu` |
| `fix/<jira-kodu>-<kisa-aciklama>` | Hata düzeltmeleri. Ör. `fix/UNI-40-takvim-saat-hatasi` |

### 10.2 Akış
1. `develop` dalından yeni bir `feature/...` dalı açılır.
2. Geliştirme bu dalda yapılır ve GitHub'a gönderilir.
3. `develop` dalına **Pull Request (PR)** açılır.
4. Diğer iki ekip üyesinden **en az biri** kodu inceler ve onaylar.
5. Onaydan sonra PR birleştirilir (merge), feature dalı silinir.
6. Her sprint sonunda `develop` → `main` birleştirmesi yapılır ve sürüm etiketi verilir: Sprint 1 → `v0.1`, Sprint 2 → `v0.2`, Sprint 3 → `v1.0` (sunum sürümü).

### 10.3 GitHub Ayarları
- `main` ve `develop` için **branch protection**: PR ve en az 1 onay zorunlu.
- PR açıklama şablonu (`.github/pull_request_template.md`): ne yapıldı, ilgili Jira görevi, ekran görüntüsü (arayüz değişikliklerinde).
- Jira – GitHub entegrasyonu: commit ve dal adlarındaki Jira kodu (`UNI-12`) sayesinde görevler Jira'da otomatik bağlanır.

### 10.4 Commit Mesajı Kuralı
Biçim: `<tür>(<kapsam>): <kısa açıklama> [<jira-kodu>]`

| Tür | Kullanım |
|---|---|
| `feat` | Yeni özellik |
| `fix` | Hata düzeltme |
| `style` | CSS / görünüm değişikliği |
| `refactor` | Davranışı değiştirmeyen kod düzenlemesi |
| `docs` | Doküman |
| `chore` | Yapılandırma, bağımlılık vb. |

Örnekler:
```
feat(auth): öğrenci kayıt uç noktası eklendi [UNI-12]
style(home): etkinlik kartlarına durum etiketi eklendi [UNI-18]
fix(calendar): saat dilimi hatası düzeltildi [UNI-40]
```

### 10.5 Önerilen Klasör Yapısı
```
unigo-dijital/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── core/          # ayarlar, güvenlik, JWT
│   │   ├── models/        # SQLAlchemy modelleri
│   │   ├── schemas/       # Pydantic şemaları
│   │   ├── routers/       # auth, events, communities, sks ...
│   │   └── services/      # e-posta, dosya yükleme, raporlar
│   ├── seed/              # SKS hesabı ve örnek veri script'leri
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── index.html
│   ├── pages/             # giriş, kayıt, etkinlikler, panel ...
│   ├── css/
│   ├── js/
│   ├── i18n/              # tr.json, en.json
│   └── assets/            # logo, ikonlar
├── docs/
│   └── UniGo_Dijital_Proje_Dokumani.md
└── README.md
```

---

## 11. Jira Planı ve Görev Dağılımı

### 11.1 Rol Dağılımı (3 kişi)
| Üye | Ana Sorumluluk | Destek Alanı |
|---|---|---|
| Üye 1 | **Backend** – FastAPI, kimlik doğrulama, API uç noktaları | Güvenlik |
| Üye 2 | **Frontend** – HTML/CSS/JS, sayfa tasarımları, responsive yapı, animasyonlar | Harita (Leaflet) |
| Üye 3 | **Veritabanı ve Raporlama** – şema, seed verisi, istatistik/rapor sorguları, SKS paneli | Proje yönetimi (Jira), test |

> Herkes kendi alanına ek olarak diğerlerinin PR'larını inceler. Roller esnektir; günlük toplantılarda yük dengelenir.

### 11.2 Epic'ler
| Kod | Epic | İçerik |
|---|---|---|
| UNI-E1 | Altyapı | Repo, klasör yapısı, Supabase projesi ve PostgreSQL bağlantısı, FastAPI iskeleti, ortam değişkenleri |
| UNI-E2 | Tasarım Sistemi | Renk/font değişkenleri, ortak bileşenler (buton, kart, form, menü), TR/EN dil altyapısı |
| UNI-E3 | Kimlik Doğrulama | Kayıt (öğrenci/topluluk), giriş, e-posta doğrulama, şifre sıfırlama, JWT |
| UNI-E4 | Ziyaretçi Ana Sayfası | Üst menü, karşılama animasyonu, etkinlik kartları, açıklama bölümü, Hakkımızda |
| UNI-E5 | Öğrenci Arayüzü | Ana sayfa, etkinlikler, topluluklar ve üyelik başvurusu, takvim, profil, bildirimler |
| UNI-E6 | Keşfet – Harita | Leaflet haritası, işaretçiler, filtreler, açılır bilgi kartları |
| UNI-E7 | Rehber | Rehber sayfaları ve içerikleri |
| UNI-E8 | Topluluk Paneli | İlk giriş profil oluşturma, panel, etkinlik yönetimi, hedef kitle, form oluşturma, üyelik başvurusu yönetimi, istatistikler |
| UNI-E9 | SKS Paneli | Topluluk hesap onayları ve onay e-postası, etkinlik inceleme, raporlar, dışa aktarma |
| UNI-E10 | Test, Demo ve Sunum | Örnek veri, uçtan uca test, yerel ortamda sunum kurulumu, sunum hazırlığı |

### 11.3 Sprint Planı (1 hafta – 3 sprint)
Sunuma **1 hafta** kaldığı için 7 gün **3 kısa sprinte** bölünür. Her sprint sonunda çalışan bir sürüm `main` dalına alınır. Üç kişi her sprintte kendi alanında paralel çalışır.

| Sprint | Süre | Hedef | Sprint Sonu Sürümü |
|---|---|---|---|
| **Sprint 1 – Temel** | Gün 1–2 | Altyapı, tasarım sistemi, kimlik doğrulama, ziyaretçi ana sayfası, seed verisi | `v0.1`: kayıt olunabiliyor, giriş yapılınca role göre doğru sayfa açılıyor |
| **Sprint 2 – Ana Özellikler** | Gün 3–5 | Etkinlikler, topluluklar ve üyelik, topluluk paneli, SKS onayı, harita | `v0.2`: P1 kapsamındaki tüm akışlar uçtan uca çalışıyor |
| **Sprint 3 – Test ve Sunum** | Gün 6–7 | P2 özellikleri (zaman kalırsa), uçtan uca test, hata düzeltme, sunum hazırlığı | `v1.0`: sunum sürümü |

#### Kapsam Önceliklendirmesi
Tüm özellikleri 1 haftada bitirmek gerçekçi olmadığı için işler üç önceliğe ayrılır. Önce P1'in tamamı bitirilir, P2 ve P3'e ancak P1 tamamlandıktan sonra geçilir.

| Öncelik | Anlamı | Kapsam |
|---|---|---|
| **P1 – Sunum için şart** | Bunlar olmadan demo yapılamaz | Altyapı ve tasarım sistemi; öğrenci/topluluk kaydı, giriş, JWT ve rol yönlendirmesi; ziyaretçi ana sayfası (menü, etkinlik kartları, açıklama bölümü); etkinlik listesi, detayı ve etkinliğe katılım; topluluk listesi, tanıtım sayfası ve üyelik başvurusu; topluluk paneli (ilk giriş profil oluşturma, etkinlik oluşturma/düzenleme, durumu elle güncelleme, üyelik başvurularını onaylama); SKS paneli (topluluk onayı/reddi, belge görüntüleme); Keşfet haritası; seed verisi ve demo hesapları |
| **P2 – Zaman kalırsa** | Demoyu zenginleştirir | Öğrenci ana sayfasında öneriler ve duyurular; takvim; profil sayfası; topluluk istatistikleri; SKS raporları (grafikler); rehber sayfaları (seed içerikleriyle); karşılama animasyonu; onay e-postasının gerçekten gönderilmesi (yetişmezse e-posta içeriği konsola/loga yazdırılır) |
| **P3 – Sunum sonrasına** | Bu hafta yapılmaz | Bildirim ve hatırlatma sistemi; şifre sıfırlama; e-posta doğrulama; rapor dışa aktarma (xlsx/pdf); TR/EN dil desteği; hedef kitleye göre bildirim; istek sınırlaması (`slowapi`) |

#### Sprint 1 – Temel (Gün 1–2)
| Üye | Görevler |
|---|---|
| Üye 1 – Backend | Repo ve klasör yapısı, FastAPI iskeleti, `.env`, CORS · Kayıt (öğrenci/topluluk + belge yükleme), giriş, JWT, rol kontrolü, onay bekleyen topluluğun girişini engelleme |
| Üye 2 – Frontend | Tasarım sistemi (renk/font değişkenleri, buton, kart, form, üst menü) · Ziyaretçi ana sayfası (menü, etkinlik kartları, açıklama bölümü) · Giriş ve kayıt sayfaları |
| Üye 3 – Veritabanı / SKS | **Supabase projesini açma, ekip üyelerini ekleme, bağlantıyı test etme (ilk gün)** · SQLAlchemy modelleri ve tabloların oluşturulması · Seed script'i: SKS hesabı, topluluklar, öğrenciler, etkinlikler (koordinatlarla), demo hesapları |

**Bitiş kriteri:** Üç demo hesabıyla giriş yapılabiliyor ve her biri kendi sayfasına yönleniyor. Ziyaretçi ana sayfasında seed'deki etkinlikler görünüyor.

#### Sprint 2 – Ana Özellikler (Gün 3–5)
| Üye | Görevler |
|---|---|
| Üye 1 – Backend | Etkinlik ve topluluk uç noktaları (liste, detay, filtre, katılım, üyelik başvurusu) · Topluluk paneli uç noktaları (profil oluşturma, etkinlik oluştur/düzenle, durumu elle güncelleme, üyelik onayı/reddi) · `/events/map` |
| Üye 2 – Frontend | Etkinlik listesi/detay, topluluk listesi/tanıtım sayfaları · Topluluk paneli (ilk giriş profil oluşturma, etkinlik formu ve haritadan konum seçme, başvuru listesi) · Keşfet haritası (Leaflet, özel işaretçiler, cluster, filtre) |
| Üye 3 – Veritabanı / SKS | SKS paneli: topluluk onay/ret uç noktaları ve ekranı, belge görüntüleme, onay e-postası (yetişmezse konsola yazdırma) · Seed'i genişletme (başvurular, üyelikler, katılımlar) · P2 için istatistik ve rapor sorgularına başlangıç |

**Bitiş kriteri:** Şu akış baştan sona çalışıyor: topluluk kaydı → SKS onayı → profil oluşturma → etkinlik oluşturma → öğrencinin etkinliği haritada görüp katılması → öğrencinin üyelik başvurusu → topluluğun başvuruyu onaylaması.

#### Sprint 3 – Test ve Sunum (Gün 6–7)
| Üye | Görevler |
|---|---|
| Üye 1 – Backend | Entegrasyon ve hata düzeltme · Zaman kalırsa P2 uç noktaları (takvim, profil, öneriler) · `develop` → `main`, `v1.0` etiketi |
| Üye 2 – Frontend | Responsive kontroller ve görsel düzeltmeler · Zaman kalırsa P2 ekranları (takvim, profil, karşılama animasyonu) · Sunum ekran akışının provası |
| Üye 3 – Veritabanı / SKS | **Uçtan uca test** (3 demo hesabıyla tüm akış), hata kayıtlarını Jira'ya açma · Zaman kalırsa SKS raporları ve topluluk istatistikleri · Seed ile veritabanını sıfırlama, sunum slaytları |

> **Kurallar:**
> - Her gün 15 dakikalık kısa bir toplantıyla (stand-up) ilerleme ve engeller konuşulur.
> - Her sprintin son akşamı 15–20 dakikalık bir değerlendirme yapılır. Bitmeyen işler bir sonraki sprinte taşınır veya önceliği düşürülür.
> - Gün 6 akşamından sonra yeni özellik eklenmez, yalnızca hata düzeltilir.

### 11.4 Jira Kullanım Kuralları
- Görev tipi: **Story** (kullanıcıya görünen özellik), **Task** (teknik iş), **Bug** (hata).
- Kart durumları: `To Do` → `In Progress` → `In Review` (PR açık) → `Done` (PR birleştirildi).
- Her Story'ye kabul kriterleri yazılır. Ör.: *"Öğrenci `@ogr.deu.edu.tr` dışında bir adresle kayıt olamaz."*
- Proje anahtarı: `UNI` (dal ve commit adlarında kullanılır).

---

## 12. Sunum İçin Örnek Veri (Seed)

Demo sırasında ekranların boş görünmemesi için `backend/seed/` altında tek komutla çalışan bir script hazırlanır (`python -m seed.run`).

| Veri | Miktar | Açıklama |
|---|---|---|
| SKS hesabı | 1 | Ekibin belirlediği e-posta ve şifre (hash'lenmiş) |
| Topluluk | 10–12 | Farklı faaliyet alanlarından kurgusal topluluklar; çoğu onaylı, 2–3 tanesi **onay bekliyor** (SKS onay akışını göstermek için) |
| Öğrenci | 30–40 | Farklı fakülte, bölüm ve sınıflarda; ilgi alanları atanmış. 1 tanesi demo hesabı olarak sabit e-posta/şifre ile |
| Etkinlik | 40–50 | Konferans, seminer, konser, atölye vb.; **geçmiş, devam eden ve yaklaşan** etkinliklerin karışımı; DEÜ kampüslerinde (Tınaztepe, Dokuzçeşmeler, Alsancak vb.) gerçek koordinatlarla |
| Başvuru / katılım | 300+ | İstatistik ve rapor grafiklerinin anlamlı görünmesi için |
| Üyelik (onaylı ve bekleyen), kayıt, duyuru, bildirim | Yeterli miktarda | Öğrenci ana sayfası ve bildirimler dolu görünsün diye |
| Rehber içerikleri | Her kategoride 2–3 yazı | CV, staj, MT programları, mülakat vb. |

**Sunum için hazır demo hesapları:**
| Hesap Türü | Kullanım |
|---|---|
| Öğrenci demo hesabı | Öğrenci arayüzünü göstermek için |
| Topluluk demo hesabı | Etkinlik oluşturma ve istatistikleri göstermek için |
| SKS hesabı | Onay ve rapor ekranlarını göstermek için |

> Topluluk ve öğrenci isimleri kurgusal olur; gerçek kişi bilgisi kullanılmaz. Script tekrar çalıştırıldığında veritabanını temizleyip baştan doldurabilir, böylece sunum öncesi veri her zaman aynı durumda olur.

---

## 13. Kararlar

### 13.1 Alınan Kararlar (5 Aralık 2026)
- [x] **Veritabanı:** Supabase üzerinde PostgreSQL (ücretsiz plan). Supabase yalnızca veritabanı olarak kullanılır, kimlik doğrulama projenin kendi JWT yapısıyla yapılır. *(Bölüm 3.1)*
- [x] **Hesap tabloları:** Hesaplar 2 tabloda tutulur: `users` (öğrenci + topluluk, `rol` alanıyla, e-posta benzersiz) ve `sks_admins`. Profil bilgileri `students` / `communities` tablolarında. *(Bölüm 6, 7)*
- [x] **Etkinlik durumu:** `events.durum` alanında saklanır ve topluluk tarafından panelden elle güncellenir. Otomatik hesaplama yapılmaz.
- [x] **CSRF koruması:** Proje canlıya alınmayacağı için şimdilik kapsam dışı. *(Bölüm 9.2)*
- [x] **Takip / üyelik:** Ayrı takip özelliği kaldırıldı. Yalnızca üyelik başvurusu var. Onaylanan üyeler topluluğu takip ediyor olarak görünür. *(Bölüm 5.3.4, 5.4.2.1, 6)*
- [x] **Üniversite alanı:** İleride başka üniversiteler eklenebilmesi için kalıyor.
- [x] **Etkinlik onayı:** Etkinlikler için SKS ön onayı yok. Etkinlik oluşturulduğu anda yayınlanır.
- [x] **Kontenjan:** Etkinlikler kontenjansız. Kontenjan alanı kaldırıldı.
- [x] **Hedefli etkinlikler:** Ziyaretçiler dahil herkese görünür. Hedef kitle öneri ve bildirimleri yönlendirir.
- [x] **Onay bekleyen topluluk:** Giriş yapamaz. SKS onayından sonra "Hesabınız onaylanmıştır" e-postası gönderilir. İlk girişte profil oluşturma ekranı açılır. *(Bölüm 5.2.1, 5.4.0, 7)*
- [x] **Sprint planı:** Sunuma 1 hafta kaldı; 7 gün 3 sprinte bölündü (Gün 1–2, Gün 3–5, Gün 6–7), işler P1/P2/P3 öncelikleriyle planlandı. *(Bölüm 11.3)*
- [x] **Yayına alma / hosting:** Proje canlıya alınmayacak; sunum yerel ortamda yapılacak. Veritabanı yine bulutta.

*7 Aralık 2026 itibarıyla 13.2'den taşınan kararlar:*
- [x] **E-posta doğrulama yöntemi:** Doğrulama kodu ile yapılır.
- [x] **Rol dağılımı:** Yapıldı. *(Bölüm 11.1)*
- [x] **Kapsam önceliklendirmesi:** Bölüm 11.3'teki P1 / P2 / P3 ekipçe onaylandı.
- [x] **Üyelikten ayrılma:** Öğrenci bir topluluğun üyeliğinden ayrılabilir, arayüzde "Üyelikten ayrıl" butonu bulunur.
- [x] **Red bildirimi:** SKS'nin reddettiği topluluğa bilgilendirme e-postası gönderilir.
- [x] **Hedef kitle dışındaki öğrenciler:** Etkinlik herkese gösterilir. Katılım formunda hedef kitle işaretlenirse altta "Yalnızca YBS öğrencileri" gibi turuncu bir uyarı yazısı görünür.
- [x] **Etkinlik iptali:** Etkinlik "İptal edildi" olarak işaretlenebilir ve katılan herkese bildirim gönderilir.
- [x] **Rehber içerikleri:** SKS paneline içerik ekleme ekranı eklenir. Seed verisi başlangıç içeriği olarak kalır.
- [x] **Hatırlatma bildirimleri:** Python APScheduler kütüphanesi ile gönderilir.

### 13.2 Açık Kararlar
- [ ] E-posta gönderim servisi (ör. Gmail SMTP, SendGrid, Brevo). Doğrulama, şifre sıfırlama ve topluluk onay e-postaları için gerekli.
- [ ] Logo teslimi (ekip)

---

## 14. Geliştirmede Kullanılan Yapay Zeka Araçları, MCP Sunucuları ve Skill'ler

| Tarih | Görev | Araç | Tür | Amaç |
|---|---|---|---|---|
| 7 Ara | UNI-51/52/54 | Claude | Yapay zeka asistanı | Tasarım sistemi (buton, form, kart), mobil menü ve ön yüz klasör yapısı için kod taslağı |
| 7 Ara | UNI-24 | Claude | Yapay zeka asistanı | Ziyaretçi ana sayfası (menü, etkinlik kartları, açıklama bölümü) için kod taslağı |
| 7 Ara | UNI-38 | Claude | Yapay zeka asistanı | Logo, favicon ve ortak üst menü için kod taslağı |
| 7 Ara | UNI-25 | Claude | Yapay zeka asistanı | Öğrenci ana sayfası (karşılama, topluluklarım, kayan etkinlikler, öneriler, duyurular) için kod taslağı |
| 7 Ara | UNI-26 | Claude | Yapay zeka asistanı | Keşfet etkinlik haritası (Leaflet, işaretçiler, filtreler), etkinlik başvuru sayfası ve sayfa genişlik düzeni için kod taslağı |
| 7 Ara | UNI-55 | Claude | Yapay zeka asistanı | Rehber/SSS sayfası (arama, konu filtresi, açılır sorular) için kod taslağı |
| 7 Ara | UNI-25 | Claude | Yapay zeka asistanı | Takvim, profil (fotoğraf, kapak, ilgi alanları) ve bildirimler sayfaları için kod taslağı |