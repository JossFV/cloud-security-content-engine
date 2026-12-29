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

def test_running_main_as_script_publishes(monkeypatch, tmp_path):
    import runpy

    calls = []

    def fake_publish(message):
        calls.append(message)
        return {"id": "123"}, 200

    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("FACEBOOK_PAGE_ACCESS_TOKEN", raising=False)
    monkeypatch.setattr("api_client.publish_to_facebook", fake_publish)
    monkeypatch.setattr("api_client.get_facebook_page_token", lambda: "TEST_TOKEN")
    monkeypatch.setattr("database.save_post", lambda *args: None)

    runpy.run_path(main.__file__, run_name="__main__")

    assert len(calls) == 1

@pytest.fixture(autouse=True)
def without_infographics(monkeypatch, tmp_path):
    monkeypatch.setattr("publisher.INFOGRAPHICS", tmp_path / "none")