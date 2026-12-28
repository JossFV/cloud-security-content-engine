import json
import os
import random

HISTORY_FILE = "publish_history.json"
BLOCKING_STATUSES = ("pending", "published")


def load_history(path=HISTORY_FILE):
    try:
        with open(path, "r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        return []


def save_history(history, path=HISTORY_FILE):
    temporary_path = f"{path}.tmp"

    with open(temporary_path, "w", encoding="utf-8") as file:
        json.dump(history, file, indent=4)

    os.replace(temporary_path, path)


def select_unpublished_topic(topics, history):
    used = [
        (entry["category"], entry["topic"])
        for entry in history
        if entry["status"] in BLOCKING_STATUSES
    ]

    available = [
        (category, topic)
        for category, category_topics in topics.items()
        for topic in category_topics
        if (category, topic) not in used
    ]

    if not available:
        return None

    used_categories = [category for category, _ in used]
    lowest_count = min(used_categories.count(c) for c, _ in available)

    return random.choice([
        (category, topic)
        for category, topic in available
        if used_categories.count(category) == lowest_count
    ])