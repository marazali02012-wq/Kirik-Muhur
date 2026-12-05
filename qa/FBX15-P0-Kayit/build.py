"""Apply the startup fix to the verified FBX15 Kolos/Tilki HTML."""
import hashlib
import sys
from pathlib import Path

source, target = map(Path, sys.argv[1:])
html = source.read_bytes()
if hashlib.sha256(html).hexdigest() != "7073f7687b3aff5886556f9d0f07d5099a44b3922952e76fd1475f3d5258413a":
    raise ValueError("Unexpected base HTML")
# Keep the ownership check available on older Android WebViews.
html = html.replace(b'Object.hasOwn(', b'kmHasOwn(')
marker = b"'use strict';\nconst ASSETS="
assert html.count(marker) == 1
html = html.replace(marker, b"'use strict';\nfunction kmHasOwn(object, key) {\n  return Object.prototype.hasOwnProperty.call(object, key);\n}\nconst ASSETS=")
# Restore reads helpers and state from scripts located later in this HTML.
start = b'(async()=>{if(KM220_PREVIEW)'
end = b'save()}}km3114Home()})();'
assert html.count(start) == html.count(end) == 1
html = html.replace(start, b"document.addEventListener('DOMContentLoaded',async()=>{if(KM220_PREVIEW)")
html = html.replace(end, b'save()}}km3114Home()},{once:true});')
target.write_bytes(html)
