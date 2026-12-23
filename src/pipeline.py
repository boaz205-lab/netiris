import sys
import os
import logging
import analyse
import pandas as pd
from visualize import DashboardVisualizer
from datetime import datetime, timezone
from ingest import abusech, cisa_kev, malwarebazaar
# Add src directory to path so imports work when running from root
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import config
import normalize
import geo
import analyse

# Setup Logging
logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL.upper(), logging.INFO),
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def run_pipeline():
    pipeline_started_at = datetime.now(timezone.utc)
    logging.info(f"PIPELINE STARTED at {pipeline_started_at} ===")
    
    run_report = {
        'fetched': {},
        'normalized': 0,
        'geolocated': 0,
        'aggregated': 0
    }

    try:

        # FETCH & INITIAL NORMALIZE PER SOURCE

        logging.info("Fetching data...")
        
        # 1. Fetch CISA KEV (Public, no key needed)
        raw_cisa_list = cisa_kev.fetch_cisa_kev()       
        if raw_cisa_list:                               
            raw_cisa_df = cisa_kev.normalize_cisa_kev(raw_cisa_list) 
        else:
            raw_cisa_df = pd.DataFrame()                

        # 2. Fetch MalwareBazaar (Requires Auth Key from .env)
        raw_mb_df = malwarebazaar.fetch_and_normalize() 

        # 3. Fetch URLhaus
        raw_urlhaus_df = abusech.fetch_and_normalize()

        # Combine ALL sources
        all_dfs = [df for df in [raw_cisa_df, raw_mb_df, raw_urlhaus_df] if not df.empty]
        combined_raw_df = pd.concat([raw_cisa_df, raw_mb_df], ignore_index=True)
        
        run_report['fetched']['cisa_kev'] = len(raw_cisa_df)
        run_report['fetched']['malwarebazaar'] = len(raw_mb_df)
        run_report['fetched']['urlhaus'] = len(raw_urlhaus_df)
        logging.info(f"Fetched total rows: {len(combined_raw_df)}")
        
        if combined_raw_df.empty:
            raise RuntimeError("No data fetched from any source; refusing to publish an empty dashboard.")
        
        # NORMALIZE
        logging.info("Normalizing data...")
        
        # Clean, map categories, validate types
        normalized_df = normalize.normalize_and_clean(combined_raw_df)
        run_report['normalized'] = len(normalized_df)
        logging.info(f"Normalized rows: {run_report['normalized']}")
        if normalized_df.empty:
            raise RuntimeError("No valid events remained after normalization; refusing to publish an empty dashboard.")

        # GEOLOCATE
        logging.info("Geolocating IPs...")
        
        # Add country/continent/lat/lng
        geolocated_df = geo.enrich_with_location(normalized_df)
        run_report['geolocated'] = len(geolocated_df)
        logging.info(f"Geolocated rows: {run_report['geolocated']}")

        # ANALYSE & SAVE
        logging.info("Aggregating and saving public files...")
        
        #  Aggregate daily counts (Group by date, country, category, source)
        # This creates the "today's snapshot"
        daily_aggregates = analyse.aggregate_daily_counts(geolocated_df)
        
        #  Update Rolling History (Append today's aggregates to history CSV)
        history_df = analyse.update_rolling_history(daily_aggregates)
        
        #  Generate Public Cube (From history -> cube.json)
        analyse.generate_public_cube(history_df)
        
        #  Generate Summary (Headline numbers -> summary.json)
        analyse.generate_summary(history_df)

        # NEW: Generate matplotlib charts
        logging.info("\n Generating visualization charts...")
        visualizer = DashboardVisualizer()
        chart_files = visualizer.generate_all_charts(history_df
        )
        
        run_report['aggregated'] = len(history_df)
        logging.info(f"History updated. Total historical rows: {run_report['aggregated']}")

        pipeline_finished_at = datetime.now(timezone.utc)
        duration = (pipeline_finished_at - pipeline_started_at).total_seconds()
        logging.info(f"* PIPELINE FINISHED SUCCESSFULLY in {duration:.2f}s ===")
        logging.info(f"Run Report: {run_report}")

    except Exception as e:
        logging.exception(f"* PIPELINE FAILED: {e}", exc_info=True)
        logging.error("Old public files in docs/data/public/ have been left unchanged.")
        sys.exit(1)

if __name__ == "__main__":
    run_pipeline()