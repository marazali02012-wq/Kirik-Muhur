#!/bin/sh
# Run locally with CHROME and KM_SEED_DIR set. Each native timeout takes at least 150 game seconds.
set -eu
python timeout-clock.py "$1" clock.html
python syntax.py clock.html
python test.py 360 abort
python test.py 393 before-ui
python loss-test.py 360 abort
python win-test.py 393 before-ui
python stock.py 393 > STOCK.json
python proof.py
