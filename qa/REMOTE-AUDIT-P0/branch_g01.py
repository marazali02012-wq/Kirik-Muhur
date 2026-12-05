"""Test the G01 branch candidate in isolated real Chromium. No game integration."""
import argparse,json
from pathlib import Path
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser();p.add_argument('css',type=Path);p.add_argument('chromium',type=Path);p.add_argument('results',type=Path);a=p.parse_args()
result={}
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=str(a.chromium.resolve()),args=['--no-sandbox'])
 for width in (360,393):
  page=b.new_page(viewport={'width':width,'height':852},offline=True)
  rows=page.evaluate("""css=>{
    const style=document.createElement('style');style.textContent=css;document.head.append(style);
    const rows=[];
    for(const sex of ['f','m'])for(let r=1;r<=10;r++)for(let s=1;s<=5;s++){
      const e=document.createElement('div');e.className='km-gear';e.dataset.stars=s;e.dataset.sex=sex;e.dataset.rank='R'+r;
      const stars=document.createElement('span');stars.className='star-row';e.append(stars);
      for(let i=0;i<s;i++){const st=document.createElement('span');st.className='s';st.textContent='★';stars.append(st)}
      document.body.append(e);let cs=getComputedStyle(e),ss=getComputedStyle(stars);
      rows.push({sex,r,s,accent:cs.getPropertyValue('--star-accent').trim(),ground:cs.getPropertyValue('--star-ground').trim(),
        starColor:ss.color,band:cs.backgroundImage,starColors:[...stars.children].map(x=>getComputedStyle(x).color)});
    }return rows;
  }""",a.css.read_text())
  expected=['','rgb(255, 255, 255)','rgb(255, 154, 69)','rgb(255, 77, 89)','rgb(89, 228, 122)']
  for r in rows:
   if r['s']<5: assert r['starColor']==expected[r['s']],r
   else: assert len(set(r['starColors']))==5 and r['band'].count('linear-gradient')==2,r
  assert len(rows)==100
  result[str(width)]={'variants':len(rows),'checks':'all R1–R10 and two model tags, stars 1–5','css_only':True}
  page.close()
 b.close()
a.results.write_text(json.dumps(result,indent=2,ensure_ascii=False));print(json.dumps(result,ensure_ascii=False))
