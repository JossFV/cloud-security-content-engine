"""Keep the page varied: alternate formats and mix in cheat sheets."""

CHEAT_SHEETS = "Cheat Sheets"
FORMATS = ("image", "video", "text")


def published(history):
    return [entry for entry in history if entry["status"] == "published"]


def next_format(history):
    """Image, video, text, and again. Old entries count as images."""
    done = published(history)
    if not done:
        return FORMATS[0]
    last = done[-1].get("format", "image")
    return FORMATS[(FORMATS.index(last) + 1) % len(FORMATS)]


def prefer_style(candidates, history):
    """Every fourth post is a cheat sheet, while there are any left."""
    used = {entry["topic"] for entry in history
            if entry["status"] in ("pending", "published")}
    recent = [entry["category"] for entry in published(history)[-3:]]
    wants_sheet = CHEAT_SHEETS not in recent
    preferred = {
        category: names for category, names in candidates.items()
        if (category == CHEAT_SHEETS) == wants_sheet
    }
    if any(name not in used for names in preferred.values()
           for name in names):
        return preferred
    return candidates
