import pandas as pd
import os
from datetime import datetime, timedelta
from config import HISTORY_DATA_DIR, PUBLIC_DATA_DIR, MAX_HISTORY_DAYS, PUBLIC_FIELDS_ALLOWED

def update_rolling_history(today_aggregate_df):
    #reads old history, appends today data, trims to 90 days and saves

    history_file = os.path.join(HISTORY_DATA_DIR, "rolling_90_days.csv")

    #load history
    if os.path.exists(history_file):
        history_df = pd.read_csv(history_file)
    else:
        #create empty data frame
        history_df = pd.DataFrame(columns=today_aggregate_df.columns)

    #append today data
    history_df = pd.concat([history_df, today_aggregate_df], ignore_index=True)

    #remove duplicates
    combined_df = history_df.drop_duplicates()

    #drop data older than MAX_HISTORY_DAYS
    cutoff_date = datetime.utcnow() - timedelta(days=MAX_HISTORY_DAYS)
    combined_df['date'] = pd.to_datetime(combined_df['date'])
    history_df_filtered = combined_df[combined_df['date'] >= cutoff_date]

    #save updated history
    os.makedirs(HISTORY_DATA_DIR, exist_ok=True)
    history_df_filtered.to_csv(history_file, index=False)
    print(f"History updated. Total rows: {len(history_df_filtered)}")

    return history_df_filtered

def generate_public_cube(history_df):
    #generates cube.json for website from 90 day history
    #filter columns to only those allowed in public files
    safe_columns = [col for col in history_df.columns if col in PUBLIC_FIELDS_ALLOWED]
    public_df = history_df[safe_columns]

    #ensure public data dir
    os.makedirs(PUBLIC_DATA_DIR, exist_ok=True)

    #save as JSON
    output_path = os.path.join(PUBLIC_DATA_DIR, "cube.json")
    public_cube.to_json(output_path, orient='records', indent=2)
    print(f"Public cube saved to {output_path}")