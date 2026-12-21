"""FastAPI'nin kendi ürettiği hata mesajlarının Türkçeye çevrildiğini doğrular."""

API = "/api/v1"


def test_utf8_olmayan_govde_turkce_mesaj_alir(client):
    # Windows'taki bazı araçlar Türkçe karakterleri UTF-8 dışında gönderebilir
    r = client.post(f"{API}/auth/login", content='{"eposta":"ç"}'.encode("cp1254"), headers={"Content-Type": "application/json"})
    assert r.status_code == 400
    assert r.json() == {"detail": "İstek gövdesi okunamadı. Metnin UTF-8 olarak gönderildiğinden emin olun."}


def test_bilinmeyen_adres_turkce_404(client):
    r = client.get(f"{API}/boyle-bir-adres-yok")
    assert r.status_code == 404
    assert r.json() == {"detail": "İstenen adres bulunamadı."}


def test_yanlis_yontem_turkce_405_ve_allow_basligi_korunur(client):
    r = client.delete(f"{API}/health")
    assert r.status_code == 405
    assert r.json() == {"detail": "Bu adres bu istek yöntemiyle kullanılamaz."}
    assert r.headers["allow"] == "GET"


def test_kendi_turkce_mesajlarimiz_degismez(client):
    assert client.get(f"{API}/events/999").json() == {"detail": "Etkinlik bulunamadı."}
    r = client.get(f"{API}/auth/me")
    assert r.status_code == 401
    assert r.json() == {"detail": "Oturum açmanız gerekiyor."}
    assert r.headers["www-authenticate"] == "Bearer"
