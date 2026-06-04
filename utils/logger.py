"""
utils/logger.py
───────────────
Centralised logging utility for the framework.

Interview concept: Using Python's built-in logging module instead of
print() is a professional pattern. It allows log-level filtering,
file output, and structured log formats — all critical for CI/CD.
"""

import logging
import os
from datetime import datetime


def get_logger(name: str = "AutomationFramework") -> logging.Logger:
    """
    Returns a configured logger with both console and file handlers.

    Args:
        name: Logger name (usually __name__ from the caller module).

    Returns:
        logging.Logger: Configured logger instance.
    """
    logger = logging.getLogger(name)

    # Prevent adding duplicate handlers if logger is reused
    if logger.handlers:
        return logger

    logger.setLevel(logging.DEBUG)

    # ── Console Handler ─────────────────────────────────
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_format = logging.Formatter(
        "%(asctime)s [%(levelname)-8s] %(name)s → %(message)s",
        datefmt="%H:%M:%S",
    )
    console_handler.setFormatter(console_format)

    # ── File Handler ─────────────────────────────────────
    log_dir = os.path.join(os.path.dirname(__file__), "..", "reports", "logs")
    os.makedirs(log_dir, exist_ok=True)
    log_file = os.path.join(
        log_dir, f"test_run_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    )
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_format = logging.Formatter(
        "%(asctime)s [%(levelname)-8s] %(name)s (%(filename)s:%(lineno)d) → %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    file_handler.setFormatter(file_format)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

    return logger


# ── Interview Q&A ──────────────────────────────────────────────────────────────
# Q: Why use logging over print()?
# A: logging supports log levels (DEBUG/INFO/WARNING/ERROR/CRITICAL), can write
#    to files, supports structured formats, and can be configured globally.
#    print() has none of these — it's not production-ready.
#
# Q: What log levels do you typically use in automation?
# A: DEBUG (verbose details), INFO (step confirmations), WARNING (soft failures),
#    ERROR (test failures, exceptions), CRITICAL (environment setup failures).
