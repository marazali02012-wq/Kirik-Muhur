"""Use one unchanged price plan for companion UI, eligibility and debits."""
from pathlib import Path
import hashlib,sys
src,dst=map(Path,sys.argv[1:]);b=src.read_bytes()
assert hashlib.sha256(b).hexdigest()=='d2eefb5dd5ae207431c59a383767e62cd9954280848d67040039d92d2d434cc7'
s=b.decode()
edits=[
("return {gold:40*l*(1+Math.floor(l/10)),toz:2*l+km30Sq(l),ess:km30Gate(l)}}","const credit=l<10&&km29Has(km30EssKey(kind));return {gold:40*l*(1+Math.floor(l/10)),toz:credit?0:2*l+km30Sq(l),ess:credit?1:km30Gate(l)}}\nfunction km334CostText(kind,c=km334Cost(kind),short=false){const parts=[c.gold+(short?'a':' altın')];if(c.toz)parts.push(c.toz+(short?'t':' ruh tozu'));if(c.ess)parts.push(c.ess+(short?' öz':' '+KM29_MAT[km30EssKey(kind)]));return parts.join(short?'+':' · ')}",1),
('c.gold,l<10&&km29Has(km30EssKey(kind))?0:c.toz','c.gold,c.toz',1),
("const mk=kind==='pet'?'pet_evo':'mount_evo',ess=l<10&&km29Has(mk),plan=km213WalletPlan(state,'companion',c.gold,ess?0:c.toz);","const mk=km30EssKey(kind),plan=km213WalletPlan(state,'companion',c.gold,c.toz);",2),
("||ess&&!km29Take(staged,mk)||c.ess&&!km29Take(staged,mk,c.ess)","||c.ess&&!km29Take(staged,mk,c.ess)",1),
("if(ess)km29Take(state,mk);if(c.ess)km29Take(state,mk,c.ess);","if(c.ess)km29Take(state,mk,c.ess);",1),
("${km334Cost('pet').gold}a+${km334Cost('pet').toz}t","${km334CostText('pet',undefined,true)}",1),
("${km334Cost('mount').gold}a+${km334Cost('mount').toz}t","${km334CostText('mount',undefined,true)}",1),
("${cost.gold} altın · ${cost.toz} ruh tozu${cost.ess?' · '+cost.ess+' öz':''}","${km334CostText(kind,cost)}",1)]
for a,z,n in edits:assert s.count(a)==n,a;s=s.replace(a,z)
raw=s.encode();dst.write_bytes(raw);print(hashlib.sha256(raw).hexdigest())
