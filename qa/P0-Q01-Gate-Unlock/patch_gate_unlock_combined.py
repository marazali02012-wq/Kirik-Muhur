"""Isolated P0 candidate for combined V30a (not merged or released).
Only clears the obsolete kmP0GateWait route after the growth gate opens.
Exact source Node test_gate_unlock.js: RED 8/9, candidate GREEN 9/9.
The 47716723410 Chromium result was for a different source; rerun native on this pair.
usage: patch_gate_unlock.py input.html output.html extract_dir
"""
import hashlib,sys
from pathlib import Path
BASE='a0e23986ffbbaef865fb95532195668046a86688256bd9509dd62578d91b3350'
OUT='29484e44f073be975f9e504a6bc5b697ae7d824cddacc73c3eb1ceb572b16117'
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
