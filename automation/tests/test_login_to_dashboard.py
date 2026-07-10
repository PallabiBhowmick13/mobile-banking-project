"""
Smoke flow: PIN login -> Accounts dashboard renders expected data.

This is the single "Vertical Slice" required by the challenge: it proves
the end-to-end path (app side Semantics + Appium automation side) works,
not just that individual widgets exist.

Steps (>= 4 required):
  1. Launch app, land on Login screen, enter PIN
  2. Submit login
  3. Wait for Accounts screen to render
  4. Read back the first account's name and balance

Assertions (>= 2 required):
  - Accounts screen root is displayed (proves navigation succeeded post-login;
    this is itself an implicit assertion that the PIN was accepted, since an
    invalid PIN keeps the user on the Login screen)
  - First account name matches the expected seed data
  - First account balance is present and non-empty (loose-coupled check —
    deliberately not pinned to an exact formatted string so a currency
    formatting tweak doesn't cause unrelated test flake)

No literal test data (PIN, expected name) appears in this file — all of it
is sourced from automation/config/config.py, which itself reads from
environment variables with documented local fallbacks.
"""

from automation.config.config import Config
from automation.pageobjects.login_screen import LoginScreen
from automation.pageobjects.accounts_screen import AccountsScreen


def test_login_with_valid_pin_shows_accounts_dashboard(driver):
    login_screen = LoginScreen(driver)
    accounts_screen = AccountsScreen(driver)

    # Step 1: Confirm we land on the Login screen and enter the PIN
    assert login_screen.is_displayed(), "Login screen did not render on app launch"
    login_screen.enter_pin(Config.VALID_PIN)

    # Step 2: Submit
    login_screen.submit()

    # Step 3: Accounts screen should now be visible
    # Assertion 1 — proves successful navigation past the PIN gate
    assert accounts_screen.is_displayed(), (
        "Accounts screen did not render after login — PIN may have been "
        "rejected, or navigation failed"
    )

    # Step 4: Read back the first account row and validate its contents
    actual_name = accounts_screen.get_account_name(index=0)
    actual_balance = accounts_screen.get_account_balance(index=0)

    # Assertion 2 — exact match against expected seed data (sourced from config,
    # not hardcoded here)
    assert actual_name == Config.EXPECTED_FIRST_ACCOUNT_NAME, (
        f"Expected first account name '{Config.EXPECTED_FIRST_ACCOUNT_NAME}', "
        f"got '{actual_name}'"
    )

    # Assertion 3 (bonus) — balance label is populated, deterministic existence
    # check without over-coupling to exact currency formatting
    assert actual_balance.strip() != "", "Account balance label was empty"
