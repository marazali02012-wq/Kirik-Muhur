#!/usr/bin/env bash
# C01 adayını GitHub içeriğinden yeniden üretir ve hash doğrular. Kullanım: qa/C01-Ekipman-Fuzyon/build_candidate.sh ÇIKTI_KLASÖRÜ
set -euo pipefail
R="$(cd "$(dirname "$0")/../.." && pwd)"; O="${1:?çıktı klasörü}"; mkdir -p "$O"; cd "$O"
cat "$R"/releases/P0-V30a-Yoldas-Gelisim/Kirik_Muhur_P0_V30a_TEST.zip.part00 "$R"/releases/P0-V30a-Yoldas-Gelisim/Kirik_Muhur_P0_V30a_TEST.zip.part01 > v30a.zip
echo "eabc32594f27ea62fc496649d474568c8905393546678d0da6b2d9606d682466  v30a.zip" | sha256sum -c -
unzip -o -q v30a.zip index.html && mv index.html v30a.html
echo "7815ef66317328ad2419f8733a9d024656a0596effb5a584c7cda938e36f7b7d  v30a.html" | sha256sum -c -
python3 -I "$R/qa/P0-Q01-Gate-Safe-Wait/patch_gate_wait.py" v30a.html v30a_gate.html
echo "8ba4e037da39661e3825766bc316cd5da0dfdd4630b78a201605ef85ec9f07e9  v30a_gate.html" | sha256sum -c -
python3 -I "$R/qa/C01-Ekipman-Fuzyon/patch_c01.py" v30a_gate.html c01.html
echo "e36b9f3af495296b0df1d14a8a521987f262340a20a33473f295e34be7da9d56  c01.html" | sha256sum -c -
python3 -I "$R/qa/C01-Ekipman-Fuzyon/mkzip.py" c01.html Kirik_Muhur_C01_V30a_Fuzyon_ADAY.zip
echo "25f7d9cedcf338ded7071c22ce5c6cc1e216b239174b9318fbcd9ebccf878f9f  Kirik_Muhur_C01_V30a_Fuzyon_ADAY.zip" | sha256sum -c -
