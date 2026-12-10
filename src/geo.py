import pandas as pd
import logging
import ipaddress
import os

# You will need to install geoip2: pip install geoip2
import geoip2.database 

from config import GEOIP_DB_PATH

# 1. The "Bridge" Dictionary
# Since the Country DB doesn't give us coordinates or continents, 
# we map the 2-letter code to the data our dashboard needs.
# (Expand this list to include all 54 African countries + major global ones)
COUNTRY_DATA_LOOKUP = {
    'KE': {'continent': 'Africa', 'lat': -0.0236, 'lng': 37.9062},
    'NG': {'continent': 'Africa', 'lat': 9.0820, 'lng': 8.6753},
    'ZA': {'continent': 'Africa', 'lat': -30.5595, 'lng': 22.9375},
    'EG': {'continent': 'Africa', 'lat': 26.8206, 'lng': 30.8025},
    'GH': {'continent': 'Africa', 'lat': 7.9465, 'lng': -1.0232},
    'US': {'continent': 'North America', 'lat': 37.0902, 'lng': -95.7129},
    'CN': {'continent': 'Asia', 'lat': 35.8617, 'lng': 104.1954},
    'RU': {'continent': 'Europe', 'lat': 61.5240, 'lng': 105.3188},
    'GB': {'continent': 'Europe', 'lat': 55.3781, 'lng': -3.4360},
    'IN': {'continent': 'Asia', 'lat': 20.5937, 'lng': 78.9629}
    # TODO: Add the rest of the African countries here!
}

def enrich_with_location(df):
    """
    Reads the local GeoIP Country database and adds country/continent/lat/lng 
    to rows where indicator_type is 'ip'.
    """
    if df.empty or not os.path.exists(GEOIP_DB_PATH):
        logging.error("GeoIP database not found or dataframe is empty. Skipping geolocation.")
        return df

    logging.info("Starting geolocation enrichment (Country DB)...")
    
    # Initialize the GeoIP reader
    reader = geoip2.database.Reader(GEOIP_DB_PATH)

    def get_geo_info(row):
        # Only process IP addresses. Skip CVEs, domains, hashes, etc.
        if row['indicator_type'] != 'ip' or pd.isna(row['indicator_value']):
            return row

        ip_str = str(row['indicator_value']).strip()
        
        # 1. Check for Private/Reserved IPs (192.168.x.x, 10.x.x.x, 127.0.0.1)
        try:
            ip_obj = ipaddress.ip_address(ip_str)
            if ip_obj.is_private or ip_obj.is_reserved or ip_obj.is_loopback:
                return row # Leave country/lat/lng as empty/None
        except ValueError:
            return row # Invalid IP format

        # 2. Query the local database using .country() instead of .city()
        try:
            response = reader.country(ip_str)
            
            # Extract the country code safely
            country_code = response.country.iso_code if response.country.iso_code else None

            if country_code:
                # 3. Look up the extra data in our dictionary
                lookup = COUNTRY_DATA_LOOKUP.get(country_code, None)
                
                if lookup:
                    row['src_country'] = country_code
                    row['src_continent'] = lookup['continent']
                    row['src_lat'] = lookup['lat']
                    row['src_lng'] = lookup['lng']
                else:
                    # We found the country, but it's not in our dictionary yet
                    row['src_country'] = country_code
                    row['src_continent'] = 'Unknown'
                    row['src_lat'] = None
                    row['src_lng'] = None
                    
        except geoip2.errors.AddressNotFoundError:
            # IP is valid but not in the database
            pass
        except Exception as e:
            logging.debug(f"GeoIP lookup failed for {ip_str}: {e}")

        return row

    # Apply the function row by row. 
    df = df.apply(get_geo_info, axis=1)
    
    # Close the database reader to free up memory
    reader.close()
    
    logging.info("Geolocation enrichment complete.")
    return df