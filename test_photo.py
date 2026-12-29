from api_client import publish_photo_to_facebook


class FakeResponse:
    status_code = 200

    def raise_for_status(self):
        pass

    def json(self):
        return {"id": "123"}


def test_publishes_image_with_caption(monkeypatch, tmp_path):
    image = tmp_path / "image.png"
    image.write_bytes(b"fake image")
    sent = {}

    def fake_post(url, **kwargs):
        sent["url"] = url
        sent.update(kwargs)
        return FakeResponse()

    monkeypatch.setenv("FACEBOOK_PAGE_ACCESS_TOKEN", "TEST_TOKEN")
    monkeypatch.setattr("api_client.requests.post", fake_post)

    result, status = publish_photo_to_facebook("My caption", image)

    assert (result, status) == ({"id": "123"}, 200)
    assert sent["url"].endswith("/photos")
    assert sent["data"] == {"caption": "My caption"}


def test_does_not_publish_without_token(monkeypatch, tmp_path):
    monkeypatch.delenv("FACEBOOK_PAGE_ACCESS_TOKEN", raising=False)

    result = publish_photo_to_facebook("Caption", tmp_path / "image.png")

    assert result == (None, None)