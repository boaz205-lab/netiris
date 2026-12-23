import pandas as pd
import requests
import logging
from config import REQUEST_TIMEOUT_SEC, USER_AGENT, ABUSECH_AUTH_KEY


def fetch_and_normalize():
    """
    Fetches recent URLhaus malware URLs via the official v2 export API.
    Auth key is required and embedded in the path (same abuse.ch key as MalwareBazaar).
    Returns a standardized DataFrame matching EVENT_COLUMNS.
    """
    if not ABUSECH_AUTH_KEY:
        logging.warning("URLhaus skipped: ABUSECH_AUTH_KEY not set.")
        return pd.DataFrame()

    # JSON export (self-describing; avoids header ambiguity of CSV).
    url = f"https://urlhaus-api.abuse.ch/v2/files/exports/{ABUSECH_AUTH_KEY}/recent.csv"

    try:
        logging.info("Fetching URLhaus data (v2 export, JSON)...")
        response = requests.get(url, headers={'User-Agent': USER_AGENT}, timeout=REQUEST_TIMEOUT_SEC)
        response.raise_for_status()
        payload = response.json()

        # Tolerate a few plausible wrapper shapes without hard-coding one.
        items = (
            payload if isinstance(payload, list)
            else payload.get('data') or payload.get('urls') or payload.get('results') or []
        )

        records = []
        for entry in items:
            if not isinstance(entry, dict):
                continue
            ip_address = entry.get('ip_address') or entry.get('ip')
            if not ip_address:
                continue  # need an IP for geolocation

            timestamp = (
                entry.get('dateadded') or entry.get('date_added')
                or entry.get('timestamp') or entry.get('created_at') or ''
            )
            threat = entry.get('threat') or entry.get('classification') or 'malware distribution'

            records.append({
                'timestamp': timestamp,
                'source': 'urlhaus',
                'indicator_type': 'ip',
                'indicator_value': ip_address,
                'category': 'malware distribution',  # keep stable for CATEGORY_MAP
                'severity': 'high',
                'raw_ref': entry.get('url', ''),
            })

        df = pd.DataFrame(records)
        logging.info(f"Fetched {len(df)} URLhaus entries with IPs.")
        return df

    except Exception as e:
        logging.error(f"Error fetching URLhaus: {e}")
        return pd.DataFrame()