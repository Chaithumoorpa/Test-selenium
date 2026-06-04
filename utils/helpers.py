"""
utils/helpers.py
────────────────
Reusable utility functions that can be used across the entire framework.

Interview concept: Utility functions prevent code duplication (DRY principle).
They also make tests cleaner and more readable.
"""

import csv
import json
import os
import time
from typing import Any

import yaml

from utils.logger import get_logger

logger = get_logger(__name__)


# ── Config Loader ──────────────────────────────────────────────────────────────

def load_config(config_path: str = None) -> dict:
    """
    Loads the YAML config file and returns it as a Python dictionary.

    Args:
        config_path: Optional path override. Defaults to config/config.yaml.

    Returns:
        dict: Parsed configuration values.
    """
    if config_path is None:
        # Resolve relative to this file's location
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        config_path = os.path.join(base, "config", "config.yaml")

    logger.debug(f"Loading config from: {config_path}")
    with open(config_path, "r") as f:
        return yaml.safe_load(f)


# ── Data Loaders ───────────────────────────────────────────────────────────────

def load_json(filepath: str) -> Any:
    """
    Loads and parses a JSON file.

    Args:
        filepath: Absolute or relative path to the JSON file.

    Returns:
        Parsed Python object (dict or list).

    Interview concept: JSON parsing using the built-in `json` module.
    """
    logger.debug(f"Loading JSON data from: {filepath}")
    with open(filepath, "r") as f:
        return json.load(f)


def load_csv(filepath: str) -> list[dict]:
    """
    Reads a CSV file and returns rows as a list of dicts.

    Args:
        filepath: Path to the CSV file.

    Returns:
        List of dicts, one per row (header row becomes keys).

    Interview concept: Data-driven testing — parameterizing test input
    from CSV files so tests run for multiple input combinations.
    """
    logger.debug(f"Loading CSV data from: {filepath}")
    rows = []
    with open(filepath, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(dict(row))
    return rows


# ── Decorators ─────────────────────────────────────────────────────────────────

def retry(times: int = 3, delay: float = 1.0, exceptions=(Exception,)):
    """
    Decorator factory that retries a function on failure.

    Args:
        times: Maximum number of retry attempts.
        delay: Seconds to wait between retries.
        exceptions: Tuple of exception types to catch.

    Interview concept: Python decorators — a function that wraps another
    function to add behaviour without modifying the original function.
    The `@retry(times=3)` syntax calls the factory which returns the
    actual decorator function.
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            last_exception = None
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    logger.warning(
                        f"Attempt {attempt}/{times} failed for '{func.__name__}': {e}"
                    )
                    if attempt < times:
                        time.sleep(delay)
            logger.error(f"All {times} attempts failed for '{func.__name__}'")
            raise last_exception
        wrapper.__name__ = func.__name__
        return wrapper
    return decorator


def log_step(func):
    """
    Simple decorator that logs when a page method is entered and exited.

    Interview concept: Using decorators for cross-cutting concerns like logging
    keeps the business logic clean and separates concerns.
    """
    def wrapper(*args, **kwargs):
        logger.info(f"▶ Executing step: {func.__name__}")
        result = func(*args, **kwargs)
        logger.info(f"✔ Completed step: {func.__name__}")
        return result
    wrapper.__name__ = func.__name__
    return wrapper


# ── Interview Q&A ──────────────────────────────────────────────────────────────
# Q: What is a decorator in Python?
# A: A decorator is a higher-order function that takes a function as input,
#    wraps it with additional behaviour, and returns it. Common uses: logging,
#    retry logic, timing, authentication checks.
#
# Q: How does @retry work under the hood?
# A: retry() is a decorator factory. Calling @retry(times=3) first calls retry()
#    which returns a `decorator` function. That decorator receives the actual
#    test function and wraps it in `wrapper` which adds the retry loop.
#
# Q: What is DRY principle?
# A: Don't Repeat Yourself. Extract repetitive logic into reusable functions/
#    classes so changes only need to happen in one place.
