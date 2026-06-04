"""
tests/test_form.py
──────────────────
Test cases for forms, dropdowns, and JavaScript alerts.

Demonstrates:
  - Selecting dropdown options
  - Handling JS Alert, Confirm, Prompt dialogs
  - Verifying result text after interactions
"""

import pytest

from pages.form_page import AlertPage, DropdownPage


class TestDropdown:
    """Tests for the native HTML <select> dropdown."""

    def test_select_option_1(self, driver, config):
        """TC-010: Select 'Option 1' and verify it is selected."""
        page = DropdownPage(driver, config["base_url"])
        page.open()

        page.select_option("Option 1")
        selected = page.get_selected_option_text()

        assert selected == "Option 1", f"Expected 'Option 1', got '{selected}'"

    def test_select_option_2(self, driver, config):
        """TC-011: Select 'Option 2' and verify it is selected."""
        page = DropdownPage(driver, config["base_url"])
        page.open()

        page.select_option("Option 2")
        selected = page.get_selected_option_text()

        assert selected == "Option 2", f"Expected 'Option 2', got '{selected}'"

    @pytest.mark.parametrize("option", ["Option 1", "Option 2"])
    def test_dropdown_options_parametrized(self, driver, config, option):
        """TC-012: Data-driven dropdown test covering all valid options."""
        page = DropdownPage(driver, config["base_url"])
        page.open()
        page.select_option(option)

        assert page.get_selected_option_text() == option


class TestJavaScriptAlerts:
    """
    Tests for JavaScript alert, confirm, and prompt dialogs.

    Interview concept: JS dialogs are modal overlays that block the browser.
    Selenium's Alert API handles them — you cannot interact with them via regular
    find_element calls.
    """

    def test_simple_alert_accepted(self, driver, config):
        """TC-020: Simple JS Alert should show text and be dismissible."""
        page = AlertPage(driver, config["base_url"])
        page.open()

        alert_text = page.trigger_simple_alert()

        assert "I am a JS Alert" in alert_text, (
            f"Unexpected alert text: '{alert_text}'"
        )
        result = page.get_result_text()
        assert "You successfully clicked an alert" in result

    def test_confirm_dialog_accepted(self, driver, config):
        """TC-021: Accepting a JS Confirm should show 'Ok' in the result."""
        page = AlertPage(driver, config["base_url"])
        page.open()

        page.trigger_confirm_and_accept()
        result = page.get_result_text()

        assert "Ok" in result, f"Expected 'Ok' in result, got: '{result}'"

    def test_confirm_dialog_dismissed(self, driver, config):
        """TC-022: Dismissing a JS Confirm should show 'Cancel' in the result."""
        page = AlertPage(driver, config["base_url"])
        page.open()

        page.trigger_confirm_and_dismiss()
        result = page.get_result_text()

        assert "Cancel" in result, f"Expected 'Cancel' in result, got: '{result}'"

    def test_prompt_with_text_input(self, driver, config):
        """TC-023: JS Prompt should capture typed text and display it."""
        page = AlertPage(driver, config["base_url"])
        page.open()

        typed_text = "Hello Interview!"
        page.trigger_prompt(typed_text)
        result = page.get_result_text()

        assert typed_text in result, (
            f"Expected '{typed_text}' in result, got: '{result}'"
        )


# ── Interview Q&A ──────────────────────────────────────────────────────────────
# Q: How do you handle JavaScript alerts in Selenium?
# A: Use driver.switch_to.alert to get the Alert object. You can then:
#      alert.text       → read the alert message
#      alert.accept()   → click OK
#      alert.dismiss()  → click Cancel
#      alert.send_keys() → type in a prompt dialog
#    Always use WebDriverWait(driver, 10).until(EC.alert_is_present()) first.
#
# Q: How do you handle native <select> dropdowns?
# A: Use selenium.webdriver.support.ui.Select:
#      Select(element).select_by_visible_text("Option 1")
#      Select(element).select_by_value("option1")
#      Select(element).select_by_index(1)
#    For custom dropdowns (divs), click the dropdown then click the option element.
