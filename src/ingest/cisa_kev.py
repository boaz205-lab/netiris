import requests
import logging
import pandas as pd
from datetime import datetime
from config import REQUEST_TIMEOUT_SEC, MAX_RETRIES, USER_AGENT

def fetch_cisa_kev():
    """Fetches the CISA Known Exploited Vulnerabilities JSON with retry logic."""
    url = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"
    headers = {'User-Agent': USER_AGENT}
    
    # Try up to 3 times with increasing timeout
    for attempt in range(3):
        try:
            timeout = REQUEST_TIMEOUT_SEC * (attempt + 1)  # 10s, 20s, 30s
            logging.info(f"Fetching CISA KEV (attempt {attempt + 1}/3, timeout={timeout}s)...")
            
            response = requests.get(url, headers=headers, timeout=timeout)
            response.raise_for_status()
            
            data = response.json()
            vulnerabilities = data.get('vulnerabilities', [])
            logging.info(f"Fetched {len(vulnerabilities)} CISA KEV records.")
            return vulnerabilities
            
        except requests.exceptions.Timeout:
            logging.warning(f"CISA KEV timeout on attempt {attempt + 1}")
            if attempt < 2:
                continue
            else:
                logging.error("CISA KEV failed after 3 attempts")
                return []
                
        except Exception as e:
            logging.error(f"Error fetching CISA KEV: {e}")
            return []
    
    return []

def normalize_cisa_kev(raw_data):
    #Converts raw CISA data into the standard EVENT_COLUMNS format.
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