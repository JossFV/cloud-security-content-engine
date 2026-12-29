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
FADE = 9  # frames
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


def with_subtitle(canvas, lines):
    frame = canvas.copy()
    draw = ImageDraw.Draw(frame)
    top = SUBTITLE_Y - len(lines) * 36
    draw.rounded_rectangle(
        (60, top - 22, 1020, top + len(lines) * 72 + 22), 24, fill="#000000"
    )
    for i, line in enumerate(lines):
        draw.text((WIDTH // 2, top + 36 + i * 72), line, font=font(46),
                  fill="#FFFFFF", anchor="mm")
    return frame


def render_video(data, image_path, output_path):
    source = Image.open(image_path).convert("RGB")
    script = build_script(data)

    # Narration first: every step lasts as long as its sentence.
    clips, lengths = [], []
    for _, text in script:
        samples = speak(text)
        frames = max(FADE + 1, round((len(samples) / RATE + PAUSE) * FPS))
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

        revealed = Image.new("RGB", source.size, source.getpixel((5, 5)))
        canvas = Image.new("RGB", (WIDTH, HEIGHT), NAVY)
        for (regions, text), frames in zip(script, lengths):
            for region in regions:
                revealed.paste(source.crop(region), region[:2])
            previous, canvas = canvas, canvas.copy()
            canvas.paste(revealed.resize(CARD_SIZE, Image.LANCZOS), CARD_AT)

            chunks = subtitle_chunks(text)
            total = sum(len(" ".join(chunk)) for chunk in chunks)
            written = spoken = 0
            for chunk in chunks:
                spoken += len(" ".join(chunk))
                end = round(frames * spoken / total)
                still = with_subtitle(canvas, chunk).tobytes()
                while written < end:
                    if written < FADE:
                        blend = Image.blend(previous, canvas,
                                            (written + 1) / FADE)
                        process.stdin.write(
                            with_subtitle(blend, chunk).tobytes())
                    else:
                        process.stdin.write(still)
                    written += 1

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
