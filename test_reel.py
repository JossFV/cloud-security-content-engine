import requests

import api_client


class Response:
    status_code = 200

    def raise_for_status(self):
        pass

    def json(self):
        return {"video_id": "55", "success": True}


def test_reel_goes_through_three_phases(monkeypatch, tmp_path):
    calls = []

    def fake_post(url, **kwargs):
        calls.append(url)
        return Response()

    video = tmp_path / "post.mp4"
    video.write_bytes(b"data")
    monkeypatch.setenv("FACEBOOK_PAGE_ACCESS_TOKEN", "TEST_TOKEN")
    monkeypatch.setattr(api_client.requests, "post", fake_post)

    result = api_client.publish_reel_to_facebook("caption", video)

    assert result == ({"id": "55"}, 200)
    assert len(calls) == 3


def test_failed_upload_is_retryable(monkeypatch, tmp_path):
    def fake_post(url, **kwargs):
        raise requests.exceptions.ConnectionError

    monkeypatch.setenv("FACEBOOK_PAGE_ACCESS_TOKEN", "TEST_TOKEN")
    monkeypatch.setattr(api_client.requests, "post", fake_post)

    result = api_client.publish_reel_to_facebook("caption", tmp_path / "x.mp4")

    assert result == (None, 400)
