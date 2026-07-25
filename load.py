"""
Load Module
-----------
Loads processed data into SQL Server
using Incremental Loading.
"""

import urllib
import pyodbc
import pandas as pd

from sqlalchemy import create_engine, inspect

from config import (
    SERVER,
    DATABASE,
    TABLE_NAME,
    SUMMARY_PATH
)

from logger import get_logger

logger = get_logger()


def get_sql_server_driver() -> str:
    """
    Dynamically detects installed SQL Server ODBC drivers.
    """
    drivers = [d for d in pyodbc.drivers() if "SQL Server" in d]
    if not drivers:
        raise RuntimeError("No SQL Server ODBC drivers found. Please install an ODBC driver.")
    # Prioritize ODBC Driver 18, then 17, and fallback to others
    for preferred in ["ODBC Driver 18 for SQL Server", "ODBC Driver 17 for SQL Server"]:
        if preferred in drivers:
            return preferred
    return drivers[0]


def create_sql_engine():
    driver = get_sql_server_driver()
    params = f"DRIVER={{{driver}}};SERVER={SERVER};DATABASE={DATABASE};Trusted_Connection=yes;"
    
    # Local SQL Server Express with Driver 18 requires trusting the server certificate if encryption is default
    if "ODBC Driver 18" in driver:
        params += "TrustServerCertificate=yes;"

    connection_string = f"mssql+pyodbc:///?odbc_connect={urllib.parse.quote_plus(params)}"
    return create_engine(connection_string)


def load_to_sql(df):

    try:

        logger.info("Starting Incremental Load.")

        engine = create_sql_engine()
        inspector = inspect(engine)

        # -----------------------------------
        # Read Existing SQL Data & Match
        # -----------------------------------

        if inspector.has_table(TABLE_NAME):
            logger.info("Table exists. Querying maximum dates per stock for incremental filter.")
            try:
                # Query only max dates to optimize memory usage and performance
                max_dates = pd.read_sql(
                    f"SELECT Stock_Name, MAX(Date) as Max_Date FROM {TABLE_NAME} GROUP BY Stock_Name",
                    engine
                )
            except Exception as query_error:
                logger.warning(f"Failed to query max dates. Falling back to empty check: {query_error}")
                max_dates = pd.DataFrame(columns=["Stock_Name", "Max_Date"])

            if len(max_dates) > 0:
                # Standardize Date formats for robust matching
                df_temp = df.copy()
                df_temp["Date"] = pd.to_datetime(df_temp["Date"])

                max_dates["Max_Date"] = pd.to_datetime(max_dates["Max_Date"])

                # Map maximum database dates per stock to the incoming dataframe
                max_date_map = max_dates.set_index("Stock_Name")["Max_Date"]
                df_temp["Max_Date"] = df_temp["Stock_Name"].map(max_date_map)

                # Filter where Max_Date is null (new stock) or Date is greater than Max_Date
                new_df = df[df_temp["Max_Date"].isna() | (df_temp["Date"] > df_temp["Max_Date"])].copy()
            else:
                new_df = df
        else:
            logger.info("Table does not exist. All records will be inserted.")
            new_df = df

        # -----------------------------------
        # Insert Only New Rows
        # -----------------------------------

        if len(new_df) > 0:

            new_df.to_sql(

                TABLE_NAME,

                engine,

                if_exists="append",

                index=False

            )

            print(f"\n{len(new_df)} New Records Inserted.")

            logger.info(

                f"{len(new_df)} rows inserted."

            )

        else:

            print("\nNo New Records Found.")

            logger.info(

                "No new records."

            )

    except Exception as error:

        logger.exception(f"Incremental load failed: {error}")

        raise


def export_summary(summary_table):

    summary_table.to_csv(

        SUMMARY_PATH

    )

    logger.info(

        "Summary CSV Exported."

    )