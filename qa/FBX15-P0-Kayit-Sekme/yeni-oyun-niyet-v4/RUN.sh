#!/usr/bin/env bash
# Working dir must contain V2 and V3 verified full HTML files.
set -euo pipefail
: "${CHROME:?Set Chromium binary}"
test -f v2.html && test -f v3.html
test -f prior.py || cp ../yeni-oyun-sekme-kapanisi-v3/prior.py .
test -f seed.json || cp ../yeni-oyun-sekme-kapanisi-v3/seed.json .
test -f close.py || cp ../yeni-oyun-sekme-kapanisi-v3/close.py .
cp v3.html index.html
python patch-v4.py v3.html v4.html
for w in 360 393; do
 for c in null undefined corrupt version clean-downgrade pending-downgrade; do
  python boundary.py "$w" "$c"
  TEST_V4=1 python boundary.py "$w" "$c"
 done
done
python visual.py
# V3 legacy regressions: copy scripts from the sibling ../yeni-oyun-sekme-kapanisi-v3/ and:
# replace expected HTML SHA in prior.py and reg1.py with the V4 SHA; run the same cases on V4 as index.html.
