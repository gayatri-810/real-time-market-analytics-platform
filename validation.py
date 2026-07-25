"""
Validation Module
-----------------
Validates cleaned stock market data.
"""

import pandas as pd

from logger import get_logger

logger = get_logger()


def validate_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Performs quality checks on data, filters out invalid records,
    and returns a clean DataFrame. Raises ValueError if the result is empty.
    """

    logger.info("Starting data validation.")

    initial_count = len(df)

    # 1. Drop missing values in critical columns
    critical_cols = ["Date", "Stock_Name", "Open_Price", "High_Price", "Low_Price", "Close_Price", "Volume"]
    df_clean = df.dropna(subset=critical_cols).copy()
    missing_dropped = initial_count - len(df_clean)

    # 2. Drop duplicate rows
    prev_count = len(df_clean)
    df_clean = df_clean.drop_duplicates(subset=["Date", "Stock_Name"])
    duplicate_dropped = prev_count - len(df_clean)

    # 3. Filter out negative prices and volumes
    prev_count = len(df_clean)
    df_clean = df_clean[
        (df_clean["Open_Price"] >= 0) &
        (df_clean["High_Price"] >= 0) &
        (df_clean["Low_Price"] >= 0) &
        (df_clean["Close_Price"] >= 0) &
        (df_clean["Volume"] >= 0)
    ]
    negative_dropped = prev_count - len(df_clean)

    # 4. Filter out invalid High-Low records
    prev_count = len(df_clean)
    df_clean = df_clean[df_clean["High_Price"] >= df_clean["Low_Price"]]
    invalid_hl_dropped = prev_count - len(df_clean)

    total_dropped = initial_count - len(df_clean)

    print("\n========== DATA VALIDATION SUMMARY ==========")
    print(f"Initial Records          : {initial_count}")
    print(f"Missing Dropped          : {missing_dropped}")
    print(f"Duplicates Dropped        : {duplicate_dropped}")
    print(f"Negative Values Dropped  : {negative_dropped}")
    print(f"Invalid High-Low Dropped : {invalid_hl_dropped}")
    print(f"Cleaned Records          : {len(df_clean)}")

    if total_dropped > 0:
        logger.warning(f"Data validation cleaned {total_dropped} anomalous rows.")

    if df_clean.empty:
        raise ValueError("Data validation failed: Cleaned DataFrame is empty.")

    logger.info("Validation completed successfully.")
    return df_clean