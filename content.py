def generate_article(topic, tip, knowledge):
    article = f"""
=== CLOUD SECURITY ARTICLE ===

Cloud Security Daily

Topic: {topic}

Introduction:
{knowledge["description"]}

Why it matters:
{knowledge["importance"]}

Security Tip:
{knowledge["security_tip"]}

Key Takeaway:
Understanding {topic} is an important part of securing cloud environments.
"""
    return article


def validate_post(title, content):
    if not title:
        return False

    if not content:
        return False

    if len(content) < 100:
        return False

    if "Introduction:" not in content:
        return False

    if "Why it matters:" not in content:
        return False

    if "Security Tip:" not in content:
        return False

    if "Key Takeaway:" not in content:
        return False

    if not content.split("Security Tip:")[1].split("Key Takeaway:")[0].strip():
        return False

    if not content.split("Key Takeaway:")[1].strip():
        return False

    return True