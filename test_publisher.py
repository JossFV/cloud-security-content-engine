import publisher


def fake_text(article):
    return "text", 200


def fake_photo(caption, image_path):
    return "photo", 200


def test_topic_with_infographic_publishes_photo(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(publisher, "publish_photo_to_facebook", fake_photo)

    result = publisher.publish_content("Least Privilege", "Article", fake_text)

    assert result == ("photo", 200)
    assert (tmp_path / "post.png").exists()


def test_topic_without_infographic_publishes_text():
    result = publisher.publish_content("Unknown Topic", "Article", fake_text)

    assert result == ("text", 200)


def test_broken_template_falls_back_to_text(monkeypatch, tmp_path):
    (tmp_path / "broken.json").write_text("{}", encoding="utf-8")
    monkeypatch.setattr(publisher, "INFOGRAPHICS", tmp_path)

    result = publisher.publish_content("Broken", "Article", fake_text)

    assert result == ("text", 200)