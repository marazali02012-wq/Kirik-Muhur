from pathlib import Path
import hashlib,sys
p=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('index.html')
b=p.read_bytes();assert hashlib.sha256(b).hexdigest()=='3179ed43712ffea51952391b6169127c046ca4b2dad04a5748cbf52beb928de2','Wrong baseline'
s=b.decode()
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:90],s.count(a));s=s.replace(a,b)
rep("const KM220_PREVIEW=location.hash==='#onizleme';","let KM220_PREVIEW=location.hash==='#onizleme';")
rep('function km3114Home(loading=false){', '''// 3.230: content:// Android document grants may not survive reload. Enter a fresh preview in the current document.
function km230EnterPreview(){
 if(!km328Booted||KM220_PREVIEW||km3178Resetting)return false;
 if(state.classId||state.mode!=='select'){location.hash='onizleme';location.reload();return true;}
 KM220_PREVIEW=true; // Disable persistent save/checkpoint before releasing the boot lock.
 km325SaveBlocked=false;km3177BootUnsafe=false;km325LoadIssue='';km3116Draft=null;
 document.documentElement.dataset.km220Preview='true';
 km329Create('guardian');return true;
}
function km230NormalEntry(){
 if(location.protocol==='content:'||location.protocol==='file:'){
  const n=$('km3114StartInfo');if(n)n.textContent='Normal kayıt için bu sekmeyi kapatıp index.html dosyasını dosya yöneticisinden yeniden aç. İnceleme ilerlemesi kaydedilmez.';return;
 }
 location.hash='';location.reload();
}
function km3114Home(loading=false){''')
rep("$('km220Preview').onclick=()=>{location.hash='onizleme';location.reload();};if($('km220Normal'))$('km220Normal').onclick=()=>{location.hash='';location.reload();};", "$('km220Preview').onclick=km230EnterPreview;if($('km220Normal'))$('km220Normal').onclick=km230NormalEntry;")
rep("if(!box.isConnected)return;actions.replaceChildren();info.textContent=message||(!km204LocalHost?", "if(!box.isConnected)return;actions.replaceChildren();if(KM220_PREVIEW){info.textContent='Kayıtsız incelemede sunucu işlemleri kapalı.';return;}info.textContent=message||(!km204LocalHost?")
rep('function km328Mirror(js){if(km3178Resetting)return;', 'function km328Mirror(js){if(KM220_PREVIEW||km3178Resetting)return;')
rep("if(ok&&!km3178Resetting){try{if(localStorage.getItem(SAVE_V32)===v)","if(ok&&!KM220_PREVIEW&&!km3178Resetting){try{if(localStorage.getItem(SAVE_V32)===v)")
rep("if(typeof KM220_PREVIEW!=='undefined'&&KM220_PREVIEW){location.reload();return true;}","if(typeof KM220_PREVIEW!=='undefined'&&KM220_PREVIEW){if(location.protocol==='content:'||location.protocol==='file:'){notify('İncelemeyi yeniden başlatmak için dosyayı yeniden aç. Kayıtların korunuyor.');return false;}location.reload();return true;}")
rep('Kırık Mühür 3.229 — Bildirim Düzeni TEST','Kırık Mühür 3.230 — Kayıtsız Giriş TEST')
rep(' · 3.229 TEST</p>',' · 3.230 TEST</p>')
p.write_bytes(s.encode())
