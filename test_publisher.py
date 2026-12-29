import main
import publisher


def fake_photo(caption, image_path):
    return "photo", 200


def fake_reel(caption, video_path):
    return "reel", 200


def test_image_is_the_default(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(publisher, "publish_photo_to_facebook", fake_photo)

    assert publisher.publish_content("Least Privilege") == ("photo", 200)
    assert (tmp_path / "post.png").exists()


def test_video_format_publishes_reel(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(publisher, "publish_reel_to_facebook", fake_reel)
    monkeypatch.setattr(publisher, "render_video", lambda data, image, out: out)

    result = publisher.publish_content("Least Privilege", "video")

    assert result == ("reel", 200)


def test_broken_video_falls_back_to_image(monkeypatch, tmp_path):
    def broken(data, image, out):
        raise RuntimeError("no ffmpeg")

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(publisher, "render_video", broken)
    monkeypatch.setattr(publisher, "publish_photo_to_facebook", fake_photo)

    result = publisher.publish_content("Least Privilege", "video")

    assert result == ("photo", 200)


def test_missing_template_publishes_nothing():
    assert publisher.publish_content("Unknown Topic") == (None, 400)


def test_every_topic_has_a_template():
    for names in main.topics.values():
        for name in names:
            slug = name.lower().replace("/", "").replace(" ", "_")
            assert (publisher.INFOGRAPHICS / f"{slug}.json").exists(), name
