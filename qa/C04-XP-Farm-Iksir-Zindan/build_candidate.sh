#!/usr/bin/env bash
# C04 adayını GitHub içeriğinden yeniden üretir ve hash doğrular (C01 → C02 → C03 → C04 zinciri). Kullanım: qa/C04-XP-Farm-Iksir-Zindan/build_candidate.sh ÇIKTI_KLASÖRÜ
set -euo pipefail
R="$(cd "$(dirname "$0")/../.." && pwd)"; O="${1:?çıktı klasörü}"; mkdir -p "$O"
bash "$R/qa/C03-Ekonomi-Etkinlik/build_candidate.sh" "$O"; cd "$O"
python3 -I "$R/qa/C04-XP-Farm-Iksir-Zindan/patch_c04.py" c03.html c04.html
echo "532e129d94e1ef7dc1303b38cfde4ec1afe2ce8602210871b22df17341ab87ea  c04.html" | sha256sum -c -
python3 -I "$R/qa/C01-Ekipman-Fuzyon/mkzip.py" c04.html Kirik_Muhur_C04_V30a_XP_ADAY.zip
echo "47199405e27969b115e7dc250f8a17e1f44c6d9fa21d81f1d5ee8df2b19653a0  Kirik_Muhur_C04_V30a_XP_ADAY.zip" | sha256sum -c -
