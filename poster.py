"""Dense cheat-sheet layouts: skill map, comparison table and flow lanes."""
from PIL import Image, ImageDraw

from infographic import BASE, font

WIDTH, HEIGHT = 1080, 1350
TOP, BOTTOM = 232, 1240  # vertical space for the rows

THEMES = {
    "dark": {"bg": "#0B1426", "card": "#14213D", "ink": "#FFFFFF",
             "muted": "#B8C5DE", "accent": "#22D3EE", "on": "#0B1426",
             "colors": ["#60A5FA", "#A78BFA", "#34D399", "#22D3EE",
                        "#FB7185", "#FBBF24", "#F472B6", "#4ADE80",
                        "#FB923C"]},
    "paper": {"bg": "#FBFAF5", "card": "#FFFFFF", "ink": "#17213A",
              "muted": "#3F4A63", "accent": "#1D4ED8", "on": "#FFFFFF",
              "colors": ["#1D4ED8", "#15803D", "#C2410C", "#6D28D9",
                         "#BE123C", "#0F766E", "#A16207", "#1E40AF",
                         "#9D174D"]},
}


def icon(draw, name, x, y, color, s=1.0):
    """Small line icons drawn around the point (x, y)."""
    w = max(3, round(4 * s))

    def p(*values):
        return [(x + a * s, y + b * s)
                for a, b in zip(values[::2], values[1::2])]

    def line(*values):
        draw.line(p(*values), fill=color, width=w, joint="curve")

    def rect(*values, r=4):
        draw.rounded_rectangle(p(*values), r * s, outline=color, width=w)

    def circle(cx, cy, r):
        draw.ellipse(p(cx - r, cy - r, cx + r, cy + r),
                     outline=color, width=w)

    if name == "lock":
        rect(-15, -2, 15, 22)
        draw.arc(p(-10, -20, 10, 8), 180, 360, fill=color, width=w)
        line(0, 7, 0, 13)
    elif name == "shield":
        line(0, -22, 19, -14, 16, 8, 0, 22, -16, 8, -19, -14, 0, -22)
        line(-8, 0, -2, 7, 9, -7)
    elif name == "cloud":
        draw.arc(p(-24, -6, -2, 16), 90, 270, fill=color, width=w)
        draw.arc(p(-14, -20, 12, 6), 180, 345, fill=color, width=w)
        draw.arc(p(2, -8, 26, 16), 270, 90, fill=color, width=w)
        line(-13, 16, 14, 16)
    elif name == "user":
        circle(0, -10, 9)
        draw.arc(p(-18, 2, 18, 38), 180, 360, fill=color, width=w)
    elif name == "bell":
        draw.arc(p(-14, -18, 14, 12), 180, 360, fill=color, width=w)
        line(-14, -3, -14, 9, -20, 15, 20, 15, 14, 9, 14, -3)
        line(-4, 21, 4, 21)
    elif name == "doc":
        line(-14, -21, 6, -21, 16, -11, 16, 21, -14, 21, -14, -21)
        for row in (-6, 3, 12):
            line(-7, row, 9, row)
    elif name == "gear":
        circle(0, 0, 8)
        circle(0, 0, 16)
        for a, b in ((0, 1), (1, 0), (0, -1), (-1, 0),
                     (.7, .7), (-.7, .7), (.7, -.7), (-.7, -.7)):
            line(16 * a, 16 * b, 23 * a, 23 * b)
    elif name == "eye":
        line(-23, 0, -11, -12, 0, -15, 11, -12, 23, 0, 11, 12, 0, 15,
             -11, 12, -23, 0)
        circle(0, 0, 6)
    elif name == "database":
        for top in (-20, -6, 8):
            draw.arc(p(-17, top - 2, 17, top + 10), 0, 180,
                     fill=color, width=w)
        draw.ellipse(p(-17, -22, 17, -10), outline=color, width=w)
        line(-17, -16, -17, 12)
        line(17, -16, 17, 12)
    elif name == "network":
        rect(-8, -21, 8, -7)
        rect(-22, 8, -7, 21)
        rect(7, 8, 22, 21)
        line(0, -7, 0, 1, -15, 1, -15, 8)
        line(0, 1, 15, 1, 15, 8)
    elif name == "terminal":
        rect(-22, -18, 22, 18)
        line(-13, -7, -5, 0, -13, 7)
        line(0, 9, 13, 9)


def wrap(draw, text, face, width):
    lines, current = [], ""
    for word in text.split():
        candidate = f"{current} {word}".strip()
        if draw.textlength(candidate, font=face) > width and current:
            lines.append(current)
            current = word
        else:
            current = candidate
    return lines + [current]


class Canvas:
    def __init__(self, theme):
        self.t = THEMES[theme]
        self.paper = theme == "paper"
        self.image = Image.new("RGB", (WIDTH, HEIGHT), self.t["bg"])
        self.draw = ImageDraw.Draw(self.image)
        self.left = 92 if self.paper else 40
        if self.paper:
            for y in range(60, HEIGHT, 44):
                self.draw.line((0, y, WIDTH, y), fill="#E3E8F1", width=2)
            self.draw.line((74, 0, 74, HEIGHT), fill="#F3A7A7", width=3)
            for y in range(40, HEIGHT, 62):
                self.draw.ellipse((18, y, 38, y + 20), fill="#4B5563")
                self.draw.line((0, y + 8, 28, y + 8), fill="#111827", width=7)

    def font(self, size, bold=True):
        if self.paper:
            return font(round(size * 1.12), "PatrickHand-Regular")
        return font(size, "DejaVuSans-Bold" if bold else "DejaVuSans")

    def fit(self, area, text, size, color, bold=True, anchor="mm"):
        """Write text inside area, wrapping and shrinking until it fits."""
        x1, y1, x2, y2 = area
        while True:
            face = self.font(size, bold)
            lines = wrap(self.draw, text, face, x2 - x1)
            step = size * 1.3
            wide = max(self.draw.textlength(v, font=face) for v in lines)
            if len(lines) * step <= y2 - y1 and wide <= x2 - x1:
                break
            size -= 1
            if size < 13:
                raise ValueError(f"Text too long: {text}")
        top = (y1 + y2) / 2 - step * len(lines) / 2 + step / 2
        x = x1 if anchor == "lm" else (x1 + x2) / 2
        for i, value in enumerate(lines):
            self.draw.text((x, top + i * step), value, font=face,
                           fill=color, anchor=anchor)

    def card(self, area, color):
        self.draw.rounded_rectangle(
            area, 16, fill=self.t["card"], outline=color, width=3)

    def header(self, data):
        area = (self.left, 22, 1040, 56)
        self.fit(area, f"CLOUD SECURITY DAILY  •  {data['category']}", 22,
                 self.t["accent"], anchor="lm")
        self.fit((self.left, 62, 1040, 162), data["title"], 62,
                 self.t["ink"], anchor="lm")
        self.fit((self.left, 168, 1040, 214), data["subtitle"], 27,
                 self.t["muted"], bold=False, anchor="lm")

    def footer(self, data):
        area = (self.left, 1258, 1040, 1328)
        self.draw.rounded_rectangle(area, 18, fill=self.t["accent"])
        self.fit((area[0] + 16, 1262, 1024, 1324), data["call_to_action"],
                 27, self.t["on"])


def draw_map(c, rows):
    height = (BOTTOM - TOP) / len(rows)
    spine = c.left + 30
    c.draw.line((spine, TOP + 20, spine, BOTTOM - 20),
                fill=c.t["muted"], width=3)
    for i, row in enumerate(rows):
        color = c.t["colors"][i % len(c.t["colors"])]
        y = TOP + i * height
        middle = y + height / 2
        c.card((c.left + 78, y + 5, 1040, y + height - 5), color)
        c.draw.line((spine, middle, c.left + 78, middle), fill=color, width=3)
        c.draw.ellipse((spine - 9, middle - 9, spine + 9, middle + 9),
                       fill=color)
        icon(c.draw, row["icon"], c.left + 122, middle, color,
             min(1.0, height / 105))
        c.fit((c.left + 166, y + 10, c.left + 420, y + height - 10),
              row["name"], 28, color, anchor="lm")
        line = (height - 18) / len(row["items"])
        for j, item in enumerate(row["items"]):
            top = y + 9 + j * line
            c.draw.ellipse((c.left + 434, top + line / 2 - 4,
                            c.left + 442, top + line / 2 + 4), fill=color)
            c.fit((c.left + 454, top, 1028, top + line), item, 21,
                  c.t["ink"], bold=False, anchor="lm")


def draw_table(c, rows, columns):
    edges = [c.left, c.left + 250]
    size = (1040 - edges[1]) / len(columns)
    edges += [edges[1] + size * (i + 1) for i in range(len(columns))]
    height = (BOTTOM - TOP - 76) / len(rows)
    for i, name in enumerate(columns):
        color = c.t["colors"][(i * 2 + 5) % 9]
        area = (edges[i + 1] + 4, TOP, edges[i + 2] - 4, TOP + 68)
        c.draw.rounded_rectangle(area, 14, fill=color)
        c.fit(area, name, 30, c.t["on"])
    for r, row in enumerate(rows):
        y = TOP + 76 + r * height
        c.card((edges[0], y + 3, edges[1] - 4, y + height - 3),
               c.t["accent"])
        icon(c.draw, row["icon"], edges[0] + 34, y + height / 2,
             c.t["accent"], .7)
        c.fit((edges[0] + 62, y + 6, edges[1] - 12, y + height - 6),
              row["name"], 22, c.t["ink"], anchor="lm")
        for i, value in enumerate(row["items"]):
            color = c.t["colors"][(i * 2 + 5) % 9]
            c.card((edges[i + 1] + 4, y + 3, edges[i + 2] - 4,
                    y + height - 3), color)
            c.fit((edges[i + 1] + 14, y + 6, edges[i + 2] - 14,
                   y + height - 6), value, 21, c.t["ink"], bold=False)


def draw_lanes(c, rows):
    height = (BOTTOM - TOP) / len(rows)
    for i, row in enumerate(rows):
        color = c.t["colors"][i % len(c.t["colors"])]
        y = TOP + i * height
        c.fit((c.left, y + 2, 1040, y + 38), f"{i + 1}. {row['name']}", 26,
              color, anchor="lm")
        top, bottom = y + 44, y + height - 12
        middle = (top + bottom) / 2
        radius = (bottom - top) / 2
        c.draw.ellipse((c.left, top, c.left + radius * 2, bottom),
                       fill=c.t["card"], outline=color, width=3)
        icon(c.draw, row["icon"], c.left + radius, middle, color, 1.0)
        start = c.left + radius * 2 + 26
        gap = 24
        size = (1040 - start - gap * (len(row["items"]) - 1))
        size /= len(row["items"])
        for j, value in enumerate(row["items"]):
            x = start + j * (size + gap)
            c.draw.line((x - 24, middle, x - 8, middle), fill=color, width=4)
            c.draw.polygon([(x - 1, middle), (x - 11, middle - 8),
                            (x - 11, middle + 8)], fill=color)
            c.card((x, top, x + size, bottom), color)
            c.fit((x + 8, top + 6, x + size - 8, bottom - 6), value, 20,
                  c.t["ink"])
        c.draw.line((c.left, y + height - 4, 1040, y + height - 4),
                    fill=color, width=1)


def render_poster(data, output_path):
    canvas = Canvas(data.get("theme", "dark"))
    canvas.header(data)
    if data["layout"] == "map":
        draw_map(canvas, data["rows"])
    elif data["layout"] == "table":
        draw_table(canvas, data["rows"], data["columns"])
    elif data["layout"] == "lanes":
        draw_lanes(canvas, data["rows"])
    else:
        raise ValueError(f"Unknown layout: {data['layout']}")
    canvas.footer(data)
    canvas.image.save(output_path)
    return output_path


def poster_script(data):
    """(regions to reveal, sentence to say) pairs for the video."""
    layout, rows = data["layout"], data["rows"]
    steps = [([(0, 0, WIDTH, TOP - 8)], f"{data['title'].title()}.")]
    first = TOP + 76 if layout == "table" else TOP
    height = (BOTTOM - first) / len(rows)
    for i, row in enumerate(rows):
        top = round(first + i * height)
        regions = [(0, top, WIDTH, round(first + (i + 1) * height))]
        if i == 0 and layout == "table":
            regions.append((0, TOP - 8, WIDTH, first))
        if layout == "table":
            said = ". ".join(f"{column}: {value}" for column, value
                             in zip(data["columns"], row["items"]))
        else:
            said = ", ".join(row.get("say") or row["items"])
        steps.append((regions, f"{row['name']}. {said}."))
    steps.append(([(0, BOTTOM, WIDTH, HEIGHT)],
                  f"{data['call_to_action']}."))
    return steps
