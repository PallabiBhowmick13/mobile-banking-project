# CodeSubmit Challenge: Mobile QA Architecture & Prototype

## Context

You are defining the automation strategy for a Flutter banking app. The repository contains the source code but no automation. Your goal is to prototype the architecture and prove it works with a single **Vertical Slice** of automation using **a test framework of your choice**.

---

## Task: The "Vertical Slice" (UI Automation + Flutter)

**Goal:** Prove you can architect a maintainable framework, justify your tooling choices, and modify Flutter code for testability.

### 2.1 Framework Skeleton
Set up a clean directory structure that demonstrates how you would organize a large suite for your chosen tool. Minimum expectation:

* `automation/tests/` (or similar folder for your test scripts/flows)
* `automation/config/` (environment/config constants)
* `automation/scripts/` (runner scripts; can be placeholders but should show intent)
* `automation/README.md` (Must include: **Why** you chose this specific framework for a Flutter app, and **How** to run it locally)

### 2.2 App-Side Testability
Modify the Flutter source code to add **stable semantic identifiers** to the elements required for the Smoke Flow.
* **Minimum required identifiers:**
    * PIN input (or PIN keypad container)
    * Login/Submit button
    * Accounts screen root/container
    * At least one account row OR a specific “account name” label OR a balance label

Use either:
* `Key('...')` for widgets
* `Semantics(label: '...')` where appropriate

*Document what you added (briefly) in the PR description or in your `automation/README.md`.*

### 2.3 The "Smoke" Flow
Implement the automated test script in your `automation/tests/` directory.

The flow must have at least 4 steps and include at least 2 assertions. Do not hardcode test data (e.g., PIN) directly in the test commands. Demonstrate how you manage configuration/constants securely using the best practices of your chosen framework (e.g., env variables, a config file, or runner scripts).

---

## Deliverables Checklist

Your submission must include:

- [ ] `automation/` directory (structure + test script + config + README with your tool justification)
- [ ] `lib/` changes (added Flutter Keys/Semantics for stable selectors)

## Evaluation Criteria

* **Clarity of strategy:** Tooling justification (why this framework?), prioritization, and pragmatic scope.
* **Testability approach:** Stable selectors via Flutter code changes (not relying on fragile XPaths or text matchers).
* **Automation structure:** Maintainable folder layout, readable script/flow, configuration handling.
* **Robustness of the smoke flow:** Deterministic assertions, minimal flake risk.
* **CI logic:** Sensible stages and commands, clear intent (if runner scripts are provided).

----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
# Automation Strategy — BanCorp Mobile Banking (Flutter)

## Why Appium + Python/pytest

**Choice: Appium (`UiAutomator2` driver for Android / `XCUITest` for iOS) + Python + pytest.**

This is not the "default" Flutter answer — Google's own `integration_test`
package talks to the widget tree directly and avoids a driver hop entirely.
I'm choosing Appium anyway, for reasons specific to where I'd expect this
codebase to sit inside a wider organisation, not just this one repo:

1. **Cross-stack reuse.** A bank's mobile estate is rarely 100% Flutter —
   it's common to have a native legacy app, a Flutter rewrite in progress,
   and possibly hybrid screens (WebViews) in between. Appium gives one
   framework, one Page Object pattern, and one CI pipeline that covers all
   of them, rather than maintaining a separate `integration_test` suite
   purely for the Flutter surface and something else for everything around
   it.
2. **Existing infrastructure fit.** Appium + Python/pytest is an
   industry-standard combination with mature device-farm integrations
   (BrowserStack App Automate, Sauce Labs, Firebase Test Lab), broad CI
   support, and a large hiring pool — practical concerns for a team
   inheriting this suite long after the initial author has moved on.
3. **Black-box parity with real usage.** Appium drives the compiled app
   exactly as a real user/device would (through the OS accessibility
   layer), rather than through an in-process test harness. For a banking
   app specifically, I'd rather the smoke suite exercise the same path a
   QA tester or pen-tester would.

### The honest tradeoff (and how the app-side changes address it)

Appium does **not** see Flutter's widget tree. It sees whatever Flutter
chooses to expose through the native accessibility tree (Android
`AccessibilityNodeInfo` / iOS `UIAccessibility`). A bare `Key('...')` is
invisible to Appium — `Key` only helps Flutter-native tools like
`integration_test` or `flutter_driver`.

That's why every selector added to `lib/main.dart` for this exercise uses
**`Semantics(identifier: ..., label: ...)`**, not just `Key`. I kept the
`Key` alongside it too (cheap to add, and keeps the door open if this repo
ever adds an `integration_test` suite alongside this one) — but the
`Semantics` node is the part that actually makes the element resolvable by
Appium's `accessibility id` locator strategy. This is a deliberate,
documented tradeoff of this tool choice, not an oversight.

If this had been a Flutter-only app with no native/hybrid neighbours, I'd
have recommended `integration_test` instead and said so — happy to build
that version too if useful for comparison.

## What I changed in `lib/`

In `lib/main.dart`:
- `pin_input_field` — `Semantics` + `Key` wrapping the PIN `TextField`
- `login_submit_button` — `Semantics(button: true)` + `Key` wrapping the
  Log In `ElevatedButton`
- `accounts_screen_root` — `Semantics` wrapping the Dashboard's `ListView`
  (proves successful navigation past the PIN gate)
- `account_name_{index}` / `account_balance_{index}` — `Semantics` on each
  account row's name and balance `Text` widgets, plus an indexed
  `Key('account_row_$index')` on each `Card`

All identifiers are stable, content-independent strings — none of them
depend on display text, so a copy change or currency-formatting tweak
won't break the locator.

## Directory structure

```
automation/
├── config/
│   └── config.py          # All env/config values; reads from env vars with
│                           # documented local fallbacks. No literal test
│                           # data in test files (see below).
├── pageobjects/
│   ├── login_screen.py    # Page Object for the PIN/login screen
│   └── accounts_screen.py # Page Object for the post-login dashboard
├── tests/
│   ├── conftest.py        # Appium driver session fixture (setup/teardown)
│   └── test_login_to_dashboard.py   # The main loging page
├── scripts/
│   ├── build_app.sh           # Builds the debug APK under test
│   ├── run_smoke_local.sh      # Starts Appium (if needed) + runs the suite
│   └── ci_pipeline.yml         # Placeholder CI workflow showing intended stages
└── requirements.txt
```

This mirrors how I'd scale the suite: `pageobjects/` grows one file per
screen, `tests/` groups by user journey (one file per flow, not per
screen), and `config/` is the single place test data and environment
wiring ever live — so adding a second flow never means hunting through
test bodies for hardcoded values.

## Config & secrets — how test data is managed

No PIN, expected name, or any other test data is hardcoded inside
`test_login_to_dashboard.py`. Everything is read via
`automation/config/config.py`, which:

- Reads from **environment variables first** (`TEST_PIN`,
  `EXPECTED_FIRST_ACCOUNT_NAME`, device/platform capabilities, etc.)
- Falls back to the documented dev/demo values only so the suite is
  runnable out-of-the-box on a fresh checkout — in any shared or CI
  environment, these are overridden by real secrets (GitHub Actions
  `secrets.*`, injected as env vars — see `scripts/ci_pipeline.yml`)
- Centralises Appium capabilities (`appium_capabilities()`) so
  platform/device swaps (Android ↔ iOS, emulator ↔ device farm) are a
  one-file change, not a find-and-replace across test files

## The Smoke flow

`test_login_with_valid_pin_shows_accounts_dashboard` in
`automation/tests/test_login_to_dashboard.py`:

1. Confirm the Login screen rendered; enter the PIN (from config)
2. Submit login
3. Wait for the Accounts screen root to render
4. Read back the first account's name and balance

Assertions:
- Accounts screen is displayed (implicitly proves the PIN was accepted —
  an invalid PIN leaves the user on the Login screen)
- First account name matches the expected seed value (from config)
- First account balance label is non-empty (a deliberately loose check —
  asserting an exact formatted string here would make the test flake on
  any currency-formatting tweak unrelated to the thing we're testing)

## How to run it locally

**Prerequisites:**
- Flutter SDK installed, Android emulator running (`adb devices` shows it)
- Node.js + Appium server (`npm i -g appium && appium driver install uiautomator2`)
- Python 3.12+, `pip install -r automation/requirements.txt`

**Steps:**

```bash
# 1. Build the app under test (only needed once, or after lib/ changes)
./automation/scripts/build_app.sh

# 2. (Optional) override defaults — the suite runs with documented
#    fallbacks otherwise
export TEST_PIN=1234
export EXPECTED_FIRST_ACCOUNT_NAME="Current Account"

# 3. Run the smoke suite (starts Appium for you if it isn't already running)
./automation/scripts/run_smoke_local.sh
```

To run directly via pytest once Appium is already running:

```bash
python -m pytest automation/tests/test_login_to_dashboard.py -v
```

## What I'd do next (out of scope for this 90–120 min exercise)

- Add a `LogoutAndReturnToLogin` flow and a negative-PIN test, reusing the
  same Page Objects
- Wire `scripts/ci_pipeline.yml` to a real device farm instead of the
  placeholder step
- Add `pytest-html`/Allure reporting for CI artifact visibility
- Consider an `integration_test` suite alongside this one purely for
  pre-merge Flutter-only checks (fast, no device farm needed), keeping
  Appium for the full black-box smoke pass
