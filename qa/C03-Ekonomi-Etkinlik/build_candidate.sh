#!/usr/bin/env bash
# C03 adayını GitHub içeriğinden yeniden üretir ve hash doğrular (C01 → C02 → C03 zinciri). Kullanım: qa/C03-Ekonomi-Etkinlik/build_candidate.sh ÇIKTI_KLASÖRÜ
set -euo pipefail
R="$(cd "$(dirname "$0")/../.." && pwd)"; O="${1:?çıktı klasörü}"; mkdir -p "$O"
bash "$R/qa/C02-Boss-Zindan/build_candidate.sh" "$O"; cd "$O"
python3 -I "$R/qa/C03-Ekonomi-Etkinlik/patch_c03.py" c02.html c03.html
echo "2308856f1ee5740738d617eeb447db63f530d4e2c17730e9a275918299275ed1  c03.html" | sha256sum -c -
python3 -I "$R/qa/C01-Ekipman-Fuzyon/mkzip.py" c03.html Kirik_Muhur_C03_V30a_Ekonomi_ADAY.zip
echo "fc323ca49f46fb0ce7b7aebc3c00b59a81ef88b4af86d7005557be6444550a6e  Kirik_Muhur_C03_V30a_Ekonomi_ADAY.zip" | sha256sum -c -
