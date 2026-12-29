import requests
import os


def get_api_token():
    return os.getenv("API_TOKEN")


def get_auth_headers():
    token = get_api_token()

    if not token:
        return None

    return {
        "Authorization": f"Bearer {token}"
    }

def get_facebook_page_token():
    return os.getenv("FACEBOOK_PAGE_ACCESS_TOKEN")

def get_data(url, timeout=10, headers=None):
    try:
        response = requests.get(
            url,
            timeout=timeout,
            headers=headers
        )
        response.raise_for_status()
        return response.json(), response.status_code

    except requests.exceptions.HTTPError as error:
        return None, error.response.status_code

    except requests.exceptions.ConnectionError:
        return None, None

    except requests.exceptions.Timeout:
        return None, None

def post_data(url, data, timeout=10, headers=None):
    try:
        response = requests.post(
            url,
            data=data,
            timeout=timeout,
            headers=headers
        )
        response.raise_for_status()
        return response.json(), response.status_code

    except requests.exceptions.HTTPError as error:
        return None, error.response.status_code

    except requests.exceptions.ConnectionError:
        return None, None

    except requests.exceptions.Timeout:
        return None, None

def publish_to_facebook(message):
    page_id = "1324344130764190"

    url = f"https://graph.facebook.com/v26.0/{page_id}/feed"

    token = get_facebook_page_token()

    if not token:
        return None, None

    headers = {
        "Authorization": f"Bearer {token}"
    }

    data = {
        "message": message
    }

    return post_data(
        url,
        data,
        headers=headers
    )

def publish_photo_to_facebook(caption, image_path):
    token = get_facebook_page_token()

    if not token:
        return None, None

    url = "https://graph.facebook.com/v26.0/1324344130764190/photos"

    try:
        with open(image_path, "rb") as image:
            response = requests.post(
                url,
                data={"caption": caption},
                files={"source": image},
                headers={"Authorization": f"Bearer {token}"},
                timeout=30
            )
        response.raise_for_status()
        return response.json(), response.status_code

    except requests.exceptions.HTTPError as error:
        return None, error.response.status_code

    except (requests.exceptions.ConnectionError,
            requests.exceptions.Timeout):
        return None, None