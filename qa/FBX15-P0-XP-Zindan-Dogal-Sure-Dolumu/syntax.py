from pathlib import Path
import re,sys,tempfile,subprocess
src=Path(sys.argv[1]).read_text()
with tempfile.TemporaryDirectory() as td:
 n=0
 for m in re.finditer(r'<script\b([^>]*)>([\s\S]*?)</script\s*>',src,re.I):
  attrs,body=m.groups()
  if re.search(r'\bsrc\s*=',attrs,re.I) or re.search(r"""\btype\s*=\s*['"](?:application/(?:ld\+)?json|text/plain|importmap)['"]""",attrs,re.I):continue
  if not body.strip():continue
  p=Path(td)/f'{n}.js';p.write_text(body);subprocess.run(['node','--check',str(p)],check=True,capture_output=True);n+=1
 print(n,'inline JS syntax passed')
