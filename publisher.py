import json
from pathlib import Path

from api_client import (publish_photo_to_facebook, publish_reel_to_facebook,
                        publish_to_facebook)
from infographic import render_infographic
from text_post import build_text
from video import render_video

INFOGRAPHICS = Path(__file__).parent / "infographics"


def publish_content(topic, post_format="image"):
    """Publish a topic as image, video or text."""
    slug = topic.lower().replace("/", "").replace(" ", "_")
    source = INFOGRAPHICS / f"{slug}.json"

    try:
        data = json.loads(source.read_text(encoding="utf-8"))
        if post_format == "text":
            return publish_to_facebook(build_text(data))
        image_path = render_infographic(data, "post.png")
        caption = "\n\n".join([
            data["title"],
            data["subtitle"],
            data["call_to_action"],
            "#CloudSecurity #CyberSecurity",
        ])
    except (OSError, ValueError, KeyError) as error:
        print(f"Template failed, nothing published: {error}")
        return None, 400

    if post_format == "video":
        try:
            video_path = render_video(data, image_path, "post.mp4")
        except Exception as error:  # any voice or encoder problem
            print(f"Video failed, publishing image: {error}")
        else:
            return publish_reel_to_facebook(caption, video_path)

    return publish_photo_to_facebook(caption, image_path)
