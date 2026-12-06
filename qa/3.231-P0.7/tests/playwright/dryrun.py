import sys,re,glob,hashlib
sys.setrecursionlimit(10000)
html=open('/home/claude/src/full/index.html',encoding='utf-8').read()
for v in ['3.233','3.234','3.235','3.236','3.237','3.238','3.239','3.240']:
    fs=glob.glob(f'/home/claude/kirik-muhur/qa/{v}/patch_*.py')
    if not fs: print(v,'no patch');continue
    src=open(fs[0],encoding='utf-8').read()
    # neutralise IO/hash lines
    src=re.sub(r"assert hashlib\.sha256\(b\)\.hexdigest\(\)=='[0-9a-f]+'(,'[^']*')?;?",'',src)
    src=src.replace("p=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('index.html')","p=None").replace("p=Path(sys.argv[1]);","p=None;").replace("p=Path(sys.argv[1])","p=None")
    src=src.replace("b=p.read_bytes()","b=b''").replace("s=b.decode()","s=HTML").replace("p.write_bytes(s.encode())","pass")
    src=src.replace("assert s.count(a)==1,(a[:100],s.count(a));s=s.replace(a,b)","c=s.count(a)\n if c==1:s=s.replace(a,b);OK.append(a[:60])\n else:BAD.append((c,a[:70]))")
    src=src.replace("assert s.count(a)==1,(a[:90],s.count(a));s=s.replace(a,b)","c=s.count(a)\n if c==1:s=s.replace(a,b);OK.append(a[:60])\n else:BAD.append((c,a[:70]))")
    g={'HTML':html,'OK':[],'BAD':[],'__file__':fs[0],'__name__':'x'}
    try:
        exec(compile(src,fs[0],'exec'),g)
    except Exception as e:
        print(v,'EXC',repr(e)[:200]); 
    print(v,'ok',len(g['OK']),'bad',len(g['BAD']),g['BAD'][:6])
