"""Reference UI system 03, only dungeon categories and tower layout."""
from pathlib import Path
import sys,hashlib
raw=Path(sys.argv[1]).read_bytes();s=raw.decode('utf-8')
assert 'id="km-ref-ui-boss"' in s and 'id="km-ref-ui-xp"' in s
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:120],s.count(a))
 s=s.replace(a,b,1)
# Keep original dungeon routing and status; move tab selection below contents.
a='body.innerHTML=`<section class="km3126screen" data-domain="${key}">${km3126Head(g,index)}${html}<button class="outlined" id="km3122Back">OYUNA DÖN</button></section>`;'
assert s.count(a)==1
s=s.replace(a,'''body.innerHTML=key==='dungeon'?`<section class="km3126screen kmRefDungeon" data-domain="${key}"><div class="km3126head"><div><h1>ZİNDANLAR</h1><small>Sv ${state.level} · Güç ${km324Power()}</small></div><button id="km3122Close" aria-label="Oyuna dön">×</button></div><div class="kmRefDungeonScroll">${html}</div><div class="kmRefDungeonFoot"><div class="km3126tabs" role="tablist">${g.tabs.map(([t],i)=>`<button role="tab" data-km3124-tab="${i}" aria-selected="${i===index}">${['TEK OYUNCU','KULE / DALGA','TAKIM'][i]}</button>`).join('')}</div><button class="outlined" id="km3122Back">OYUNA DÖN</button></div></section>`:`<section class="km3126screen" data-domain="${key}">${km3126Head(g,index)}${html}<button class="outlined" id="km3122Back">OYUNA DÖN</button></section>`;''',1)
# The tower's soldiers use a different atlas from giant bosses. Reuse actual art without touching combat.
rep('function km3106Menu(mode,kind=km3106Kind){',"""function kmRefTowerPortrait(def,cv){
 if(!def||!cv)return Promise.resolve(false);
 const v=def.visual||def.kind;
 const cast={'soldier:minion':'kemik-nobetcisi','soldier:rogue':'kule-golge-bicagi','soldier:mage':'kule-run-askeri','tower':'muhur-devi'}[v]||kmCastBossName(v);
 const paint=(im,sx,sy,w,h)=>{
  const tmp=document.createElement('canvas');tmp.width=w;tmp.height=h;const ctx=tmp.getContext('2d');ctx.drawImage(im,sx,sy,w,h,0,0,w,h);
  const px=ctx.getImageData(0,0,w,h).data;let x0=w,y0=h,x1=-1,y1=-1;
  for(let y=0;y<h;y++)for(let x=0;x<w;x++)if(px[(y*w+x)*4+3]>32){x0=Math.min(x0,x);y0=Math.min(y0,y);x1=Math.max(x1,x);y1=Math.max(y1,y)}
  if(x1<x0||y1<y0||!cv.isConnected)return false;
  const bw=x1-x0+1,bh=y1-y0+1,k=Math.min((cv.width-12)/bw,(cv.height-12)/bh),g=cv.getContext('2d');
  g.clearRect(0,0,cv.width,cv.height);g.imageSmoothingEnabled=true;g.imageSmoothingQuality='high';
  g.drawImage(tmp,x0,y0,bw,bh,(cv.width-bw*k)/2,(cv.height-bh*k)/2,bw*k,bh*k);
  cv.dataset.towerModel=v;return true;
 };
 const load=(im,draw)=>new Promise(resolve=>{if(im.complete){resolve(im.naturalWidth?draw():false);return;}im.addEventListener('load',()=>resolve(draw()),{once:true});im.addEventListener('error',()=>resolve(false),{once:true})});
 if(cast&&KM_CAST_ART[cast]){const c=kmCastGet(cast,'idle');return load(c.img,()=>paint(c.img,c.m.w,0,c.m.w,c.m.w))}
 if(v.startsWith('soldier:')){
  const k=v.slice(8),m=KM355_ATLAS[k]?.idle;if(!m)return Promise.resolve(false);
  const im=new Image();im.src=m.src;const w=km09W(m),h=km09H(m);return load(im,()=>paint(im,w*2,0,w,h))
 }
 const im=km3111Model(v,'idle',0,1);return Promise.resolve(paint(im,0,0,im.width,im.height));
}
function km3106Menu(mode,kind=km3106Kind){""")
# Legacy dungeon hub must use the real category rather than duplicate boss shortcuts.
a="if(mode==='dungeon'){\n  const next=km3105Next();"
i=s.index(a);j=s.index("\n }\n if(mode==='tower')",i)
s=s[:i]+"if(mode==='dungeon'){return km3124Category('dungeon',0);"+s[j:]
# Tower: only reposition existing controls. Preserve the drawing, reward and admission callbacks.
a="body.innerHTML=head+`<p class=\"km3106status\" id=\"km3106TowerStatus\"></p>"
b=" $('km3106Challenge').onclick=()=>{const d=km3105Next();if(d)km388Start(d)};"
i=s.index(a);j=s.index(b,i)
s=s[:i]+'''body.innerHTML=`<section class="kmRefTower">`+head+`<div class="kmRefTowerTop"><div class="kmRefTowerHero"><canvas id="kmRefTowerPortrait" width="128" height="144" aria-label="Sıradaki kat muhafızı"></canvas><div><small>SIRADAKİ MÜCADELE</small><b>${next?next.guardian:'Kule tamamlandı'}</b><p class="km3106status" id="km3106TowerStatus"></p><div id="km3159PowerInfo" class="km3159power"></div></div></div><div class="kmRefTowerProgress"><span>İlerleme ${km3146Cleared()}/500</span><progress value="${km3146Cleared()}" max="500"></progress></div></div><div class="kmRefTowerScroll"><div class="km3159nav"><button id="km3159Prev" class="outlined" aria-label="Önceki kat grubu">‹</button><b id="km3159Title"></b><button id="km3159Next" class="outlined" aria-label="Sonraki kat grubu">›</button></div><select id="km3161Jump" aria-label="Kat grubu seç">${Array.from({length:50},(_,i)=>`<option value="${i}">Kat ${i*10+1}–${i*10+10}</option>`).join('')}</select><div class="km3106floors" id="km3159Floors"></div><details class="kmRefTowerRewards"><summary>İlk zafer ödülü</summary><div class="km3106card" id="km3159Loot">${next?km3107Tiles(km3107Loot(next))+'<p class="km3106note">Her katın ödülü yalnızca ilk zaferde alınır.</p>':'<p>Bütün kat ödülleri tamamlandı.</p>'}</div></details><div class="km3106card" id="km3159Daily"></div></div><div class="kmRefTowerFoot"><button class="primary" id="km3106Challenge">MÜCADELE ET</button></div></section>`;if(next)kmRefTowerPortrait(next,$('kmRefTowerPortrait'));
'''+s[j:]
# Old draw routine reorders the controls into the old layout. Skip reorder only for the new layout.
rep("if(loot&&challenge){claim.before(loot);$('km3159PowerInfo').after(challenge);}","if(loot&&challenge&&!$('modalBody').querySelector('.kmRefTower')){claim.before(loot);$('km3159PowerInfo').after(challenge);}")
css="""<style id="km-ref-ui-dungeon">
#modalBody:has(.kmRefDungeon),#modalBody:has(.kmRefTower){overflow:hidden!important}
#modalBody .kmRefDungeon,#modalBody .kmRefTower{display:flex;flex-direction:column;gap:6px;min-height:0;max-height:calc(100dvh - 100px);min-width:0}
#modalBody .kmRefDungeon .km3126head,#modalBody .kmRefTower .km3106head{flex-shrink:0;margin:0!important;padding:0!important;width:100%;box-sizing:border-box}
#modalBody .kmRefDungeon .km3126head h1,#modalBody .kmRefTower .km3106head h1{font-size:19px!important;min-width:0}
#modalBody .kmRefDungeon .km3126head button,#modalBody .kmRefTower .km3106head button{min-width:44px!important;min-height:44px!important}
.kmRefDungeonScroll,.kmRefTowerScroll{min-height:0;min-width:0;overflow:auto;overscroll-behavior:contain;scrollbar-width:thin}
#modalBody .kmRefDungeonScroll .km3126grid{display:grid;grid-template-columns:1fr!important;gap:6px}
#modalBody .kmRefDungeonScroll .km3126tile{display:grid;grid-template-columns:42px minmax(0,1fr);text-align:left;gap:3px 8px;min-height:70px;padding:8px!important;color:#f5e5c5!important}
#modalBody .kmRefDungeonScroll .km3126tile .km3126sig{grid-row:1/4;align-self:center;font-size:27px!important}
#modalBody .kmRefDungeonScroll .km3126tile b{font-size:14px!important}
#modalBody .kmRefDungeonScroll .km3126tile small,#modalBody .kmRefDungeonScroll .km3126tile em{font-size:12px!important;line-height:1.3!important;color:#f5e5c5!important}
#modalBody .kmRefDungeonScroll .km3126tile[data-state=ready]{background:#4c3823!important}
#modalBody .kmRefDungeonScroll .km3126tile[data-state=online],#modalBody .kmRefDungeonScroll .km3126tile[data-state=pending]{background:#504a42!important}
.kmRefDungeonFoot,.kmRefTowerFoot{flex-shrink:0;display:grid;gap:5px}
#modalBody .kmRefDungeonFoot .km3126tabs{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4px;margin:0!important}
#modalBody .kmRefDungeonFoot button,#modalBody .kmRefTowerFoot button{min-height:44px!important;height:auto!important;margin:0!important}
#modalBody .kmRefDungeonFoot .km3126tabs button{font-size:11px!important;white-space:normal;padding:4px!important}
#modalBody .kmRefTowerTop{flex-shrink:0;min-width:0}
.kmRefTowerHero{display:flex;gap:8px;align-items:center;padding:6px;background:#30271e;color:#f5e5c5;border-radius:6px}
.kmRefTowerHero canvas{width:70px;height:82px;flex-shrink:0}
.kmRefTowerHero>div{min-width:0;display:grid;gap:3px}
#modalBody .kmRefTowerHero small,#modalBody .kmRefTowerHero p,#modalBody .kmRefTowerHero .km3159power{font-size:11px!important;color:#f5e5c5!important;margin:0!important;padding:0!important;background:none!important;line-height:1.3!important}
#modalBody .kmRefTowerHero b{font-size:14px!important;color:#ffe0a0!important}
#modalBody .kmRefTowerHero{color:#f5e5c5!important}
#modalBody .kmRefTower .km3106head{margin:0!important;padding:0!important;min-width:0}
#modalBody .kmRefTower .km3106head h1{flex:1;overflow-wrap:anywhere}
#modalBody .kmRefTowerScroll .km3146card button{min-height:44px!important}
.kmRefTowerProgress{display:flex;align-items:center;gap:6px;font-size:12px;padding:5px 0}
.kmRefTowerProgress progress{flex:1;min-width:0;accent-color:#986422}
#modalBody .kmRefTowerScroll .km3159nav button,#modalBody .kmRefTowerScroll select,#modalBody .kmRefTowerScroll #km3159Claim{min-height:44px!important}
#modalBody .kmRefTowerScroll .km3106floors{max-height:none!important;overflow:visible!important}
#modalBody .kmRefTowerScroll .km3106floor{min-width:0;gap:3px;font-size:11px!important;padding:6px!important}
.kmRefTowerRewards{border:1px solid #9c7943;border-radius:5px;margin:4px 0}
.kmRefTowerRewards summary{min-height:44px;padding:0 8px;align-content:center;cursor:pointer;font-size:13px}
/* Explicit foreground/background pairs: the old theme overrides button text and gradients. */
#modalBody .kmRefDungeon .kmRefDungeonScroll button.km3126tile{background:#4b392b!important;background-image:none!important;color:#fff4e2!important;opacity:1!important}
#modalBody .kmRefDungeon .kmRefDungeonScroll button.km3126tile[data-state=pending],#modalBody .kmRefDungeon .kmRefDungeonScroll button.km3126tile[data-state=online]{background:#514b43!important;background-image:none!important;border-color:#ac9c85!important}
#modalBody .kmRefDungeon .kmRefDungeonScroll button.km3126tile[data-state=ready]{background:#3f4932!important;background-image:none!important;border-color:#a6d9a0!important}
#modalBody .kmRefDungeon .kmRefDungeonScroll button.km3126tile b{color:#fff4e2!important}
#modalBody .kmRefDungeon .kmRefDungeonScroll button.km3126tile small,#modalBody .kmRefDungeon .kmRefDungeonScroll button.km3126tile em{color:#f6ead8!important;opacity:1!important}
#modalBody .kmRefDungeon .kmRefDungeonScroll button.km3126tile .km3126sig{color:#ffe0a0!important}
#modalBody .kmRefTowerHero canvas{width:88px;height:100px;object-fit:contain}
</style>"""
rep('</head>',css+'</head>')
out=s.encode();Path(sys.argv[2]).write_bytes(out);print('Dungeon and tower UI SHA256',hashlib.sha256(out).hexdigest())
