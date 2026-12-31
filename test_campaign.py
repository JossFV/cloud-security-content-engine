from datetime import datetime

from campaign import LOCAL, plan_campaign

TOPICS = {"IAM": ["Roles"], "Stories": ["Leak"], "Promos": ["Follow"]}
MONDAY = datetime(2027, 1, 4, 9, tzinfo=LOCAL)
SUNDAY = datetime(2027, 1, 3, 9, tzinfo=LOCAL)


def test_day_theme_comes_first():
    assert plan_campaign(TOPICS, [], MONDAY) == {"IAM": ["Roles"]}


def test_one_promo_on_sunday_only():
    assert plan_campaign(TOPICS, [], SUNDAY) == {"Promos": ["Follow"]}

    posted = [{"category": "Promos", "topic": "Other", "status": "published",
               "created_at": "2027-01-03T13:03:00"}]
    assert "Promos" not in plan_campaign(TOPICS, posted, SUNDAY)


def test_falls_back_without_promos():
    used = [{"category": "IAM", "topic": "Roles", "status": "published",
             "created_at": "2026-12-01T00:00:00"}]

    assert "Stories" in plan_campaign(TOPICS, used, MONDAY)
