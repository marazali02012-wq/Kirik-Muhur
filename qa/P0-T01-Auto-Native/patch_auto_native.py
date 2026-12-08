"""Commit auto skill preferences before changing the live order."""
from pathlib import Path
from hashlib import sha256
import sys
a,b=map(Path,sys.argv[1:])
raw=a.read_bytes()
assert sha256(raw).hexdigest()=='d91a9dfa4ff40efcdf2865a0a72954037f7a841c5ad47a5c78e6c5620622a1a9'
s=raw.decode()
i=s.index('function km195AutoCommit(');j=s.index('\n',i)
old=s[i:j]
k=s.index('async function km193Learn(){');e=s.index('\nfunction km193LearnPreview',k)
new=s[k:e].replace('async function km193Learn(){','async function km195AutoCommit(next){').replace(
'!km193BookReady()||km193Learned()','km325RewardOpen').replace(
' if(KM220_PREVIEW)return km193LearnPreview();',
' const order=km333SanAuto(next);\n if(JSON.stringify(order)===JSON.stringify(km333SanAuto(state.skillAuto)))return true;\n if(KM220_PREVIEW)return km195AutoCommitPreview(order);').replace(
'Kayıt doğrulanamadı; kitap öğrenme iptal.', 'Beceri sırası kaydedilemedi. Mevcut sıra korundu.').replace(
'book193:true,player:{...owner.player}', 'skillAuto:order').replace(
'owner.book193=true;', 'owner.skillAuto=order;').replace(
" syncUI();notify('Mühür Yankısı öğrenildi');return true;"," return true;")
assert 'km193' not in new and 'owner.skillAuto=order' in new
s=s[:i]+new+'\n'+old.replace('function km195AutoCommit(', 'function km195AutoCommitPreview(',1)+s[j:]
replacements=[
("""body.querySelectorAll('[data-auto]').forEach(b=>{let t=0,long=false;b.addEventListener('pointerdown',()=>{long=false;t=setTimeout(()=>{long=true;km333AutoToggle(b.dataset.auto);re()},550)});b.addEventListener('pointerup',()=>clearTimeout(t));b.addEventListener('pointerleave',()=>clearTimeout(t));b.onclick=()=>{if(long)return;km333AutoFront(b.dataset.auto);re()}});""",
"""body.querySelectorAll('[data-auto]').forEach(b=>{let t=0,long=false;const act=async(fn)=>{if(!b.isConnected)return;try{await fn(b.dataset.auto)}finally{if(b.isConnected&&!$('modal').classList.contains('hidden'))re()}};b.addEventListener('pointerdown',()=>{long=false;t=setTimeout(()=>{long=true;void act(km333AutoToggle)},550)});for(const ev of ['pointerup','pointerleave','pointercancel'])b.addEventListener(ev,()=>clearTimeout(t));b.onclick=()=>{if(!long)void act(km333AutoFront)}});"""),
("b.onclick=()=>{km333AutoToggle(id);km333Screen(body)};toggles.append(b)",
 "b.onclick=async()=>{try{await km333AutoToggle(id)}finally{if(b.isConnected&&!$('modal').classList.contains('hidden'))km333Screen(body)}};toggles.append(b)")
]
for x,y in replacements:
 assert s.count(x)==1
 s=s.replace(x,y)
o=s.encode();b.write_bytes(o);print(sha256(o).hexdigest())
