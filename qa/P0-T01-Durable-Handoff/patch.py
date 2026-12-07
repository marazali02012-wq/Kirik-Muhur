from pathlib import Path
import hashlib,sys
raw=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(raw).hexdigest()=='90c60c9a81a1e03c82a3d0aef974a7211294c07a731c1cda192c5208ddca07c2'
s=raw.decode('utf-8')
a='    const localSaved = !!snapshot && km3180Local;\n'; b='        if (!localSaved && !mirrored) {'
assert s.count(a)==1 and s.count(b)==1
s=s.replace(a,'',1).replace(b,'        // Do not transfer authority until the native durable transaction completes.\n        if (!mirrored) {',1)
out=s.encode('utf-8');assert hashlib.sha256(out).hexdigest()=='e515ed4ec49a79cd4c9e987c530a736bd5ce62dc2e10a8ac086b89d392e903e5';Path(sys.argv[2]).write_bytes(out);print(hashlib.sha256(out).hexdigest())
