"""Reference lobby V2: selection is read-only; reuse existing admission and combat handlers."""
from pathlib import Path
import hashlib,sys
raw=Path(sys.argv[1]).read_bytes();s=raw.decode('utf-8')
assert 'id="km-ref-ui-xp"' in s and 'async function km364Transfer' in s
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a))
 s=s.replace(a,b,1)
rep("km3124Category=function(key,index=0){if(!['boss','dungeon','arena'].includes(key))","km3124Category=function(key,index=0){if(key==='boss'&&index===0){km3124Parent=null;return km27Menu('1')}if(!['boss','dungeon','arena'].includes(key))")
rep("['Tek oyuncu',['boss']],['Ortak savaş',['worldboss','guildboss']]","['Boss lobisi',['boss']],['Diğer bosslar',['worldboss','guildboss']]")
rep("else if(key==='arena'&&items.length===1)","else if(key==='boss'&&index===1){const w=km3103Wallet(state);html=`<div class=\"km3126wallet\"><span>BİLET <b>${w.tickets}/6</b></span><span>YENİLEME <b>${w.cards}</b></span></div><div class=\"km3126bosslist\">${KM3126_BOSS.map(km3126BossCard).join('')}</div><div class=\"km3126grid\">${items.map(e=>km3126Tile(e,key)).join('')}</div>`}\n else if(key==='arena'&&items.length===1)")
start=s.index('function km27Menu(tab=km27Tab)')
end=s.index('setInterval(()=>{try{const els=document.querySelectorAll(\'.km27cd\')',start)
old=s[start:end]
# Reuse original callbacks for region admission, battle, refresh card and leave verbatim.
handlers=old[old.index(" body.querySelectorAll('[data-km27reg]')"):]
assert handlers.endswith('}\n')
new=r'''let kmRefBossRegion={'1':1,'2':1},kmRefBossPick={};
function kmRefBossLoot(d){
 if(!d.bz){const l=km3107Loot(d);return {gold:l.gold,dust:l.dust,gear:'Çırak Miğferi',extra:[]}}
 const l=KM27_LOOT[d.bz];return {gold:Math.floor(d.level*l.gold),dust:l.mb+Math.floor(d.level/50)*l.m50,gear:'%'+l.gear+' ekipman · R'+km3163Tier(d.level),extra:d.bz==='2'?(KM29_B2X[d.fam]||[]).map(k=>KM29_MAT[k]+' %'+l.ex):[]};
}
function km27Menu(tab=km27Tab){
 if(km388Run||km390Entering||km395Suspended())return;
 if(!['1','2','3'].includes(tab))tab='1';
 km27Tab=tab;const body=$('modalBody'),el=$('modal');state.paused=true;km395Release();
 el.classList.remove('hidden','km364open');el.classList.add('km3106open');
 body.classList.remove('km364','worldpanel','rewardPanel');body.classList.add('km3106body');
 const now=Date.now(),st=km27St(),w=km3103Wallet(state,now),N=n=>Number(n).toLocaleString('tr-TR'),ses=tab==='3'?null:km27Ses(tab,now),reg=tab==='3'?1:(ses?.reg||kmRefBossRegion[tab]||1),R=KM27_REG[reg-1];
 const defs=tab==='3'?[KM388_DUNGEON,...KM27_DEFS.filter(d=>d.bz==='3')]:KM27_DEFS.filter(d=>d.bz===tab&&d.region===reg);
 const d=defs.find(x=>x.id===kmRefBossPick[tab])||defs[0],fee=tab==='1'?km27Fee(reg):0,left=tab==='2'?km27B2Left(now):tab==='3'?km3101Status(KM388_DUNGEON,state.bossLife,now).remaining:null;
 const cap=tab==='2'?KM27.b2[Math.min(7,km27Vip())]:KM388_DUNGEON.daily;
 const regionLocked=tab!=='3'&&km27RegLocked(R),ready=d?km3101Status(d,state.bossLife,now):null,access=d?km3102Access(d,state,now):null;
 const tabs=[['1','EKİPMAN'],['2','GELİŞİM'],['3','KİŞİSEL']].map(([k,n])=>`<button class="km27tab${k===tab?' on':''}" data-km27tab="${k}" aria-pressed="${k===tab}">${n}</button>`).join('');
 const regions=tab==='3'?'':`<div class="kmRefBossRegions">${KM27_REG.map(r=>`<button data-kmref-region="${r.n}" aria-pressed="${reg===r.n}" ${ses&&ses.reg!==r.n?'disabled':''}>${r.n}<small>${r.peri?'Peri':r.min+'–'+r.max}</small></button>`).join('')}</div>`;
 const status=x=>{const a=km3101Status(x,state.bossLife,now);if(tab==='3'){const ac=km3102Access(x,state,now);if(ac.locked)return 'Sv '+x.level+' / görev gerekli';if(ac.rollback)return 'Saat kontrolü';if(!ac.ticketOK)return 'Bilet yetersiz';if(!ac.remaining)return 'Hak bitti';}else if(regionLocked)return 'Bölge kilitli';if(a.rollback)return 'Saat kontrolü';if(a.cooldown>0)return '<span class="km27cd" data-km27at="'+(now+a.cooldown*1000)+'">'+km27Fmt(a.cooldown)+'</span>';return 'Hazır';};
 const loot=d?kmRefBossLoot(d):null;
 const hero=d?`<div class="kmRefBossHero"><canvas id="kmRefBossPortrait" width="128" height="160" aria-label="${d.name}"></canvas><div><small>${tab==='3'?'KİŞİSEL BOSS':R.name}</small><b>${d.name}</b><span>Sv ${d.level} · ${km3102Time(d.time)} savaş</span><span>${status(d)}</span>${d.respawn?'<span>Yenilenme: '+Math.round(d.respawn/60)+' dk</span>':''}</div></div><div class="kmRefBossLoot"><small>GARANTİ GANİMET</small><div>◆ ${N(loot.gold)} altın · ❖ ${loot.dust} toz</div><small>${d.bz?'OLASI GANİMET':'EKİPMAN ÖDÜLÜ'}</small><div>${loot.gear}${loot.extra.length?' · '+loot.extra.join(' · '):''}</div></div>`:`<div class="kmRefBossHero"><div><b>${R.name}</b><span>${R.peri?'Peri 1–100':'Sv '+R.min+'–'+R.max}</span><span>Bu bölgede henüz boss bulunmuyor.</span></div></div>`;
 const list=defs.map(x=>`<button class="kmRefBossItem" data-kmref-pick="${x.id}" aria-pressed="${d?.id===x.id}"><canvas width="48" height="58" aria-label=""></canvas><div><b>${x.name.replace(' · Kişisel','')}</b><small>Sv ${x.level} · ${status(x)}</small></div></button>`).join('');
 const rules=tab==='1'?'Günlük sınır yok. Bölgeye girişte ücret bir kez ödenir; VIP yalnız ücret muafiyeti sağlar.':tab==='2'?'Tüm gelişim bölgelerinde ortak günlük hak: VIP0–3: 2, VIP4–5: 3, VIP6–7: 4. Ekipman zindanıyla paylaşılmaz.':'Günde '+KM388_DUNGEON.daily+' ortak hak. Her giriş '+KM3103_COST+' bilet + 1 hak. VIP ek hakkı yok.';
 let action='',hint='';
 if(tab==='3'){action=d?`<button class="primary" data-km27go="${d.id}" ${access.allowed?'':'disabled'}>MÜCADELE ET</button>`:'';hint='Hak '+left+'/'+cap+' · Bilet '+w.tickets;}
 else if(ses){hint='Açık bölge '+ses.reg+(tab==='2'?' · Hak '+left+'/'+cap:' · Ödenen '+N(ses.fee)+' altın');action=d?`<button class="primary" data-km27go="${d.id}" ${access.allowed?'':'disabled'}>MÜCADELE ET</button>${ready.cooldown>0&&w.cards>0&&!ready.rollback?`<button class="outlined" data-km27card="${d.id}">YENİLE (1 KART)</button>`:''}`:'';action+='<button class="outlined" id="km27Leave">BÖLGEDEN ÇIK</button>'}
 else {hint=tab==='1'?'Bölge ücreti: '+(fee?N(fee)+' altın':'Ücretsiz'):'Hak '+left+'/'+cap+' · Giriş: 1 hak';action=`<button class="primary" data-km27reg="${reg}" ${!d||regionLocked||(tab==='1'?state.coins<fee:left<1)?'disabled':''}>BÖLGEYE GİR</button>`;}
 const log=st.log.slice(-5).reverse().map(x=>`<p class="km27log">${new Date(x.t).toLocaleTimeString('tr-TR',{hour:'2-digit',minute:'2-digit'})} · ${km364Escape(x.b)} · +${x.g} altın +${x.d} toz${x.i?' · '+km364Escape(x.i):''}</p>`).join('')||'<p>Henüz ganimet yok.</p>';
 body.innerHTML=`<div class="kmRefBoss"><div class="km3106head"><h1>BOSS LOBİSİ</h1><button id="km3114HubBack" aria-label="Zindan merkezine dön">‹</button><button id="km3106Close" aria-label="Oyuna dön">×</button></div><p class="km27wallet">◆ ${N(state.coins)} · ❖ ${N(state.materials)} · Bilet ${w.tickets} · Kart ${w.cards}</p><div class="kmRefBossScroll">${hero}<div class="kmRefBossList">${list}</div><details class="kmRefBossLog"><summary>Kurallar</summary><p>${rules}</p></details><details class="kmRefBossLog"><summary>Son ganimet</summary>${log}</details></div><div class="kmRefBossFoot">${regions}<p class="kmRefBossHint">${hint}</p><div class="kmRefBossActions">${action}</div><div class="km27tabs" role="tablist">${tabs}</div><button class="outlined" id="kmRefBossOther">DİĞER BOSSLAR</button></div></div>`;
 $('km3106Close').onclick=closeModal;$('km3114HubBack').onclick=()=>km3106Menu('dungeon');$('kmRefBossOther').onclick=()=>km3124Category('boss',1);
 body.querySelectorAll('[data-km27tab]').forEach(b=>b.onclick=()=>km27Menu(b.dataset.km27tab));
 body.querySelectorAll('[data-kmref-region]').forEach(b=>b.onclick=()=>{kmRefBossRegion[tab]=Number(b.dataset.kmrefRegion);delete kmRefBossPick[tab];km27Menu(tab)});
 body.querySelectorAll('[data-kmref-pick]').forEach(b=>{const def=defs.find(x=>x.id===b.dataset.kmrefPick);km3106Portrait({...def,kind:def.visual||def.kind},b.querySelector('canvas'));b.onclick=()=>{kmRefBossPick[tab]=def.id;km27Menu(tab)}});
 if(d)km3106Portrait({...d,kind:d.visual||d.kind},$('kmRefBossPortrait'));
'''
s=s[:start]+new+handlers+s[end:]
css="""<style id="km-ref-ui-boss">
#modalBody:has(.kmRefBoss){overflow:hidden!important}
#modalBody .kmRefBoss{display:flex;flex-direction:column;max-height:calc(100dvh - 100px);min-height:0;gap:5px}
.kmRefBoss .km3106head{flex-shrink:0;margin:0!important}.kmRefBoss .km3106head h1{font-size:19px!important}
.kmRefBoss .km3106head button{min-width:44px;min-height:44px}.kmRefBoss .km27wallet{margin:0!important;font-size:11px!important;text-align:center}
.kmRefBossScroll{min-height:0;overflow:auto;overscroll-behavior:contain}
.kmRefBossHero{display:flex;align-items:center;gap:8px;padding:6px;border:1px solid #94794e;background:#29231e;border-radius:6px}.kmRefBossHero canvas{width:76px;height:88px;flex-shrink:0}.kmRefBossHero div{display:grid;gap:4px;min-width:0}.kmRefBossHero b{font-size:16px;color:#f5d38b}.kmRefBossHero span,.kmRefBossHero small{font-size:11px;line-height:1.3}
.kmRefBossLoot{display:grid;gap:3px;padding:7px;margin:4px 0;border:1px solid #94794e;border-radius:5px;font-size:12px}.kmRefBossLoot small{font-size:10px;color:#e7bd78}
.kmRefBossList{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:4px}.kmRefBossItem{display:flex;align-items:center;min-width:0;min-height:55px;gap:4px;text-align:left;padding:4px!important;border:1px solid #84704c!important;background:#302822!important;color:#f5e5c5!important;border-radius:5px}.kmRefBossItem[aria-pressed=true]{border-color:#e8bd68!important;background:#514024!important}.kmRefBossItem canvas{width:32px;height:40px;flex-shrink:0}.kmRefBossItem div{min-width:0;display:grid;gap:2px}.kmRefBossItem b{font-size:11px;line-height:1.2;overflow-wrap:anywhere}.kmRefBossItem small{font-size:10px;line-height:1.2}
.kmRefBossLog{margin:4px 0;padding:0 7px;border:1px solid #94794e;border-radius:5px}.kmRefBossLog summary{min-height:44px;align-content:center;cursor:pointer;font-size:12px}.kmRefBossLog p{font-size:11px;line-height:1.4}
.kmRefBossFoot{flex-shrink:0;display:grid;gap:4px}.kmRefBossRegions{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:3px}.kmRefBossRegions button{min-height:44px;min-width:44px;padding:2px!important;font-size:12px!important}.kmRefBossRegions small{display:block;font-size:8px;white-space:nowrap}.kmRefBossRegions button[aria-pressed=true]{border-color:#e8bd68!important;background:#514024!important}
.kmRefBossHint{margin:0!important;text-align:center;font-size:12px;font-weight:bold}.kmRefBossActions{display:flex;gap:4px;flex-wrap:wrap}.kmRefBossActions button{flex:1 1 120px;min-height:44px;margin:0!important}.kmRefBossFoot .km27tabs{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr));gap:4px;margin:0!important}.kmRefBossFoot .km27tabs button,#kmRefBossOther{min-height:44px;width:100%;margin:0!important;font-size:12px!important}
#modalBody.km3106body:has(.kmRefBoss) .kmRefBoss .km3106head{margin:0!important;padding:0!important;min-width:0;width:100%;box-sizing:border-box}
#modalBody.km3106body:has(.kmRefBoss) .kmRefBoss .km3106head h1{min-width:0;flex:1;overflow-wrap:anywhere}
#modalBody.km3106body:has(.kmRefBoss) .kmRefBossActions button{min-height:44px!important;height:auto!important;box-sizing:border-box}
#modalBody.km3106body:has(.kmRefBoss) .kmRefBossScroll{min-width:0;overflow-x:hidden}
#modalBody.km3106body:has(.kmRefBoss) .kmRefBossFoot{min-width:0}
/* Visual audit: keep readable foregrounds independent of inherited parchment theme. */
#modalBody .kmRefBossHero{color:#f5e5c5!important;min-width:0}
#modalBody .kmRefBossHero span,#modalBody .kmRefBossHero small{color:#f5e5c5!important;font-size:12px!important;line-height:1.35!important}
#modalBody .kmRefBossHero b{color:#ffe0a0!important}
#modalBody .kmRefBossLoot{background:#f0e4cf;color:#30251b!important}
#modalBody .kmRefBossLoot small{color:#65431d!important;font-size:11px!important;font-weight:700}
#modalBody .kmRefBossItem small{color:#f5e5c5!important;font-size:11px!important}
#modalBody .kmRefBossRegions button{color:#fff!important;background:#554a3e!important}
#modalBody .kmRefBossRegions button[aria-pressed=true]{background:#72501e!important}
#modalBody .kmRefBossRegions button:disabled{background:#d6cdbd!important;color:#655e54!important;opacity:1!important}
#modalBody .kmRefBossScroll{scrollbar-width:thin;scrollbar-color:#987542 #e9d9bf}
#modalBody .kmRefBoss .kmRefBossHero canvas{width:88px;height:110px;object-fit:contain}
#modalBody .kmRefBossRegions{display:flex!important;overflow-x:auto;gap:4px;padding:2px 0;scrollbar-width:thin}
#modalBody .kmRefBossRegions button{flex:0 0 58px;min-width:58px;min-height:44px!important}
#modalBody .kmRefBossRegions small{font-size:10px!important}
#modalBody .kmRefBossFoot{gap:4px}
#modalBody .kmRefBoss .km3106head button#km3114HubBack{font-size:24px!important;color:#fff!important}
</style>"""
rep('</head>',css+'</head>')
out=s.encode();Path(sys.argv[2]).write_bytes(out);print('Boss lobby SHA256',hashlib.sha256(out).hexdigest())
