import hashlib,sys
from pathlib import Path
p=Path(sys.argv[1]);out=Path(sys.argv[2]);data=p.read_bytes()
assert hashlib.sha256(data).hexdigest()=='ed7c93505ee5e4d79262cb1ceafc99262084c24c2c5838731ef2abf03502a16f'
a=b"if(!state.questRewards.includes(id)){if(!questAward(id,q.coin,q.xp,q.mat))return false;km325QueueReward({id,kind:'sidequest',"
b=b"if(!state.questRewards.includes(id)){if(!questAward(id,q.coin,q.xp,q.mat)){st.st='active';return false;}km325QueueReward({id,kind:'sidequest',"
assert data.count(a)==1
out.write_bytes(data.replace(a,b,1));print(hashlib.sha256(out.read_bytes()).hexdigest())
