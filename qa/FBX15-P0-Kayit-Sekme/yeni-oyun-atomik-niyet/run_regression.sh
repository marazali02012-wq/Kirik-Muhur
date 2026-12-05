#!/bin/sh
# Run in a folder holding index.html, seed.json and this directory's *.py files. Needs CHROME.
# Each test writes evidence/<w>-<case> under its own subfolder so results never overwrite each other.
h=$(pwd)
t(){ mkdir -p "$h/$1"; cd "$h/$1"; ln -sf "$h/index.html" "$h/seed.json" "$h/prior.py" .; python3 "$h/$2" $3 $4 >log-$3-$4.txt 2>&1; echo "$1 $3 $4 exit=$?"; cd "$h"; }
for w in 360 393; do
 for c in success abort; do t sekme_kapanisi test_tab_close.py $w $c; done
 t cift_yerel_ret prior.py $w dual
 for c in success marker remove idb; do t sifirlama reg_sifirlama.py $w $c; done
 for c in success abort; do t sekme_devri reg_sekme_devri.py $w $c; done
done
