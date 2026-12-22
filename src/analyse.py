import pandas as pd
import os
import json
from datetime import datetime, timedelta

# Import your config variables
from config import (
    HISTORY_DATA_DIR, PUBLIC_DATA_DIR, MAX_HISTORY_DAYS, 
    PUBLIC_FIELDS_ALLOWED, MIN_COUNT_TO_SHOW
)

def aggregate_daily_counts(df):
    """
    Groups events by Date, Country, Continent, Category, Source and counts them.
    Returns a DataFrame ready for rolling history.
    """
    if df.empty:
        return pd.DataFrame(columns=['date', 'country', 'continent', 'category', 'source', 'count'])

    # 1. Extract Date from Timestamp (YYYY-MM-DD)
    df['date'] = pd.to_datetime(df['timestamp']).dt.strftime('%Y-%m-%d')
    
    # 2. Group and Count
    aggregated = df.groupby(['date', 'src_country', 'src_continent', 'category', 'source']).size().reset_index(name='count')
    
    # 3. Rename columns to match HISTORY/CUBE expectations
    aggregated.rename(columns={
        'src_country': 'country',
        'src_continent': 'continent'
    }, inplace=True)
    
    # 4. Ensure all required columns exist (fill NaNs with 'Unknown' or 'Global' if needed)
    aggregated['country'] = aggregated['country'].fillna('UNKNOWN')
    aggregated['continent'] = aggregated['continent'].fillna('UNKNOWN')
    
    return aggregated[['date', 'country', 'continent', 'category', 'source', 'count']]

def update_rolling_history(today_aggregate_df):
    # Reads old history, upserts today's aggregates, trims to 90 days, and saves.
    history_file = os.path.join(HISTORY_DATA_DIR, "rolling_90_days.csv")

    # 1. Load existing history if it exists
    if os.path.exists(history_file):
        history_df = pd.read_csv(history_file)
    else:
        # Create an empty DataFrame with the correct columns
        history_df = pd.DataFrame(columns=today_aggregate_df.columns)

    # 2. Upsert by aggregate dimensions so reruns replace counts instead of adding them.
    combined_df = pd.concat([history_df, today_aggregate_df], ignore_index=True)
    aggregate_keys = ['date', 'country', 'continent', 'category', 'source']
    combined_df['date'] = pd.to_datetime(combined_df['date'], errors='raise').dt.normalize()
    combined_df = combined_df.drop_duplicates(subset=aggregate_keys, keep='last')

    # 4. Drop data older than MAX_HISTORY_DAYS (90 days)
    cutoff_date = datetime.utcnow() - timedelta(days=MAX_HISTORY_DAYS)
    history_df_filtered = combined_df[combined_df['date'] >= cutoff_date]

    # 5. Save the updated history back to the CSV
    os.makedirs(HISTORY_DATA_DIR, exist_ok=True)
    history_df_filtered.to_csv(history_file, index=False)
    print(f"History updated. Total rows: {len(history_df_filtered)}")

    return history_df_filtered

def generate_public_cube(history_df):
    """
    Generates the cube.json for the website from the 90-day history.
    STRICTLY enforces PUBLIC_FIELDS_ALLOWED.
    """
    # 1. Filter columns to ONLY those allowed in public files
    safe_columns = [col for col in history_df.columns if col in PUBLIC_FIELDS_ALLOWED]
    public_df = history_df[safe_columns].copy() # <-- FIXED: use .copy() to avoid warnings

    # Keep the low-count indicator but omit the exact value from public data.
    public_df['count'] = pd.to_numeric(public_df['count'], errors='raise').astype('Int64')
    public_df['low_count'] = public_df['count'] < MIN_COUNT_TO_SHOW
    public_df.loc[public_df['low_count'], 'count'] = pd.NA

    # 3. Ensure the public directory exists
    os.makedirs(PUBLIC_DATA_DIR, exist_ok=True)

    # 4. Save as JSON
    output_path = os.path.join(PUBLIC_DATA_DIR, "cube.json")
    public_df.to_json(output_path, orient='records', indent=2) # <-- FIXED: use public_df
    print(f"Public cube saved to {output_path}")

def generate_summary(history_df):
    """
    Generates the summary.json with headline numbers and config values.
    This fixes the dashboard 'Loading...' bug by providing min_count_to_show.
    """
    total_events = int(history_df['count'].sum()) if 'count' in history_df.columns else 0
    generated_at = datetime.utcnow().isoformat()
    
    summary = {
        "total_events": total_events,
        "generated_at": generated_at,
        "stale_after_hours": 24, # You can load this from config if you want
        "min_count_to_show": MIN_COUNT_TO_SHOW, # <-- CRITICAL: Passes the value to JS
        "schema_version": 2 
    }
    
    os.makedirs(PUBLIC_DATA_DIR, exist_ok=True)
    output_path = os.path.join(PUBLIC_DATA_DIR, "summary.json")
    
    with open(output_path, 'w') as f:
        json.dump(summary, f, indent=2)
        
    print(f"Summary saved to {output_path}")