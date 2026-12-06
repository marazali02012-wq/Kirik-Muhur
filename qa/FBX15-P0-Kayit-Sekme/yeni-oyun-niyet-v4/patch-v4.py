"""Patch exact isolated V3 full HTML; no IDB schema or key changes."""
import hashlib, pathlib, sys
src,dst=map(pathlib.Path,sys.argv[1:])
b=src.read_bytes()
assert hashlib.sha256(b).hexdigest()=='a8c29e2841c61817153d36d9f53aca19b75c71771cc9b9288197554cdbe91374'
for old,new in [
 (",intent=o.get(KM328_RESET_INTENT);",",intent=o.get(KM328_RESET_INTENT),intentKey=o.getKey(KM328_RESET_INTENT);"),
 ("intent:intent.result??null","intent:intent.result,intentPresent:intentKey.result!==undefined"),
 ("else if(result.intent!==null)","else if(result.intentPresent)"),
 (",q=o.get(KM328_RESET_INTENT),v=o.get(SAVE_V32);\n  tx.onabort=fail",",q=o.getKey(KM328_RESET_INTENT),v=o.get(SAVE_V32);\n  tx.onabort=fail"),
]:
 old=old.encode(); assert b.count(old)==1,old; b=b.replace(old,new.encode(),1)
with dst.open('xb') as f:f.write(b)
