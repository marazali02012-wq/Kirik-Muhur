#!/bin/bash
# P0 satır 27 regresyonu (görev/kayıt). usage: run_all.sh <html> <out>
# Eski FBX15 Q02/Q03 testleri run_legacy.py ile değiştirilmeden (393×852) çalışır; göç testi 4 genişlikte.
H=$(readlink -f $1); O=$(readlink -f $2); Q=$(cd $(dirname $0)/.. && pwd); SEED=$Q/G01-Etkinlik-Takvimi/seed.json; mkdir -p $O; rc=0
export CHROME=${CHROME:-/opt/pw-browsers/chromium-1243/chrome-linux64/chrome}
for f in FBX15-P0-Q02-Kayit-Reddi/q02_atomic_side.py FBX15-P0-Q02-Dolu-Canta-Odul-Postasi/q02_full_bag_mail.py FBX15-P0-Q03-Arena-Zindan-Goreve-Donus/q03_resume_from_pve.py; do
  n=$(basename $f .py); rm -rf $O/$n; KM_TMP=$O timeout 900 python3 $Q/P0-Gorev-Kayit-Regresyon/run_legacy.py $Q/$f $H $SEED $O/$n > $O/$n.log 2>&1; r=$?; [ $r = 0 ] || rc=1; echo "$n exit=$r"
done
n=q03_touch_suspend; rm -rf $O/$n; KM_TMP=$O timeout 600 python3 $Q/P0-Gorev-Kayit-Regresyon/run_legacy.py $Q/FBX15-P0-Q03-Dokunmatik-Gorevi-Durdur/$n.py $H $SEED $O/$n --seed-arg > $O/$n.log 2>&1; r=$?; [ $r = 0 ] || rc=1; echo "$n exit=$r"
for w in 320 360 393 412; do timeout 600 python3 $Q/P0-Gorev-Kayit-Regresyon/test_migration.py $H $SEED $w $O/goc > $O/goc-$w.log 2>&1; echo "goc $w: $(tail -n 1 $O/goc-$w.log)"; grep -q "SONUC \([0-9]*\) / \1$" $O/goc-$w.log || rc=1; done
for w in 320 360 393 412; do timeout 600 python3 $Q/P0-Gorev-Kayit-Regresyon/test_t01_kayit_dogrulama.py $H $SEED $w $O/t01 > $O/t01-$w.log 2>&1; echo "t01 $w: $(tail -n 1 $O/t01-$w.log)"; grep -q "SONUC \([0-9]*\) / \1$" $O/t01-$w.log || rc=1; done
for w in 320 360 393 412; do timeout 600 python3 $Q/P0-Q01-Dogal-Zincir/olum_penceresi.py $H $SEED $w $O/olum > $O/olum-$w.log 2>&1; echo "olum $w: $(tail -n 1 $O/olum-$w.log)"; grep -q "SONUC \([0-9]*\) / \1$" $O/olum-$w.log || rc=1; done
rm -rf $O/kmprof-*; echo "EXIT $rc"; exit $rc
