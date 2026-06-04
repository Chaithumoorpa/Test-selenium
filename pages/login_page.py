"""
pages/login_page.py
────────────────────
LoginPage — Page Object for https://the-internet.herokuapp.com/login
"""

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver

from pages.base_page import BasePage
from utils.helpers import log_step
from utils.logger import get_logger

logger = get_logger(__name__)


class LoginPage(BasePage):
    """
    Page Object representing the Login page.

    Locators are defined as class-level tuples (not hardcoded in methods).
    This is the standard POM pattern — if the UI changes, you update ONE place.
    """

    # ── Locators ────────────────────────────────────────────────────────────
    URL_PATH = "/login"

    USERNAME_INPUT = (By.ID, "username")
    PASSWORD_INPUT = (By.ID, "password")
    LOGIN_BUTTON   = (By.CSS_SELECTOR, "button[type='submit']")
    SUCCESS_MSG    = (By.CSS_SELECTOR, ".flash.success")
    ERROR_MSG      = (By.CSS_SELECTOR, ".flash.error")
    LOGOUT_BUTTON  = (By.CSS_SELECTOR, "a[href='/logout']")

    def __init__(self, driver: WebDriver, base_url: str, timeout: int = 15):
        super().__init__(driver, timeout)
        self.base_url = base_url

    # ── Page Actions ────────────────────────────────────────────────────────

    @log_step
    def open_login_page(self) -> "LoginPage":
        """Navigate to the login page. Returns self for method chaining."""
        self.open(self.base_url + self.URL_PATH)
        return self

    @log_step
    def enter_username(self, username: str) -> "LoginPage":
        self.type_text(self.USERNAME_INPUT, username)
        return self

    @log_step
    def enter_password(self, password: str) -> "LoginPage":
        self.type_text(self.PASSWORD_INPUT, password)
        return self

    @log_step
    def click_login(self) -> "LoginPage":
        self.click(self.LOGIN_BUTTON)
        return self

    def login(self, username: str, password: str) -> "LoginPage":
        """
        High-level method: complete login flow in one call.

        Interview concept: Provide both granular methods (enter_username,
        click_login) AND composite methods (login) to support both
        detailed step-by-step tests and quick setup in fixture code.
        """
        logger.info(f"Logging in with username='{username}'")
        return (
            self.enter_username(username)
                .enter_password(password)
                .click_login()
        )

    # ── Assertions (state checks) ────────────────────────────────────────────

    def get_success_message(self) -> str:
        """Returns the flash success message text."""
        return self.get_text(self.SUCCESS_MSG)

    def get_error_message(self) -> str:
        """Returns the flash error message text."""
        return self.get_text(self.ERROR_MSG)

    def is_logged_in(self) -> bool:
        """Returns True if the logout button is visible (user is logged in)."""
        return self.is_displayed(self.LOGOUT_BUTTON)

    def is_error_displayed(self) -> bool:
        """Returns True if the error flash message is visible."""
        return self.is_displayed(self.ERROR_MSG)

    @log_step
    def logout(self) -> None:
        """Click the logout button."""
        self.click(self.LOGOUT_BUTTON)
        logger.info("User logged out")
