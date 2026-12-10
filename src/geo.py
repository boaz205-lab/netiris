import pandas as pd
import logging
import ipaddress
import os

# You will need to install geoip2: pip install geoip2
import geoip2.database 

from config import GEOIP_DB_PATH, AFRICAN_COUNTRY_CODES, CONTINENTS

def enrich_with_location(df):
    """
    Reads the local GeoIP database and adds country/continent/lat/lng 
    to rows where indicator_type is 'ip'.
    """
    if df.empty or not os.path.exists(GEOIP_DB_PATH):
        logging.error("GeoIP database not found or dataframe is empty. Skipping geolocation.")
        return df

    logging.info("Starting geolocation enrichment...")
    
    # Initialize the GeoIP reader
    # Note: In a production app, you'd use a context manager (with) to ensure it closes.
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

        # 2. Query the local database
        try:
            response = reader.city(ip_str)
            
            # Extract data safely
            country_code = response.country.iso_code if response.country.iso_code else None
            continent = response.continent.code if response.continent.code else None
            lat = response.location.latitude if response.location.latitude else None
            lng = response.location.longitude if response.location.longitude else None

            # Update the row
            row['src_country'] = country_code
            row['src_continent'] = continent
            row['src_lat'] = lat
            row['src_lng'] = lng

        except geoip2.errors.AddressNotFoundError:
            # IP is valid but not in the database
            pass
        except Exception as e:
            logging.debug(f"GeoIP lookup failed for {ip_str}: {e}")

        return row

    # Apply the function row by row. 
    # (Note: For massive datasets, pandas apply is slow. For <100k rows, it's fine for R2).
    df = df.apply(get_geo_info, axis=1)
    
    # Close the database reader to free up memory
    reader.close()
    
    logging.info("Geolocation enrichment complete.")
    return df