"""Check the configured odds key using the quota-free sports catalog endpoint."""
import os
import sys

import requests

URL = "https://api.the-odds-api.com/v4/sports/"

def verify(session=requests, key=None):
    key = (key if key is not None else os.getenv("ODDS_API_KEY") or "").strip()
    if not key:
        return "API_KEY_REQUIRED", 1
    try:
        response = session.get(URL, headers={"x-api-key": key}, timeout=15)
        if response.status_code != 200:
            return "ODDS_HTTP_" + str(response.status_code), 1
        if not isinstance(response.json(), list):
            return "INVALID_CATALOG_RESPONSE", 1
    except (requests.RequestException, ValueError, TypeError):
        return "PROVIDER_UNAVAILABLE", 1
    return "AUTHENTICATION_ACCEPTED", 0

if __name__ == "__main__":
    status, code = verify()
    print("The Odds API key-health status:", status)
    sys.exit(code)
