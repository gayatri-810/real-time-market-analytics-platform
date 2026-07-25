"""
Logger Module
-------------
Creates a project-wide logger.
"""

import logging
import os
from logging.handlers import RotatingFileHandler

from config import LOG_FILE

# Create logs directory automatically
os.makedirs("logs", exist_ok=True)

# Configure logger with a rotating file handler
logger = logging.getLogger("MarketAnalysis")
logger.setLevel(logging.INFO)

if not logger.handlers:
    # 5MB file size limit, keep up to 5 backups
    file_handler = RotatingFileHandler(
        LOG_FILE,
        maxBytes=5 * 1024 * 1024,
        backupCount=5
    )
    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)


def get_logger():
    """
    Returns the configured logger.
    """
    return logger