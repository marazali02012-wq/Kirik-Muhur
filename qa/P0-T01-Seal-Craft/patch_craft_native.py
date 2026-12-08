from pathlib import Path
import hashlib,sys
src,dst=map(Path,sys.argv[1:]);b=src.read_bytes()
assert hashlib.sha256(b).hexdigest()=='532ef22b1b08b4d5efa3342d72f93be88b2159f28fac9816798e16f58062733a'
i=b.index(b'function km1103Craft(n=1,now=Date.now()){');j=b.index(b'function km1103Box(',i)
f=b[i:j]
a=f.index(b' const old={jade110:')
s=b.index(b'async function km1106Buy(');e=b.index(b'function km1106BuyBtn(',s)
known=b[s:e]; start=known.index(b' }else{'); end=known.index(b' try{syncUI()}catch(e){}return {ok:true,price};}')
stage=known[start:end].replace(b'j.buy++;j.tick++;',b'j.frag-=KM1103.need*n;j.tick+=n;')
assert b'owner.jade110=staged.jade110;' in stage and b'await kmWriteSnapshot(raw)' in stage
preview=b''' if(KM220_PREVIEW){
  const old={jade110:state.jade110,coins:state.coins,materials:state.materials};if(!km213WalletApply(state,plan))return {ok:false,why:'gold'};
  j.frag-=KM1103.need*n;j.tick+=n;j.lastAt=Math.max(j.lastAt,now);state.jade110=j;
  if(!save(false,null,true)){Object.assign(state,old);return {ok:false,why:'save'};}
'''
b=b[:i]+b'async '+f[:a]+preview+stage+b' try{syncUI()}catch(e){}return {ok:true,n};}\n'+b[j:]
a=b'const make=n=>{const r=km1103Craft(n);';p=b'const make=async n=>{const r=await km1103Craft(n);'
assert b.count(a)==1;b=b.replace(a,p,1)
dst.write_bytes(b);print(hashlib.sha256(b).hexdigest())
