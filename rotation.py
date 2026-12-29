"""Keep the page varied: alternate formats and mix in cheat sheets."""

CHEAT_SHEETS = "Cheat Sheets"


def published(history):
    return [entry for entry in history if entry["status"] == "published"]


def next_format(history):
    """The opposite of the last published post (old entries are images)."""
    done = published(history)
    if done and done[-1].get("format", "image") == "image":
        return "video"
    return "image"


def prefer_style(candidates, history):
    """Every third post is a cheat sheet, while there are any left."""
    used = {entry["topic"] for entry in history
            if entry["status"] in ("pending", "published")}
    recent = [entry["category"] for entry in published(history)[-2:]]
    wants_sheet = CHEAT_SHEETS not in recent
    preferred = {
        category: names for category, names in candidates.items()
        if (category == CHEAT_SHEETS) == wants_sheet
    }
    if any(name not in used for names in preferred.values()
           for name in names):
        return preferred
    return candidates
