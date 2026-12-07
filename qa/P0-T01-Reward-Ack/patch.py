from pathlib import Path
import sys,hashlib
raw=Path(sys.argv[1]).read_bytes();assert hashlib.sha256(raw).hexdigest()=='7aa259fe9bc8113d9853345a577b344faf3fbb72adea3e3ca100f78a75be7691'
s=raw.decode('utf-8')
def rep(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b,1)
rep('function km325QueueReward(r){', '''// Only native completion may confirm the receipt in the completion panel.
const kmP0RewardConfirmed=new Set();
let kmP0RewardNoticeAt=-Infinity;
function kmP0ConfirmRewardReceipts(raw){
 const waiting=km325RewardQueue.filter(r=>!kmP0RewardConfirmed.has(r.id));if(!waiting.length)return;
 try{const ids=new Set(JSON.parse(raw).questRewards||[]);for(const r of waiting)if(ids.has(r.id))kmP0RewardConfirmed.add(r.id);}catch(e){}
}
function kmP0RewardPanelReady(r){
 if(KM220_PREVIEW)return true;
 if(!r||!state.questRewards.includes(r.id))return false;
 if(kmP0RewardConfirmed.has(r.id))return true;
 if(performance.now()-kmP0RewardNoticeAt>=5000){kmP0RewardNoticeAt=performance.now();notify('Ödül kaydı doğrulanıyor; güvenli kayıt bekleniyor.');}
 return false;
}
function km325QueueReward(r){''')
rep('if(i<0)return;km325ShowReward(km325RewardQueue.splice(i,1)[0])}', 'if(i<0||!kmP0RewardPanelReady(km325RewardQueue[i]))return;km325ShowReward(km325RewardQueue.splice(i,1)[0])}')
rep("'Ödül hesabına otomatik ve tek kez eklendi. Onay gerekmez.'","'Ödülün güvenli kaydı doğrulandı. Tekrar alman gerekmez.'")
rep('if(v===km3180Latest){km3178MirrorFailed=!ok;km3180Idb=ok;km3180Show();}', 'if(ok)kmP0ConfirmRewardReceipts(v);\n  if(v===km3180Latest){km3178MirrorFailed=!ok;km3180Idb=ok;km3180Show();}')
out=s.encode('utf-8');assert hashlib.sha256(out).hexdigest()=='164a1a9f791a0bd735734f8cb611dd358ef112b7a71e4935b65405b794935c25';Path(sys.argv[2]).write_bytes(out);print(hashlib.sha256(out).hexdigest())
