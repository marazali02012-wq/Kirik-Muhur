from pathlib import Path
import hashlib,sys
a,b=map(Path,sys.argv[1:]);raw=a.read_bytes();s=raw.decode();ed=[]
assert hashlib.sha256(raw).hexdigest()=='6df5967e1cd9a3ceea2fb6eab10c56949a269b32cddee318a8ff2e08fbd3f2c0'
def e(x,y):
 global s
 assert s.count(x)==1,(x,s.count(x));s=s.replace(x,y,1);ed.append((x,y))
e("if(r?.phase==='wave-boundary')return kmXpdValidBoundary(r,world);","if(r?.phase==='wave-boundary'||r?.phase==='wave-mid')return kmXpdValidBoundary(r,world);")
e("const sc=x.scene,p=sc.player,w=JSON.parse(world),es=sc.enemies,m=x.motion,ai=x.battle;",
  "const sc=x.scene,p=sc.player,w=JSON.parse(world),es=sc.enemies,m=x.motion,ai=x.battle,mid=x.phase==='wave-mid';")
e("x.phase!=='wave-boundary'||x.world!==world", "(x.phase!=='wave-boundary'&&!mid)||x.world!==world")
e("a.hp!==a.maxHp||a.hp!==145", "a.maxHp!==145||!Number.isFinite(a.hp)||a.hp<=0||a.hp>a.maxHp||(!mid&&a.hp!==145)")
e("sc.targetId!==null||ai?.phase!==2", "(!mid&&sc.targetId!==null)||ai?.phase!==2")
e("m.shots.length!==0||!Number.isFinite(m.glow))return false;\n  return true;",
  """m.shots.length!==0||!Number.isFinite(m.glow))return false;
  if(mid){
   const n=m.pending;
   if(!n||x.frame<145||sc.autoBattle!==true||!Number.isFinite(p.attackAnim)||
      p.attackAnim<=0||p.attackAnim>KM342_ATTACK_DURATION||KM342_ATTACK_DURATION-p.attackAnim>=KM_NORMAL_HIT||
      typeof n.enemy!=='string'||n.enemy!==sc.targetId||!es.some(v=>v.id===n.enemy)||
      (n.extra!==null&&(n.extra===n.enemy||!es.some(v=>v.id===n.extra))))return false;
  }else if(m.pending!==undefined)return false;
  return true;""")
e("function kmXpdMotion(){\n if(kmNormalCast||kmMageCast||kmNovaCast||kmSpinCast||kmJumpCast||km329Shots.length)throw Error('pending casts at wave boundary');\n return kmQaCopy({moveTarget,path,pathDestination,flash,deathFX,shots:km329Shots,glow:km329Glow,\n  mark:{dir:km347V.dir,attackDir:km347V.attackDir,kind:km347V.kind}});\n}",
  """function kmXpdMotion(mid=false){
 if((!mid&&kmNormalCast)||kmMageCast||kmNovaCast||kmSpinCast||kmJumpCast||km329Shots.length)throw Error('unhandled pending cast');
 const m={moveTarget,path,pathDestination,flash,deathFX,shots:km329Shots,glow:km329Glow,
  mark:{dir:km347V.dir,attackDir:km347V.attackDir,kind:km347V.kind}};
 if(mid){
  const c=kmNormalCast;
  if(!c||c.owner!==state.player||c.wave!==state.enemies||c.zone!==state.zone||c.run!==km388Run||!c.wave.includes(c.e)||c.e.dead||(c.extra&&(!c.wave.includes(c.extra)||c.extra.dead)))throw Error('invalid pending normal cast');
  m.pending={enemy:c.e.id,extra:c.extra?.id||null};
 }
 return kmQaCopy(m);
}""")
e("Object.assign(km347V,o.mark,{last:null,deadAt:null});state.autoBattle=x.scene.autoBattle;",
  """Object.assign(km347V,o.mark,{last:null,deadAt:null});state.autoBattle=x.scene.autoBattle;
 if(x.phase==='wave-mid'){
  const es=state.enemies,n=o.pending;
  kmNormalStart(state.player,es.find(v=>v.id===n.enemy),es,n.extra?es.find(v=>v.id===n.extra):null);
 }""")
e("async function kmXpdCommitBoundary(){\n const r=km388Run;if(kmXpdWorking||!kmQaEligible()||!r?.qaInitial||r.qaTainted||r.def!==KM3132_XPD||r.wave!==1)return false;",
  """async function kmXpdCommitBoundary(mid=false){
 const r=km388Run;if(kmXpdWorking||!kmQaEligible()||!r?.qaInitial||r.qaTainted||r.def!==KM3132_XPD||r.wave!==(mid?2:1))return false;""")
e("  if(!x||before.reset||x.phase!=='initial'||x.id!==r.qaInitial||!kmQaValidRow(x,before.world))return false;\n  kmXpdScan(880);\n  const next={...x,phase:'wave-boundary',wave:r.wave,frame:r.qaFrame,clock:r.left,seed:r.qaSeed,\n   scene:kmQaCopy(state),battle:kmQaCopy(r.combat),motion:kmXpdMotion()};",
  """  if(!x||before.reset||x.phase!==(mid?'wave-boundary':'initial')||x.id!==r.qaInitial||!kmQaValidRow(x,before.world)||
     (mid&&(r.qaFrame!==x.frame||r.qaSeed!==x.seed||r.left!==x.clock)))return false;
  if(mid)kmXpdScan(400,true);else kmXpdScan(880);
  const next={...x,phase:mid?'wave-mid':'wave-boundary',wave:r.wave,frame:r.qaFrame,clock:r.left,seed:r.qaSeed,
   scene:kmQaCopy(state),battle:kmQaCopy(r.combat),motion:kmXpdMotion(mid)};""")
e("if(x.phase==='wave-boundary')kmXpdRestore(x);","if(x.phase==='wave-boundary'||x.phase==='wave-mid')kmXpdRestore(x);")
z=s
for x,y in reversed(ed):z=z.replace(y,x,1)
assert z.encode()==raw
b.write_text(s);print(hashlib.sha256(b.read_bytes()).hexdigest())
