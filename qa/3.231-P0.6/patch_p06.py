from pathlib import Path
import hashlib,sys
p=Path(sys.argv[1]);b=p.read_bytes();assert hashlib.sha256(b).hexdigest()=='1fd0a65bc5bce3de146a7b1d535fb834f9346ef1c687af114da11e609b13493c';s=b.decode()
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a));s=s.replace(a,b)
rep("if(r.gear&&(!Number.isSafeInteger(state.gearSeq)||state.gearSeq<0||state.gearSeq>=Number.MAX_SAFE_INTEGER||Object.hasOwn(itemdefs,'g'+(state.gearSeq+1))))return false;", "if(r.gear&&km238FusionSeq(state)!==state.gearSeq+1)return false;")
rep("if(!Number.isSafeInteger(state.gearSeq)||state.gearSeq<0||state.gearSeq>=Number.MAX_SAFE_INTEGER||Object.hasOwn(itemdefs,'g'+(state.gearSeq+1))||Object.hasOwn(state.gear,'g'+(state.gearSeq+1))){d.km226RetryAt=performance.now()+1500;return false;}","if(km238FusionSeq(state)!==state.gearSeq+1){d.km226RetryAt=performance.now()+1500;notify('Eşya kimliği kontrolü gerekli. Ganimet yerde kaldı.');return false;}")
rep('let uid=null,mailed=false;d.craft.dailyDay=a.day;',"const next=g?km238FusionSeq(state):null;if(g&&next===null){notify('Eşya kimliği kontrolü gerekli. Ödül korunuyor.');return false;}let uid=null,mailed=false;d.craft.dailyDay=a.day;")
rep("while(itemdefs['g'+(state.gearSeq+1)]||state.gear['g'+(state.gearSeq+1)])state.gearSeq++;uid=km332Make(g.slot,g.tier,g.rarity,g.stars||0);mailed=km200Place(uid)==='mail';", "state.gearSeq=next-1;uid=km332Make(g.slot,g.tier,g.rarity,g.stars||0);const placed=km200Place(uid);if(placed!=='bag'&&placed!=='mail')throw Error('placement');mailed=placed==='mail';")
rep("const a=km3159Daily();$('km3159Daily').innerHTML=", "const a=km3159Daily(),identityOK=!km3163DailyGear(a)||km238FusionSeq(state)!==null;$('km3159Daily').innerHTML=")
rep("Çanta doluysa mevcut eritme kuralı uygulanır.</small></p>`:''}<button class=\"outlined\" id=\"km3159Claim\" ${a.allowed?'':'disabled'}>", "Çanta doluysa ödül postasına gönderilir.</small></p>`:''}${a.allowed&&!identityOK?'<small style=\"color:#ffb39d\">Eşya kimliği kontrolü gerekli. Ödül korunuyor.</small>':''}<button class=\"outlined\" id=\"km3159Claim\" ${a.allowed&&identityOK?'':'disabled'}>")
rep('Kırık Mühür 3.231-P0.5 — Envanter Güvenliği TEST','Kırık Mühür 3.231-P0.6 — Ödül Güvenliği TEST')
rep(' · 3.231-P0.5 TEST</p>',' · 3.231-P0.6 TEST</p>')
rep("!a.n?'İlk kat gerekli':a.allowed?'Alınabilir':'Bugün alındı'", "!a.n?'İlk kat gerekli':!a.allowed?'Bugün alındı':!identityOK?'Kilitli':'Alınabilir'")
p.write_bytes(s.encode())
