import pandas as pd
import logging
import os
from datetime import datetime, timezone

# Import your static variables from config
from config import (
    EVENT_COLUMNS, CATEGORY_MAP, PROCESSED_DATA_DIR, 
    INDICATOR_TYPES, SEVERITY_LEVELS
)

def normalize_and_clean(combined_df):
    """
    Takes a combined DataFrame from all ingestors and forces it into 
    the standard EVENT_COLUMNS contract.
    """
    if combined_df.empty:
        logging.warning("No data to normalize.")
        return pd.DataFrame(columns=EVENT_COLUMNS)

    logging.info(f"Starting normalization on {len(combined_df)} raw rows.")

    # 1. Ensure all required EVENT_COLUMNS exist (fill missing with None)
    for col in EVENT_COLUMNS:
        if col not in combined_df.columns:
            combined_df[col] = None

    # 2. Filter to ONLY keep the standard columns
    df = combined_df[EVENT_COLUMNS].copy()

    # 3. Map Categories (The "Category Map" logic)
    # If a source label isn't in CATEGORY_MAP, it becomes 'other'
    df['category'] = df['category'].map(
        lambda x: CATEGORY_MAP.get(
            str(x).strip().lower().replace('_', ' '), 'other'
        ) if pd.notna(x) else 'other'
    )
    
    # Log how many were mapped to 'other' so you can update categories.csv later
    other_count = (df['category'] == 'other').sum()
    if other_count > 0:
        logging.warning(f"{other_count} events mapped to 'other' category. Check config/categories.csv.")

    # 4. Validate Indicator Types and Severity
    # Drop rows where the indicator type is completely invalid
    df = df[df['indicator_type'].isin(INDICATOR_TYPES)]
    
    # Standardize severity (default to 'low' if missing or invalid)
    df['severity'] = df['severity'].apply(
        lambda x: x if x in SEVERITY_LEVELS else 'low'
    )

    # 5. Standardize Timestamps to UTC
    # (Assuming your ingestors provide ISO strings or datetime objects)
    df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce', utc=True)
    
    # Drop rows where the timestamp failed to parse
    df = df.dropna(subset=['timestamp'])

    # 6. Drop exact duplicates based on the unique identity of an event
    # (e.g., same indicator value, same source, same time)
    initial_count = len(df)
    df = df.drop_duplicates(subset=['indicator_value', 'source', 'timestamp'])
    logging.info(f"Dropped {initial_count - len(df)} duplicate rows.")

    # 7. Save to PROCESSED_DATA_DIR (NOT committed to Git)
    os.makedirs(PROCESSED_DATA_DIR, exist_ok=True)
    processed_path = os.path.join(PROCESSED_DATA_DIR, "cleaned_events.csv")
    df.to_csv(processed_path, index=False)
    logging.info(f"Saved {len(df)} normalized events to {processed_path}")

    return df