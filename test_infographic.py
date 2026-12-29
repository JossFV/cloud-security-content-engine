import json
from pathlib import Path

import pytest
from PIL import Image

from infographic import render_infographic

SOURCE = Path(__file__).parent / "infographics" / "least_privilege.json"


def load_data():
    return json.loads(SOURCE.read_text(encoding="utf-8"))


def test_renders_vertical_image(tmp_path):
    path = render_infographic(load_data(), tmp_path / "image.png")

    assert Image.open(path).size == (1080, 1350)


def test_rejects_text_that_does_not_fit(tmp_path):
    data = load_data()
    data["title"] = "A" * 200

    with pytest.raises(ValueError):
        render_infographic(data, tmp_path / "image.png")


@pytest.mark.parametrize(
    "source", sorted(SOURCE.parent.glob("*.json")), ids=lambda p: p.stem
)
def test_every_template_renders(source, tmp_path):
    data = json.loads(source.read_text(encoding="utf-8"))

    render_infographic(data, tmp_path / "image.png")
