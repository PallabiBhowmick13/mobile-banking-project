#!/usr/bin/env bash
# Builds the debug APK that automation/config/config.py points to by default.
# Run this once before your first local test run, and again after any
# lib/ changes.
set -euo pipefail

cd "$(dirname "$0")/../.."  # repo root

echo "==> flutter pub get"
flutter pub get

echo "==> flutter build apk --debug"
flutter build apk --debug

echo "==> Done. APK at build/app/outputs/flutter-apk/app-debug.apk"
