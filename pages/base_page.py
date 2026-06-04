"""
pages/base_page.py
──────────────────
BasePage — the parent class for all Page Object Model (POM) pages.

Interview concept: Page Object Model (POM) is a design pattern where each
web page has a corresponding Python class. The class holds:
  - Locators (element selectors)
  - Methods (actions that can be performed on the page)
Tests ONLY interact with page objects, never with Selenium directly.

Benefits:
  - Single place to update if UI changes
  - Tests are readable (they read like English sentences)
  - Reusability across multiple test files
"""

from selenium.common.exceptions import (
    NoSuchElementException,
    TimeoutException,
)
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

from utils.logger import get_logger

logger = get_logger(__name__)


class BasePage:
    """
    Base class inherited by all page objects.
    Wraps common Selenium actions with explicit waits and logging.
    """

    def __init__(self, driver: WebDriver, timeout: int = 15):
        """
        Args:
            driver: The Selenium WebDriver instance.
            timeout: Explicit wait timeout in seconds.
        """
        self.driver = driver
        self.timeout = timeout
        self.wait = WebDriverWait(driver, timeout)

    # ── Navigation ──────────────────────────────────────────────────────────

    def open(self, url: str) -> None:
        """Navigate to a URL."""
        logger.info(f"Navigating to: {url}")
        self.driver.get(url)

    def get_title(self) -> str:
        """Returns the current page title."""
        return self.driver.title

    def get_current_url(self) -> str:
        """Returns the current page URL."""
        return self.driver.current_url

    # ── Element Interactions ────────────────────────────────────────────────

    def find_element(self, locator: tuple) -> WebElement:
        """
        Wait for an element to be present in the DOM and return it.

        Args:
            locator: Tuple of (By.strategy, value), e.g. (By.ID, "username")

        Interview concept: Explicit waits (WebDriverWait) are preferred over
        implicit waits because they target specific elements and conditions,
        making tests more reliable and faster.
        """
        try:
            element = self.wait.until(
                EC.presence_of_element_located(locator)
            )
            logger.debug(f"Found element: {locator}")
            return element
        except TimeoutException:
            logger.error(f"Timeout: Element not found → {locator}")
            raise

    def find_clickable(self, locator: tuple) -> WebElement:
        """Wait until element is clickable then return it."""
        return self.wait.until(EC.element_to_be_clickable(locator))

    def click(self, locator: tuple) -> None:
        """Click an element after waiting for it to be clickable."""
        element = self.find_clickable(locator)
        logger.debug(f"Clicking element: {locator}")
        element.click()

    def type_text(self, locator: tuple, text: str) -> None:
        """Clear an input field and type text into it."""
        element = self.find_element(locator)
        element.clear()
        logger.debug(f"Typing '{text}' into: {locator}")
        element.send_keys(text)

    def get_text(self, locator: tuple) -> str:
        """Returns the visible text of an element."""
        element = self.find_element(locator)
        text = element.text
        logger.debug(f"Got text '{text}' from: {locator}")
        return text

    def is_displayed(self, locator: tuple) -> bool:
        """Returns True if element is visible, False otherwise (no exception)."""
        try:
            element = self.wait.until(EC.visibility_of_element_located(locator))
            return element.is_displayed()
        except (TimeoutException, NoSuchElementException):
            return False

    # ── Dropdown ────────────────────────────────────────────────────────────

    def select_dropdown_by_visible_text(self, locator: tuple, text: str) -> None:
        """
        Select a <select> dropdown option by its visible label.

        Interview concept: Selenium's Select class handles native HTML dropdowns.
        For custom dropdowns (built with divs/li), you click them manually.
        """
        element = self.find_element(locator)
        select = Select(element)
        logger.debug(f"Selecting '{text}' from dropdown: {locator}")
        select.select_by_visible_text(text)

    def select_dropdown_by_value(self, locator: tuple, value: str) -> None:
        """Select a dropdown option by its value attribute."""
        element = self.find_element(locator)
        Select(element).select_by_value(value)

    # ── Alerts ──────────────────────────────────────────────────────────────

    def accept_alert(self) -> str:
        """
        Wait for a JS alert, capture its text, then accept it.

        Interview concept: JS alerts are not DOM elements. Selenium has a
        separate Alert API to handle them. Always wait before interacting.
        """
        alert = self.wait.until(EC.alert_is_present())
        text = alert.text
        logger.info(f"Alert text: '{text}' — accepting")
        alert.accept()
        return text

    def dismiss_alert(self) -> str:
        """Dismiss (cancel) a JS alert and return its text."""
        alert = self.wait.until(EC.alert_is_present())
        text = alert.text
        logger.info(f"Alert text: '{text}' — dismissing")
        alert.dismiss()
        return text

    # ── Waits ────────────────────────────────────────────────────────────────

    def wait_for_text_in_element(self, locator: tuple, text: str) -> None:
        """Wait until an element contains the expected text."""
        self.wait.until(EC.text_to_be_present_in_element(locator, text))

    def wait_for_element_invisible(self, locator: tuple) -> None:
        """Wait until an element becomes invisible/removed."""
        self.wait.until(EC.invisibility_of_element_located(locator))

    # ── Frames ───────────────────────────────────────────────────────────────

    def switch_to_frame(self, frame_reference) -> None:
        """Switch WebDriver context into an iframe."""
        self.driver.switch_to.frame(frame_reference)

    def switch_to_default(self) -> None:
        """Switch WebDriver context back to the main document."""
        self.driver.switch_to.default_content()

    # ── Screenshot ───────────────────────────────────────────────────────────

    def take_screenshot(self, filename: str) -> None:
        """Save a screenshot to the reports folder."""
        import os
        screenshots_dir = os.path.join(
            os.path.dirname(__file__), "..", "reports", "screenshots"
        )
        os.makedirs(screenshots_dir, exist_ok=True)
        path = os.path.join(screenshots_dir, filename)
        self.driver.save_screenshot(path)
        logger.info(f"Screenshot saved: {path}")


# ── Interview Q&A ──────────────────────────────────────────────────────────────
# Q: What is Page Object Model (POM)?
# A: POM is a design pattern where each web page is represented as a class.
#    Locators and user actions live inside the class. Tests call page methods
#    instead of using Selenium directly. This keeps tests clean, readable,
#    and easy to maintain.
#
# Q: Difference between implicit and explicit waits?
# A: Implicit wait sets a global timeout for all element lookups — blunt and
#    can cause unexpected slowdowns. Explicit wait (WebDriverWait) waits for
#    a SPECIFIC condition on a SPECIFIC element — precise and reliable.
#    Never mix both in the same script.
#
# Q: How do you handle dynamic elements?
# A: Use explicit waits with expected_conditions like visibility_of_element_located,
#    presence_of_element_located, or element_to_be_clickable instead of fixed sleeps.
