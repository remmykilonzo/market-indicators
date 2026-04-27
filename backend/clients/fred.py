import os
import requests
from datetime import datetime

FRED_API_KEY = os.getenv("FRED_API_KEY")
BASE_URL = "https://api.stlouisfed.org/fred/series/observations"

def fetch_series_latest(series_id: str) -> dict:
    """
    Fetches the most recent observation for a given FRED series ID.
    Returns a dict with 'date' and 'value'.
    """
    if not FRED_API_KEY:
        raise ValueError("FRED_API_KEY is not set.")

    params = {
        "series_id": series_id,
        "api_key": FRED_API_KEY,
        "file_type": "json",
        "sort_order": "desc",
        "limit": 1
    }

    response = requests.get(BASE_URL, params=params)
    response.raise_for_status()
    data = response.json()

    if "observations" not in data or len(data["observations"]) == 0:
        raise ValueError(f"No observations found for {series_id}")

    obs = data["observations"][0]
    
    return {
        "source": "FRED",
        "series_id": series_id,
        "date": datetime.strptime(obs["date"], "%Y-%m-%d"),
        "value": float(obs["value"]) if obs["value"] != '.' else None # FRED sometimes uses '.' for missing values
    }
