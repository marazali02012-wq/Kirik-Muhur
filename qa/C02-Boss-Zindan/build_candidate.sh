#!/usr/bin/env bash
# C02 adayını GitHub içeriğinden yeniden üretir ve hash doğrular (C01 zinciri + C02). Kullanım: qa/C02-Boss-Zindan/build_candidate.sh ÇIKTI_KLASÖRÜ
set -euo pipefail
R="$(cd "$(dirname "$0")/../.." && pwd)"; O="${1:?çıktı klasörü}"; mkdir -p "$O"
bash "$R/qa/C01-Ekipman-Fuzyon/build_candidate.sh" "$O"; cd "$O"
python3 -I "$R/qa/C02-Boss-Zindan/patch_c02.py" c01.html c02.html
echo "f8842e6ec294da63a627dc8f101dc59aa4b054a67c9875e10b9be8b991e32478  c02.html" | sha256sum -c -
python3 -I "$R/qa/C01-Ekipman-Fuzyon/mkzip.py" c02.html Kirik_Muhur_C02_V30a_Boss_ADAY.zip
echo "962efc377fab83816cc8b9df2ebd55b9d21c591a12ebfc7ef2f5c5caaf16f3ff  Kirik_Muhur_C02_V30a_Boss_ADAY.zip" | sha256sum -c -
