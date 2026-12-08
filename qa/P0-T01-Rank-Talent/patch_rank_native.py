"""Stage character promotion and talents until native save succeeds."""
from hashlib import sha256
from pathlib import Path
import sys
a,b=map(Path,sys.argv[1:])
raw=a.read_bytes()
assert sha256(raw).hexdigest()=='054abf034c2d1c5bb8e8d23b359caba7b3ccbaf43ba979f8faf84d007d18fa72'
s=raw.decode()
i=s.index('function km3135Change(');j=s.index('\n',i);old=s[i:j]
rules=old[old.index("if(op==='rank')"):old.index('state.master135=d;')]
k=s.index('async function km195AutoCommit(');e=s.index('\nfunction km195AutoCommitPreview',k)
n=s[k:e];n=n[n.index('  kmP0DropWorld='):n.index(' return true;')]
n=n.replace('   raw=save(false,staged,false,true);','   state=staged;try{baseStats();}finally{state=owner;}\n   raw=save(false,staged,false,true);').replace('owner.skillAuto=order;','owner.master135=d;Object.assign(owner.player,staged.player);')
new="""async function km3135Change(op,id){
 if(!km3134Can()||km395Suspended()||km325RewardOpen)return false;
 if(KM220_PREVIEW)return km3135ChangePreview(op,id);
 const owner=state,d=km3135San(owner.master135,owner);
 """+rules+"""
 const fail=()=>{notify('Kayıt doğrulanamadı; değişiklik uygulanmadı.');return false;};
 if(!km328Db||!kmCanWriteSave()||km3178Resetting)return fail();
 const staged={...owner,master135:d,player:{...owner.player}},wasPaused=owner.paused;
"""+n+""" syncUI();notify(op==='rank'?'Terfi tamamlandı':'Yetenekler güncellendi');return true;
}"""
s=s[:i]+new+'\n'+old.replace('function km3135Change(', 'function km3135ChangePreview(',1)+s[j:]
i=s.index("if(rank){const b=$('km3135Rank');if(b)b.onclick=()=>{if(km3135Change('rank'))")
j=s.index('body.scrollTop=0;',i)
s=s[:i]+"""const act=async(b,op,id)=>{const y=body.scrollTop;b.disabled=true;try{if(await km3135Change(op,id)&&b.isConnected&&!modal.classList.contains('hidden')){km3135UI(kind);body.scrollTop=y;}}finally{if(b.isConnected)b.disabled=false;}};
 if(rank){const b=$('km3135Rank');if(b)b.onclick=()=>act(b,'rank');}else{body.querySelectorAll('[data-talent]').forEach(b=>b.onclick=()=>act(b,'tal',b.dataset.talent));$('km3135Reset').onclick=()=>$('km3135Confirm').hidden=false;$('km3135No').onclick=()=>$('km3135Confirm').hidden=true;$('km3135Yes').onclick=e=>act(e.currentTarget,'reset');}"""+s[j:]
o=s.encode();b.write_bytes(o);print(sha256(o).hexdigest())
