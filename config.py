"""
Project Configuration File
--------------------------
Stores all configurable settings used across the ETL pipeline.
"""

import os
from dotenv import load_dotenv

# Load environment variables from a .env file
load_dotenv()

# ==========================================
# STOCK CONFIGURATION
# ==========================================

STOCKS = [
    "RELIANCE.NS",
    "TCS.NS",
    "INFY.NS",
    "HDFCBANK.NS",
    "ICICIBANK.NS"
]

# Historical period

PERIOD = "1y"

# ==========================================
# DATABASE CONFIGURATION
# ==========================================

SERVER = os.getenv("DB_SERVER", r"localhost\SQLEXPRESS")

DATABASE = os.getenv("DB_DATABASE", "MarketAnalyticsDB")

TABLE_NAME = os.getenv("DB_TABLE_NAME", "Market_Data")

# ==========================================
# FILE PATHS
# ==========================================

RAW_DATA_PATH = "data/raw/raw_market_data.csv"

PROCESSED_DATA_PATH = "data/processed/processed_market_data.csv"

SUMMARY_PATH = "output/summary_table.csv"

LOG_FILE = "logs/pipeline.log"