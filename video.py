"""Animated vertical Reel with English narration and synced subtitles."""
import json
import os
import subprocess
import sys
import tempfile
import wave
from functools import lru_cache
from pathlib import Path

import imageio_ffmpeg
import numpy
from PIL import Image, ImageDraw

from infographic import font, render_infographic
from poster import poster_script

BASE = Path(__file__).parent
MODELS = Path(os.getenv("KOKORO_DIR") or BASE / "models")
WIDTH, HEIGHT, FPS, RATE = 1080, 1920, 30, 24000
CARD_SIZE, CARD_AT = (972, 1215), (54, 130)
SUBTITLE_Y = 1470  # above the area covered by the Reels interface
NAVY = "#0B1426"
ENTER = 14  # frames an element takes to slide in
PAUSE = 0.3  # seconds of silence after each sentence
MAX_SECONDS = 89


def sentence(text):
    text = text.replace("(*)", "").replace("*", "wildcard").strip()
    text = text.replace(" .", ".")
    return text if text.endswith((".", "?", "!")) else f"{text}."


def build_script(data):
    """(regions of the infographic to reveal, sentence to say) pairs."""
    if data.get("layout"):
        return [(regions, sentence(said.rstrip(".")))
                for regions, said in poster_script(data)]

    flow = [" ".join(step) for step in data["flow"]]
    title = data["title"].title()
    steps = [
        ([(0, 0, 1080, 240)], f"{sentence(title)} {sentence(data['subtitle'])}"),
        ([(0, 240, 1080, 300), (0, 300, 291, 440)],
         f"{sentence(data['flow_title'])} {sentence(flow[0])}"),
    ]
    steps += [([(x, 300, x + 252, 440)], sentence(words))
              for x, words in zip((291, 543, 795), flow[1:])]
    steps += [
        ([(0, 440, 1080, 505), (0, 505, 540, 875)],
         f"The risky way: {sentence(data['risky']['note'])}"),
        ([(540, 505, 1080, 875)],
         f"The better way: {sentence(data['better']['note'])}"),
    ]
    for i, (name, detail) in enumerate(data["checklist"]):
        y = 1003 + i * 58
        regions = [(0, y, 1080, y + 58)]
        words = f"{sentence(name)} {sentence(detail)}"
        if i == 0:
            regions.append((0, 875, 1080, 1003))
            words = f"{sentence(data['checklist_title'])} {words}"
        steps.append((regions, words))
    steps.append(([(0, 1240, 1080, 1350)], sentence(data["call_to_action"])))
    return steps


@lru_cache(maxsize=1)
def voice_model():
    from kokoro_onnx import Kokoro

    return Kokoro(str(MODELS / "kokoro-v1.0.int8.onnx"),
                  str(MODELS / "voices-v1.0.bin"))


def speak(text):
    """Return the narration as float samples at 24 kHz."""
    samples, rate = voice_model().create(
        text, voice="am_michael", speed=1.05, lang="en-us"
    )
    if rate != RATE:
        raise RuntimeError(f"Unexpected sample rate: {rate}")
    return samples


def subtitle_chunks(text):
    """Split a sentence into captions of at most two short lines."""
    lines, line = [], ""
    for word in text.split():
        candidate = f"{line} {word}".strip()
        if len(candidate) > 30 and line:
            lines.append(line)
            line = word
        else:
            line = candidate
    lines.append(line)
    return [lines[i:i + 2] for i in range(0, len(lines), 2)]


def ease(t):
    """Ease-out with a small overshoot, so elements "land"."""
    t = min(max(t, 0), 1) - 1
    return 1 + t * t * (2.4 * t + 1.4)


def background(number):
    """Slowly rising dots connected by faint lines."""
    frame = Image.new("RGB", (WIDTH, HEIGHT), NAVY)
    draw = ImageDraw.Draw(frame)
    points = []
    for i in range(46):
        x = (i * 397 + 60 * numpy.sin(number / 70 + i)) % WIDTH
        y = (i * 283 - number * (0.6 + i % 5 * 0.3)) % HEIGHT
        points.append((float(x), float(y)))
    for i, (x, y) in enumerate(points):
        for other_x, other_y in points[i + 1:]:
            if (x - other_x) ** 2 + (y - other_y) ** 2 < 200 ** 2:
                draw.line((x, y, other_x, other_y), fill="#17305A", width=2)
        radius = 3 + i % 3 * 2
        draw.ellipse((x - radius, y - radius, x + radius, y + radius),
                     fill="#1F6F8B")
    return frame


def draw_subtitle(draw, lines, active):
    """Caption box with the word being spoken highlighted."""
    top = SUBTITLE_Y - len(lines) * 36
    draw.rounded_rectangle(
        (60, top - 22, 1020, top + len(lines) * 72 + 22), 24, fill="#000000"
    )
    face, index = font(46), 0
    for i, line in enumerate(lines):
        x = (WIDTH - draw.textlength(line, font=face)) / 2
        y = top + 36 + i * 72
        for word in line.split():
            length = draw.textlength(word, font=face)
            if index == active:
                draw.rounded_rectangle(
                    (x - 8, y - 32, x + length + 8, y + 32), 12,
                    fill="#22D3EE")
            draw.text((x, y), word, font=face, anchor="lm",
                      fill=NAVY if index == active else "#FFFFFF")
            x += length + draw.textlength(" ", font=face)
            index += 1


def word_timeline(text, frames):
    """For every frame: the caption lines and the active word in them."""
    chunks = subtitle_chunks(text)
    words = [(chunk, i, len(word) + 1)
             for chunk in chunks
             for i, word in enumerate(" ".join(chunk).split())]
    total = sum(weight for _, _, weight in words)
    timeline, spoken = [], 0
    for chunk, i, weight in words:
        spoken += weight
        end = round(frames * spoken / total)
        timeline += [(chunk, i)] * (end - len(timeline))
    return timeline


def to_frame(region):
    """Position and size of a card region inside the video frame."""
    scale = CARD_SIZE[0] / 1080
    left, top, right, bottom = (round(v * scale) for v in region)
    return (CARD_AT[0] + left, CARD_AT[1] + top,
            CARD_AT[0] + right, CARD_AT[1] + bottom)


def render_video(data, image_path, output_path):
    source = Image.open(image_path).convert("RGB")
    script = build_script(data)

    # Narration first: every step lasts as long as its sentence.
    clips, lengths = [], []
    for _, text in script:
        samples = speak(text)
        frames = max(ENTER + 1, round((len(samples) / RATE + PAUSE) * FPS))
        audio = numpy.zeros(frames * RATE // FPS, dtype=numpy.float32)
        audio[:len(samples)] = samples[:len(audio)]
        clips.append(audio)
        lengths.append(frames)

    if sum(lengths) > MAX_SECONDS * FPS:
        raise RuntimeError("The narration is too long for a Reel.")

    with tempfile.TemporaryDirectory() as folder:
        audio_path = Path(folder) / "narration.wav"
        pcm = (numpy.clip(numpy.concatenate(clips), -1, 1) * 32767)
        with wave.open(str(audio_path), "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(RATE)
            wav.writeframes(pcm.astype("<i2").tobytes())

        command = [
            imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24",
            "-s", f"{WIDTH}x{HEIGHT}", "-r", str(FPS), "-i", "-",
            "-i", str(audio_path),
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-g", str(FPS * 2),
            "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2",
            "-shortest", "-movflags", "+faststart", str(output_path),
        ]
        process = subprocess.Popen(command, stdin=subprocess.PIPE)

        card = source.resize(CARD_SIZE, Image.LANCZOS)
        paper = source.getpixel((5, 5))
        shown = Image.new("RGB", CARD_SIZE, paper)
        number, total_frames = 0, sum(lengths)

        for (regions, text), frames in zip(script, lengths):
            pieces = []
            for region in regions:
                x1, y1, x2, y2 = to_frame(region)
                local = (x1 - CARD_AT[0], y1 - CARD_AT[1],
                         x2 - CARD_AT[0], y2 - CARD_AT[1])
                pieces.append((card.crop(local), local))
            boxes = [to_frame(region) for region in regions]
            glow = (min(b[0] for b in boxes), min(b[1] for b in boxes),
                    max(b[2] for b in boxes), max(b[3] for b in boxes))

            for i, (lines, active) in enumerate(word_timeline(text, frames)):
                frame = background(number)
                frame.paste(shown, CARD_AT)
                progress = ease(i / ENTER)
                for n, (piece, local) in enumerate(pieces):
                    if i >= ENTER:
                        break
                    side = -1 if n % 2 else 1
                    offset = round((1 - progress) * 420 * side)
                    mask = Image.new("L", piece.size,
                                     round(255 * min(i / ENTER * 1.6, 1)))
                    frame.paste(piece, (CARD_AT[0] + local[0] + offset,
                                        CARD_AT[1] + local[1]), mask)
                draw = ImageDraw.Draw(frame)
                if i >= ENTER:
                    for piece, local in pieces:
                        frame.paste(piece, (CARD_AT[0] + local[0],
                                            CARD_AT[1] + local[1]))
                    pulse = 4 + round(3 * (1 + numpy.sin((i - ENTER) / 5)))
                    draw.rounded_rectangle(
                        (glow[0] + 8, glow[1], glow[2] - 8, glow[3]),
                        18, outline="#22D3EE", width=pulse)
                draw_subtitle(draw, lines, active)
                draw.rectangle(
                    (0, 0, WIDTH * (number + 1) // total_frames, 12),
                    fill="#22D3EE")
                process.stdin.write(frame.tobytes())
                number += 1

            for piece, local in pieces:
                shown.paste(piece, local[:2])

        process.stdin.close()
        if process.wait() != 0:
            raise RuntimeError("ffmpeg could not create the video.")

    return output_path


if __name__ == "__main__":
    # Sample video without publishing: python video.py [template_name]
    name = sys.argv[1] if len(sys.argv) > 1 else "least_privilege"
    path = BASE / "infographics" / f"{name}.json"
    sample = json.loads(path.read_text(encoding="utf-8"))
    render_infographic(sample, "post.png")
    print(render_video(sample, "post.png", "post.mp4"))
