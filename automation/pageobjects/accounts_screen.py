"""
Page Object for the post-login Accounts/Dashboard screen.

Locator strategy: AppiumBy.ANDROID_UIAUTOMATOR with UiSelector().resourceId(),
consistent with LoginScreen — see that file's docstring for the full
debugging trail on why this strategy was chosen over ACCESSIBILITY_ID/ID.

Reading element values: a live `adb shell uiautomator dump` on this screen
showed something specific to non-editable Text-based Semantics nodes (as
opposed to the EditText on the login screen): `text` is empty, and the
actual displayed label lives in `content-desc`, formatted as
"<identifier>\nCurrent Account" (the identifier and label joined with a
newline). `_extract_label()` below reads content-desc and strips that
identifier prefix, rather than relying on `.text`.
"""

from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from automation.config.config import Config


class AccountsScreen:
    SCREEN_ROOT = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("accounts_screen_root")',
    )

    @staticmethod
    def account_name_locator(index: int = 0):
        return (
            AppiumBy.ANDROID_UIAUTOMATOR,
            f'new UiSelector().resourceId("account_name_{index}")',
        )

    @staticmethod
    def account_balance_locator(index: int = 0):
        return (
            AppiumBy.ANDROID_UIAUTOMATOR,
            f'new UiSelector().resourceId("account_balance_{index}")',
        )

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, Config.EXPLICIT_WAIT_SECONDS)

    @staticmethod
    def _extract_label(element) -> str:
        """Reads the human-readable label off an element's content-desc.

        Flutter packs "<resource-id>\\n<label>" into content-desc for these
        Text-based Semantics nodes (confirmed via uiautomator dump — .text
        is empty on them). Falls back to .text first in case a future
        Flutter version changes this behaviour, so this keeps working
        either way without needing another round of manual dumping.
        """
        text_value = (element.text or "").strip()
        if text_value:
            return text_value

        content_desc = element.get_attribute("contentDescription") or element.get_attribute("name") or ""
        if "\n" in content_desc:
            return content_desc.split("\n", 1)[1].strip()
        return content_desc.strip()

    def is_displayed(self) -> bool:
        return self.wait.until(EC.visibility_of_element_located(self.SCREEN_ROOT)) is not None

    def get_account_name(self, index: int = 0) -> str:
        element = self.wait.until(
            EC.visibility_of_element_located(self.account_name_locator(index))
        )
        return self._extract_label(element)

    def get_account_balance(self, index: int = 0) -> str:
        element = self.wait.until(
            EC.visibility_of_element_located(self.account_balance_locator(index))
        )
        return self._extract_label(element)