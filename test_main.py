from content import generate_article, validate_post
from unittest.mock import patch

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

def test_select_category_returns_valid_topic(monkeypatch):
    import main

    monkeypatch.setattr(main, "state_file", "test_category_state.json")

    selected_category, selected_topic, selected_tip = main.select_category()

    assert selected_topic in main.topics[selected_category]

    import os
    os.remove("test_category_state.json")

def test_select_category_returns_valid_topic(monkeypatch):
    import main

    monkeypatch.setattr(main, "state_file", "test_category_state.json")

    selected_category, selected_topic, selected_tip = main.select_category()

    assert selected_topic in main.topics[selected_category]

    import os
    os.remove("test_category_state.json")

def test_select_category_returns_topic(monkeypatch):
    import main

    monkeypatch.setattr(main, "state_file", "test_category_state.json")

    selected_category, selected_topic, selected_tip = main.select_category()

    assert selected_topic

    import os
    os.remove("test_category_state.json")

def test_generated_article_uses_selected_tip():
    from content import generate_article

    knowledge = {
        "description": "Test description.",
        "importance": "Test importance.",
        "security_tip": "Knowledge base security tip."
    }

    selected_tip = "Selected security tip."

    article = generate_article(
        "Test Topic",
        selected_tip,
        knowledge
    )

    assert selected_tip in article

def test_select_category_does_not_repeat_used_category(monkeypatch):
    import main

    monkeypatch.setattr(main, "state_file", "test_category_state.json")

    with open("test_category_state.json", "w") as file:
        file.write('["AWS Security"]')

    selected_category, selected_topic, selected_tip = main.select_category()

    assert selected_category != "AWS Security"

    import os
    os.remove("test_category_state.json")

def test_select_category_resets_when_all_categories_are_used(monkeypatch):
    import main

    monkeypatch.setattr(main, "state_file", "test_category_state.json")

    with open("test_category_state.json", "w") as file:
        import json
        json.dump(main.categories, file)

    selected_category, selected_topic, selected_tip = main.select_category()

    assert selected_category in main.categories

    import os
    os.remove("test_category_state.json")

def test_select_category_saves_selected_category(monkeypatch):
    import main
    import json
    import os

    monkeypatch.setattr(main, "state_file", "test_category_state.json")

    with open("test_category_state.json", "w") as file:
        json.dump([], file)

    selected_category, selected_topic, selected_tip = main.select_category()

    with open("test_category_state.json", "r") as file:
        used_categories = json.load(file)

    assert selected_category in used_categories

    os.remove("test_category_state.json")

def test_get_data_handles_timeout():
    from api_client import get_data
    import requests

    with patch("api_client.requests.get") as mock_get:
        mock_get.side_effect = requests.exceptions.Timeout()

        result = get_data("https://example.com")

    assert result == (None, None)

def test_get_data_sends_headers():
    from api_client import get_data
    from unittest.mock import patch

    headers = {
        "Authorization": "Bearer TEST_TOKEN"
    }

    with patch("api_client.requests.get") as mock_get:
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = {"success": True}

        get_data(
            "https://example.com",
            headers=headers
        )

    mock_get.assert_called_once_with(
        "https://example.com",
        timeout=10,
        headers=headers
    )

def test_get_auth_headers_without_token(monkeypatch):
    from api_client import get_auth_headers

    monkeypatch.delenv("API_TOKEN", raising=False)

    result = get_auth_headers()

    assert result is None

def test_get_auth_headers_with_token(monkeypatch):
    from api_client import get_auth_headers

    monkeypatch.setenv("API_TOKEN", "TEST_TOKEN")

    result = get_auth_headers()

    assert result == {
        "Authorization": "Bearer TEST_TOKEN"
    }

def test_post_data_success(monkeypatch):
    from api_client import post_data

    class FakeResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {"id": "123"}

        status_code = 200

    def fake_post(url, data, timeout, headers):
        return FakeResponse()

    monkeypatch.setattr("api_client.requests.post", fake_post)

    data = {"message": "Test post"}

    result, status = post_data(
        "https://example.com/feed",
        data
    )

    assert result == {"id": "123"}
    assert status == 200

def test_publish_to_facebook_without_token(monkeypatch):
    from api_client import publish_to_facebook

    monkeypatch.delenv("FACEBOOK_PAGE_ACCESS_TOKEN", raising=False)

    result, status = publish_to_facebook(
        "Test post"
    )

    assert result is None
    assert status is None
    