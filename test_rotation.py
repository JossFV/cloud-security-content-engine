from rotation import next_format, prefer_style


def entry(category="IAM", topic="Roles", **extra):
    return {"category": category, "topic": topic,
            "status": "published", **extra}


def test_formats_take_turns():
    assert next_format([]) == "image"
    assert next_format([entry()]) == "video"
    assert next_format([entry(format="video")]) == "text"
    assert next_format([entry(format="text")]) == "image"


def test_failed_posts_do_not_change_the_turn():
    failed = {**entry(format="video"), "status": "failed"}

    assert next_format([entry(), failed]) == "video"


def test_every_fourth_post_is_a_cheat_sheet():
    topics = {"Cheat Sheets": ["Map"], "IAM": ["Roles", "Policies"]}
    after_sheet = [entry("Cheat Sheets", "Other")]

    assert list(prefer_style(topics, after_sheet)) == ["IAM"]
    assert list(prefer_style(topics, [entry(), entry()])) == ["Cheat Sheets"]


def test_falls_back_when_sheets_run_out():
    topics = {"Cheat Sheets": ["Map"], "IAM": ["Roles"]}
    history = [entry("Cheat Sheets", "Map"), entry(), entry()]

    assert prefer_style(topics, history) == topics
