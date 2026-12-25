#!/bin/bash
# Runs inside NUC CT 140 as user audit. The blog's phone, kept apart from the
# audit emulators (own AVD names, own DNS on 127.0.0.2, see server-setup.sh).
#   emu.sh create <name>          make an AVD (Pixel 7 size, Android 17 AOSP)
#   emu.sh start <name> [port]    boot headless (port 5554 default, 5556 for a 2nd phone)
#                                 CAMERA=<mp4> plays that film as the front camera (video calls)
#   emu.sh install <apk> [serial] install / update an app
#   emu.sh tidy [serial]          clean status bar (phone's time, full battery), no animations
#   emu.sh shot <file> [serial]   full-size PNG screenshot
#   emu.sh stop [serial]          shut one down (default: all)
set -uo pipefail
export ANDROID_HOME=/srv/android/sdk ANDROID_AVD_HOME=/srv/android/avd
ADB=$ANDROID_HOME/platform-tools/adb
IMG="system-images;android-37.0;default;x86_64"
mkdir -p /srv/blog-screens/runs
a() { $ADB -s "$SER" "$@"; }

case ${1:-} in
create)
  N=blog-${2:?name}
  echo no | $ANDROID_HOME/cmdline-tools/latest/bin/avdmanager create avd -n "$N" -k "$IMG" -d pixel_7 --force >/dev/null
  cfg=$ANDROID_AVD_HOME/$N.avd/config.ini
  sed -i '/^hw.ramSize=/d;/^disk.dataPartition.size=/d;/^hw.keyboard=/d' "$cfg"
  printf 'hw.ramSize=3072\ndisk.dataPartition.size=6G\nhw.keyboard=yes\n' >> "$cfg"
  echo "created $N"
  ;;
start)
  N=blog-${2:?name}; PORT=${3:-5554}; SER=emulator-$PORT
  $ADB start-server >/dev/null 2>&1
  $ADB devices | grep -q "^$SER" && { echo "$SER already running" >&2; exit 2; }
  nohup $ANDROID_HOME/emulator/emulator -avd "$N" -port "$PORT" -no-window -no-audio \
    -no-boot-anim -no-snapshot -gpu swiftshader_indirect -accel on -dns-server 127.0.0.2 \
    ${CAMERA:+-camera-front "videofile:$CAMERA"} \
    > "/srv/blog-screens/runs/$N.log" 2>&1 &
  t0=$(date +%s)
  timeout 120 $ADB -s "$SER" wait-for-device || { echo "no device" >&2; exit 3; }
  until [[ $(a shell getprop sys.boot_completed 2>/dev/null | tr -d '\r') == 1 ]]; do
    (( $(date +%s) - t0 > 900 )) && { echo "boot over 15 min" >&2; exit 3; }
    sleep 5
  done
  sleep 30
  a shell svc power stayon true
  echo "booted $N as $SER in $(( $(date +%s) - t0 )) s"
  ;;
install)
  SER=${3:-emulator-5554}
  timeout 300 $ADB -s "$SER" install -r -g "${2:?apk}" | tail -1
  # no battery-optimisation dialog over the screens we photograph
  for pkg in eu.siacs.conversations one.chatrix.app; do
    $ADB -s "$SER" shell dumpsys deviceidle whitelist +$pkg >/dev/null 2>&1 || true
  done
  ;;
tidy)
  SER=${2:-emulator-5554}
  for k in window_animation_scale transition_animation_scale animator_duration_scale; do
    a shell settings put global $k 0
  done
  a shell settings put global sysui_demo_allowed 1
  b() { a shell am broadcast -a com.android.systemui.demo -e command "$@" >/dev/null; }
  # leave demo mode first: entering it again while it is on stacks its own
  # network icons on top of the old ones (two Wi-Fi icons on Android 17), and
  # after a framework restart (phone-lang.sh) it starts with no network icons
  b exit
  sleep 1
  b enter
  # the phone's own time, so the clock fits the message times (CLOCK=1200 to fix it)
  b clock -e hhmm "${CLOCK:-$(a shell date +%H%M | tr -d '\r')}"
  b battery -e level 100 -e plugged false
  # one full Wi-Fi icon, no mobile signal (checked on Android 17 after exit/enter)
  b network -e mobile hide
  b network -e wifi show -e level 4 -e fully true
  b notifications -e visible false
  # gesture navigation, as on most phones today (AOSP default is 3 buttons)
  a shell cmd overlay enable com.android.internal.systemui.navbar.gestural >/dev/null
  echo "tidy $SER"
  ;;
shot)
  SER=${3:-emulator-5554}
  a exec-out screencap -p > "${2:?file}" && echo "$2"
  ;;
stop)
  if [[ -n ${2:-} ]]; then $ADB -s "$2" emu kill >/dev/null 2>&1
  else for s in $($ADB devices | awk '/^emulator-/{print $1}'); do $ADB -s "$s" emu kill >/dev/null 2>&1; done
  fi
  echo stopped
  ;;
*) sed -n '2,10p' "$0" >&2; exit 1 ;;
esac
