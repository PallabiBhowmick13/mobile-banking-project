#!/usr/bin/env bash
# Runs the smoke suite locally against a running Android emulator.
#
# Usage:
#   export TEST_PIN=1234              # or rely on the documented dev fallback
#   ./automation/scripts/run_smoke_local.sh
#
# Assumes:
#   - An Android emulator/device is already running and visible to `adb devices`
#   - automation/scripts/build_app.sh has been run at least once
#   - Appium server is installed (npm i -g appium) with the uiautomator2 driver
#     (appium driver install uiautomator2)
set -euo pipefail

cd "$(dirname "$0")/../.."  # repo root

# Start Appium in the background if it isn't already running on the
# configured port, and make sure it's stopped on exit.
APPIUM_PID=""
if ! curl -sf "${APPIUM_SERVER_URL:-http://127.0.0.1:4723}/status" > /dev/null 2>&1; then
  echo "==> Starting Appium server"
  appium > automation/appium.log 2>&1 &
  APPIUM_PID=$!
  sleep 3
fi

cleanup() {
  if [[ -n "$APPIUM_PID" ]]; then
    echo "==> Stopping Appium server (pid $APPIUM_PID)"
    kill "$APPIUM_PID" 2>/dev/null || true
  fi
}
trap cleanup EXIT

echo "==> Running smoke suite"
python -m pytest automation/tests/test_login_to_dashboard.py -v
