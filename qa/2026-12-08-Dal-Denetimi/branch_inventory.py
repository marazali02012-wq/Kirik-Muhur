import csv, hashlib, json, subprocess as sp, sys
from pathlib import Path

def git(*args):
    return sp.check_output(['git','-C',sys.argv[1],*args])

def one(*args):return git(*args).decode().strip()
base='handoff/claude-v30-20261207'
rows=[]; branch_diff={};snap=[]
for line in git('for-each-ref','--format=%(refname:short)%09%(objectname)%09%(committerdate:iso-strict)%09%(subject)','refs/heads').decode().splitlines():
 name,sha,date,subject=line.split('\t',3)
 tree=one('rev-parse',sha+'^{tree}');idx=one('rev-parse',sha+':index.html') if git('ls-tree',sha,'index.html') else '-'
 files=git('ls-tree','-r','-z','--full-tree',sha).split(b'\0')[:-1]
 cnt=lambda pred:sum(pred(f.split(b'\t',1)[-1].decode()) for f in files)
 left,right=map(int,one('rev-list','--left-right','--count',base+'...'+sha).split())
 a,m=map(int,one('rev-list','--left-right','--count','main...'+sha).split())
 merge=sp.run(['git','-C',sys.argv[1],'merge-base',base,sha],capture_output=True,text=True).stdout.strip() or '-'
 diff=git('diff','--name-status','--no-renames',base,sha).decode().splitlines()
 singular=git('log','--format=%h %s',base+'..'+sha).decode().splitlines()
 rows.append([name,sha,tree,date,left,right,a,m,merge,len(files),cnt(lambda f:f.endswith('.html')),cnt(lambda f:f.startswith('.github/workflows/')),cnt(lambda f:f.endswith('.sql')),idx,len(diff),subject])
 branch_diff[name]={'exclusive_commits':singular,'changed_paths':diff}
 snap.append((name,sha))
keys='branch sha tree date active_only branch_only main_only branch_vs_main merge_base files html workflows sql root_html_blob changed_vs_active subject'.split()
with open('UZAK-DALLAR.tsv','w') as f:
 w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow(keys);w.writerows(rows)
Path('UZAK-DAL-FARKLARI.json').write_text(json.dumps(branch_diff,ensure_ascii=False,separators=(',',':'))+'\n')
net={r.split('\t')[1].removeprefix('refs/heads/'):r.split('\t')[0] for r in Path('ls-remote.tsv').read_text().splitlines()}
assert len(rows)==len(net) and dict(snap)==net
print('branches',len(rows),'roots',len(set(r[13] for r in rows)),'unique trees',len(set(r[2] for r in rows)))
for r in rows:
 print(r[0],r[4:8],r[9:15])
