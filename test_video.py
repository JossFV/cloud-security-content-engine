import json
import subprocess

import imageio_ffmpeg
import numpy

import publisher
import video
from infographic import render_infographic


def templates():
    for path in sorted(publisher.INFOGRAPHICS.glob("*.json")):
        yield json.loads(path.read_text(encoding="utf-8"))


def test_subtitles_keep_every_word():
    for data in templates():
        for _, text in video.build_script(data):
            chunks = video.subtitle_chunks(text)
            words = " ".join(" ".join(chunk) for chunk in chunks)
            assert words == " ".join(text.split())
            assert all(len(chunk) <= 2 for chunk in chunks)


def test_video_has_audio_and_picture(monkeypatch, tmp_path):
    monkeypatch.setattr(video, "speak",
                        lambda text: numpy.zeros(2400, numpy.float32))
    data = next(templates())
    image = render_infographic(data, tmp_path / "post.png")
    output = video.render_video(data, image, tmp_path / "post.mp4")

    info = subprocess.run(
        [imageio_ffmpeg.get_ffmpeg_exe(), "-i", str(output)],
        capture_output=True, text=True
    ).stderr

    assert "Video: h264" in info and "Audio: aac" in info
