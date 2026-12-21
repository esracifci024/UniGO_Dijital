// UniGo – TR/EN dil desteği (tek dosya, sayfalara dokunmadan çalışır)
// Not: bu dosya mobil açılış ekranı ve mobil menü düzenini (js/mobil.js) da yükler.
(function () {
  if (window.__unigoAcilisYuklendi) return;
  window.__unigoAcilisYuklendi = true;
  var b = document.currentScript && document.currentScript.src;
  if (!b) return;
  var yol = b.replace(/i18n\.js.*$/, 'mobil.js');
  if (document.readyState === 'loading') document.write('<script src="' + yol + '"><\/script>');
  else { var s = document.createElement('script'); s.src = yol; document.head.appendChild(s); }
})();
// Nasıl çalışır: sayfadaki Türkçe metinleri aşağıdaki sözlükten (DICT) bulup İngilizceye çevirir.
// Sözlükte olmayan metin Türkçe kalır. Yeni bir metin çevirmek için DICT'e  'Türkçe': 'English',  satırı ekleyin.
// Seçim tarayıcıda (localStorage: unigo_dil) saklanır; adrese ?dil=en veya ?dil=tr eklenerek de değiştirilebilir.
(function () {
  if (window.__unigoI18n) return;
  window.__unigoI18n = true;

  var DICT = {
 "Menü": "Menu",
 "Ana Sayfa": "Home",
 "Hakkımızda": "About",
 "Etkinlikler": "Events",
 "Topluluklar": "Communities",
 "Keşfet": "Explore",
 "Rehber": "Guide",
 "Takvim": "Calendar",
 "Bildirimler": "Notifications",
 "Profil": "Profile",
 "Giriş Yap / Kayıt Ol": "Log in / Sign up",
 "Çıkış": "Log out",
 "Ana menü": "Main menu",
 "UniGo ana sayfa": "UniGo home",
 "Dil seçimi (şimdilik yalnızca Türkçe)": "Language",
 "Dil seçimi": "Language",
 "Kampüste ne olup": "What's happening on",
 "bittiğini": "campus –",
 "kaçırma.": "don't miss it.",
 "Dokuz Eylül Üniversitesi'ndeki konferans, konser, atölye ve topluluk etkinliklerini tek yerde bul, haritada gör, takvimine ekle.": "Find conferences, concerts, workshops and community events at Dokuz Eylül University in one place, see them on the map and add them to your calendar.",
 "Kayıt ol": "Sign up",
 "Kampüste ne olup bittiğini kaçırma.": "Don't miss what's happening on campus.",
 "Etkinliklere göz at": "Browse events",
 "Örnek görünüm": "Sample view",
 "Öne çıkan etkinlikler": "Featured events",
 "Tüm etkinlikler": "All events",
 "UniGo ile neler yapabilirsin?": "What can you do with UniGo?",
 "Etkinlikleri keşfet": "Discover events",
 "Üniversitedeki tüm etkinlikler tek sayfada, kategori ve tarihe göre filtrelenebilir.": "All university events on one page, filterable by category and date.",
 "Toplulukları tanı": "Get to know communities",
 "Öğrenci topluluklarını incele, üyelik başvurunu doğrudan yap.": "Explore student communities and apply for membership directly.",
 "Sana uygun öneriler al": "Get recommendations for you",
 "Bölümüne ve ilgi alanlarına göre etkinlik önerileri gör.": "See event suggestions based on your department and interests.",
 "Haritada gör": "See on the map",
 "Etkinliklerin yerlerini İzmir haritasında bul.": "Find where events take place on the İzmir map.",
 "Takvimini oluştur": "Build your calendar",
 "Kayıt olduğun etkinlikler takviminde görünsün, hatırlatma al.": "Events you register for show up in your calendar, with reminders.",
 "Rehberden yararlan": "Use the guide",
 "CV, staj ve mülakat hazırlığı için rehber içerikleri oku.": "Read guide content for CV, internship and interview preparation.",
 "UniGo Dijital · Dokuz Eylül Üniversitesi öğrencileri için": "UniGo Dijital · For Dokuz Eylül University students",
 "Etkinlik haritası örneği": "Sample event map",
 "UniGo – DEÜ etkinliklerini keşfet": "UniGo – Discover DEÜ events",
 "Devam ediyor": "Ongoing",
 "Devam Ediyor": "Ongoing",
 "Yaklaşan": "Upcoming",
 "Tamamlandı": "Completed",
 "Konferans": "Conference",
 "Konser": "Concert",
 "Atölye": "Workshop",
 "Seminer": "Seminar",
 "Etkinlik": "Event",
 "Üniversitedeki tüm etkinlikleri tek yerde keşfedin.": "Discover all university events in one place.",
 "Kategori": "Category",
 "Tümü": "All",
 "Durum": "Status",
 "Bu tarihten sonra": "After this date",
 "Filtreleri temizle": "Clear filters",
 "Arama": "Search",
 "Oca": "Jan",
 "Şub": "Feb",
 "Nis": "Apr",
 "Haz": "Jun",
 "Tem": "Jul",
 "Ağu": "Aug",
 "Eyl": "Sep",
 "Eki": "Oct",
 "Kas": "Nov",
 "Ara": "Dec",
 "Etkinlik, topluluk veya yer ara…": "Search events, communities or places…",
 "Bu filtrelere uygun etkinlik yok. Filtreleri temizleyip tekrar deneyin.": "No events match these filters. Clear the filters and try again.",
 "Aramana uygun etkinlik bulunamadı. Başka bir kelime dene ya da filtreleri temizle.": "No events match your search. Try another word or clear the filters.",
 "Etkinlikler yüklenemedi. Sayfayı yenileyip tekrar deneyin.": "Events could not be loaded. Refresh the page and try again.",
 "Detay →": "Details →",
 "Öğrenci topluluklarını tanıyın. Üyelik başvurusu ve etkinlikler için bir topluluğa tıklayın.": "Get to know student communities. Click a community to apply for membership and see its events.",
 "Faaliyet alanı": "Field of activity",
 "Çevre": "Environment",
 "Doğa": "Nature",
 "İş Dünyası": "Business",
 "Kariyer": "Career",
 "Müzik": "Music",
 "Sahne": "Stage",
 "Sanat": "Art",
 "Sosyal Sorumluluk": "Social responsibility",
 "Spor": "Sports",
 "Teknoloji": "Technology",
 "Filtreyi temizle": "Clear filter",
 "Bu faaliyet alanında topluluk bulunamadı. Filtreyi temizleyip tekrar deneyin.": "No communities found in this field. Clear the filter and try again.",
 "Topluluklar yüklenemedi. Sayfayı yenileyip tekrar deneyin.": "Communities could not be loaded. Refresh the page and try again.",
 "İşletme Fakültesi": "Faculty of Business",
 "Bilişim sistemleri, veri ve kariyer üzerine seminer ve atölyeler düzenler.": "Organizes seminars and workshops on information systems, data and careers.",
 "Güzel Sanatlar Fakültesi": "Faculty of Fine Arts",
 "Konserler, açık mikrofon geceleri ve müzik atölyeleri.": "Concerts, open-mic nights and music workshops.",
 "Mühendislik Fakültesi": "Faculty of Engineering",
 "CTF yarışmaları, güvenlik eğitimleri ve sektör buluşmaları.": "CTF competitions, security trainings and industry meetups.",
 "İktisadi ve İdari Bilimler Fakültesi": "Faculty of Economics and Administrative Sciences",
 "Girişimci konuşmaları, fikir yarışmaları ve mentorluk programları.": "Entrepreneur talks, idea competitions and mentorship programs.",
 "Fotoğraf yürüyüşleri, sergiler ve teknik eğitimler.": "Photo walks, exhibitions and technical trainings.",
 "Edebiyat Fakültesi": "Faculty of Letters",
 "Sezon boyunca oyunlar sahneler, yeni üyelere oyunculuk atölyesi verir.": "Stages plays throughout the season and offers acting workshops to new members.",
 "Doğa Sporları Kulübü": "Outdoor Sports Club",
 "Spor Bilimleri Fakültesi": "Faculty of Sport Sciences",
 "Doğa yürüyüşleri, kamp ve tırmanış etkinlikleri.": "Hiking, camping and climbing events.",
 "Sürdürülebilirlik Topluluğu": "Sustainability Community",
 "Kampüste geri dönüşüm ve enerji tasarrufu projeleri yürütür.": "Runs recycling and energy-saving projects on campus.",
 "etkinlik haritada": "events on the map",
 "Tarih": "Date",
 "Bugün": "Today",
 "Bu hafta": "This week",
 "Bu ay": "This month",
 "Kayıtlı olduğun": "Registered",
 "Devam eden": "Ongoing",
 "Harita yüklenemedi. İnternet bağlantını kontrol edip sayfayı yenile.": "The map could not be loaded. Check your internet connection and refresh the page.",
 "Bu filtreyle eşleşen etkinlik yok.": "No events match this filter.",
 "İzmir etkinlik haritası": "İzmir events map",
 "Harita filtreleri": "Map filters",
 "İşaretçi renkleri": "Marker colors",
 "Etkinlikler yüklenemedi. Sayfayı yenileyip tekrar dene.": "Events could not be loaded. Refresh the page and try again.",
 "Başvur / Detay": "Apply / Details",
 "Kayıtlısın ✓": "You're registered ✓",
 "Kayıtlı": "Registered",
 "UniGo'yu kullanırken aklına takılanlar burada. Sorunu yaz, cevabı bul.": "Everything you wonder while using UniGo is here. Type your question and find the answer.",
 "Başlangıç": "Getting started",
 "Harita": "Map",
 "Hesap": "Account",
 "Konu başlıkları": "Topics",
 "Örn. başvuru, üyelik, harita": "e.g. application, membership, map",
 "Aramanla eşleşen bir soru bulamadık. Başka kelimelerle dene.": "We couldn't find a question matching your search. Try different words.",
 "Cevabı bulamadın mı?": "Couldn't find the answer?",
 "Bize yaz, en kısa sürede dönelim.": "Write to us and we'll get back to you soon.",
 "Destek ekibine yaz": "Contact the support team",
 "UniGo nedir?": "What is UniGo?",
 "UniGo, Dokuz Eylül Üniversitesi öğrencilerine özel bir etkinlik ve topluluk keşif platformudur. Kampüsteki etkinlikleri, toplulukları ve etkinliklerin nerede olduğunu tek yerden görürsün.": "UniGo is an event and community discovery platform built for Dokuz Eylül University students. You can see campus events, communities and where events take place, all in one place.",
 "UniGo'yu kimler kullanabilir?": "Who can use UniGo?",
 "Platform DEÜ öğrencilerine özeldir. Etkinlikleri ve toplulukları ziyaretçi olarak da görebilirsin, ama başvuru ve üyelik için öğrenci hesabınla giriş yapman gerekir.": "The platform is exclusive to DEÜ students. You can also browse events and communities as a visitor, but you need to log in with your student account to apply or become a member.",
 "Giriş yapmazsam neleri görebilirim?": "What can I see if I do not log in?",
 "Ziyaretçiler etkinlik listesini, toplulukları ve haritayı gezebilir. Etkinliklere başvurmak, etkinlikleri takvimine kaydetmek ve kişisel öneriler almak için giriş gerekir.": "Visitors can browse the event list, communities and the map. Logging in is required to apply to events, save events to your calendar and get personal recommendations.",
 "Bir etkinliğe nasıl başvururum?": "How do I apply to an event?",
 "Etkinlikler sayfasından ya da haritadan etkinliği seç, açılan sayfada \"Başvur\" butonuna bas. Başvurunu aynı sayfadan iptal edebilirsin.": "Choose the event from the Events page or the map and press the \"Apply\" button on the page that opens. You can cancel your application from the same page.",
 "Etkinlik durumları ne anlama geliyor?": "What do the event statuses mean?",
 "\"Yaklaşan\" etkinlik henüz başlamamıştır. \"Devam ediyor\" etkinlik şu an sürmektedir. \"Tamamlandı\" etkinlik sona ermiştir ve yeni başvuru alınmaz.": "An \"Upcoming\" event has not started yet. An \"Ongoing\" event is happening right now. A \"Completed\" event has ended and no new applications are accepted.",
 "Etkinlikleri nasıl filtrelerim?": "How do I filter events?",
 "Etkinlikler sayfasında kategori, durum ve tarihe göre filtreleyebilirsin. Harita sayfasında kategori ve tarih (bugün, bu hafta, bu ay) filtreleri vardır.": "On the Events page you can filter by category, status and date. The map page has category and date filters (today, this week, this month).",
 "Üyelik başvurusu": "Apply for membership",
 "Bir topluluğa nasıl üye olurum?": "How do I join a community?",
 "Topluluklar sayfasında ilgini çeken topluluğa tıkla, açılan sayfada \"Üyelik başvurusu\" düğmesine bas ve formu doldur. Başvurunu topluluk değerlendirir.": "On the Communities page, click a community you like, press the \"Apply for membership\" button on its page and fill in the form. The community reviews your application.",
 "Bazı topluluklarda neden \"Üyelik başvurusu\" düğmesi yok?": "Why do some communities have no \"Apply for membership\" button?",
 "Düğme, topluluk üyelik formunun bağlantısını eklediğinde görünür. Bağlantı yoksa toplulukla doğrudan iletişime geçebilirsin.": "The button appears once the community adds a link to its membership form. If there is no link, you can contact the community directly.",
 "Haritadaki renkler ne anlama geliyor?": "What do the colors on the map mean?",
 "Lacivert işaret kayıtlı olduğun etkinlik, altın sarısı devam eden etkinlik, kırmızı ise yaklaşan etkinliktir. Birbirine yakın etkinlikler numaralı kümelerde toplanır, yakınlaştırdıkça ayrılır.": "A navy marker is an event you are registered for, gold is an ongoing event and red is an upcoming event. Nearby events are grouped into numbered clusters that split apart as you zoom in.",
 "Haritada neden bazı etkinlikler yok?": "Why are some events missing from the map?",
 "Tamamlanan etkinlikler ve konumu belirtilmemiş etkinlikler haritada gösterilmez. Seçili bir filtre de etkinlikleri gizleyebilir, \"Filtreleri temizle\" ile hepsini görebilirsin.": "Completed events and events without a location are not shown on the map. A selected filter can also hide events; use \"Clear filters\" to see them all.",
 "Şifremi unuttum, ne yapmalıyım?": "I forgot my password, what should I do?",
 "Giriş ekranındaki \"Şifremi unuttum\" bağlantısını kullan. Kayıtlı DEÜ e-posta adresine yenileme bağlantısı gönderilir.": "Use the \"Forgot password\" link on the login screen. A reset link is sent to your registered DEÜ email address.",
 "Bildirimleri nasıl yönetirim?": "How do I manage notifications?",
 "Sağ üstteki zil simgesinden duyuruları ve etkinlik hatırlatmalarını görebilirsin. Bildirim tercihleri profil ayarlarında yer alacak.": "You can see announcements and event reminders from the bell icon at the top right. Notification preferences will be available in your profile settings.",
 "← Haritaya dön": "← Back to map",
 "← Etkinliklere dön": "← Back to events",
 "← Takvime dön": "← Back to calendar",
 "Şu anda yaklaşan etkinlik yok. Yakında burada olacak.": "There are no upcoming events right now. They will appear here soon.",
 "Etkinlik bilgileri": "Event details",
 "Tarih ve saat": "Date and time",
 "Konum": "Location",
 "Yaklaşıyor": "Coming up",
 "Düzenleyen": "Organizer",
 "Haritada göster": "Show on map",
 "Başvuru": "Application",
 "Başvurmak için DEÜ öğrenci hesabınla giriş yapmalısın.": "You need to log in with your DEÜ student account to apply.",
 "Giriş yap": "Log in",
 "Başvuruyu iptal et": "Cancel application",
 "Etkinlik bulunamadı.": "Event not found.",
 "Tüm etkinliklere dön": "Back to all events",
 "Şu an devam ediyor": "Happening now",
 "Bu etkinlik sona erdi.": "This event has ended.",
 "Başvurular kapandı": "Applications closed",
 "Bu etkinliğe kayıtlısın. Görüşmek üzere!": "You're registered for this event. See you there!",
 "Başvuruldu ✓": "Applied ✓",
 "Katılmak için tek tıkla başvur. Başvurun etkinlik düzenleyicisine iletilir.": "Apply with one click. Your application is sent to the event organizer.",
 "Başvur": "Apply",
 "Başvurun alındı ✓": "Application received ✓",
 "Başvurun iptal edildi.": "Your application was cancelled.",
 "Bu hafta kampüste": "This week on campus",
 "Topluluklara göz at": "Browse communities",
 "üye olduğun topluluk": "communities joined",
 "bekleyen başvuru": "applications pending",
 "kayıtlı etkinlik": "events registered",
 "Üyesi olduğun topluluklardan": "From your communities",
 "Tüm topluluklar": "All communities",
 "✓ Üye": "✓ Member",
 "Başvuru beklemede": "Application pending",
 "✓ Üyesin": "✓ You're a member",
 "Sana önerilenler": "Recommended for you",
 "Yaklaşan etkinlikler": "Upcoming events",
 "Takvimim": "My calendar",
 "Şimdi": "Now",
 "Topluluk duyuruları": "Community announcements",
 "Yapay Zeka ve Kariyer Zirvesi için kontenjan sınırlıdır, erken kayıt önerilir.": "Capacity for the AI and Career Summit is limited, early registration is recommended.",
 "Girişimcilik Semineri konuşmacıları açıklandı. Program yakında paylaşılacak.": "The Entrepreneurship Seminar speakers have been announced. The program will be shared soon.",
 "Dönem sonu buluşması için anket açıldı, görüşlerinizi bekliyoruz.": "A survey for the end-of-term meetup is open, we look forward to your feedback.",
 "Üyeliklerin": "Your memberships",
 "Üyesi olduğun toplulukların etkinlikleri": "Events from your communities",
 "Önceki": "Previous",
 "Sonraki": "Next",
 "Yaklaşan etkinlikler ve duyurular": "Upcoming events and announcements",
 "Etkinliklerini ay ay gör. Kayıtlı olduklarını lacivert noktayla işaretledik.": "See your events month by month. Events you registered for are marked with a navy dot.",
 "Pzt": "Mon",
 "Sal": "Tue",
 "Çar": "Wed",
 "Per": "Thu",
 "Cum": "Fri",
 "Cmt": "Sat",
 "Paz": "Sun",
 "Tamamlanan": "Completed",
 "Aylık takvim": "Monthly calendar",
 "Önceki ay": "Previous month",
 "Sonraki ay": "Next month",
 "Bu gün için etkinlik yok.": "No events for this day.",
 "🖼 Kapak fotoğrafı ekle": "🖼 Add cover photo",
 "🖼 Kapağı değiştir": "🖼 Change cover photo",
 "Kapağı kaldır": "Remove cover",
 "Fotoğrafı kaldır": "Remove photo",
 "üye olduğum topluluk": "communities joined",
 "ilgi alanı": "interests",
 "etkinlik bu hafta": "events this week",
 "Bilgilerim": "My details",
 "Adın": "Your name",
 "Hakkımda": "About me",
 "Bölüm": "Department",
 "Yönetim Bilişim Sistemleri": "Management Information Systems",
 "İşletme": "Business Administration",
 "İktisat": "Economics",
 "Bilgisayar Mühendisliği": "Computer Engineering",
 "Elektrik-Elektronik Mühendisliği": "Electrical and Electronics Engineering",
 "Endüstri Mühendisliği": "Industrial Engineering",
 "Makine Mühendisliği": "Mechanical Engineering",
 "İnşaat Mühendisliği": "Civil Engineering",
 "Tıp": "Medicine",
 "Hukuk": "Law",
 "Mimarlık": "Architecture",
 "Güzel Sanatlar": "Fine Arts",
 "Eğitim Bilimleri": "Educational Sciences",
 "Fen Fakültesi": "Faculty of Science",
 "Diğer": "Other",
 "Sınıf": "Year",
 "Hazırlık": "Preparatory",
 "1. sınıf": "1st year",
 "2. sınıf": "2nd year",
 "3. sınıf": "3rd year",
 "4. sınıf": "4th year",
 "Yüksek lisans": "Master's",
 "Takvime kaydet": "Save to calendar",
"Takvime kaydedildi ✓": "Saved to calendar ✓",
"Takvimden kaldır": "Remove from calendar",
"Takvime kaydedildi. Takvim sayfasında görebilirsin.": "Saved to your calendar. You can see it on the Calendar page.",
"Takvimden kaldırıldı.": "Removed from calendar.",
"Takvime kaydetmek için öğrenci hesabınla giriş yapmalısın.": "Log in with your student account to save to your calendar.",
"Takvime kaydedilemedi. Lütfen tekrar deneyin.": "Could not save to calendar. Please try again.",
 "İlgi alanlarım": "My interests",
 "(önerileri bunlara göre hazırlıyoruz)": "(we tailor your recommendations to these)",
 "Yapay Zeka": "Artificial Intelligence",
 "Girişimcilik": "Entrepreneurship",
 "Siber Güvenlik": "Cyber Security",
 "Yazılım": "Software",
 "Veri Bilimi": "Data Science",
 "Tiyatro": "Theatre",
 "Fotoğraf": "Photography",
 "Gönüllülük": "Volunteering",
 "Kitap": "Books",
 "Oyun": "Games",
 "Kaydet": "Save",
 "Sıradaki etkinliğin": "Your next event",
 "Topluluklarım": "My communities",
 "Bekleyen başvurular": "Pending applications",
 "Onay bekliyor": "Awaiting approval",
 "Yeni topluluk keşfet →": "Discover a new community →",
 "Kayıtlı etkinliklerim": "My registered events",
 "Takvimde gör →": "See in calendar →",
 "Profil fotoğrafını değiştir": "Change profile photo",
 "Profil fotoğrafı": "Profile photo",
 "Özet": "Summary",
 "Kendini birkaç cümleyle tanıt": "Introduce yourself in a few sentences",
 "Dokuz Eylül Üniversitesi": "Dokuz Eylül University",
 "Lütfen bir görsel dosyası seç.": "Please choose an image file.",
 "Fotoğraf kaydedilemedi, daha küçük bir görsel dene.": "The photo could not be saved, try a smaller image.",
 "Bu dosya okunamadı, başka bir görsel dene.": "This file could not be read, try another image.",
 "Ad boş olamaz.": "Name cannot be empty.",
 "Profilin güncellendi ✓": "Profile updated ✓",
 "Henüz bir topluluğa üye değilsin.": "You haven't joined any community yet.",
 "Bekleyen başvurun yok.": "You have no pending applications.",
 "Henüz kayıtlı olduğun etkinlik yok.": "You haven't registered for any event yet.",
 "Duyurular": "Announcements",
 "Hatırlatmalar": "Reminders",
 "Tümünü okundu yap": "Mark all as read",
 "Okundu": "Mark as read",
 "Dün": "Yesterday",
 "Bildirim türü": "Notification type",
 "Kayıtlı olduğun etkinlik yaklaşıyor": "An event you registered for is coming up",
 "Tüm bildirimleri okudun.": "You've read all notifications.",
 "Bu başlıkta bildirim yok.": "No notifications in this category.",
 // Giriş sayfası ve topluluk paneli (UNI-27)
 "Giriş": "Log in",
 "Giriş ve kayıt": "Log in and sign up",
 "Öğrenci kaydı": "Student sign-up",
 "Topluluk başvurusu": "Community application",
 "E-posta": "Email",
 "Parola": "Password",
 "Hesabın yok mu?": "Don't have an account?",
 "Ad soyad": "Full name",
 "Üniversite e-postanı kullan.": "Use your university email.",
 "En az 8 karakter; en az bir harf ve bir rakam.": "At least 8 characters, with at least one letter and one number.",
 "Seç": "Select",
 "Seçin": "Select",
 "Bölüm seçilmedi": "No department selected",
 "SKS belgenizi inceleyip başvurunuzu onayladıktan sonra giriş yapıp etkinlik ekleyebilirsiniz.": "Once SKS reviews your document and approves your application, you can log in and add events.",
 "Topluluk adı": "Community name",
 "Topluluk belgesi": "Community document",
 "PDF, JPG ya da PNG; en fazla 5 MB. Belgeyi yalnızca SKS görür.": "PDF, JPG or PNG, up to 5 MB. Only SKS can see this document.",
 "Topluluk belgesi:": "Community document:",
 "Topluluk belgesi yüklenmemiş.": "No community document uploaded.",
 "Belgeyi aç": "Open document",
 "Topluluk belgesi boş olamaz.": "The community document cannot be empty.",
 "Topluluk belgesi en fazla 5 MB olabilir.": "The community document can be at most 5 MB.",
 "Topluluk belgesi PDF, JPG ya da PNG olmalı.": "The community document must be a PDF, JPG or PNG.",
 "Bu topluluğun yüklediği belge yok.": "This community has not uploaded a document.",
 "Başvuruyu gönder": "Submit application",
 "Oturumunuzun süresi doldu. Lütfen tekrar giriş yapın.": "Your session has expired. Please log in again.",
 "Başvurunuz SKS'ye iletildi. Onaylandığında bu sayfadan giriş yapabilirsiniz.": "Your application has been sent to SKS. You can log in from this page once it is approved.",
 "Topluluk Paneli": "Community Panel",
 "Profilinizi ve etkinliklerinizi buradan yönetin. Eklediğiniz etkinlikler hemen yayına girer.": "Manage your profile and events here. Events you add are published immediately.",
 "Etkinliklerim": "My events",
 "+ Yeni etkinlik": "+ New event",
 "Yeni etkinlik": "New event",
 "Etkinliği düzenle": "Edit event",
 "Yükleniyor…": "Loading…",
 "Topluluk profili": "Community profile",
 "Açıklama": "Description",
 "Üyelik / başvuru bağlantısı": "Membership / application link",
 "Öğrencilerin topluluğa katılmak için kullanacağı form. Boş bırakırsanız gösterilmez.": "The form students use to join the community. It is hidden if left blank.",
 "Topluluk fotoğrafı": "Community photo",
 "Topluluk fotoğrafı kaldırılsın mı?": "Remove the community photo?",
 "Fotoğraf kaldırıldı.": "Photo removed.",
 "Yalnızca JPG, PNG veya WEBP dosyası seçebilirsiniz.": "You can only choose a JPG, PNG or WEBP file.",
 "Fotoğraf en fazla 3 MB olabilir. Daha küçük bir dosya seçin.": "The photo can be at most 3 MB. Choose a smaller file.",
 "← Tüm topluluklar": "← All communities",
 "Üyelik": "Membership",
 "Topluluğun etkinlikleri": "Community events",
 "Topluluk bulunamadı.": "Community not found.",
 "Topluluk yüklenemedi. Sayfayı yenileyip tekrar deneyin.": "The community could not be loaded. Refresh the page and try again.",
 "Topluluk henüz bir açıklama eklememiş.": "The community has not added a description yet.",
 "Topluluğun üyelik formu yeni sekmede açılır. Başvurunu topluluk değerlendirir.": "The community's membership form opens in a new tab. The community reviews your application.",
 "Topluluk henüz üyelik formu eklememiş.": "The community has not added a membership form yet.",
 "Topluluğun yayında etkinliği yok.": "The community has no published events.",
 "JPG, PNG veya WEBP, en fazla 3 MB. Fotoğraf yoksa baş harfler gösterilir.": "JPG, PNG or WEBP, up to 3 MB. Initials are shown if there is no photo.",
 "Profili kaydet": "Save profile",
 "Başlık": "Title",
 "ör. Tınaztepe, Kültür Merkezi": "e.g. Tınaztepe, Kültür Merkezi",
 "Başlangıç zamanı": "Start",
 "Bitiş": "End",
 "Bitiş (boşsa 2 saat sürer)": "End (2 hours if left blank)",
 "Katılım formu bağlantısı (isteğe bağlı)": "Registration form link (optional)",
 "Katılım için topluluk onayı gereksin": "Require community approval to attend",
 "Başvurular açık": "Registration open",
 "Kapalıysa sitede \"Kontenjan doldu\" yazar ve form bağlantısı gizlenir.": "When closed, the site shows \"Fully booked\" and hides the form link.",
 "Harita konumu (isteğe bağlı)": "Map location (optional)",
 "Enlem": "Latitude",
 "Boylam": "Longitude",
 "Vazgeç": "Cancel",
 "SKS yayından kaldırdı": "Unpublished by SKS",
 "SKS onayı bekliyor": "Awaiting SKS approval",
 "Kontenjan doldu": "Fully booked",
 "Katılım onaya bağlı": "Approval required",
 "Katılım formu:": "Registration form:",
 "Düzenle": "Edit",
 "Sil": "Delete",
 "Başvuruları kapat": "Close registration",
 "Başvuruları aç": "Open registration",
 "Henüz etkinliğiniz yok. \"Yeni etkinlik\" ile ilk etkinliğinizi ekleyin.": "You have no events yet. Add your first one with \"New event\".",
 "Profil kaydedildi.": "Profile saved.",
 "Başvurular kapatıldı.": "Registration closed.",
 "Başvurular açıldı.": "Registration opened.",
 "Etkinlik silindi.": "Event deleted.",
 "Etkinlik güncellendi.": "Event updated.",
 "Etkinlik eklendi ve yayına girdi.": "Event added and published.",
 "Bir hata oluştu. Lütfen tekrar deneyin.": "Something went wrong. Please try again.",
 "Sunucuya ulaşılamadı. Biraz sonra tekrar deneyin.": "Could not reach the server. Please try again shortly.",
 "Topluluk hesabınız SKS onayı bekliyor.": "Your community account is awaiting SKS approval.",
 "Geçerli bir e-posta adresi girin.": "Enter a valid email address.",
 "Etkinlik başlangıcı geçmiş bir zaman olamaz.": "The event cannot start in the past.",
 "Bitiş saati başlangıç saatinden sonra olmalı.": "The end time must be after the start time.",
 "Enlem ve boylam birlikte girilmeli.": "Latitude and longitude must be entered together.",
 "Bağlantı http:// ya da https:// ile başlamalı.": "The link must start with http:// or https://.",
 "Tamamlanmış etkinlik düzenlenemez.": "A completed event cannot be edited.",
 "Topluluk adı boş bırakılamaz.": "Community name cannot be blank.",
 "E-posta ya da parola hatalı.": "Incorrect email or password.",
 "Topluluk hesabınız SKS tarafından onaylanmadı.": "Your community account was not approved by SKS.",
 "Bu e-posta adresiyle kayıtlı bir hesap var.": "An account with this email already exists.",
 "Parola en az 8 karakter olmalı ve en az bir harf ile bir rakam içermeli.": "The password must be at least 8 characters and include at least one letter and one number.",
 "Oturum açmanız gerekiyor.": "You need to log in.",
 "Ad": "Name",
 "Katılım formu bağlantısı": "Registration form link",
 "Başvuru bağlantısı": "Application link",
 "Konum girerseniz etkinlik Keşfet haritasında da görünür.": "If you add a location, the event also appears on the Explore map.",
 "Yerleşke": "Campus",
 "Tınaztepe Yerleşkesi": "Tınaztepe Campus",
 "Dokuzçeşmeler Yerleşkesi": "Dokuzçeşmeler Campus",
 "Buca Eğitim Fakültesi": "Buca Faculty of Education",
 "Sağlık Yerleşkesi (İnciraltı)": "Health Campus (İnciraltı)",
 "Sabancı Kültür Sarayı": "Sabancı Cultural Palace",
 "Tam yeri işaretlemek için haritaya tıklayın ya da işareti sürükleyin.": "Click the map or drag the marker to set the exact spot.",
 "Etkinlik konumu haritası": "Event location map",
 "Etkinlik konumu": "Event location",
 "Konumu kaldır": "Remove location",
 // Etkinlik sayfaları (gerçek veri)
 "Örnek veri": "Sample data",
 "Kapat": "Turn off",
 "Bu etkinliğin kontenjanı doldu, yeni başvuru alınmıyor.": "This event is fully booked and no longer accepts applications.",
 "Topluluk bu etkinlik için başvuru formu eklememiş. Ayrıntılar için toplulukla iletişime geçebilirsin.": "The community has not added an application form for this event. Contact them for details.",
 "Başvuru yalnızca öğrenci hesabıyla yapılır.": "Only student accounts can apply.",
 "Topluluğun başvuru formu yeni sekmede açılır. Katılımın topluluk onayından sonra kesinleşir.": "The community's application form opens in a new tab. Your place is confirmed once they approve it.",
 "Topluluğun başvuru formu yeni sekmede açılır.": "The community's application form opens in a new tab.",
 // SKS paneli (UNI-28)
 "SKS Paneli": "SKS Panel",
 "SKS Birimi": "SKS Office",
  "© 2026 UniGo Dijital · Kampüsteki tüm etkinlikler tek yerde": "© 2026 UniGo Dijital · All campus events in one place",
  "Fotoğraf (isteğe bağlı)": "Photo (optional)",
 "JPG, PNG veya WEBP, en fazla 3 MB. Seçmezseniz kategoriye uygun varsayılan görsel kullanılır.": "JPG, PNG or WEBP, up to 3 MB. If you choose none, a default image for the category is used.",
 "5. sınıf": "5th year",
"6. sınıf": "6th year",
"Yüksek Lisans": "Master's",
 "Dokuz Eylül'de Etkinlikler ve Duyurular": "Events and Announcements at Dokuz Ey\u200blül",
"Kategoriye göre filtrele": "Filter by category",
"Eğitim": "Education",
"Eğlence": "Entertainment",
"Kültür ve Sanat": "Culture and Arts",
"Kaynağa git": "Go to source",
"Daha fazla göster": "Show more",
"Henüz duyuru yok.": "No announcements yet.",
"Bu kategoride duyuru yok.": "No announcements in this category.",
"Duyurular için backend gerekli.": "The backend is required to show announcements.",
"Duyurular yüklenemedi. Sayfayı yenileyip tekrar deneyin.": "Announcements could not be loaded. Refresh the page and try again.",
 "Topluluk başvurularını, etkinlikleri ve raporları buradan yönetin.": "Manage community applications, events and reports here.",
 "SKS paneli bölümleri": "SKS panel sections",
 "Başvurular": "Applications",
 "Raporlar": "Reports",
 "Onay bekleyen topluluklar": "Communities awaiting approval",
 "Topluluk adı veya e-posta": "Community name or email",
 "Hesap durumu": "Account status",
 "Onaylı": "Approved",
 "Reddedildi": "Rejected",
 "Başlık veya konum": "Title or location",
 "Topluluk": "Community",
 "Yayın durumu": "Publication status",
 "Yayında": "Published",
 "Yayından kaldırıldı": "Unpublished",
 "Zaman": "Time",
 "Toplulukların faaliyeti": "Community activity",
 "Yaklaşan ya da son 90 gün içinde yapılmış etkinliği olan topluluklar aktif sayılır.": "Communities with an upcoming event or one held in the last 90 days count as active.",
 "Yayındaki etkinlik": "Published events",
 "Son etkinlik": "Latest event",
 "Faaliyet": "Activity",
 "Kategoriye göre etkinlikler": "Events by category",
 "Etkinlik raporu indir": "Download event report",
 "Başlangıç tarihi (isteğe bağlı)": "Start date (optional)",
 "Bitiş tarihi (isteğe bağlı)": "End date (optional)",
 "CSV indir": "Download CSV",
 "Faaliyet raporunu CSV olarak indir": "Download the activity report as CSV",
 "Dosya Excel'de açılabilir.": "The file opens in Excel.",
 "Bekleyen başvuru": "Pending applications",
 "Onaylı topluluk": "Approved communities",
 "Yaklaşan etkinlik": "Upcoming events",
 "Yayından kaldırılan": "Unpublished events",
 "Üyelik bağlantısı:": "Membership link:",
 "Onayla": "Approve",
 "Reddet": "Reject",
 "Onayı geri al": "Revoke approval",
 "Etkinliklerini gör": "View events",
 "Onay bekleyen topluluk yok.": "No communities are awaiting approval.",
 "Bu filtrelere uygun topluluk yok.": "No communities match these filters.",
 "Bu filtrelere uygun etkinlik yok.": "No events match these filters.",
 "Yayından kaldır": "Unpublish",
 "Yeniden yayınla": "Republish",
 "Aktif": "Active",
 "Pasif": "Inactive",
 "Onaylı topluluk yok.": "No approved communities.",
 "Rapor indirildi.": "Report downloaded.",
 "Topluluk onaylandı.": "Community approved.",
 "Topluluk silindi.": "Community deleted.",
 "Topluluğun onayını geri al": "Revoke community approval",
 "Başvuruyu reddet": "Reject application",
 "Topluluk giriş yapamaz ve etkinlikleri sitede görünmez. Açıklama, giriş yapmaya çalıştığında gösterilir.": "The community cannot log in and its events are hidden from the site. The note is shown when it tries to log in.",
 "Açıklama, topluluk giriş yapmaya çalıştığında gösterilir.": "The note is shown when the community tries to log in.",
 "Topluluğun onayı geri alındı.": "Community approval revoked.",
 "Başvuru reddedildi.": "Application rejected.",
 "Etkinlik yeniden yayınlandı.": "Event republished.",
 "Etkinliği yayından kaldır": "Unpublish event",
 "Etkinlik sitede görünmez. Açıklama, topluluğun panelinde gösterilir.": "The event is hidden from the site. The note is shown in the community's panel.",
 "Etkinlik yayından kaldırıldı.": "Event unpublished.",
 "Bitiş tarihi başlangıç tarihinden önce olamaz.": "The end date cannot be before the start date.",
 "Açıklama boş bırakılamaz.": "Description cannot be blank."
};

  var AY = { 'Ocak': 'January', 'Şubat': 'February', 'Mart': 'March', 'Nisan': 'April', 'Mayıs': 'May', 'Haziran': 'June', 'Temmuz': 'July',
             'Ağustos': 'August', 'Eylül': 'September', 'Ekim': 'October', 'Kasım': 'November', 'Aralık': 'December' };
  var AY_KISA = { January: 'Jan', February: 'Feb', March: 'Mar', April: 'Apr', May: 'May', June: 'Jun', July: 'Jul', August: 'Aug',
                  September: 'Sep', October: 'Oct', November: 'Nov', December: 'Dec' };
  var GUN = { 'Pazartesi': 'Monday', 'Salı': 'Tuesday', 'Çarşamba': 'Wednesday', 'Perşembe': 'Thursday', 'Cuma': 'Friday', 'Cumartesi': 'Saturday', 'Pazar': 'Sunday' };
  var AYRE = Object.keys(AY).join('|'), GUNRE = Object.keys(GUN).join('|');
  var L = '(?![\\p{L}])';
  function cogul(n, bir, cok) { return n + ' ' + (Number(n) === 1 ? bir : cok); }

  var DESEN = [
    [new RegExp('^(\\d{1,2}) (' + AYRE + ')( (\\d{4}))? (' + GUNRE + ') (\\d{1,2}:\\d{2})$', 'u'),
      function (m) { return GUN[m[5]] + ', ' + m[1] + ' ' + AY[m[2]] + (m[4] ? ' ' + m[4] : '') + ', ' + m[6]; }],
    [new RegExp('^(\\d{1,2}) (' + AYRE + ') (' + GUNRE + ')$', 'u'), function (m) { return GUN[m[3]] + ', ' + m[1] + ' ' + AY[m[2]]; }],
    [new RegExp('^(\\d{1,2}) (' + AYRE + ')( ·)? (\\d{1,2}:\\d{2})$', 'u'), function (m) { return m[1] + ' ' + AY_KISA[AY[m[2]]] + (m[3] ? ' ·' : ',') + ' ' + m[4]; }],
    [new RegExp('^(' + AYRE + ') (\\d{4})$', 'u'), function (m) { return AY[m[1]] + ' ' + m[2]; }],
    [/^(\d+) etkinlik$/, function (m) { return cogul(m[1], 'event', 'events'); }],
    [/^(.+), (\d+) etkinlik$/, function (m) { return core(m[1]) + ', ' + cogul(m[2], 'event', 'events'); }],
    [/^(\d+) okunmamış bildirimin var\.$/, function (m) { return 'You have ' + cogul(m[1], 'unread notification', 'unread notifications') + '.'; }],
    [/^(\d+) gün sonra$/, function (m) { return 'in ' + cogul(m[1], 'day', 'days'); }],
    [/^(\d+) gün önce$/, function (m) { return cogul(m[1], 'day', 'days') + ' ago'; }],
    [/^(\d+)\. kart$/, function (m) { return 'Card ' + m[1]; }],
    [/^İlgi alanın: (.+)$/, function (m) { return 'Your interest: ' + core(m[1]); }],
    [/^Merhaba, (.+)!$/, function (m) { return 'Hello, ' + m[1] + '!'; }],
    [/^Bu hafta kampüste (\d+) etkinlik var\. Topluluklarının ve ilgi alanlarının öne çıkanları aşağıda\.$/,
      function (m) { return 'There ' + (Number(m[1]) === 1 ? 'is 1 event' : 'are ' + m[1] + ' events') + ' on campus this week. Highlights from your communities and interests are below.'; }],
    [/^(.+) tarafından düzenlenen bu etkinliğe DEÜ öğrencileri katılabilir\.$/, function (m) { return 'DEÜ students can attend this event organized by ' + m[1] + '.'; }],
    [/^(.+) tarafından düzenleniyor\.$/, function (m) { return 'Organized by ' + m[1] + '.'; }],
    // Giriş ve topluluk paneli (UNI-27): değişken içeren metinler ve backend'in form hataları
    [/^"(.+)" etkinliği silinsin mi\? Bu işlem geri alınamaz\.$/, function (m) { return 'Delete the event "' + m[1] + '"? This cannot be undone.'; }],
    [/^SKS açıklaması: (.+)$/, function (m) { return 'SKS note: ' + m[1]; }],
    [/^"(.+)" topluluğu ve (\d+) etkinliği silinsin mi\? Bu işlem geri alınamaz\.$/, function (m) {
      return 'Delete the community "' + m[1] + '" and its ' + (m[2] === '1' ? 'event' : m[2] + ' events') + '? This cannot be undone.'; }],
    [/^"(.+)" topluluğu silinsin mi\? Bu işlem geri alınamaz\.$/, function (m) { return 'Delete the community "' + m[1] + '"? This cannot be undone.'; }],
    [/^Açıklama: (.+)$/, function (m) { return 'Note: ' + m[1]; }],
    [/^Başvuru tarihi: (.+)$/, function (m) { return 'Applied on ' + tarihKelime(m[1]); }],
    [/^(.+): (onayla|reddet|onayı geri al|etkinliklerini gör|yayından kaldır|yeniden yayınla)$/, function (m) {
      return m[1] + ': ' + core(m[2].charAt(0).toLocaleUpperCase('tr') + m[2].slice(1)).toLowerCase(); }],
    [/^(.+): (düzenle|sil|başvuruları kapat|başvuruları aç)$/, function (m) {
      return m[1] + ': ' + { 'düzenle': 'edit', 'sil': 'delete', 'başvuruları kapat': 'close registration', 'başvuruları aç': 'open registration' }[m[2]]; }],
    [/^(.+) alanı zorunludur\.$/, function (m) { return (m[1] === 'Başlangıç' ? 'Start' : core(m[1])) + ' is required.'; }],
    [/^(.+) en az (\d+) karakter olmalı\.$/, function (m) { return core(m[1]) + ' must be at least ' + m[2] + ' characters.'; }],
    [/^(.+) en fazla (\d+) karakter olabilir\.$/, function (m) { return core(m[1]) + ' can be at most ' + m[2] + ' characters.'; }],
    [/^(.+) en az (-?\d+) olmalı\.$/, function (m) { return core(m[1]) + ' must be at least ' + m[2] + '.'; }],
    [/^(.+) en fazla (-?\d+) olmalı\.$/, function (m) { return core(m[1]) + ' must be at most ' + m[2] + '.'; }],
    [/^Yalnızca şu alan adlarındaki e-postalarla kayıt olunabilir: (.+)$/, function (m) { return 'You can only sign up with an email from: ' + m[1]; }],
    [/^(.+) – UniGo$/, function (m) { return core(m[1]) + ' – UniGo'; }]
  ];

  function tarihKelime(t) {
    return t.replace(new RegExp('(' + AYRE + ')' + L, 'gu'), function (x) { return AY[x]; })
            .replace(new RegExp('(' + GUNRE + ')' + L, 'gu'), function (x) { return GUN[x]; });
  }
  function core(t) {
    if (Object.prototype.hasOwnProperty.call(DICT, t)) return DICT[t];
    for (var i = 0; i < DESEN.length; i++) { var m = t.match(DESEN[i][0]); if (m) return DESEN[i][1](m); }
    if (t.indexOf(' · ') > -1) return t.split(' · ').map(core).join(' · ');
    return tarihKelime(t);
  }
  function cevir(s) {
    var t = s.replace(/\s+/g, ' ').trim();
    if (!t) return s;
    return s.match(/^\s*/)[0] + core(t) + s.match(/\s*$/)[0];
  }

  window.unigoCevir = cevir;
  var dil = 'tr';
  try {
    var q = new URLSearchParams(location.search).get('dil');
    if (q === 'en' || q === 'tr') localStorage.setItem('unigo_dil', q);
    dil = localStorage.getItem('unigo_dil') === 'en' ? 'en' : 'tr';
  } catch (e) {}

  var HARF = /[A-Za-zÇĞİÖŞÜçğıöşü]/;
  var ATTR = ['placeholder', 'title', 'aria-label', 'alt'];
  var metinKayit = new WeakMap(), attrKayit = new WeakMap();

  function metinUygula(n) {
    var p = n.parentNode; if (!p) return;
    var tag = p.nodeName; if (tag === 'SCRIPT' || tag === 'STYLE' || tag === 'NOSCRIPT' || tag === 'TEXTAREA') return;
    var v = n.nodeValue, kay = metinKayit.get(n);
    var tr = (kay && v === kay.cikti) ? kay.tr : v;
    if (!HARF.test(tr)) return;
    // <option value="…"> yoksa değer metinden gelir; çeviri değeri bozmasın diye Türkçe değeri sabitle
    if (tag === 'OPTION' && !p.hasAttribute('value')) p.setAttribute('value', tr.trim());
    var cikti = dil === 'en' ? cevir(tr) : tr;
    metinKayit.set(n, { tr: tr, cikti: cikti });
    if (n.nodeValue !== cikti) n.nodeValue = cikti;
  }
  function attrUygula(el) {
    if (!el.getAttribute) return;
    var kay = attrKayit.get(el); if (!kay) { kay = {}; attrKayit.set(el, kay); }
    ATTR.forEach(function (a) {
      var v = el.getAttribute(a); if (v === null) return;
      var k = kay[a], tr = (k && v === k.cikti) ? k.tr : v;
      if (!HARF.test(tr)) return;
      var cikti = dil === 'en' ? cevir(tr) : tr;
      kay[a] = { tr: tr, cikti: cikti };
      if (v !== cikti) el.setAttribute(a, cikti);
    });
  }
  function dolas(kok) {
    if (kok.nodeType === 3) { metinUygula(kok); return; }
    if (kok.nodeType !== 1) return;
    if (kok.nodeName === 'SCRIPT' || kok.nodeName === 'STYLE') return;
    attrUygula(kok);
    var w = document.createTreeWalker(kok, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT, null), n;
    while ((n = w.nextNode())) { if (n.nodeType === 3) metinUygula(n); else if (n.nodeName !== 'SCRIPT' && n.nodeName !== 'STYLE') attrUygula(n); }
  }

  function dugmeKur() {
    var sag = document.querySelector('.nav .nav-right'); if (!sag) return;
    var d = sag.querySelector('.lang');
    if (!d) {
      d = document.createElement('button'); d.type = 'button'; d.className = 'lang';
      d.innerHTML = '<span>TR</span> / <span>EN</span>';
      sag.insertBefore(d, sag.firstChild);
    }
    d.setAttribute('aria-label', 'Dil / Language');
    d.setAttribute('title', dil === 'en' ? 'Türkçe\'ye geç' : 'Switch to English');
    var sp = d.querySelectorAll('span');
    if (sp.length >= 2) { sp[0].className = dil === 'tr' ? 'on' : ''; sp[1].className = dil === 'en' ? 'on' : ''; }
  }

  function degistir(yeni) {
    dil = yeni;
    try { localStorage.setItem('unigo_dil', dil); } catch (e) {}
    document.documentElement.lang = dil;
    gozle.disconnect();
    dolas(document.documentElement);
    dugmeKur();
    baslat();
  }

  document.addEventListener('click', function (e) {
    var d = e.target.closest && e.target.closest('.lang');
    if (d) { e.preventDefault(); degistir(dil === 'en' ? 'tr' : 'en'); }
  });

  var gozle = new MutationObserver(function (liste) {
    gozle.disconnect();
    liste.forEach(function (m) {
      if (m.type === 'characterData') metinUygula(m.target);
      else if (m.type === 'attributes') attrUygula(m.target);
      else m.addedNodes.forEach(function (n) { dolas(n); });
    });
    dugmeKur();
    baslat();
  });
  function baslat() {
    gozle.observe(document.documentElement, { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ATTR });
  }

  function ilk() {
    document.documentElement.lang = dil;
    dolas(document.documentElement); dugmeKur(); baslat();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', ilk); else ilk();
})();
