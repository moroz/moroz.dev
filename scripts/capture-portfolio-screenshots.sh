#!/usr/bin/env bash
# Capture matched light & dark screenshots for mobile portfolio projects and
# process them into content/projects/<slug>/screen-*.png.
#
# Usage:
#   ./scripts/capture-portfolio-screenshots.sh [all|duongondro|indutch|codeshare]
#
# Intermediate raw captures are stored in .cache/portfolio-screenshots/
# (gitignored). Requires Android SDK (ANDROID_HOME), gh CLI, and python3 + Pillow.

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CACHE="$ROOT/.cache/portfolio-screenshots"
ANDROID_HOME="${ANDROID_HOME:-$HOME/Android/Sdk}"
ADB="$ANDROID_HOME/platform-tools/adb"
EMULATOR="$ANDROID_HOME/emulator/emulator"
AVD_NAME="${AVD_NAME:-duongondro_phone}"

if python3 -c "import PIL" 2>/dev/null; then
  PYTHON="python3"
elif /usr/bin/python3 -c "import PIL" 2>/dev/null; then
  PYTHON="/usr/bin/python3"
else
  echo "Error: Pillow (PIL) is required for python3" >&2
  exit 1
fi

STARTED_EMULATOR_PID=""

cleanup() {
  if [[ -n "$STARTED_EMULATOR_PID" ]]; then
    "$ADB" emu kill >/dev/null 2>&1 || true
    kill "$STARTED_EMULATOR_PID" >/dev/null 2>&1 || true
  fi
}
trap cleanup EXIT

ensure_emulator() {
  if ! "$ADB" devices | awk 'NR>1 && $2=="device"' | grep -q .; then
    echo "Starting headless Android emulator ($AVD_NAME)..."
    "$EMULATOR" -avd "$AVD_NAME" -no-window -no-audio -no-boot-anim -gpu swiftshader_indirect \
      >"$CACHE/emulator.log" 2>&1 &
    STARTED_EMULATOR_PID=$!
    "$ADB" wait-for-device
    for _ in $(seq 1 60); do
      if [[ "$("$ADB" shell getprop sys.boot_completed | tr -d '\r')" == "1" ]]; then
        break
      fi
      sleep 1
    done
  fi

  "$ADB" root >/dev/null
  sleep 1
  "$ADB" wait-for-device

  # Clean demo status bar (09:41, full signal & battery, no notifications)
  "$ADB" shell settings put global sysui_demo_allowed 1
  "$ADB" shell am broadcast -a com.android.systemui.demo -e command enter >/dev/null
  "$ADB" shell am broadcast -a com.android.systemui.demo -e command clock -e hhmm 0941 >/dev/null
  "$ADB" shell am broadcast -a com.android.systemui.demo -e command battery -e level 100 -e plugged false >/dev/null
  "$ADB" shell am broadcast -a com.android.systemui.demo -e command network -e wifi show -e level 4 -e mobile show -e datatype none >/dev/null
  "$ADB" shell am broadcast -a com.android.systemui.demo -e command notifications -e visible false >/dev/null
}

capture_indutch() {
  echo "==> Capturing InDutch Desktop PWA & fetching matched Android Roborazzi screenshots..."
  local out="$CACHE/indutch"
  mkdir -p "$out"
  node "$ROOT/scripts/capture-indutch-pwa.mjs"
  for f in Stats_week_light.png Stats_week_dark.png; do
    gh api -H "Accept: application/vnd.github.raw" \
      "repos/HolyShitDutch/holy-shit-android/contents/app/src/test/screenshots/$f" \
      > "$out/$f"
  done
  "$PYTHON" "$ROOT/scripts/process-portfolio-screenshots.py" indutch
}

capture_duongondro() {
  echo "==> Capturing matched Duongöndro screenshots..."
  local out="$CACHE/duongondro"
  mkdir -p "$out"
  ensure_emulator

  # Pin clock to the demo streak date (2026-11-28)
  "$ADB" shell settings put global auto_time 0
  "$ADB" shell date 112809412026.00 >/dev/null

  "$ADB" shell am force-stop app.duongondro
  "$ADB" shell monkey -p app.duongondro -c android.intent.category.LAUNCHER 1 >/dev/null 2>&1
  sleep 2

  "$ADB" shell cmd uimode night no >/dev/null
  sleep 1.2
  "$ADB" exec-out screencap -p > "$out/today_light.png"

  "$ADB" shell cmd uimode night yes >/dev/null
  sleep 1.2
  "$ADB" exec-out screencap -p > "$out/today_dark.png"

  # Open Refuge and the Enlightened Attitude
  "$ADB" shell input tap 400 800
  sleep 1.5
  "$ADB" exec-out screencap -p > "$out/refuge_dark.png"

  "$ADB" shell cmd uimode night no >/dev/null
  sleep 1.2
  "$ADB" exec-out screencap -p > "$out/refuge_light.png"

  "$PYTHON" "$ROOT/scripts/process-portfolio-screenshots.py" duongondro
}

capture_codeshare() {
  echo "==> Capturing matched Code Share screenshots..."
  local out="$CACHE/codeshare"
  mkdir -p "$out"
  ensure_emulator

  if ! "$ADB" shell pm list packages dev.moroz.codeshare.debug | grep -q dev.moroz.codeshare.debug; then
    local repo_dir="$CACHE/codeshare-android"
    if [[ ! -d "$repo_dir/.git" ]]; then
      gh repo clone CodeShareApp/codeshare-android "$repo_dir" -- --depth 1
    fi
    (cd "$repo_dir" && ANDROID_HOME="$ANDROID_HOME" ./gradlew --console=plain :app:installDebug)
  fi

  # Ensure local mode and DB exist
  "$ADB" shell monkey -p dev.moroz.codeshare.debug -c android.intent.category.LAUNCHER 1 >/dev/null 2>&1
  sleep 2
  "$ADB" shell input tap 540 1830 || true
  sleep 1.5
  "$ADB" shell am force-stop dev.moroz.codeshare.debug
  sleep 0.5

  local db_remote="/data/data/dev.moroz.codeshare.debug/databases/codeshare.db"
  local owner
  owner="$("$ADB" shell stat -c '%u:%g' "$db_remote" | tr -d '\r')"

  rm -f "$out/codeshare.db" "$out/codeshare.db-wal" "$out/codeshare.db-shm"
  "$ADB" pull "$db_remote" "$out/codeshare.db" >/dev/null
  "$ADB" pull "${db_remote}-wal" "$out/codeshare.db-wal" >/dev/null 2>&1 || true
  "$ADB" pull "${db_remote}-shm" "$out/codeshare.db-shm" >/dev/null 2>&1 || true

  "$PYTHON" "$ROOT/scripts/seed-codeshare-demo.py" "$out/codeshare.db"

  "$ADB" shell rm -f "${db_remote}-wal" "${db_remote}-shm"
  "$ADB" push "$out/codeshare.db" "$db_remote" >/dev/null
  "$ADB" shell chown "$owner" "$db_remote"
  "$ADB" shell chmod 600 "$db_remote"

  # Revoke mock California GPS so store headers stay clean
  "$ADB" shell pm revoke dev.moroz.codeshare.debug android.permission.ACCESS_FINE_LOCATION 2>/dev/null || true
  "$ADB" shell pm revoke dev.moroz.codeshare.debug android.permission.ACCESS_COARSE_LOCATION 2>/dev/null || true

  "$ADB" shell cmd uimode night no >/dev/null
  "$ADB" shell monkey -p dev.moroz.codeshare.debug -c android.intent.category.LAUNCHER 1 >/dev/null 2>&1
  sleep 2
  "$ADB" exec-out screencap -p > "$out/home_light.png"

  "$ADB" shell uiautomator dump /sdcard/ui.xml >/dev/null
  local voucher_y
  voucher_y="$("$ADB" shell cat /sdcard/ui.xml | tr '>' '\n' | grep 'text="€0.55"' | sed -n 's/.*bounds="\[[0-9]*,\([0-9]*\)\].*/\1/p' | head -n 1)"

  "$ADB" shell cmd uimode night yes >/dev/null
  sleep 1.2
  "$ADB" exec-out screencap -p > "$out/home_dark.png"

  "$ADB" shell input tap 300 "${voucher_y:-1280}"
  sleep 1.5
  "$ADB" exec-out screencap -p > "$out/detail_dark.png"

  "$ADB" shell cmd uimode night no >/dev/null
  sleep 1.2
  "$ADB" exec-out screencap -p > "$out/detail_light.png"

  "$PYTHON" "$ROOT/scripts/process-portfolio-screenshots.py" codeshare
}

mkdir -p "$CACHE"
target="${1:-all}"
case "$target" in
  all)
    capture_indutch
    capture_duongondro
    capture_codeshare
    ;;
  indutch) capture_indutch ;;
  duongondro) capture_duongondro ;;
  codeshare) capture_codeshare ;;
  *)
    echo "Usage: $0 [all|duongondro|indutch|codeshare]" >&2
    exit 1
    ;;
esac
