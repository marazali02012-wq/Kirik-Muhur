#!/usr/bin/env bash
# C05b adayını GitHub içeriğinden yeniden üretir ve hash doğrular (C01 → C02 → C03 → C04 → C05 → C05b zinciri). Kullanım: qa/C05b-Yoldas-Ekipman-Aktif/build_candidate.sh ÇIKTI_KLASÖRÜ
set -euo pipefail
R="$(cd "$(dirname "$0")/../.." && pwd)"; O="${1:?çıktı klasörü}"; mkdir -p "$O"
bash "$R/qa/C05-Pet-Binek-Kanat-Evrim/build_candidate.sh" "$O"; cd "$O"
python3 -I "$R/qa/C05b-Yoldas-Ekipman-Aktif/patch_c05b.py" c05.html c05b.html
echo "b92c66bc97b91ee07e3b928e7b72215fa34eeeea8321ca9ef68da7009d4432cd  c05b.html" | sha256sum -c -
python3 -I "$R/qa/C01-Ekipman-Fuzyon/mkzip.py" c05b.html Kirik_Muhur_C05b_V30a_YoldasEkipman_ADAY.zip
echo "ed324c8ccf8ceb0220568ecc728514fd0c7416cb96bcc53fd4f9671f13849be8  Kirik_Muhur_C05b_V30a_YoldasEkipman_ADAY.zip" | sha256sum -c -
