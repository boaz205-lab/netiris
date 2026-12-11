import sys
import os
import logging
import pandas as pd
from datetime import datetime

# Add src directory to path so imports work when running from root
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import config
from ingest import abusech, cisa_kev # Import your fetchers
import normalize
import geo
import analyse

# Setup Logging
logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL.upper(), logging.INFO),
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def run_pipeline():
    pipeline_started_at = datetime.utcnow()
    logging.info(f"=== PIPELINE STARTED at {pipeline_started_at} ===")
    
    run_report = {
        'fetched': {},
        'normalized': 0,
        'geolocated': 0,
        'aggregated': 0
    }

    try:
        # FETCH
        logging.info("Step 1: Fetching data...")
        
        # Fetch Abuse.ch (URLhaus/MalwareBazaar)
        raw_abusech_df = abusech.fetch_and_normalize() 
        
        # Fetch CISA KEV
        raw_cisa_df = cisa_kev.fetch_and_normalize()

        # Combine all fetched DataFrames
        # Note: Ensure both return DataFrames with similar columns 
        # before concatenation, or handle separately.
        # For simplicity, let's assume they return standardized DFs.
        combined_raw_df = pd.concat([raw_abusech_df, raw_cisa_df], ignore_index=True)
        
        run_report['fetched']['abusech'] = len(raw_abusech_df)
        run_report['fetched']['cisa_kev'] = len(raw_cisa_df)
        logging.info(f"Fetched total rows: {len(combined_raw_df)}")

        if combined_raw_df.empty:
            logging.warning("No data fetched. Stopping pipeline.")
            return

        # STEP 2: NORMALIZE
        logging.info("Step 2: Normalizing data...")
        
        # Clean, map categories, validate types
        normalized_df = normalize.normalize_and_clean(combined_raw_df)
        run_report['normalized'] = len(normalized_df)
        logging.info(f"Normalized rows: {run_report['normalized']}")

        # STEP 3: GEOLOCATE
        logging.info("Step 3: Geolocating IPs...")
        
        # Add country/continent/lat/lng
        geolocated_df = geo.enrich_with_location(normalized_df)
        run_report['geolocated'] = len(geolocated_df)
        logging.info(f"Geolocated rows: {run_report['geolocated']}")

        # STEP 4: ANALYSE & SAVE
        logging.info("Step 4: Aggregating and saving public files...")
        
        # 4a. Aggregate daily counts (Group by date, country, category, source)
        # This creates the "today's snapshot"
        daily_aggregates = analyse.aggregate_daily_counts(geolocated_df)
        
        # 4b. Update Rolling History (Append today's aggregates to history CSV)
        history_df = analyse.update_rolling_history(daily_aggregates)
        
        # 4c. Generate Public Cube (From history -> cube.json)
        analyse.generate_public_cube(history_df)
        
        # 4d. Generate Summary (Headline numbers -> summary.json)
        analyse.generate_summary(history_df)
        
        run_report['aggregated'] = len(history_df)
        logging.info(f"History updated. Total historical rows: {run_report['aggregated']}")

        pipeline_finished_at = datetime.utcnow()
        duration = (pipeline_finished_at - pipeline_started_at).total_seconds()
        logging.info(f"=== PIPELINE FINISHED SUCCESSFULLY in {duration:.2f}s ===")
        logging.info(f"Run Report: {run_report}")

    except Exception as e:
        logging.error(f"!!! PIPELINE FAILED: {e}", exc_info=True)
        logging.error("Old public files in docs/data/public/ have been left unchanged.")
        sys.exit(1)

if __name__ == "__main__":
    run_pipeline()