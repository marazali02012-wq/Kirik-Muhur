#!/usr/bin/env bash
set -euo pipefail
: "${KM_SEED_DIR:?}" "${CHROME:?}"
python test-clock.py 360 pause
python test-clock.py 393 boundary-close
python test-clock.py 360 refuse
python regression-stock.py 393
