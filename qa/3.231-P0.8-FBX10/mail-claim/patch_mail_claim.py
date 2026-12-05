from pathlib import Path
import sys, hashlib
src,dst=map(Path,sys.argv[1:3]); b=src.read_bytes()
old=b"if(i<0||!itemdefs[id]?.slot||state.inv.includes(id)||km364Depot().includes(id))return false;m.splice(i,1);"
new="if(i<0||!itemdefs[id]?.slot)return false;if(m.filter(x=>x===id).length!==1||state.inv.includes(id)||km364Depot().includes(id)||km332Equipped(id)){notify('Eşya kimliği çakışıyor. Ödül postada korundu.');return false;}m.splice(i,1);".encode()
assert b.count(old)==1,'source mismatch'
dst.write_bytes(b.replace(old,new,1));print(hashlib.sha256(dst.read_bytes()).hexdigest())
