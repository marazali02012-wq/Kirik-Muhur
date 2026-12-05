"""Build the combat pause test candidate from the verified FBX15-P0-Sekme HTML."""

import argparse
import hashlib
from pathlib import Path

BASE_SHA256 = "42e32c9d4c6df006869456e53961c6d932020ba595928d535d77f05afc5b6f76"

SUSPEND_OLD = """function km3156Suspend(){if(km388Run)return;const first=!state.manual156;state.manual156=true;stopMissionMovement();state.introRouting=false;state.km3130Train=false;attackHeld=false;km337Chan=0;state.moving=false;if(first)notify('Manuel kontrol • görev duraklatıldı');syncUI();save();}"""

SUSPEND_NEW = """function km3156CancelPendingCombat(){
 const pendingSkills=[kmSpinCast,kmJumpCast,kmNovaCast].filter(cast=>cast&&!cast.hit);
 if(kmNormalCast||kmMageCast||pendingSkills.length)state.player.attackAnim=0;
 kmNormalCast=null;
 kmMageCancel();
 for(const cast of pendingSkills)cast.fx.t=0;
 if(kmSpinCast&&!kmSpinCast.hit)kmSpinCast=null;
 if(kmJumpCast&&!kmJumpCast.hit)kmJumpCast=null;
 if(kmNovaCast&&!kmNovaCast.hit)kmNovaCast=null;
}
function km3156Suspend(){
 if(km388Run)return;
 const first=!state.manual156;
 state.manual156=true;
 stopMissionMovement();
 state.introRouting=false;
 state.km3130Train=false;
 attackHeld=false;
 km337Chan=0;
 state.moving=false;
 if(first){
  km3156CancelPendingCombat();
  notify('Manuel kontrol • görev duraklatıldı');
 }
 syncUI();
 save();
}"""


def build(source: Path, destination: Path) -> None:
    data = source.read_bytes()
    if hashlib.sha256(data).hexdigest() != BASE_SHA256:
        raise SystemExit("Kaynak HTML SHA-256 eşleşmedi.")
    edits = (
        (SUSPEND_OLD, SUSPEND_NEW),
        (
            "if(state.pet&&state.petOpen){const nearest=state.enemies",
            "if(!km3156Manual()&&state.pet&&state.petOpen){const nearest=state.enemies",
        ),
        (
            "<title>Kırık Mühür 3.231-P0.8-FBX10 — Birleşik TEST</title>",
            "<title>Kırık Mühür FBX15-P0-Savaş-Duraklatma — TEST</title>",
        ),
    )
    for old, new in edits:
        anchor = old.encode()
        if data.count(anchor) != 1:
            raise SystemExit("Yama konumu benzersiz değil.")
        data = data.replace(anchor, new.encode(), 1)
    with destination.open("xb") as candidate:
        candidate.write(data)
    print(f"{hashlib.sha256(data).hexdigest()}  {destination}")


if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("source", type=Path)
    args.add_argument("destination", type=Path)
    options = args.parse_args()
    build(options.source, options.destination)
