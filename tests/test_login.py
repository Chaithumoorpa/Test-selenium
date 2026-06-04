"""
tests/test_login.py
────────────────────
Login test cases — valid login, invalid login, logout.

Demonstrates:
  - pytest marks (@pytest.mark.smoke, @pytest.mark.regression)
  - Parametrize for data-driven testing
  - Positive and negative test cases
  - Asserting flash messages
"""

import pytest

from pages.login_page import LoginPage


# ── Helper ─────────────────────────────────────────────────────────────────────

def _make_login_page(driver, config) -> LoginPage:
    """Create a LoginPage and navigate to it."""
    page = LoginPage(driver, config["base_url"])
    page.open_login_page()
    return page


# ── Test Class ─────────────────────────────────────────────────────────────────

class TestLogin:
    """
    Grouping related tests inside a class is optional but useful for:
      - Shared setup (class-scoped fixtures)
      - Logical grouping that shows up in reports
      - Running a subset: pytest tests/test_login.py::TestLogin
    """

    @pytest.mark.smoke
    def test_valid_login_shows_success_message(self, driver, config):
        """
        TC-001: Valid credentials should show a success flash message.

        Positive test case — the happy path.
        """
        page = _make_login_page(driver, config)
        creds = config["credentials"]["valid_user"]

        page.login(creds["username"], creds["password"])

        assert page.is_logged_in(), "Logout button not visible after login"
        success_msg = page.get_success_message()
        assert "You logged into a secure area!" in success_msg, (
            f"Unexpected success message: {success_msg}"
        )

    @pytest.mark.regression
    def test_invalid_password_shows_error(self, driver, config):
        """
        TC-002: Wrong password should display an error flash message.

        Negative test case — tests failure handling.
        """
        page = _make_login_page(driver, config)
        creds = config["credentials"]["invalid_user"]

        page.login(creds["username"], creds["password"])

        assert not page.is_logged_in(), "User should NOT be logged in with invalid creds"
        error_msg = page.get_error_message()
        assert "Your username is invalid!" in error_msg or "Your password is invalid!" in error_msg, (
            f"Expected an error message, got: {error_msg}"
        )

    @pytest.mark.regression
    def test_empty_username_shows_error(self, driver, config):
        """
        TC-003: Submitting with empty username should show an error.
        """
        page = _make_login_page(driver, config)
        page.login("", "anypassword")

        assert page.is_error_displayed(), "Error message should appear for empty username"

    @pytest.mark.regression
    def test_empty_password_shows_error(self, driver, config):
        """
        TC-004: Submitting with empty password should show an error.
        """
        page = _make_login_page(driver, config)
        page.login("tomsmith", "")

        assert page.is_error_displayed(), "Error message should appear for empty password"

    @pytest.mark.smoke
    def test_logout_redirects_to_login_page(self, logged_in_driver, config):
        """
        TC-005: After logout, the user should be redirected to /login.

        Uses the `logged_in_driver` fixture which handles login setup.
        This is an example of fixture composition.
        """
        page = LoginPage(logged_in_driver, config["base_url"])
        page.logout()

        current_url = page.get_current_url()
        assert "/login" in current_url, f"Expected /login URL after logout, got: {current_url}"

    # ── Data-Driven Test (parametrize) ─────────────────────────────────────

    @pytest.mark.regression
    @pytest.mark.parametrize("username,password,expected_error", [
        ("tomsmith",   "wrongpass",   "Your password is invalid!"),
        ("wronguser",  "SuperSecretPassword!", "Your username is invalid!"),
        ("",           "",            "Your username is invalid!"),
    ])
    def test_invalid_credentials_parameterized(
        self, driver, config, username, password, expected_error
    ):
        """
        TC-006: Data-driven test for multiple invalid credential combinations.

        Interview concept: @pytest.mark.parametrize runs the SAME test with
        different inputs. This is cleaner than writing separate test functions
        for each combination.

        This generates 3 separate test cases automatically.
        """
        page = _make_login_page(driver, config)
        page.login(username, password)

        assert page.is_error_displayed(), "Error should be displayed for invalid credentials"
        error_msg = page.get_error_message()
        assert expected_error in error_msg, (
            f"Expected '{expected_error}' in error message, got: '{error_msg}'"
        )


# ── Interview Q&A ──────────────────────────────────────────────────────────────
# Q: What is @pytest.mark.parametrize?
# A: A decorator that lets you run the same test with multiple input data sets.
#    Each tuple in the list becomes a separate test case in the output.
#    The parameter names in the decorator must match the function arguments.
#
# Q: How do you run only smoke tests?
# A: pytest -m smoke
#    This uses the markers defined in pytest.ini to filter test execution.
#
# Q: What is a positive vs negative test case?
# A: Positive: tests the expected/happy path (valid credentials → login success).
#    Negative: tests failure/edge cases (invalid credentials → error message).
#    Both are equally important for comprehensive test coverage.
