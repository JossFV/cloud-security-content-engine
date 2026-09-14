from content import generate_article, validate_post


def test_validate_post():
    content = """
    === CLOUD SECURITY ARTICLE ===

    Topic: KMS

    Introduction:
    AWS KMS helps protect sensitive data using encryption keys.

    Why it matters:
    Proper key management reduces the risk of unauthorized access.

    Security Tip:
    Use least privilege when granting access to KMS keys.

    Key Takeaway:
    Proper key management is important for cloud security.
    """

    assert validate_post("Cloud Security Tip: AWS Security", content) is True


def test_empty_security_tip():
    content = """
    === CLOUD SECURITY ARTICLE ===

    Topic: KMS

    Introduction:
    AWS KMS helps protect sensitive data using encryption keys.

    Why it matters:
    Proper key management reduces the risk of unauthorized access.

    Security Tip:

    Key Takeaway:
    Proper key management is important for cloud security.
    """

    assert validate_post("Cloud Security Tip: AWS Security", content) is False


def test_missing_introduction():
    content = """
    === CLOUD SECURITY ARTICLE ===

    Topic: KMS

    Why it matters:
    Proper key management reduces the risk of unauthorized access.

    Security Tip:
    Use least privilege when granting access to KMS keys.

    Key Takeaway:
    Proper key management is important for cloud security.
    """

    assert validate_post("Cloud Security Tip: AWS Security", content) is False


def test_missing_why_it_matters():
    content = """
    === CLOUD SECURITY ARTICLE ===

    Topic: KMS

    Introduction:
    AWS KMS helps protect sensitive data using encryption keys.

    Security Tip:
    Use least privilege when granting access to KMS keys.

    Key Takeaway:
    Proper key management is important for cloud security.
    """

    assert validate_post("Cloud Security Tip: AWS Security", content) is False


def test_missing_key_takeaway():
    content = """
    === CLOUD SECURITY ARTICLE ===

    Topic: KMS

    Introduction:
    AWS KMS helps protect sensitive data using encryption keys.

    Why it matters:
    Proper key management reduces the risk of unauthorized access.

    Security Tip:
    Use least privilege when granting access to KMS keys.
    """

    assert validate_post("Cloud Security Tip: AWS Security", content) is False


def test_empty_key_takeaway():
    content = """
    === CLOUD SECURITY ARTICLE ===

    Topic: KMS

    Introduction:
    AWS KMS helps protect sensitive data using encryption keys.

    Why it matters:
    Proper key management reduces the risk of unauthorized access.

    Security Tip:
    Use least privilege when granting access to KMS keys.

    Key Takeaway:
    """

    assert validate_post("Cloud Security Tip: AWS Security", content) is False


def test_empty_title():
    content = """
    === CLOUD SECURITY ARTICLE ===

    Topic: KMS

    Introduction:
    AWS KMS helps protect sensitive data using encryption keys.

    Why it matters:
    Proper key management reduces the risk of unauthorized access.

    Security Tip:
    Use least privilege when granting access to KMS keys.

    Key Takeaway:
    Proper key management is important for cloud security.
    """

    assert validate_post("", content) is False


def test_generate_article():
    knowledge = {
        "description": "AWS KMS helps protect sensitive data using encryption keys.",
        "importance": "Proper key management reduces the risk of unauthorized access.",
        "security_tip": "Use least privilege when granting access to KMS keys."
    }

    article = generate_article(
        "KMS",
        "Use least privilege when granting access to KMS keys.",
        knowledge
    )

    assert "Topic: KMS" in article
    assert "Introduction:" in article
    assert "Why it matters:" in article
    assert "Security Tip:" in article
    assert "Key Takeaway:" in article


def test_generated_article_passes_validation():
    knowledge = {
        "description": "AWS KMS helps protect sensitive data using encryption keys.",
        "importance": "Proper key management reduces the risk of unauthorized access.",
        "security_tip": "Use least privilege when granting access to KMS keys."
    }

    article = generate_article(
        "KMS",
        "Use least privilege when granting access to KMS keys.",
        knowledge
    )

    assert validate_post("Cloud Security Tip: AWS Security", article) is True