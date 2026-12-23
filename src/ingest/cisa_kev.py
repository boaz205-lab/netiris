import requests
import logging
import pandas as pd
from datetime import datetime, timezone
from config import REQUEST_TIMEOUT_SEC, MAX_RETRIES, USER_AGENT

def fetch_cisa_kev():
    """Fetches CISA KEV with retry logic to handle timeouts."""
    url = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"
    headers = {'User-Agent': USER_AGENT}

    for attempt in range(3):
        try:
            # Increase timeout on each attempt (e.g., 20s, 40s, 60s)
            timeout = REQUEST_TIMEOUT_SEC * (attempt + 1)
            logging.info(f"Fetching CISA KEV (attempt {attempt + 1}/3, timeout={timeout}s)...")
            
            response = requests.get(url, headers=headers, timeout=timeout)
            response.raise_for_status()
            
            data = response.json()
            vulns = data.get('vulnerabilities', [])
            logging.info(f"Successfully fetched {len(vulns)} CISA KEV records.")
            return vulns
            
        except requests.exceptions.Timeout:
            if attempt < 2:
                logging.warning(f"CISA KEV timeout on attempt {attempt + 1}. Retrying...")
                continue
            else:
                logging.error("CISA KEV failed after 3 attempts due to timeout.")
                return []
                
        except Exception as e:
            if attempt < 2:
                logging.warning(f"CISA KEV attempt {attempt + 1} failed: {e}. Retrying...")
                continue
            logging.error(f"CISA KEV failed after 3 attempts: {e}")
            return []
    
    return []

def normalize_cisa_kev(raw_data):
    """Converts raw CISA data into the standard EVENT_COLUMNS format."""
    records = []
    # Use timezone-aware UTC now to match pandas UTC handling in normalize.py
    today_str = datetime.now(timezone.utc).strftime('%Y-%m-%d')

    for vuln in raw_data:
        records.append({
            'timestamp': vuln.get('dateAdded', today_str),
            'source': 'cisa_kev',
            'indicator_type': 'cve',
            'indicator_value': vuln.get('cveID', ''),
            'category': 'exploited vulnerability',
            'src_country': None,  # Let geo.py/normalize.py handle missing countries gracefully
            'src_continent': 'Global',
            'src_lat': None,
            'src_lng': None
        })

    return pd.DataFrame(records)