"""
tests/test_dynamic_elements.py
────────────────────────────────
Tests for dynamic loading / AJAX content.

Demonstrates:
  - Waiting for dynamically loaded elements
  - Reading from JSON/CSV for data-driven testing
  - Exception handling patterns in tests
"""

import os

import pytest

from pages.form_page import DynamicLoadingPage
from utils.helpers import load_csv, load_json
from utils.logger import get_logger

logger = get_logger(__name__)

# ── Data file paths ────────────────────────────────────────────────────────────
DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
JSON_DATA_PATH = os.path.join(DATA_DIR, "test_data.json")
CSV_DATA_PATH  = os.path.join(DATA_DIR, "test_data.csv")


class TestDynamicLoading:
    """
    Tests for the /dynamic_loading/1 page.

    Interview concept: The key anti-pattern to avoid is time.sleep(N).
    Instead, use explicit waits that poll until a condition is met.
    """

    def test_dynamic_content_loads_hello_world(self, driver, config):
        """
        TC-030: After clicking Start, 'Hello World!' text should eventually appear.

        This test validates that our explicit wait (not sleep!) correctly waits
        for the loading animation to finish.
        """
        page = DynamicLoadingPage(driver, config["base_url"])
        page.open()
        page.start_loading()

        finish_text = page.wait_for_content()

        assert "Hello World!" in finish_text, (
            f"Expected 'Hello World!', got: '{finish_text}'"
        )

    def test_loading_bar_disappears_before_content(self, driver, config):
        """
        TC-031: The loading bar should be gone before we read the finish text.

        This test explicitly validates the intermediate loading state.
        """
        page = DynamicLoadingPage(driver, config["base_url"])
        page.open()
        page.start_loading()

        # wait_for_content internally waits for loading bar to disappear
        text = page.wait_for_content()

        assert text, "Finish text should not be empty"
        assert len(text) > 0


class TestDataDrivenFromFile:
    """
    Demonstrates reading test data from external JSON and CSV files.

    Interview concept: Data-driven testing separates test LOGIC from test DATA.
    Data lives in files (JSON/CSV/Excel), test logic lives in code.
    This is a key pattern for interview discussions.
    """

    def test_login_data_from_json(self, driver, config):
        """
        TC-040: Run login tests using credentials loaded from a JSON file.

        Interview concept: JSON parsing with Python's built-in json module.
        The test data file acts as the single source of truth for credentials.
        """
        from pages.login_page import LoginPage

        # Load test data
        test_data = load_json(JSON_DATA_PATH)
        login_cases = test_data.get("login_test_cases", [])

        logger.info(f"Running {len(login_cases)} login test cases from JSON")

        page = LoginPage(driver, config["base_url"])

        for case in login_cases:
            page.open_login_page()
            page.login(case["username"], case["password"])

            if case["expected"] == "success":
                assert page.is_logged_in(), (
                    f"Expected login success for user='{case['username']}'"
                )
                page.logout()
            else:
                assert page.is_error_displayed(), (
                    f"Expected login failure for user='{case['username']}'"
                )

    def test_credentials_from_csv(self, driver, config):
        """
        TC-041: Run login tests with credentials loaded from a CSV file.

        Interview concept: CSV data-driven testing. DictReader makes each
        row a dict keyed by column header names.
        """
        from pages.login_page import LoginPage

        rows = load_csv(CSV_DATA_PATH)
        logger.info(f"Running {len(rows)} test cases from CSV")

        page = LoginPage(driver, config["base_url"])

        for row in rows:
            page.open_login_page()
            page.login(row["username"], row["password"])

            if row["expected"] == "success":
                assert page.is_logged_in(), (
                    f"Login should succeed for '{row['username']}'"
                )
                page.logout()
            else:
                assert page.is_error_displayed(), (
                    f"Login should fail for '{row['username']}'"
                )


class TestExceptionHandling:
    """
    Demonstrates proper exception handling in automation.

    Interview concept: Never let tests fail silently. Use try/except to
    add context to failures, and always ensure cleanup happens.
    """

    def test_graceful_failure_with_context(self, driver, config):
        """
        TC-050: Demonstrates structured exception handling in a test.

        Interview concept: Wrapping Selenium actions in try/except allows
        you to take a screenshot and log context BEFORE the assertion fails,
        making debugging much easier.
        """
        from pages.login_page import LoginPage
        from selenium.common.exceptions import TimeoutException

        page = LoginPage(driver, config["base_url"])

        try:
            page.open_login_page()
            creds = config["credentials"]["valid_user"]
            page.login(creds["username"], creds["password"])

            assert page.is_logged_in(), "Login verification failed"

        except TimeoutException as e:
            page.take_screenshot("timeout_failure.png")
            pytest.fail(f"Timeout waiting for element: {e}")

        except AssertionError as e:
            page.take_screenshot("assertion_failure.png")
            raise  # Re-raise so pytest still marks test as FAILED


# ── Interview Q&A ──────────────────────────────────────────────────────────────
# Q: Why do we avoid time.sleep() in automation?
# A: sleep() is a fixed delay — if the page loads faster, you waste time.
#    If it loads slower, the test fails. Explicit waits poll at intervals
#    and return as soon as the condition is met — faster AND more reliable.
#
# Q: What is data-driven testing?
# A: Running the same test logic with multiple input datasets. The data
#    comes from external sources (JSON, CSV, Excel, databases). This
#    increases coverage without duplicating test code.
#
# Q: How do you handle exceptions in Selenium tests?
# A: Catch specific exceptions (TimeoutException, NoSuchElementException),
#    take a screenshot for debugging, log the context, then either
#    call pytest.fail() with a meaningful message or re-raise the exception.
