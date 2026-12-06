#!/bin/sh
# CHROME and KM_SEED_DIR are required; optional KM_HEADED=1 with a private DISPLAY.
set -eu
: "${CHROME:?pinned Chromium executable}" "${KM_SEED_DIR:?local QA seed directory}"
mode="${1:-synthetic}"
case "$mode" in native|synthetic) ;; *) echo "use native or synthetic" >&2; exit 2 ;; esac
echo '14d7caa9c52b067811108330c51e38af627be7383526a7a0cb439667346319dd  clock.html' | sha256sum -c
python hide-test.py 360 "$mode"
python hide-test.py 393 "$mode"
if [ "$mode" = synthetic ]; then python proof.py; fi
