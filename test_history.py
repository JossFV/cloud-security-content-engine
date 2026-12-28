import json

import pytest

from history import load_history, save_history, select_unpublished_topic

TOPICS = {"IAM": ["Roles", "Policies"], "AWS Security": ["KMS"]}


def entry(category, topic, status="published"):
    return {"category": category, "topic": topic, "status": status}


def test_missing_file_returns_empty_history(tmp_path):
    assert load_history(tmp_path / "missing.json") == []


def test_saved_history_can_be_loaded(tmp_path):
    path = tmp_path / "history.json"
    history = [entry("IAM", "Roles")]

    save_history(history, path)

    assert load_history(path) == history


def test_corrupt_file_raises_error(tmp_path):
    path = tmp_path / "history.json"
    path.write_text("not json", encoding="utf-8")

    with pytest.raises(json.JSONDecodeError):
        load_history(path)


def test_skips_published_and_pending_topics():
    history = [entry("IAM", "Roles"), entry("AWS Security", "KMS", "pending")]

    assert select_unpublished_topic(TOPICS, history) == ("IAM", "Policies")


def test_failed_topic_can_be_selected_again():
    history = [entry("AWS Security", "KMS", "failed")]

    result = select_unpublished_topic({"AWS Security": ["KMS"]}, history)

    assert result == ("AWS Security", "KMS")


def test_prioritizes_least_used_category():
    history = [entry("IAM", "Roles")]

    assert select_unpublished_topic(TOPICS, history) == ("AWS Security", "KMS")


def test_returns_none_when_all_topics_are_used():
    history = [entry("AWS Security", "KMS")]

    assert select_unpublished_topic({"AWS Security": ["KMS"]}, history) is None