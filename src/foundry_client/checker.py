"""The test call: one minimal request per key, in the profile's API style."""
import requests

from foundry_client.api import ANTHROPIC, build_request

TIMEOUT_SECONDS = 15

# Plain-language reasons for common failing status codes.
FAIL_REASONS = {
    401: "bad key (401)",
    403: "no permission (403)",
    404: "wrong endpoint or deployment (404)",
    429: "rate limit (429)",
}


def check_key(endpoint, deployment, key, api=ANTHROPIC):
    """Send one tiny request and return (passed, reason)."""
    url, headers, body = build_request(
        api, endpoint, deployment, key, [{"role": "user", "content": "ping"}], 16
    )

    try:
        response = requests.post(url, headers=headers, json=body, timeout=TIMEOUT_SECONDS)
    except requests.RequestException:
        return False, "network error"

    if response.status_code == 200:
        return True, ""
    return False, FAIL_REASONS.get(
        response.status_code, f"unexpected response ({response.status_code})"
    )
