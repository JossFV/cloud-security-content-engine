import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).parent
WIDTH, HEIGHT = 1080, 1350
NAVY, CARD, WHITE, MUTED = "#0B1426", "#14213D", "#FFFFFF", "#A9B8D4"
CYAN, RED, GREEN, AMBER = "#22D3EE", "#FB7185", "#34D399", "#FBBF24"


def font(size, name="DejaVuSans-Bold"):
    return ImageFont.truetype(str(BASE / "fonts" / f"{name}.ttf"), size)


def render_infographic(data, output_path):
    if data.get("layout"):
        from poster import render_poster

        return render_poster(data, output_path)

    image = Image.new("RGB", (WIDTH, HEIGHT), NAVY)
    draw = ImageDraw.Draw(image)

    def text(x, y, value, size, color=WHITE, anchor="la",
             name="DejaVuSans-Bold", max_width=None):
        # Shrink long text; fail instead of publishing an unreadable image.
        if max_width:
            while draw.textlength(value, font=font(size, name)) > max_width:
                size -= 1
                if size < 14:
                    raise ValueError(f"Text too long: {value}")
        draw.text((x, y), value, font=font(size, name),
                  fill=color, anchor=anchor)

    def box(area, outline=None, fill=CARD):
        draw.rounded_rectangle(area, 18, fill=fill, outline=outline, width=3)

    def section(y, number, title):
        draw.ellipse((50, y, 96, y + 46), fill=CYAN)
        text(73, y + 23, str(number), 26, NAVY, "mm")
        text(112, y + 23, title, 30, anchor="lm", max_width=918)

    def check(x, y, color):
        draw.line([(x, y), (x + 10, y + 10), (x + 28, y - 10)],
                  fill=color, width=5)

    def code_card(x1, x2, color, heading, card, is_good):
        if len(card["code"]) > 8:
            raise ValueError("Code blocks allow 8 lines at most.")
        box((x1, 520, x2, 850), color)
        cx, cy = x1 + 38, 556
        draw.ellipse((cx - 18, cy - 18, cx + 18, cy + 18), fill=color)
        if is_good:
            draw.line([(cx - 9, cy), (cx - 2, cy + 8), (cx + 10, cy - 7)],
                      fill=NAVY, width=5)
        else:
            draw.line((cx - 8, cy - 8, cx + 8, cy + 8), fill=NAVY, width=5)
            draw.line((cx - 8, cy + 8, cx + 8, cy - 8), fill=NAVY, width=5)
        text(x1 + 70, 556, heading, 26, color, "lm")
        for i, line in enumerate(card["code"]):
            text(x1 + 22, 590 + i * 27, line, 19,
                 name="DejaVuSansMono", max_width=x2 - x1 - 44)
        text((x1 + x2) // 2, 824, card["note"], 21, color, "mm",
             max_width=x2 - x1 - 30)

    if len(data["flow"]) != 4 or len(data["checklist"]) != 5:
        raise ValueError("The template needs 4 flow steps and 5 checks.")

    text(50, 40, f"CLOUD SECURITY DAILY  •  {data['category']}", 22, CYAN,
         max_width=980)
    text(50, 78, data["title"], 84, max_width=980)
    text(50, 182, data["subtitle"], 30, MUTED, name="DejaVuSans",
         max_width=980)

    section(245, 1, data["flow_title"])
    colors = [RED, AMBER, CYAN, GREEN]
    for i, (step, color) in enumerate(zip(data["flow"], colors)):
        x = 50 + i * 252
        box((x, 310, x + 220, 420), color)
        for line, y in zip(step, (348, 382)):
            text(x + 110, y, line, 22, color, "mm", max_width=200)
        if i < 3:
            draw.line((x + 223, 365, x + 243, 365), fill=MUTED, width=5)
            draw.polygon([(x + 250, 365), (x + 238, 356), (x + 238, 374)],
                         fill=MUTED)

    section(455, 2, data["compare_title"])
    code_card(50, 525, RED, "RISKY", data["risky"], False)
    code_card(555, 1030, GREEN, "BETTER", data["better"], True)

    section(885, 3, data["checklist_title"])
    for i, (title, detail) in enumerate(data["checklist"]):
        y = 950 + i * 58
        box((50, y, 1030, y + 50))
        check(72, y + 25, GREEN)
        text(120, y + 25, title, 22, anchor="lm", max_width=390)
        text(1010, y + 25, detail, 19, MUTED, "rm", "DejaVuSans", 480)

    box((50, 1252, 1030, 1320), fill=CYAN)
    text(540, 1286, data["call_to_action"], 26, NAVY, "mm", max_width=940)

    image.save(output_path)
    return output_path


if __name__ == "__main__":
    source = BASE / "infographics" / "least_privilege.json"
    data = json.loads(source.read_text(encoding="utf-8"))
    print(render_infographic(data, BASE / "preview.png"))
