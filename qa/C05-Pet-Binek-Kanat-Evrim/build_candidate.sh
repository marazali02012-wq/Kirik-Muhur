#!/usr/bin/env bash
# C05 adayını GitHub içeriğinden yeniden üretir ve hash doğrular (C01 → C02 → C03 → C04 → C05 zinciri). Kullanım: qa/C05-Pet-Binek-Kanat-Evrim/build_candidate.sh ÇIKTI_KLASÖRÜ
set -euo pipefail
R="$(cd "$(dirname "$0")/../.." && pwd)"; O="${1:?çıktı klasörü}"; mkdir -p "$O"
bash "$R/qa/C04-XP-Farm-Iksir-Zindan/build_candidate.sh" "$O"; cd "$O"
python3 -I "$R/qa/C05-Pet-Binek-Kanat-Evrim/patch_c05.py" c04.html c05.html
echo "fec62af4b594f497897399ab843e0b28b109b0b63262a0a3fde094b879e7fc19  c05.html" | sha256sum -c -
python3 -I "$R/qa/C01-Ekipman-Fuzyon/mkzip.py" c05.html Kirik_Muhur_C05_V30a_Yoldas_ADAY.zip
echo "6b84aad1822b3077fc2f4ee78ff53a3f5e1de9d53da972623b5ee2740abfc5c3  Kirik_Muhur_C05_V30a_Yoldas_ADAY.zip" | sha256sum -c -
