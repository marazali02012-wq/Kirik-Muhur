"""Isolated follow-up: cancel only obsolete safe-wait route on growth unlock.
Requires exact already-patched V30a; not auto-published.
usage: patch_gate_unlock.py input.html output.html extract_dir
"""
import hashlib,sys
from pathlib import Path
BASE='8ba4e037da39661e3825766bc316cd5da0dfdd4630b78a201605ef85ec9f07e9'
OUT='c2946e9f3fc26411677a3daf6da48916c73bf48e800285115a19cf61d5c607e2'
src,dst,folder=map(Path,sys.argv[1:4])
b=src.read_bytes()
assert hashlib.sha256(b).hexdigest()==BASE
start=b.index(b'function km3125Auto(){')
end=b.index(b'\nlet km08LastTickUI=',start)
old=b[start:end]
anchor=b' if(state.mapRoute){state.autoPath=false;state.autoBattle=false;return;}'
assert old.count(anchor)==1
new=old.replace(anchor,b" if(state.mapRoute?.id==='kmP0GateWait'&&km3130Gate()?.kind!=='growth')stopMissionMovement();\n"+anchor)
candidate=b[:start]+new+b[end:]
assert hashlib.sha256(candidate).hexdigest()==OUT
folder.mkdir(parents=True,exist_ok=True)
(folder/'before.js').write_bytes(old)
(folder/'after.js').write_bytes(new)
dst.write_bytes(candidate)
print(OUT)
