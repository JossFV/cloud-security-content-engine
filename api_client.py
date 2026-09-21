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