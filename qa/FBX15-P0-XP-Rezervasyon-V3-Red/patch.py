from pathlib import Path
import hashlib,sys
src,dst=map(Path,sys.argv[1:]);raw=src.read_bytes();s=raw.decode()
assert hashlib.sha256(raw).hexdigest()=='dcf0472851420bf92b629711ae6a26efc9207a9f9c47016240d04436dd7a9dee'
changes=[]
def edit(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b,1);changes.append((a,b))
edit('dungeonInterrupted:checkpoint===true,bossLife:', 'dungeonInterrupted:checkpoint===true,...(kmXPEntrySan(src.xpEntryPending155,src.bossLife)?{xpEntryPending155:kmXPEntrySan(src.xpEntryPending155,src.bossLife)}:{}),bossLife:')
edit('state.bossLife=km3101San(old.bossLife);state.bossWallet=', 'state.bossLife=km3101San(old.bossLife);state.xpEntryPending155=kmXPEntrySan(old.xpEntryPending155,state.bossLife);state.bossWallet=')
edit('async function km388Start(def=KM388_DUNGEON){','''// An XP reservation saved before the screen opens is reclaimable with the same paid right.
function kmXPEntrySan(m,ledger){
 if(!m||typeof m!=='object'||Array.isArray(m)||m.v!==1||!['xp_arena','xp_dungeon'].includes(m.id))return null;
 if(!Number.isSafeInteger(m.at)||m.at<1||!Number.isSafeInteger(m.used)||m.used<1||m.used>(m.id==='xp_arena'?3:2))return null;
 const r=km3101San(ledger)[m.id];
 if(!r||r.used!==m.used||r.lastAt!==m.at||r.day!==km3101Day(m.at))return null;
 return {v:1,id:m.id,at:m.at,used:m.used};
}
function kmXPEntryPending(w=state,now=Date.now()){
 const m=kmXPEntrySan(w.xpEntryPending155,w.bossLife);
 return m&&km3101Day(m.at)===km3101Day(now)&&now>=m.at?m:null;
}
async function km388Start(def=KM388_DUNGEON){''')
edit(" if(!KM3102_BOSSES.includes(def))return false;if(!km3102Access(def).allowed){notify(km3102Label(def)+' • giriş kapalı');return false;}if(blocked(def.zone,...def.entry)||blocked(def.zone,...def.boss)){notify('Boss alanı geçersiz');return false;}", """ if(!KM3102_BOSSES.includes(def))return false;
 const xp=km3132IsXP(def),access=km3102Access(def),pending=xp?kmXPEntryPending():null,resume=!!pending&&pending.id===def.id;
 if(xp&&pending&&!resume){notify('Başka XP girişi bekliyor. Önce bekleyen mücadeleyi aç.');return false;}
 if(!access.allowed&&!(resume&&!access.locked&&!access.rollback&&access.ticketOK)){notify(km3102Label(def)+' • giriş kapalı');return false;}
 if(blocked(def.zone,...def.entry)||blocked(def.zone,...def.boss)){notify('Boss alanı geçersiz');return false;}""")
a=s.index(' const oldLedger=km3101San(state.bossLife),reserved=km3101Reserve(def,oldLedger);',s.index('async function km388Start'))
b=s.index(' const snapshot=state;',a)
edit(s[a:b],""" const oldLedger=km3101San(state.bossLife),oldWallet=state.bossWallet,oldPending=state.xpEntryPending155,at=Date.now();
 const reserved=resume?oldLedger:km3101Reserve(def,oldLedger,at);
 if(!reserved){notify(km3101Label(def,oldLedger)+' • giriş kapalı');return false;}
 const spent=resume?oldWallet:km3103Spend(def,state);if(!spent)return false;
 if(!resume){state.bossLife=reserved;state.bossWallet=spent;}
 if(xp&&!resume)state.xpEntryPending155={v:1,id:def.id,at,used:reserved[def.id].used};
 const oldPaused=state.paused;km390Entering=true;state.paused=true;km398SyncGuard();km395Release();
 let safe=false,staged=resume?pending:null;
 try{
   if(!resume){
     safe=await km390Checkpoint();
     if(safe&&xp)staged=state.xpEntryPending155;
   }
   if(xp&&staged){
     if(km395Suspended()||!kmCanWriteSave())safe=false;
     else{state.xpEntryPending155=null;safe=await km390Checkpoint();}
   }
 }catch(e){safe=false;}finally{km390Entering=false;state.paused=oldPaused;km398SyncGuard();}
 if(!safe){
   if(staged){
     state.xpEntryPending155=staged;save();notify('XP girişi bekliyor • aynı hakla tekrar açabilirsin');
   }else{
     state.bossLife=oldLedger;state.bossWallet=oldWallet;state.xpEntryPending155=oldPending;save();notify('Kayıt doğrulanamadı • zindana giriş iptal edildi');
   }
   return false;
 }
 if(km395Suspended()){
   if(staged){state.xpEntryPending155=staged;save();notify('XP girişi bekliyor • aynı hakla tekrar açabilirsin');}
   else{state.bossLife=oldLedger;state.bossWallet=oldWallet;save();notify('Zindana giriş iptal edildi • dikey ekrana dönüp tekrar dene');}
   return false;
 }
""")
edit(" const a=km3102Access(def),d=km3132Ledger(state),prize=km3132Prize(def,state.level);",""" const a=km3102Access(def),d=km3132Ledger(state),prize=km3132Prize(def,state.level);
 const m=kmXPEntryPending(),resume=!!m&&m.id===def.id&&!a.locked&&!a.rollback,enter=resume||(!m&&a.allowed);""")
edit("""id="km3132Enter" ${a.allowed?'':'disabled'}>MÜCADELEYE GİR</button>""","""id="km3132Enter" ${enter?'':'disabled'}>${resume?'BEKLEYEN GİRİŞE DEVAM ET':'MÜCADELEYE GİR'}</button>""")
edit("$('km3132Enter').disabled=!a.allowed}", """const m=kmXPEntryPending(),resume=!!m&&m.id===def.id&&!a.locked&&!a.rollback;
 const button=$('km3132Enter');button.disabled=!(resume||(!m&&a.allowed));button.textContent=resume?'BEKLEYEN GİRİŞE DEVAM ET':'MÜCADELEYE GİR'}""")
v=s
for x,y in reversed(changes):v=v.replace(y,x,1)
assert v.encode()==raw
with dst.open('xb') as h:h.write(s.encode())
print(hashlib.sha256(s.encode()).hexdigest())
