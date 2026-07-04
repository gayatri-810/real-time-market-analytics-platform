"""
Load Module
-----------
Loads processed data into SQL Server
using Incremental Loading.
"""

import pandas as pd

from sqlalchemy import create_engine

from config import (
    SERVER,
    DATABASE,
    TABLE_NAME,
    SUMMARY_PATH
)

from logger import get_logger

logger = get_logger()


def create_sql_engine():

    connection_string = (
        f"mssql+pyodbc://@{SERVER}/{DATABASE}"
        "?driver=ODBC+Driver+17+for+SQL+Server"
        "&trusted_connection=yes"
    )

    return create_engine(connection_string)


def load_to_sql(df):

    try:

        logger.info("Starting Incremental Load.")

        engine = create_sql_engine()

        # -----------------------------------
        # Read Existing SQL Data
        # -----------------------------------

        try:

            existing_df = pd.read_sql(

                f"SELECT Date, Stock_Name FROM {TABLE_NAME}",

                engine

            )

        except:

            existing_df = pd.DataFrame(
                columns=["Date", "Stock_Name"]
            )

        # -----------------------------------
        # Find New Records
        # -----------------------------------

        if len(existing_df) > 0:

            # Standardize Date formats for robust matching
            df_temp = df.copy()
            df_temp["Date"] = pd.to_datetime(df_temp["Date"])

            existing_temp = existing_df.copy()
            existing_temp["Date"] = pd.to_datetime(existing_temp["Date"])

            # Vectorized search using MultiIndex hashing
            existing_index = pd.MultiIndex.from_frame(
                existing_temp[["Date", "Stock_Name"]]
            )
            df_index = pd.MultiIndex.from_frame(
                df_temp[["Date", "Stock_Name"]]
            )

            new_df = df[~df_index.isin(existing_index)].copy()

        else:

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

        logger.exception(error)

        raise


def export_summary(summary_table):

    summary_table.to_csv(

        SUMMARY_PATH

    )

    logger.info(

        "Summary CSV Exported."

    )