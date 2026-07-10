"""
Page Object for the PIN login screen.

Locator strategy: 'accessibility id' maps to the Semantics(identifier:)
/ Semantics(label:) values added in lib/main.dart. This is deliberately
NOT text-matching (e.g. find by "Log In") or XPath/index-based, because:
  - Text matchers break the moment copy changes or is localised.
  - XPath against Flutter's render tree is notoriously brittle — Flutter
    re-flattens/re-batches the widget tree across versions, so structural
    XPath queries are one Flutter upgrade away from failing.
  - Accessibility id (backed by an explicit Semantics node) is the one
    locator Appium + Flutter both treat as a first-class, stable contract.
"""

from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from automation.config.config import Config


class LoginScreen:
    PIN_INPUT = (AppiumBy.ANDROID_UIAUTOMATOR,
    'new UiSelector().resourceId("pin_input_field")',)
    LOGIN_BUTTON = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().resourceId("login_submit_button")',)

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, Config.EXPLICIT_WAIT_SECONDS)

    def is_displayed(self) -> bool:
        return self.wait.until(EC.visibility_of_element_located(self.PIN_INPUT)) is not None

    def enter_pin(self, pin: str) -> "LoginScreen":
        pin_field = self.wait.until(EC.visibility_of_element_located(self.PIN_INPUT))
        pin_field.click()
        pin_field.clear()
        pin_field.send_keys(pin)

        actual_value = pin_field.get_attribute("text") or ""
        digit_count = sum(ch.isdigit() for ch in actual_value)
        if digit_count not in (0, len(pin)):
            raise AssertionError(
                f"PIN field shows {digit_count} digit(s) after typing "
                f"{len(pin)}-digit PIN — entry may not have registered "
                f"correctly (field value: '{actual_value}')"
            )

        return self

    def submit(self) -> "LoginScreen":
        login_button = self.wait.until(EC.element_to_be_clickable(self.LOGIN_BUTTON))
        login_button.click()
        return self
