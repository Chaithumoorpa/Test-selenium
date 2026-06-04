"""
pages/form_page.py
──────────────────
FormPage — Page Object for https://the-internet.herokuapp.com/dropdown
and https://the-internet.herokuapp.com/javascript_alerts

Demonstrates: dropdowns, JavaScript alerts, dynamic content.
"""

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver

from pages.base_page import BasePage
from utils.helpers import log_step
from utils.logger import get_logger

logger = get_logger(__name__)


class DropdownPage(BasePage):
    """Page Object for the /dropdown page."""

    URL_PATH = "/dropdown"

    # Locators
    DROPDOWN = (By.ID, "dropdown")

    def __init__(self, driver: WebDriver, base_url: str, timeout: int = 15):
        super().__init__(driver, timeout)
        self.base_url = base_url

    @log_step
    def open(self, url: str = None) -> "DropdownPage":
        super().open(url or self.base_url + self.URL_PATH)
        return self

    @log_step
    def select_option(self, option_text: str) -> "DropdownPage":
        """Select a dropdown option by its visible text."""
        self.select_dropdown_by_visible_text(self.DROPDOWN, option_text)
        return self

    def get_selected_option_text(self) -> str:
        """Returns the currently selected option text."""
        from selenium.webdriver.support.ui import Select
        element = self.find_element(self.DROPDOWN)
        return Select(element).first_selected_option.text


class AlertPage(BasePage):
    """
    Page Object for /javascript_alerts.

    Demonstrates three types of JavaScript dialogs:
    - Alert (only OK button)
    - Confirm (OK + Cancel)
    - Prompt (text input + OK/Cancel)
    """

    URL_PATH = "/javascript_alerts"

    # Locators
    BTN_ALERT   = (By.XPATH, "//button[text()='Click for JS Alert']")
    BTN_CONFIRM = (By.XPATH, "//button[text()='Click for JS Confirm']")
    BTN_PROMPT  = (By.XPATH, "//button[text()='Click for JS Prompt']")
    RESULT_TEXT = (By.ID, "result")

    def __init__(self, driver: WebDriver, base_url: str, timeout: int = 15):
        super().__init__(driver, timeout)
        self.base_url = base_url

    @log_step
    def open(self, url: str = None) -> "AlertPage":
        super().open(url or self.base_url + self.URL_PATH)
        return self

    @log_step
    def trigger_simple_alert(self) -> str:
        """Click the JS Alert button and accept the alert. Returns alert text."""
        self.click(self.BTN_ALERT)
        return self.accept_alert()

    @log_step
    def trigger_confirm_and_accept(self) -> str:
        """Trigger JS Confirm dialog and click OK."""
        self.click(self.BTN_CONFIRM)
        return self.accept_alert()

    @log_step
    def trigger_confirm_and_dismiss(self) -> str:
        """Trigger JS Confirm dialog and click Cancel."""
        self.click(self.BTN_CONFIRM)
        return self.dismiss_alert()

    @log_step
    def trigger_prompt(self, input_text: str) -> str:
        """
        Trigger JS Prompt dialog, enter text, and accept.

        Interview concept: For prompt dialogs, after switching to alert context,
        use alert.send_keys() to enter text before accepting.
        """
        from selenium.webdriver.support import expected_conditions as EC
        self.click(self.BTN_PROMPT)
        alert = self.wait.until(EC.alert_is_present())
        alert.send_keys(input_text)
        alert.accept()
        return input_text

    def get_result_text(self) -> str:
        """Returns the result message displayed after alert interaction."""
        return self.get_text(self.RESULT_TEXT)


class DynamicLoadingPage(BasePage):
    """
    Page Object for /dynamic_loading/1 — element hidden, rendered after click.

    Interview concept: Dynamic elements require explicit waits. Using
    time.sleep() is an anti-pattern — it makes tests brittle and slow.
    Use WebDriverWait + expected_conditions instead.
    """

    URL_PATH = "/dynamic_loading/1"

    # Locators
    START_BUTTON = (By.XPATH, "//div[@id='start']//button")
    LOADING_BAR  = (By.ID, "loading")
    FINISH_TEXT  = (By.XPATH, "//div[@id='finish']/h4")

    def __init__(self, driver: WebDriver, base_url: str, timeout: int = 30):
        super().__init__(driver, timeout)
        self.base_url = base_url

    @log_step
    def open(self, url: str = None) -> "DynamicLoadingPage":
        super().open(url or self.base_url + self.URL_PATH)
        return self

    @log_step
    def start_loading(self) -> "DynamicLoadingPage":
        """Click the Start button to trigger dynamic loading."""
        self.click(self.START_BUTTON)
        return self

    def wait_for_content(self) -> str:
        """
        Wait for the loading bar to disappear, then return the finish text.

        Interview concept: wait_for_element_invisible() polls until the loading
        indicator disappears — reliable for AJAX-heavy pages.
        """
        logger.info("Waiting for loading bar to disappear...")
        self.wait_for_element_invisible(self.LOADING_BAR)
        text = self.get_text(self.FINISH_TEXT)
        logger.info(f"Dynamic content loaded: '{text}'")
        return text
