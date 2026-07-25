"""
Extract Module
--------------
Downloads stock market data from Yahoo Finance.
"""

import pandas as pd
import yfinance as yf

from config import (
    STOCKS,
    PERIOD,
    RAW_DATA_PATH
)

from logger import get_logger

logger = get_logger()


def extract_data() -> pd.DataFrame:
    """
    Downloads historical stock data.

    Returns
    -------
    pandas.DataFrame
        Combined stock market data.
    """

    logger.info("Starting data extraction.")

    all_data = []

    for stock in STOCKS:
        try:
            logger.info(f"Downloading {stock}")
            data = yf.Ticker(stock).history(
                period=PERIOD
            )
            if data.empty:
                logger.warning(f"No data returned for ticker {stock}")
                continue
            data["Stock_Name"] = stock
            all_data.append(data)
        except Exception as ticker_error:
            logger.warning(f"Failed to download {stock}: {ticker_error}")

    if not all_data:
        raise ValueError("Extraction failed for all stocks. No data retrieved.")

    try:
        market_data = pd.concat(
            all_data,
            ignore_index=False
        )

        market_data = market_data.reset_index()

        market_data.to_csv(
            RAW_DATA_PATH,
            index=False
        )

        logger.info(
            "Raw data saved successfully."
        )

        logger.info(
            "Data extraction completed."
        )

        return market_data

    except Exception as error:

        logger.exception(
            f"Extraction compilation failed: {error}"
        )

        raise