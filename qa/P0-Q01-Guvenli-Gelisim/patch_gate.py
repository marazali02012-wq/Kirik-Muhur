#!/usr/bin/env python3
"""P0 Q01 candidate patch. Refuses non-V29d input, never overwrites source."""
import argparse, hashlib, json, pathlib, sys, zlib
p=argparse.ArgumentParser()
p.add_argument("source",type=pathlib.Path)
p.add_argument("output",type=pathlib.Path)
a=p.parse_args()
spec=json.loads(pathlib.Path(__file__).with_name("gate_patch.json").read_text(encoding="utf-8"))
src=a.source.read_bytes()
sha=hashlib.sha256(src).hexdigest()
if sha!=spec["base_sha256"] or f"{zlib.crc32(src):08x}"!=spec["base_crc32"]:
    sys.exit("Base hash/CRC mismatch; do not patch another version")
if a.source.resolve()==a.output.resolve() or a.output.exists():
    sys.exit("Refusing overwrite")
for change in spec["changes"]:
    old,new=change["old"].encode(),change["new"].encode()
    if src.count(old)!=1:
        sys.exit("Source anchor missing or duplicated")
    src=src.replace(old,new,1)
a.output.write_bytes(src)
print("Candidate SHA256:",hashlib.sha256(src).hexdigest())
print("Candidate CRC32:",f"{zlib.crc32(src):08x}")
print("Candidate only; full Chromium, ZIP and Android tests required")
