"""
Shared pytest fixtures for the automation suite.

Keeping driver setup/teardown here (rather than inside each test) means
every test file gets a fresh, isolated app session and that session is
always quit even if a test fails — avoiding orphaned emulator processes
in CI.
"""

import pytest
from appium import webdriver

from automation.config.config import Config


@pytest.fixture()
def driver():
    options_capabilities = Config.appium_capabilities()
    appium_driver = webdriver.Remote(
        command_executor=Config.APPIUM_SERVER_URL,
        options=_build_options(options_capabilities),
    )
    yield appium_driver
    appium_driver.quit()


def _build_options(capabilities: dict):
    """Builds platform-appropriate Appium Options from a plain capabilities dict."""
    if capabilities["platformName"] == "Android":
        from appium.options.android import UiAutomator2Options

        options = UiAutomator2Options()
    else:
        from appium.options.ios import XCUITestOptions

        options = XCUITestOptions()

    options.load_capabilities(capabilities)
    return options
