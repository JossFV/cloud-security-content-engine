import pytest

import main
from history import load_history


@pytest.fixture
def isolated(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(main, "get_facebook_page_token", lambda: "TEST_TOKEN")
    monkeypatch.setattr(main, "save_post", lambda *args: None)


def fake_facebook(monkeypatch, result, status):
    monkeypatch.setattr(
        main, "publish_to_facebook", lambda message: (result, status)
    )


def test_success_is_recorded_as_published(isolated, monkeypatch):
    fake_facebook(monkeypatch, {"id": "123"}, 200)

    main.run()

    entry = load_history()[0]
    assert entry["status"] == "published"
    assert entry["post_id"] == "123"


@pytest.mark.parametrize("status, expected", [
    (400, "failed"),
    (500, "pending"),
    (None, "pending"),
])
def test_unconfirmed_publication(isolated, monkeypatch, status, expected):
    fake_facebook(monkeypatch, None, status)

    with pytest.raises(SystemExit):
        main.run()

    assert load_history()[0]["status"] == expected