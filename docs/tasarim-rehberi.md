# UniGo tasarım rehberi

UNI-50 kapsamında hazırlandı. Tüm sayfalarda aynı görünümü korumak için kısa ve uygulanabilir kurallar. Değerlerin hepsi `frontend/css/style.css` içindeki `:root` değişkenlerinde tanımlıdır; sayfalarda renk ya da boyutu elle yazmak yerine bu değişkenleri kullanın. Canlı örnekler için `frontend/pages/tasarim.html` sayfasını açın.

## 1. Renkler

Palet proje dokümanının 4. bölümünden alınmıştır. Her rengin bir görevi vardır; görevi dışında kullanmayın.

| Değişken | Renk | Görevi | Yazı rengi olarak |
|---|---|---|---|
| `--navy` | `#0A1680` | Marka rengi: üst menü, başlıklar, ana buton, bağlantılar | Evet (beyaz zeminde 14.3:1) |
| `--text` | `#1E2554` | Gövde metni | Evet (14.3:1) |
| `--muted` | `#5C648F` | Tarih, konum gibi yardımcı metinler | Evet (beyaz zeminde 5.6:1) |
| `--blue` | `#93B2F8` | Kart kapağı, yumuşak vurgu zemini | Hayır (beyaz zeminde 2.1:1) |
| `--line` | `#D6E0FB` | Kenarlık, ayırıcı, pasif etiket zemini | Hayır |
| `--cream` | `#FBEDB0` | Duyuru ve bilgi kutusu zemini | Hayır |
| `--gold` | `#F1B94C` | Lacivert zemin üstünde vurgu: menüde aktif sayfa çizgisi, odak çerçevesi | Yalnızca lacivert zeminde (8.2:1) |
| `--red` | `#FB2943` | Büyük vurgular, ikonlar | Hayır (beyaz zeminde 3.75:1) |
| `--red-dark` | `#D41F36` | Üzerinde beyaz yazı olan kırmızı zeminler ("Yaklaşan" etiketi, hata) | Beyaz yazı 5.2:1 |
| `--white` | `#FCFDFF` | Sayfa zemini | — |

Kurallar:

- Bir ekranda tek bir ana vurgu rengi olsun: lacivert. Kırmızı ve altın yalnızca dikkat çekmesi gereken küçük alanlarda kullanılır.
- Altın ve açık mavi beyaz zemin üstünde **yazı ya da ince çizgi olarak kullanılmaz**; okunmaz.
- Küçük yazı (18px altı) en az 4.5:1, büyük yazı ve kenarlık/ikon gibi öğeler en az 3:1 kontrast taşımalıdır. Yeni bir renk eşleşmesi eklerken bunu kontrol edin.

### Etkinlik durumu renkleri

| Durum | Zemin | Yazı | Kontrast |
|---|---|---|---|
| Yaklaşan | `--red-dark` | beyaz | 5.2:1 |
| Devam ediyor | `--gold` | `--navy` | 8.2:1 |
| Tamamlandı | `--line` | `--text` | 11:1 |

## 2. Yazı tipleri

- **Başlıklar:** Poppins 600/700 (`--font-head`)
- **Gövde ve arayüz:** Inter 400/600 (`--font-body`)

| Değişken | Boyut | Kullanım |
|---|---|---|
| `--fs-2xl` | 2.25rem (36px) | Sayfa başlığı (h1), sayfada bir kez |
| `--fs-xl` | 1.6rem (≈26px) | Bölüm başlığı (h2) |
| `--fs-lg` | 1.25rem (20px) | Kart ve kutu başlığı (h3) |
| `--fs-base` | 1rem (16px) | Gövde metni, form alanları |
| `--fs-sm` | 0.9rem (≈14px) | Yardımcı metin (tarih, konum) |
| `--fs-xs` | 0.8rem (≈13px) | Etiketler; bundan küçük yazı kullanmayın |

- Satır yüksekliği gövdede 1.5, başlıklarda 1.2.
- Bir satır en fazla 70 karakter civarında olsun (`max-width: 65ch`).
- Büyük harfle yazılmış etiket ve başlık kullanmayın; yalnızca ilk harf büyük.

## 3. Boşluk

Tüm boşluklar 4px tabanlı ölçekten seçilir:

| Değişken | Değer |
|---|---|
| `--space-1` | 4px |
| `--space-2` | 8px |
| `--space-3` | 12px |
| `--space-4` | 16px |
| `--space-5` | 24px |
| `--space-6` | 32px |
| `--space-7` | 48px |

- Kart içi boşluk `--space-4`, kartlar arası `--space-5`.
- Bölümler arası `--space-7`.
- Form etiketi ile alan arası `--space-1`, alanlar arası `--space-3`.

## 4. Köşe yuvarlaklığı ve gölge

| Değişken | Değer | Kullanım |
|---|---|---|
| `--radius-sm` | 8px | Buton, form alanı |
| `--radius-md` | 14px | Kart, kutu, modal |
| `--radius-pill` | 999px | Etiket (badge), filtre çipi |
| `--shadow-sm` | hafif | Kart üzerine gelindiğinde |
| `--shadow-md` | belirgin | Açılır menü, modal |

Kartlar varsayılan olarak gölgesiz, `--line` kenarlıklıdır; gölge yalnızca etkileşimde ya da üstte duran katmanlarda kullanılır.

## 5. Logo

- Logo dosyaları (UNI-17) `frontend/assets/logo/` klasörüne SVG ve PNG olarak eklenmelidir. Dosyalar eklenene kadar menüde metin logo kullanılır: "UniGo", Poppins 700.
- Lacivert zeminde beyaz, açık zeminde lacivert logo kullanılır. Logo kırmızı, altın ya da fotoğraf üstüne konmaz.
- Logonun çevresinde en az logonun yüksekliğinin yarısı kadar boşluk bırakılır. Logo esnetilmez, döndürülmez, gölge eklenmez.
- Menüdeki en küçük boyut 24px yüksekliktir.

## 6. İkonlar

- Tek bir ikon seti kullanılır: çizgi (outline) stili, 2px çizgi kalınlığı, yuvarlak uçlar. Önerilen set: Lucide (ücretsiz, SVG).
- Boyutlar: metin içinde 16px, buton ve menüde 20px, boş durum ekranlarında 48px.
- İkon rengi yanındaki metinle aynıdır. Yalnız başına anlam taşıyan ikonlara `aria-label` verilir.
- Emoji ikon olarak kullanılmaz.

## 7. Erişilebilirlik ve etkileşim

- Klavye odağı her zaman görünür: açık zeminde 3px lacivert çerçeve, lacivert zeminde (menü) altın çerçeve.
- Tıklanabilir alanlar en az 44×44px.
- Form alanlarının kenarlığı zemine karşı en az 3:1 olmalı. Şu an kullanılan `--blue` kenarlık 2.1:1 kalıyor; UNI-51'de `--muted` ya da `--navy` ile değiştirilmesi önerilir.
- Renk tek başına bilgi taşımaz: durum etiketlerinde renk yanında mutlaka metin de bulunur.
- Hareketler 150–250ms sürer ve `prefers-reduced-motion` açıkken kapatılır.

## 8. Duyarlı tasarım

| Kırılma noktası | Genişlik | Düzen |
|---|---|---|
| Mobil | 600px altı | Tek sütun, menü yatay kaydırılabilir |
| Tablet | 600–1024px | Kartlar 2 sütun |
| Masaüstü | 1024px üstü | İçerik en fazla 1100px, kartlar 3 sütun |

Ayrıntılı responsive ve TR/EN kuralları UNI-52'de tamamlanacaktır.
