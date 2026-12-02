import requests

def check_api(url: str) -> dict:
    '''
    Check if a given URL is working or not
    Returns a dict
    '''
    try:
        response = requests.get(url, timeout=10)

        return {
            "url": url,
            "status_code": response.status_code,
            "is_valid": response.status_code == 200,
            "error": None
        }

    except requests.exceptions.RequestException as e:
        return {
            "url": url,
            "status_code": None,
            "is_valid": False,
            "error": str(e)
        }