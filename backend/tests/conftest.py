from datetime import datetime

import pytest
from fastapi.testclient import TestClient

from app.core.zaman import TR, simdi
from app.main import app
from app.repositories.belgeler import InMemoryBelgeRepository, get_belge_repository
from app.repositories.events import InMemoryEventRepository, get_event_repository
from app.repositories.gorseller import get_gorsel_deposu, get_topluluk_gorsel_deposu
from app.repositories.takvim import InMemoryTakvimRepository, get_takvim_repository
from app.repositories.users import InMemoryUserRepository, get_user_repository

# Testlerde "şu an" sabittir; böylece yaklaşan/devam ediyor/tamamlandı hesapları değişmez.
SIMDI = datetime(2026, 12, 7, 12, 0, tzinfo=TR)


@pytest.fixture
def repo():
    """Her test boş bir kullanıcı deposuyla başlar."""
    test_repo = InMemoryUserRepository()
    app.dependency_overrides[get_user_repository] = lambda: test_repo
    yield test_repo
    app.dependency_overrides.clear()


@pytest.fixture
def event_repo(repo):
    test_repo = InMemoryEventRepository()
    app.dependency_overrides[get_event_repository] = lambda: test_repo
    app.dependency_overrides[simdi] = lambda: SIMDI
    return test_repo


@pytest.fixture
def belge_repo(repo):
    test_repo = InMemoryBelgeRepository()
    app.dependency_overrides[get_belge_repository] = lambda: test_repo
    return test_repo


@pytest.fixture
def takvim_repo(repo):
    test_repo = InMemoryTakvimRepository()
    app.dependency_overrides[get_takvim_repository] = lambda: test_repo
    return test_repo


class SahteGorselDeposu:
    """Testler gerçek Storage'a dosya yüklemesin diye."""

    def __init__(self):
        self.dosyalar = {}

    def yukle(self, icerik, tur):
        url = f"https://ornek.supabase.co/{len(self.dosyalar) + 1}"
        self.dosyalar[url] = (icerik, tur)
        return url

    def sil(self, url):
        self.dosyalar.pop(url, None)


@pytest.fixture
def gorsel_deposu(repo):
    depo = SahteGorselDeposu()
    app.dependency_overrides[get_gorsel_deposu] = lambda: depo
    return depo


@pytest.fixture
def topluluk_gorsel_deposu(repo):
    depo = SahteGorselDeposu()
    app.dependency_overrides[get_topluluk_gorsel_deposu] = lambda: depo
    return depo


@pytest.fixture
def client(repo, event_repo, belge_repo, takvim_repo, gorsel_deposu, topluluk_gorsel_deposu):
    return TestClient(app)
