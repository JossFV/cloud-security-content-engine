import json

import publisher
from text_post import build_text


def test_every_template_becomes_a_text_post():
    for path in publisher.INFOGRAPHICS.glob("*.json"):
        data = json.loads(path.read_text(encoding="utf-8"))

        text = build_text(data)

        assert data["title"] in text and data["call_to_action"] in text
        assert len(text) < 5000


def test_text_format_publishes_to_the_feed(monkeypatch):
    sent = []

    def fake_feed(message):
        sent.append(message)
        return {"id": "1"}, 200

    monkeypatch.setattr(publisher, "publish_to_facebook", fake_feed)

    result = publisher.publish_content("Least Privilege", "text")

    assert result == ({"id": "1"}, 200)
    assert "LEAST PRIVILEGE" in sent[0]
