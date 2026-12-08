"""Keep visible NPC dialogue out of the existing two-column event rail."""
import hashlib, sys
from pathlib import Path
a,b=map(Path,sys.argv[1:])
data=a.read_bytes()
assert hashlib.sha256(data).hexdigest()=='5c3e74f83f4eb9a062254fc4c30bd6399d2790b2bc09fb24972d3d9b018f2c80', 'Unexpected input candidate'
anchor=b'</head>'
assert data.count(anchor)==1
style=b'''<style id="km-p0-dialogue-rail">
/* Two 44px buttons, 4px gap, 5px right margin and 8px clearance. */
#app:has(#km3106Rail:not([hidden])) #km3118Dialogue {
  right:105px;
  white-space:normal;
  overflow-wrap:anywhere;
}
</style>
'''
out=data.replace(anchor,style+anchor,1)
assert out.replace(style,b'',1)==data
b.write_bytes(out)
print(hashlib.sha256(out).hexdigest())
