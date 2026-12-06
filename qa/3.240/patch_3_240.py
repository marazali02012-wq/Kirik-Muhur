from pathlib import Path
import hashlib,sys
p=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('index.html')
b=p.read_bytes();assert hashlib.sha256(b).hexdigest()=='f654786f0c7fbb666d07c96cf1d8c3d401bc0ca6ef53ed16db74a4f3b675e94e';s=b.decode()
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:90],s.count(a));s=s.replace(a,b)
rep('let uid=null,mailed=false;d.craft.dailyDay=a.day;',"const next=g?km238FusionSeq(state):null;if(g&&next===null){notify('Eşya kimliği kontrolü gerekli. Ödül korunuyor.');return false;}let uid=null,mailed=false;d.craft.dailyDay=a.day;")
rep("while(itemdefs['g'+(state.gearSeq+1)]||state.gear['g'+(state.gearSeq+1)])state.gearSeq++;uid=km332Make(g.slot,g.tier,g.rarity,g.stars||0);mailed=km200Place(uid)==='mail';", "state.gearSeq=next-1;uid=km332Make(g.slot,g.tier,g.rarity,g.stars||0);const placed=km200Place(uid);if(placed!=='bag'&&placed!=='mail')throw Error('placement');mailed=placed==='mail';")
rep("const a=km3159Daily();$('km3159Daily').innerHTML=", "const a=km3159Daily(),identityOK=!km3163DailyGear(a)||km238FusionSeq(state)!==null;$('km3159Daily').innerHTML=")
rep("Çanta doluysa mevcut eritme kuralı uygulanır.</small></p>`:''}<button class=\"outlined\" id=\"km3159Claim\" ${a.allowed?'':'disabled'}>", "Çanta doluysa ödül postasına gönderilir.</small></p>`:''}${a.allowed&&!identityOK?'<small>Eşya kimliği kontrolü gerekli. Ödül korunuyor.</small>':''}<button class=\"outlined\" id=\"km3159Claim\" ${a.allowed&&identityOK?'':'disabled'}>")
rep('Kırık Mühür 3.239 — Ganimet ve Ödül Kimliği TEST','Kırık Mühür 3.240 — Kule Ödülü Güvenliği TEST')
rep(' · 3.239 TEST</p>',' · 3.240 TEST</p>')
p.write_bytes(s.encode())
