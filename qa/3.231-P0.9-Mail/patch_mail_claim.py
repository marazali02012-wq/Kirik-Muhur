"""Apply the mail ownership guard to either exact verified source; never overwrite input."""
import argparse, hashlib
from pathlib import Path
BASES = {
    '0863bd0997db706c6cf5386a7d26d5510174dd0c908b7365a95490c863bb6540',
    'f0e659cf7d553b43fd1f1fd68326455f0d958900acfae1e432d10a6864514239',
}
OLD = b'function km200Claim(id){if(!km3134Can()||km332Count()>=km200Cap())return false;const m=km200Mail(),i=m.indexOf(id);if(i<0||!itemdefs[id]?.slot||state.inv.includes(id)||km364Depot().includes(id))return false;'
NEW = b'function km200Claim(id){if(!km3134Can()||km332Count()>=km200Cap())return false;const m=km200Mail(),i=m.indexOf(id);if(i<0||m.lastIndexOf(id)!==i||!itemdefs[id]?.slot||state.inv.includes(id)||km364Depot().includes(id)||km332Equipped(id))return false;'

def main():
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
    b=a.source.read_bytes();h=hashlib.sha256(b).hexdigest()
    if h not in BASES or b.count(OLD)!=1: raise SystemExit('Unverified base or nonunique target')
    c=b.replace(OLD,NEW,1)
    with a.output.open('xb') as f: f.write(c)
    print(f'{h} -> {hashlib.sha256(c).hexdigest()} ({len(c)} bytes)')
if __name__=='__main__':main()
