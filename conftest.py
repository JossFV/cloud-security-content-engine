import pytest


@pytest.fixture(autouse=True)
def no_real_facebook_token(monkeypatch):
    monkeypatch.delenv("FACEBOOK_PAGE_ACCESS_TOKEN", raising=False)