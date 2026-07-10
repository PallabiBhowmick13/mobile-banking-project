"""
Central configuration for the Appium smoke suite.

Best-practice notes (see automation/README.md "Config & secrets" section):
- No test data (PINs, account numbers, URLs) is ever hardcoded inside a
  test method. Everything flows through this module.
- Secrets (e.g. TEST_PIN) are read from environment variables first, with a
  fallback only for local/dev convenience. In CI, the env var is injected
  via a secrets store (GitHub Actions secrets / Jenkins credentials, etc.),
  never committed to source control.
- Platform/device values are also overridable via env vars so the same
  test file runs unmodified on a local emulator, a real device, or a
  cloud device farm (BrowserStack/Sauce Labs/Firebase Test Lab).
"""

import os


def _env(key: str, default: str | None = None) -> str:
    value = os.getenv(key, default)
    if value is None:
        raise RuntimeError(
            f"Required environment variable '{key}' is not set. "
            f"See automation/README.md for setup instructions."
        )
    return value


class Config:
    # --- Test data (never hardcoded in test bodies) ---
    # Local fallback is the documented seed PIN baked into DataService
    # in lib/main.dart purely so the suite is runnable out-of-the-box;
    # in any shared/CI environment this is overridden by a real secret.
    VALID_PIN: str = _env("TEST_PIN", default="1234")
    INVALID_PIN: str = _env("TEST_INVALID_PIN", default="0000")

    # Expected data — kept here (not in the test) so that if the mock
    # DataService in lib/main.dart changes, only this file needs updating.
    EXPECTED_FIRST_ACCOUNT_NAME: str = _env(
        "EXPECTED_FIRST_ACCOUNT_NAME", default="Current Account"
    )

    # --- Appium / device config ---
    APPIUM_SERVER_URL: str = _env("APPIUM_SERVER_URL", default="http://127.0.0.1:4723")
    PLATFORM_NAME: str = _env("PLATFORM_NAME", default="Android")
    DEVICE_NAME: str = _env("DEVICE_NAME", default="emulator-5554")
    AUTOMATION_NAME: str = _env(
        "AUTOMATION_NAME",
        default="UiAutomator2" if PLATFORM_NAME == "Android" else "XCUITest",
    )

    # Path to the built debug app under test. Built fresh in CI; for local
    # runs, see automation/scripts/build_app.sh
    # APP_PATH: str = _env(
    #     "APP_PATH",
    #     default="../build/app/outputs/flutter-apk/app-debug.apk",
    # )

    _PROJECT_ROOT = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..")
)

    APP_PATH: str = _env(
        "APP_PATH",
        default=os.path.join(
            _PROJECT_ROOT, "build", "app", "outputs", "flutter-apk", "app-debug.apk"
         ),
    )

    # --- Timeouts ---
    EXPLICIT_WAIT_SECONDS: int = int(_env("EXPLICIT_WAIT_SECONDS", default="10"))

    @classmethod
    def appium_capabilities(cls) -> dict:
        """Returns the W3C-style capabilities dict for the Appium session."""
        return {
            "platformName": cls.PLATFORM_NAME,
            "appium:deviceName": cls.DEVICE_NAME,
            "appium:automationName": cls.AUTOMATION_NAME,
            "appium:app": cls.APP_PATH,
            "appium:autoGrantPermissions": True,
            "appium:newCommandTimeout": 120,
            # Flutter apps render most widgets outside the native a11y tree
            # unless Semantics nodes are explicit (see lib/main.dart changes).
            # UiAutomator2/XCUITest still locate them fine via accessibility id
            # once Semantics(identifier:) / Semantics(label:) is set.
        }
