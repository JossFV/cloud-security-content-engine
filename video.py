"""Turn a rendered 1080x1350 infographic into an animated vertical Reel."""
import subprocess

import imageio_ffmpeg
from PIL import Image

WIDTH, HEIGHT, FPS = 1080, 1920, 30
TOP = (HEIGHT - 1350) // 2
NAVY = "#0B1426"
FADE = 12  # frames

# (regions of the infographic revealed together, seconds on screen)
STEPS = (
    [([(0, 0, 1080, 240)], 2.5),
     ([(0, 240, 1080, 300), (0, 300, 291, 440)], 1.2)]
    + [([(x, 300, x + 252, 440)], 1.2) for x in (291, 543, 795)]
    + [([(0, 440, 1080, 505), (0, 505, 540, 875)], 4.0),
       ([(540, 505, 1080, 875)], 4.0),
       ([(0, 875, 1080, 1003)], 1.6)]
    + [([(0, y, 1080, y + 58)], 1.6) for y in (1003, 1061, 1119, 1177)]
    + [([(0, 1240, 1080, 1350)], 4.0)]
)


def render_video(image_path, output_path):
    source = Image.open(image_path).convert("RGB")
    canvas = Image.new("RGB", (WIDTH, HEIGHT), NAVY)

    command = [
        imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{WIDTH}x{HEIGHT}", "-r", str(FPS), "-i", "-",
        # Reels expect an audio track; this one is silent.
        "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
        "-shortest", "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-g", str(FPS * 2), "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart", str(output_path),
    ]
    process = subprocess.Popen(command, stdin=subprocess.PIPE)

    for regions, seconds in STEPS:
        revealed = canvas.copy()
        for left, top, right, bottom in regions:
            revealed.paste(source.crop((left, top, right, bottom)),
                           (left, top + TOP))
        for i in range(1, FADE + 1):
            frame = Image.blend(canvas, revealed, i / FADE)
            process.stdin.write(frame.tobytes())
        still = revealed.tobytes()
        for _ in range(round(seconds * FPS) - FADE):
            process.stdin.write(still)
        canvas = revealed

    process.stdin.close()
    if process.wait() != 0:
        raise RuntimeError("ffmpeg could not create the video.")
    return output_path
