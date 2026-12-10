import os
from dotenv import load_dotenv

load_dotenv()
GEO_DB_PATH = os.getenv("GEOIP_DB_PATH", 'data/gioip/dbip-country-lite.mmdb'
PUBLIC_DATA_DIR = os.getenv("PUBLIC_DATA_DIR", "docs/data/public")
HISTORY_DATA_DIR = os.getenv("HISTORY_DATA_DIR", "data/history")
MAX_HISTORY_DAYS = int(os.getenv("MAX_HISTORY_DAYS", 90))
PUBLIC_FIELDS_ALLOWED = [
    'date', 'country', 'continent', 'category', 'source', 'count', 'low_count'
]