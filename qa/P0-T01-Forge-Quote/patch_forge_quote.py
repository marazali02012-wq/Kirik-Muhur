"""Show the exact demirci single purchase quote; do not change any cost."""
from pathlib import Path
import hashlib,sys
src,dst=map(Path,sys.argv[1:]);b=src.read_bytes()
assert hashlib.sha256(b).hexdigest()=='a735682bb6d73cb1a6d98734fa62bd1f6eec4b8e78a287e329782638feb8fbe9'
s=b.decode()
edits=[
 ("max=l>=cap,c=km335Cost(k),eligible=", "max=l>=cap,one=km218ForgePlan(id,1),eligible="),
 ("!eligible?'Kilitli':max?'—':c.gold+' altın'", "!eligible?'Kilitli':max?'—':one?one.gold+' altın':'Kaynak yetersiz'"),
 ("!eligible||max?'':c.toz+' ruh tozu'", "!one?'':one.stones?one.stones+' Geliştirme Taşı':one.dust+' ruh tozu'"),
 ("${!km218ForgePlan(id,1)?'disabled':''}", "${!one?'disabled':''}"),
 ("const c=km335Cost(d.slot),v=km332Value(d)", "const c=km218ForgePlan(id,1),v=km332Value(d)"),
 ("${!eq||sl>=km3163Cap(d)?'disabled':''}>${!eq?'KUŞANINCA GÜÇLENİR':sl>=km3163Cap(d)?'YUVA +'+sl+' (EN YÜKSEK)':`YUVA +${sl+1} (${c.gold}a+${c.toz}t)`}", "${!c?'disabled':''}>${!eq?'KUŞANINCA GÜÇLENİR':sl>=km3163Cap(d)?'YUVA +'+sl+' (EN YÜKSEK)':!c?'YÜKSELTME KAPALI':`YUVA +${sl+1} (${c.gold} altın + ${c.stones?c.stones+' taş':c.dust+' toz'})`}")
]
for a,z in edits:
 assert s.count(a)==1,a;s=s.replace(a,z)
out=s.encode();dst.write_bytes(out);print(hashlib.sha256(out).hexdigest())
