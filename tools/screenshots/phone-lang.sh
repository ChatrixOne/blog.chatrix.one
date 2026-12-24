#!/bin/bash
# Runs inside NUC CT 140 as user audit. phone-lang.sh en|bg: the blog phone's
# system language (status bar, Android dialogs) and the Sofia time zone, so
# message times match the clock. Restarts Android's framework when the
# language changes (~1 min). Needs adb root (AOSP emulator image).
set -euo pipefail
A="/srv/android/sdk/platform-tools/adb -s ${SER:-emulator-5554}"
case $1 in en) L=en-US ;; bg) L=bg-BG ;; *) exit 1 ;; esac
$A root >/dev/null; sleep 2
if [[ $($A shell getprop persist.sys.locale | tr -d '\r') != "$L" ]]; then
  $A shell setprop persist.sys.locale $L
  $A shell stop; sleep 2; $A shell start
  sleep 10
  until [[ $($A shell getprop sys.boot_completed | tr -d '\r') == 1 ]]; do sleep 3; done
  sleep 25
fi
$A shell settings put system time_12_24 24  # 24-hour clock, as message times
$A shell cmd alarm set-timezone Europe/Sofia >/dev/null  # the time_zone_detector way did not stick on a new AVD
# its "Your time zone changed" note would leave a clock icon in every picture
sleep 3; $A shell "cmd notification snooze --for 86400000 '0|android|1001|TimeZoneDetector|1000'" >/dev/null || true
echo "locale $($A shell getprop persist.sys.locale | tr -d '\r'), tz $($A shell getprop persist.sys.timezone | tr -d '\r'), time $($A shell date +%H:%M | tr -d '\r')"
