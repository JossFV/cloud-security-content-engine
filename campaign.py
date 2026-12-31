"""Weekly campaign: a theme for each day and one promo post on Sundays."""
from datetime import datetime, timedelta, timezone

LOCAL = timezone(timedelta(hours=-4))  # Santo Domingo has no DST
PROMOS = "Promos"
THEMES = {  # Monday is 0
    0: ("IAM",),
    1: ("AWS Security", "Azure Security"),
    2: ("Stories",),
    3: ("DevSecOps", "Kubernetes Security"),
    4: ("Cloud Threat Intelligence", "Stories"),
    5: ("Explainers", "Cloud Security Posture Management"),
    6: ("Cloud Security", "Explainers"),
}


def plan_campaign(candidates, history, now=None):
    """Narrow the candidate topics according to the day of the week."""
    now = now or datetime.now(LOCAL)
    used = {entry["topic"] for entry in history
            if entry["status"] in ("pending", "published")}

    def available(categories):
        return {category: names for category, names in categories.items()
                if any(name not in used for name in names)}

    promos = available({PROMOS: candidates.get(PROMOS, [])})
    others = {category: names for category, names in candidates.items()
              if category != PROMOS}
    week_ago = (now - timedelta(days=6)).astimezone(timezone.utc)
    promoted = any(
        entry["category"] == PROMOS and entry["status"] != "failed"
        and entry["created_at"] >= week_ago.replace(tzinfo=None).isoformat()
        for entry in history)

    if now.weekday() == 6 and promos and not promoted:
        return promos

    themed = available({category: others[category]
                        for category in THEMES[now.weekday()]
                        if category in others})
    return themed or others
