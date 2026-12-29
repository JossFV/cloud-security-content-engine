import json
from pathlib import Path

from api_client import publish_photo_to_facebook
from infographic import render_infographic

INFOGRAPHICS = Path(__file__).parent / "infographics"


def publish_content(topic, article, publish_text):
    slug = topic.lower().replace("/", "").replace(" ", "_")
    source = INFOGRAPHICS / f"{slug}.json"

    if not source.exists():
        return publish_text(article)

    try:
        data = json.loads(source.read_text(encoding="utf-8"))
        image_path = render_infographic(data, "post.png")
        caption = "\n\n".join([
            data["title"],
            data["subtitle"],
            data["call_to_action"],
            "#CloudSecurity #CyberSecurity",
        ])
    except (ValueError, KeyError) as error:
        print(f"Infographic failed, publishing text: {error}")
        return publish_text(article)

    return publish_photo_to_facebook(caption, image_path)