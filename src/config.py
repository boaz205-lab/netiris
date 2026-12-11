import os
import csv
from pathlib import Path
from dotenv import load_dotenv

# 1. Load environment variables from .env file (local development)
# In GitHub Actions, these will come from Secrets/Variables automatically
load_dotenv()

# PATHS (Global | text | R1/R2)

# Base directory of the project
BASE_DIR = Path(__file__).resolve().parent.parent

# Data directories (NOT committed to Git except history/public)
RAW_DATA_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DATA_DIR = BASE_DIR / "data" / "processed"
HISTORY_DATA_DIR = BASE_DIR / "data" / "history"      # Committed to Git
GEOIP_DB_PATH = BASE_DIR / "data" / "geoip" / "dbip-country-lite.mmdb" # Adjust filename if needed

# Public data directory (Committed to Git, served by MkDocs)
# NOTE: In v4, this MUST be inside docs/ so MkDocs can serve it
PUBLIC_DATA_DIR = BASE_DIR / "docs" / "data" / "public"

# Config files directory
CONFIG_DIR = BASE_DIR / "config"

# ENVIRONMENT VARIABLES (Global | loaded from OS/.env)
 
# Site Settings (Used mainly for logging/context, not runtime config on site)
SITE_NAME = os.getenv("SITE_NAME", "NetIris")
SITE_URL = os.getenv("SITE_URL", "https://boaz205-lab.github.io/netiris/")
DEFAULT_REGION = os.getenv("DEFAULT_REGION", "Africa")

# API Keys & Secrets (GitHub Secrets)
ABUSECH_AUTH_KEY = os.getenv("ABUSECH_AUTH_KEY", "")
NVD_API_KEY = os.getenv("NVD_API_KEY", "")
GEOIP_LICENSE_KEY = os.getenv("GEOIP_LICENSE_KEY", "") # If using MaxMind; empty if DB-IP

# Pipeline Behavior
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
REQUEST_TIMEOUT_SEC = int(os.getenv("REQUEST_TIMEOUT_SEC", 20))
MAX_RETRIES = int(os.getenv("MAX_RETRIES", 3))
USER_AGENT = os.getenv("USER_AGENT", f"{SITE_NAME}-Pipeline/1.0 (+{SITE_URL})")

# Analysis Parameters
MAX_HISTORY_DAYS = int(os.getenv("MAX_HISTORY_DAYS", 90))
MIN_COUNT_TO_SHOW = int(os.getenv("MIN_COUNT_TO_SHOW", 5))
STALE_AFTER_HOURS = int(os.getenv("STALE_AFTER_HOURS", 24))

# Schema Version (Increment when JSON structure changes)
SNAPSHOT_SCHEMA_VERSION = 2 

# STATIC CONSTANTS & MAPPINGS (Static | defined once)

# The exact columns allowed in public JSON files (Privacy Whitelist)
# Anything NOT in this list is dropped before saving to docs/data/public
PUBLIC_FIELDS_ALLOWED = [
    'date', 
    'country', 
    'continent', 
    'category', 
    'source', 
    'count', 
    'low_count'
]

# The contract for internal cleaned events (Never published raw)
EVENT_COLUMNS = [
    'id', 
    'timestamp', 
    'source', 
    'indicator_type', 
    'indicator_value', 
    'category', 
    'malware_family', 
    'severity', 
    'src_country', 
    'src_continent', 
    'src_lat', 
    'src_lng', 
    'raw_ref'
]

# Allowed indicator types
INDICATOR_TYPES = ['ip', 'domain', 'url', 'hash', 'cve']

# Allowed severity levels
SEVERITY_LEVELS = ['low', 'medium', 'high', 'critical']

# Supported continents (for filtering)
CONTINENTS = ['Africa', 'Asia', 'Europe', 'North America', 'South America', 'Oceania', 'Antarctica']

# Time ranges supported by the dashboard
TIME_RANGES = ['24h', '7d', '30d', '90d']

# Snapshot files expected in PUBLIC_DATA_DIR
SNAPSHOT_FILES = [
    'summary.json',
    'cube.json',
    'by_country.json',
    'by_category.json',
    'comparison.json',
    'sources.json'
]

# DYNAMIC CONFIG LOADING (From CSV/YAML files)

def load_categories_map():
    """Loads config/categories.csv into a dictionary: SourceLabel -> NetIrisCategory"""
    map_dict = {}
    categories_file = CONFIG_DIR / "categories.csv"
    
    if categories_file.exists():
        with open(categories_file, mode='r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                # Assuming CSV has columns: source_label, netiris_category
                map_dict[row['source_label']] = row['netiris_category']
    
    return map_dict

def load_african_countries():
    """Loads config/african_countries.csv into a set of ISO codes"""
    codes_set = set()
    countries_file = CONFIG_DIR / "african_countries.csv"
    
    if countries_file.exists():
        with open(countries_file, mode='r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                # Assuming CSV has column: iso_code
                codes_set.add(row['iso_code'])
                
    return codes_set

# Execute loaders at startup
CATEGORY_MAP = load_categories_map()
AFRICAN_COUNTRY_CODES = load_african_countries()

# Ensure all required categories exist in the map, defaulting to 'other'
ATTACK_CATEGORIES = [
    'malware distribution', 
    'botnet command server', 
    'phishing', 
    'brute force', 
    'scanning', 
    'exploited vulnerability', 
    'other'
]

# Validate that CATEGORY_MAP covers known labels, or log warning
missing_labels = [label for label in ATTACK_CATEGORIES if label not in CATEGORY_MAP.values()]
if missing_labels:
    print(f"WARNING: Some standard categories are not mapped in categories.csv: {missing_labels}")

# HELPER FUNCTIONS FOR OTHER MODULES

def get_safe_path(path_str):
    """Ensures directory exists and returns Path object"""
    p = Path(path_str)
    p.mkdir(parents=True, exist_ok=True)
    return p

# Initialize directories immediately
get_safe_path(RAW_DATA_DIR)
get_safe_path(PROCESSED_DATA_DIR)
get_safe_path(HISTORY_DATA_DIR)
get_safe_path(PUBLIC_DATA_DIR)