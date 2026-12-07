"""Boss UI only; preserve all original boss admission, cost, rights and combat handlers."""
from pathlib import Path
import sys,hashlib
raw=Path(sys.argv[1]).read_bytes();s=raw.decode('utf-8')
assert 'id="km-ref-ui-xp"' in s
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a))
 s=s.replace(a,b,1)
# Default Boss menu routes to existing B1/B2/B3. Legacy local and online entries stay available.
rep("km3124Category=function(key,index=0){if(!['boss','dungeon','arena'].includes(key))", "km3124Category=function(key,index=0){if(key==='boss'&&index===0){km3124Parent=null;return km27Menu('1')}if(!['boss','dungeon','arena'].includes(key))")
# Keep the three existing legacy local bosses reachable alongside unchanged online tab.
rep("else if(key==='arena'&&items.length===1)", "else if(key==='boss'&&index===1){const w=km3103Wallet(state);html=\x60<div class=\"km3126wallet\"><span>BİLET <b>${w.tickets}/6</b></span><span>YENİLEME <b>${w.cards}</b></span></div><div class=\"km3126bosslist\">${KM3126_BOSS.map(km3126BossCard).join('')}</div><div class=\"km3126grid\">${items.map(e=>km3126Tile(e,key)).join('')}</div>\x60}\n else if(key==='arena'&&items.length===1)")
rep("['Tek oyuncu',['boss']],['Ortak savaş',['worldboss','guildboss']]", "['Boss zindanları',['boss']],['Diğer bosslar',['worldboss','guildboss']]")
# Rearrange existing zone markup into header + scrollable region list + lower categories.
rep("let h=\x60<div class=\"km3106head\"><h1>BOSS ZİNDANLARI</h1><button id=\"km3114HubBack\" aria-label=\"Zindan merkezine dön\">‹</button><button id=\"km3106Close\" aria-label=\"Oyuna dön\">×</button></div><div class=\"km27tabs\" role=\"tablist\">${tabs}</div><p class=\"km27wallet\">◆ ${N(state.coins)} altın · ❖ ${N(state.materials)} ruh tozu · VIP ${km27Vip()} (yerel)</p>\x60;", "let h=\x60<div class=\"kmRefBoss\"><div class=\"km3106head\"><h1>BOSS ZİNDANLARI</h1><button id=\"km3114HubBack\" aria-label=\"Zindan merkezine dön\">‹</button><button id=\"km3106Close\" aria-label=\"Oyuna dön\">×</button></div><p class=\"km27wallet\">◆ ${N(state.coins)} altın · ❖ ${N(state.materials)} ruh tozu · VIP ${km27Vip()} (yerel)</p><div class=\"kmRefBossScroll\">\x60;")
rep("h+=\x60<h3>Son ganimet</h3>\x60+", "h+=\x60<details class=\"kmRefBossLog\"><summary>Son ganimet</summary>\x60+")
rep("body.innerHTML=h;$('km3106Close').onclick=closeModal;$('km3114HubBack').onclick=()=>km3106Menu('dungeon');", "body.innerHTML=h+\x60</details></div><div class=\"kmRefBossFoot\"><div class=\"km27tabs\" role=\"tablist\">${tabs}</div><button class=\"outlined\" id=\"kmRefBossOther\">DİĞER BOSSLAR</button></div></div>\x60;$('km3106Close').onclick=closeModal;$('km3114HubBack').onclick=()=>km3106Menu('dungeon');$('kmRefBossOther').onclick=()=>km3124Category('boss',1);")
css="""
<style id="km-ref-ui-boss">
#modalBody:has(.kmRefBoss){overflow:hidden!important}
#modalBody .kmRefBoss{display:flex;flex-direction:column;max-height:calc(100dvh - 100px);min-height:0;gap:6px}
#modalBody .kmRefBoss .km3106head{flex-shrink:0;margin:0!important}
#modalBody .kmRefBoss .km3106head h1{font-size:19px!important;min-width:0}
#modalBody .kmRefBoss .km3106head button{min-width:44px;min-height:44px}
#modalBody .kmRefBoss .km27wallet{margin:0!important;padding:7px 5px!important;font-size:11px!important;text-align:center}
#modalBody .kmRefBossScroll{overflow:auto;min-height:0;overscroll-behavior:contain}
#modalBody .kmRefBossScroll .km3106note{font-size:12px!important;line-height:1.4;margin:5px 0!important}
#modalBody .kmRefBossScroll .km27card{padding:7px!important;gap:6px!important;margin:4px 0!important;min-height:52px}
#modalBody .kmRefBossScroll .km27card>div{min-width:0;flex:1}
#modalBody .kmRefBossScroll .km27card small{white-space:normal;overflow-wrap:anywhere;font-size:11px!important;line-height:1.35}
#modalBody .kmRefBossScroll .km27card button{min-width:48px;min-height:44px;flex-shrink:0}
#modalBody .kmRefBossLog{margin:7px 0;padding:0 7px;border:1px solid #9c7943;border-radius:5px}
#modalBody .kmRefBossLog summary{min-height:44px;align-content:center;cursor:pointer}
#modalBody .kmRefBossFoot{flex-shrink:0;display:grid;gap:5px}
#modalBody .kmRefBossFoot .km27tabs{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr));gap:4px;margin:0!important}
#modalBody .kmRefBossFoot .km27tabs button,#modalBody #kmRefBossOther{min-height:44px;width:100%;margin:0!important}
</style>
"""
rep('</head>',css+'</head>')
out=s.encode();Path(sys.argv[2]).write_bytes(out);print('Boss UI SHA256',hashlib.sha256(out).hexdigest())
