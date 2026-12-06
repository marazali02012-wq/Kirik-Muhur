"""Browser screenshots and exact canvas label measurements in isolated mobile scenes."""
import json,sys,math,time
from pathlib import Path
from playwright.sync_api import sync_playwright
html,seed,out=map(Path,sys.argv[1:4]);mode=sys.argv[4]; width,height=map(int,sys.argv[5:7]);out.mkdir(parents=True,exist_ok=True)
src=json.loads(seed.read_text());key=src['key'];save=src['save']
assert key=='kirikMuhurQuestFlowV324Test'
STATE="""()=>{const p=$('questPanel'),q=p.getBoundingClientRect(),g=KM326_GATES.forest.find(g=>g.to==='village');return {zone:state.zone,p:[Math.round(state.player.x),Math.round(state.player.y)],m:state.missionIndex,coins:state.coins,side:state.km3125Side,sq:state.sq?.moss,manual:km3156Manual(),action:$('trackBtn').dataset.questAction, label:$('trackBtn').textContent, questRect:{left:q.left,right:q.right,top:q.top,bottom:q.bottom},panelBackground:getComputedStyle(p).backgroundColor,gate:{x:g.x,y:g.y,to:g.to,open:km326Unlocked(g.to)},portalSample:window.__qaPortal||null,heroSample:window.__qaHero||null}}"""
def wrap(seed_key,content):
 return "try {if(location.protocol==='file:'&&!localStorage.getItem("+json.dumps(seed_key)+"))localStorage.setItem("+json.dumps(seed_key)+","+json.dumps(content)+");}catch(e){}"
MON="""(()=>{const p=CanvasRenderingContext2D.prototype,r=p.fillText;
p.fillText=function(txt,x,y,...v){if(this.canvas.id==='game'&&(txt==='FENER KÖYÜ'||txt==='KIRIK TAPINAK')){const a=this.getTransform(),c=this.canvas.getBoundingClientRect(),sx=c.width/this.canvas.width,sy=c.height/this.canvas.height,b=this.measureText(txt),w=b.width/2,xx=c.left+sx*(a.a*x+a.c*y+a.e),yy=c.top+sy*(a.b*x+a.d*y+a.f),mx=Math.abs(a.a*sx),my=Math.abs(a.d*sy),line=this.lineWidth/2;
 const sample={x:xx,y:yy,world:[x,y],left:xx-(w+line)*mx,right:xx+(w+line)*mx,top:yy-((b.actualBoundingBoxAscent||13)+line)*my,bottom:yy+((b.actualBoundingBoxDescent||3)+line)*my,at:performance.now(),t:txt};
 if(txt==='FENER KÖYÜ')window.__qaPortal=sample;else window.__qaOther=sample;
}
return r.call(this,txt,x,y,...v)};
})()"""
with sync_playwright() as w:
 c=w.chromium.launch(executable_path='/tmp/chromium',args=['--no-sandbox']).new_context(offline=True,viewport={'width':width,'height':height},is_mobile=True,has_touch=True)
 p=c.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)));c.add_init_script(wrap(key,save));c.add_init_script(MON)
 p.goto(html.resolve().as_uri());p.locator('#km3114Start').click()
 def pose(x,y):
  p.evaluate("""([x,y])=>{state.manual156=true;state.autoPath=false;state.autoBattle=false;state.km3130Train=false;state.km3125Side='moss';state.sq.moss={st:'active',n:1};
   state.questRewards=state.questRewards.filter(v=>v!=='side327-moss');enterZone('forest',x,y);state.player.x=x;state.player.y=y;state.player.hp=state.player.maxHp;state.navDelay=0;moveTarget=null;path=[];
   syncUI();window.__qaPortal=null;
  }""",[x,y])
  p.wait_for_function("()=>window.__qaPortal && performance.now()-window.__qaPortal.at<100",timeout=4000)
  p.wait_for_timeout(380);return p.evaluate(STATE)
 def overlap(a,b):return a['left']<b['right'] and a['right']>b['left'] and a['top']<b['bottom'] and a['bottom']>b['top']
 observed=pose(257,447)
 assert observed['side']=='moss' and observed['m']==16 and observed['gate']['open'] and observed['portalSample'],observed
 observed['overlap']=overlap(observed['portalSample'],observed['questRect'])
 p.screenshot(path=out/'label.jpg',quality=86)
 if mode=='red':assert observed['overlap'],observed
 if mode=='green':assert not observed['overlap'],observed
 free=pose(257,575);free['overlap']=overlap(free['portalSample'],free['questRect'])
 # Evidence of an unaffected anchor in a scene where the label does not collide.
 p.screenshot(path=out/'different-camera.jpg',quality=81)
 record={'width':width,'height':height,'variant':mode,'overlapPose':observed,'otherPose':free,'errors':errors}
 if mode=='green' and width==393:
  again=pose(257,447);money=again['coins'];before=again['sq'];
  fold=p.locator('#km3118QuestFold');fold.click();p.wait_for_timeout(420);folded=p.evaluate(STATE)
  assert fold.get_attribute('aria-expanded')=='false' and folded['questRect']['bottom']<again['questRect']['bottom'],folded
  assert not overlap(folded['portalSample'],folded['questRect']),folded
  move=lambda z:math.hypot(z['portalSample']['world'][0]-145,z['portalSample']['world'][1]-559)
  assert move(folded)<move(again),(folded,again)
  fold.click();p.wait_for_timeout(420);unfolded=p.evaluate(STATE)
  assert fold.get_attribute('aria-expanded')=='true' and unfolded['portalSample']['world']!=[145,559] and not overlap(unfolded['portalSample'],unfolded['questRect']),unfolded
  record['panelFold']={'collapsed':folded,'expanded':unfolded}
  session=c.new_cdp_session(p)
  x=177;y=620
  def finger(kind,x1=0,y1=0):session.send('Input.dispatchTouchEvent',{'type':kind,'touchPoints':[] if kind=='touchEnd' else [{'x':x1,'y':y1,'id':1}]})
  finger('touchStart',x,y);p.wait_for_timeout(50);finger('touchMove',x-36,y+56)
  p.wait_for_function("()=>state.zone==='village'",timeout=9000);finger('touchEnd')
  after=p.evaluate(STATE);record['actualTouchPortal']={'before':again,'after':after}
  assert after['zone']=='village' and after['sq']==before and after['side']=='moss' and after['coins']==money,after
  p.screenshot(path=out/'village-after.jpg',quality=85)
 assert not errors,errors
 (out/'kanit.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
 print(width,mode,observed['overlap'],observed['portalSample']['world'],free['overlap'],free['portalSample']['world'],record.get('actualTouchPortal',{}).get('after',{}).get('zone'))
 c.close()
