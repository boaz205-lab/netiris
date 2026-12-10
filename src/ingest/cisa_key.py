import requests
import pandas as pd
from datetime import datetime
from config import REQUEST_TIMEOUT_SEC, MAX_RETRIES, USER_AGENT

def fetch_cisa_key():
    #Fetches the CISA Known Exploited Vulnerabilities JSON.
    url = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"
    headers = {'User-Agent': USER_AGENT}
    
    try:
        response = requests.get(url, headers=headers, timeout=REQUEST_TIMEOUT_SEC)
        response.raise_for_status()
        data = response.json()
        return data.get('vulnerabilities', [])
    except Exception as e:
        print(f"Error fetching CISA KEV: {e}")
        return []

def normalize_cisa_kev(raw_data):
    """Converts raw CISA data into the standard EVENT_COLUMNS format."""
    records = []
    today_str = datetime.utcnow().strftime('%Y-%m-%d')
    
    for vuln in raw_data:
        records.append({
            'timestamp': vuln.get('dateAdded', today_str),
            'source': 'cisa_kev',
            'indicator_type': 'cve',
            'indicator_value': vuln.get('cveID', ''),
            'category': 'exploited vulnerability', # Mapped to NetIris category
            'src_country': 'GLOBAL', # CISA is global/US, no specific IP to geolocate
            'src_continent': 'Global',
            'src_lat': None,
            'src_lng': None
        })
    
    return pd.DataFrame(records)