import pandas as pd
import requests
from config import REQUEST_TIMEOUT_SEC, RAW_DATA_DIR, USER_AGENT
import os
from datetime import datetime

def fetch_and_normalize():
    """
    Fetches URLhaus CSV and returns a standardized DataFrame.
    """
    url = "https://urlhaus.abuse.ch/downloads/csv/"
    
    try:
        response = requests.get(url, headers={'User-Agent': USER_AGENT}, timeout=REQUEST_TIMEOUT_SEC)
        response.raise_for_status()
        
        # Save raw data (optional, good for debugging)
        os.makedirs(RAW_DATA_DIR, exist_ok=True)
        raw_path = os.path.join(RAW_DATA_DIR, f"urlhaus_{datetime.utcnow().strftime('%Y%m%d')}.csv")
        with open(raw_path, 'w') as f:
            f.write(response.text)
            
        # Parse CSV directly into Pandas
        # URLhaus CSV format: id, dateadded, lastmodified, threat, source, classification, takedown_request, hash, url, host, http_response_code, ip_address, asn, cn
        df = pd.read_csv(raw_path, header=None, names=[
            'id', 'dateadded', 'lastmodified', 'threat', 'source', 
            'classification', 'takedown_request', 'hash', 'url', 
            'host', 'http_response_code', 'ip_address', 'asn', 'cn'
        ])
        
        # Normalize to EVENT_COLUMNS contract
        records = []
        for _, row in df.iterrows():
            # Only process rows with valid IPs
            if pd.isna(row['ip_address']) or row['ip_address'] == '':
                continue
                
            records.append({
                'timestamp': row['dateadded'],
                'source': 'urlhaus',
                'indicator_type': 'ip',
                'indicator_value': row['ip_address'],
                'category': 'malware distribution', # Map URLhaus threats to NetIris category
                'severity': 'medium', # Default severity
                'raw_ref': row['url'] # Keep URL for internal reference only (never published)
            })
            
        return pd.DataFrame(records)

    except Exception as e:
        print(f"Error fetching URLhaus: {e}")
        return pd.DataFrame()