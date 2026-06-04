"""
tests/conftest.py
──────────────────
Pytest fixtures shared across ALL test files in this folder.

Interview concept: conftest.py is pytest's special file for shared fixtures.
Fixtures in conftest.py are automatically available to every test in the
same directory (and subdirectories) without needing explicit imports.

Key pytest fixture concepts:
  - scope="function"  → fresh fixture per test (default)
  - scope="class"     → shared across tests in a class
  - scope="module"    → shared across all tests in a file
  - scope="session"   → shared across the ENTIRE test run (e.g., one browser)
  - yield fixtures    → setup before yield, teardown after yield
"""

import os

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions

from utils.helpers import load_config
from utils.logger import get_logger

logger = get_logger("conftest")

# Load config once at module level
CONFIG = load_config()


# ── Driver Factory ─────────────────────────────────────────────────────────────

def _create_driver(browser: str, headless: bool):
    """
    Factory function that creates and returns a WebDriver instance.

    Interview concept: Selenium 4.6+ includes its own 'selenium-manager' which
    automatically downloads and caches the correct driver binary for your
    installed browser version. No external webdriver-manager library needed.
    Just pass Options to webdriver.Chrome() or webdriver.Firefox() directly.
    """
    browser = browser.lower()
    logger.info(f"Creating {browser} driver (headless={headless})")

    if browser == "chrome":
        options = ChromeOptions()
        if headless:
            options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--window-size=1920,1080")
        # Suppress driver logs in console
        options.add_experimental_option("excludeSwitches", ["enable-logging"])
        # Selenium 4.6+ auto-manages ChromeDriver — no Service/path needed
        return webdriver.Chrome(options=options)

    elif browser == "firefox":
        options = FirefoxOptions()
        if headless:
            options.add_argument("--headless")
        # Selenium 4.6+ auto-manages GeckoDriver — no Service/path needed
        return webdriver.Firefox(options=options)

    else:
        raise ValueError(f"Unsupported browser: '{browser}'. Use 'chrome' or 'firefox'.")


# ── Fixtures ───────────────────────────────────────────────────────────────────

@pytest.fixture(scope="session")
def config():
    """
    Session-scoped fixture: config loaded once and shared across all tests.

    Interview concept: Session scope is ideal for read-only data like config,
    base URLs, or credentials that never change during a test run.
    """
    logger.info("Loading test configuration (session scope)")
    return CONFIG


@pytest.fixture(scope="function")
def driver(config, request):
    """
    Function-scoped fixture: creates a fresh browser per test.

    Uses pytest's `request` object to allow per-test browser override:
        @pytest.mark.parametrize("driver", ["firefox"], indirect=True)

    yield pattern:
        - Code BEFORE yield → setup (open browser)
        - Code AFTER yield  → teardown (close browser)
        This guarantees cleanup even if the test throws an exception.
    """
    # Allow CLI override: pytest --browser=firefox
    browser = request.config.getoption("--browser", default=None) or config["browser"]
    headless = config.get("headless", False)

    web_driver = _create_driver(browser, headless)
    web_driver.implicitly_wait(config.get("implicit_wait", 10))
    web_driver.maximize_window()

    logger.info(f"Browser started: {browser.upper()}")
    yield web_driver                         # ← test runs here

    # ── Teardown ────────────────────────────────────────────────────────────
    logger.info("Closing browser...")
    web_driver.quit()


@pytest.fixture(scope="function")
def logged_in_driver(driver, config):
    """
    Composite fixture: provides a driver that is ALREADY logged in.

    Interview concept: Composing fixtures (using one fixture inside another)
    avoids repeating login logic in every test that needs an authenticated state.
    """
    from pages.login_page import LoginPage

    creds = config["credentials"]["valid_user"]
    login_page = LoginPage(driver, config["base_url"])
    login_page.open_login_page()
    login_page.login(creds["username"], creds["password"])
    assert login_page.is_logged_in(), "Setup failed: could not log in"
    logger.info("Logged-in driver ready")
    yield driver                              # ← test gets authenticated driver


# ── CLI Option Registration ────────────────────────────────────────────────────

def pytest_addoption(parser):
    """
    Register custom CLI options.
    Usage: pytest --browser=firefox
    """
    parser.addoption(
        "--browser",
        action="store",
        default=None,
        help="Browser to use: chrome (default) | firefox",
    )


# ── Hooks ──────────────────────────────────────────────────────────────────────

@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """
    Hook that captures a screenshot on test FAILURE automatically.

    Interview concept: pytest hooks allow you to inject behaviour into the
    test lifecycle (setup, call, teardown). This one captures screenshots on
    failure without modifying any test code.
    """
    outcome = yield
    report = outcome.get_result()

    if report.when == "call" and report.failed:
        # Retrieve the driver from the test's fixtures
        driver = item.funcargs.get("driver") or item.funcargs.get("logged_in_driver")
        if driver:
            screenshot_dir = os.path.join(
                os.path.dirname(__file__), "..", "reports", "screenshots"
            )
            os.makedirs(screenshot_dir, exist_ok=True)
            test_name = item.name.replace(" ", "_").replace("/", "_")
            path = os.path.join(screenshot_dir, f"FAIL_{test_name}.png")
            driver.save_screenshot(path)
            logger.warning(f"Screenshot saved on failure: {path}")


# ── Interview Q&A ──────────────────────────────────────────────────────────────
# Q: What is conftest.py?
# A: A special pytest file where you define fixtures and hooks that are
#    automatically shared across all tests in the same directory without imports.
#
# Q: What is a fixture in pytest?
# A: A fixture is a function decorated with @pytest.fixture that provides
#    setup/teardown logic and returns a value to tests. Tests declare what
#    fixtures they need as function parameters.
#
# Q: What is the difference between yield fixture and return fixture?
# A: yield fixtures support teardown. Code before yield = setup, code after
#    yield = teardown. Even if the test fails, teardown still runs.
#    return fixtures cannot run teardown code.
#
# Q: How do you run tests in parallel?
# A: Install pytest-xdist and run: pytest -n 4  (4 parallel workers).
#    Fixtures with scope="session" can cause issues in parallel — prefer
#    function scope or use pytest-xdist's dist modes.
