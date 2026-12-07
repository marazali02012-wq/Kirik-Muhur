from pathlib import Path
import sys,hashlib
raw=Path(sys.argv[1]).read_bytes();assert hashlib.sha256(raw).hexdigest()=='e515ed4ec49a79cd4c9e987c530a736bd5ce62dc2e10a8ac086b89d392e903e5'
s=raw.decode('utf-8')
def replace(a,b):
 global s
 assert s.count(a)==1,(a[:60],s.count(a));s=s.replace(a,b,1)
replace('function save(checkpoint=false,world=null,strict=false){','function save(checkpoint=false,world=null,strict=false,nativeOnly=false){')
replace('return js;}let localOK=false;try{localStorage.setItem(SAVE_V32,js);','return js;}if(nativeOnly){if(checkpoint!==true)throw Error("Native checkpoint required");return js;}let localOK=false;try{localStorage.setItem(SAVE_V32,js);')
a=s.index('async function km390Checkpoint(){');b=s.index('// 3.91:',a)
s=s[:a]+'''async function km390Checkpoint(){
 if(typeof KM220_PREVIEW!=='undefined'&&KM220_PREVIEW)return !!save(true);
 if(!km328Db)return false;
 // Build reservation without exposing an uncommitted checkpoint in localStorage.
 const js=save(true,null,false,true);if(!js)return false;
 km328Pending=null;
 if(!await kmWriteSnapshot(js))return false;
 // Native transaction completed. Local cache is now optional.
 let localOK=false;try{localStorage.setItem(SAVE_V32,js);localOK=localStorage.getItem(SAVE_V32)===js;}catch(e){}
 km3180Track(js,localOK,false);km3180Idb=true;km3180Show();
 return true;
}
'''+s[b:]
out=s.encode('utf-8');assert hashlib.sha256(out).hexdigest()=='b58cdeb84f4a803ad97ccfa15513830e4afd3b510479acbc3679c033f4f72a77';Path(sys.argv[2]).write_bytes(out);print(hashlib.sha256(out).hexdigest())
