"""Build the respawn and quest resume test candidate."""

import argparse
import hashlib
from pathlib import Path

BASE_SHA256 = "d339edae48d0b78b6859dc2bd75dbff0c175d61031c37306b33cf0cf84bfdd25"
DEATH_OLD = """if(p.hp<=0){state.autoBattle=false;state.autoPath=false;state.mapRoute=null;moveTarget=null;path=[];state.targetId=null;attackHeld=false;save();state.mode='dead';openModal('dead');if(!km388Run)notify('Yenildin')}"""
DEATH_NEW = """if(p.hp<=0){
 if(km388Run){
  stopMissionMovement();
  attackHeld=false;
  save();
 }else{
  km3156Suspend(false);
 }
 state.mode='dead';
 openModal('dead');
 if(!km388Run)notify('Yenildin');
 return;
}"""
EDITS = (
    (DEATH_OLD, DEATH_NEW),
    (
        "function km3156Suspend(){\n",
        "function km3156Suspend(announce=true){\n",
    ),
    (
        "  notify('Manuel kontrol • görev duraklatıldı');\n",
        "  if(announce)notify('Manuel kontrol • görev duraklatıldı');\n",
    ),
    (
        "enemyTick(dt);\nif(km388Run&&km388Run.status!=='active')return;",
        "enemyTick(dt);\nif(state.mode!=='game'||(km388Run&&km388Run.status!=='active'))return;",
    ),
    (
        "<title>Kırık Mühür FBX15-P0-Savaş-Duraklatma — TEST</title>",
        "<title>Kırık Mühür FBX15-P0-Dirilme-Rotası — TEST</title>",
    ),
)


def build(source: Path, destination: Path) -> None:
    data = source.read_bytes()
    if hashlib.sha256(data).hexdigest() != BASE_SHA256:
        raise SystemExit("Kaynak HTML SHA-256 eşleşmedi.")
    for old, new in EDITS:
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
