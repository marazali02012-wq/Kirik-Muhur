"""Inventory reference layout; moves only existing nodes, preserves every data ID and callback."""
from pathlib import Path
import sys,hashlib
s=Path(sys.argv[1]).read_text(encoding='utf-8')
assert 'id="km-ref-ui-dungeon"' in s and 'async function km364Transfer' in s
a='// Preserve every item button, index, handler, capacity and lock hint; style only.\nreturn result;};'
assert s.count(a)==1
s=s.replace(a,'''// Keep original nodes and handlers, fix the narrow navigation and capacity/scroll hierarchy.
const scroll=body.querySelector('.km364body');
if(scroll&&nav){
 body.dataset.refInventory=km364Page;
 const foot=scroll.querySelector('.km364foot');
 if(foot)nav.before(foot);
 for(const b of nav.querySelectorAll('button')){b.setAttribute('aria-current',b.classList.contains('on')?'page':'false');}
 // Keep the ten original equipment slots and their handlers, but give inventory priority.
 if(km364Page==='bag'){
  const slots=[...body.querySelectorAll('.km364slot')];
  if(slots.length===10){
   let hero=slots[0].parentElement;
   while(hero&&hero!==body&&!slots.every(e=>hero.contains(e)))hero=hero.parentElement;
   if(hero&&hero!==body&&hero!==scroll&&!hero.querySelector('.km364grid,.km364tabs,.km364nav,.km364foot')){
    const group=document.createElement('details');group.className='kmRefInventoryCharacter';
    const summary=document.createElement('summary');summary.textContent='Karakter ve kuşanılan ekipman';
    hero.before(group);group.append(summary,hero);
   }
  }
 }
 if(km364Page==='depot'){
  const grids=scroll.querySelectorAll('.km364grid');
  for(const g of grids){g.setAttribute('aria-label',g.dataset.grid==='depot'?'Depo yuvaları':'Çanta yuvaları');g.tabIndex=0;}
 }
}
return result;};''',1)
# Exact original rank markup; override the legacy cascade at the source, leaving data-km-s on cell.
a='<small>${d.slot?\'R\'+(d.tier||1)+(km3164Star(d)?\' · \'+kmGearPips(d):\'\'):\'Görev\'}</small>'
# Python quoting: use an exact substring in a double-quoted string.
a="<small>${d.slot?'R'+(d.tier||1)+(km3164Star(d)?' · '+kmGearPips(d):''):'Görev'}</small>"
b=a.replace('<small>','<small style="background:#30251c!important;color:#fff2cc!important;text-shadow:none!important;opacity:1!important">',1)
assert s.count(a)==1
s=s.replace(a,b,1)
a='</head>';assert s.count(a)==1
css="""<style id="km-ref-ui-inventory">
#modalBody.km231inventory{min-width:0}
/* Keep the same mobile panel width for all inventory tabs, including empty quest and mail. */
@media (max-width:480px){#app #modal #modalBody.km231inventory{box-sizing:border-box!important;width:calc(100vw - 4px)!important;min-width:calc(100vw - 4px)!important;max-width:calc(100vw - 4px)!important}}
#modalBody.km231inventory .km364head{min-height:44px!important;height:auto!important;justify-content:space-between!important;padding:4px 8px!important}
#modalBody.km231inventory .km364head button{min-width:44px!important;min-height:44px!important}
#modalBody.km231inventory .km364nav{width:100%!important;display:grid!important;grid-template-columns:repeat(5,minmax(0,1fr));gap:3px!important;padding:4px!important;box-sizing:border-box}
#modalBody.km231inventory .km364nav button{min-height:48px!important;max-width:none!important;min-width:0!important;width:100%!important;padding:3px 0!important;white-space:nowrap!important;overflow-wrap:normal!important;font-size:11px!important;line-height:1.15!important}
#modalBody.km231inventory .km364nav button span{white-space:nowrap!important;overflow-wrap:normal!important;font-size:11px!important}
#modalBody.km231inventory .km364body{min-width:0;gap:5px!important;padding:5px 7px!important}
#modalBody.km231inventory .km364tabs{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr));gap:3px!important;flex-shrink:0}
#modalBody.km231inventory[data-ref-inventory=depot] .km364tabs{grid-template-columns:repeat(2,minmax(0,1fr))}
#modalBody.km231inventory .km364tabs button{min-height:44px!important;min-width:0!important;white-space:normal!important}
#modalBody.km231inventory .km364grid{grid-template-columns:repeat(6,minmax(0,1fr));gap:3px!important;padding:4px!important;min-width:0;scrollbar-width:thin}
#modalBody.km231inventory .km364grid .km364cell{min-width:0!important;box-sizing:border-box}
#modalBody.km231inventory .km364grid .km364cell.full small{font-size:9px!important;background:#211b18c9;border-radius:2px;padding:1px 2px;color:#fff2cc!important;text-shadow:none!important}
#modalBody.km231inventory .km364grid .km364cell.full[data-km-s] small{color:var(--km-s)!important}
#modalBody.km231inventory .km200cap{padding:5px 7px!important;line-height:1.3;flex-shrink:0}
#modalBody.km231inventory .km200cap small{font-size:11px!important}
#modalBody.km231inventory .km364foot{flex:none;display:grid!important;grid-template-columns:minmax(0,1fr) auto auto;gap:4px!important;padding:4px 7px!important;margin:0!important;min-height:44px!important}
#modalBody.km231inventory .km364foot span{min-width:0;font-size:11px!important;line-height:1.3!important}
#modalBody.km231inventory .km364foot button{min-height:44px!important;padding:4px 7px!important;min-width:54px!important}
#modalBody.km231inventory[data-ref-inventory=depot] .km364body{overflow:auto!important}
#modalBody.km231inventory[data-ref-inventory=depot] .km364grid{flex:1 0 100px!important;min-height:100px!important;max-height:29dvh!important;overflow-y:auto!important}
#modalBody.km231inventory[data-ref-inventory=mail] .km364body{overflow:auto!important}
#modalBody.km231inventory .km200mailrow{min-height:58px;flex-shrink:0}
#modalBody.km231inventory .km200mailrow button{min-height:44px!important;min-width:44px!important}
#modalBody.km231inventory .km364detail .acts button{min-height:44px!important}
/* Visual acceptance fixes: explicit contrast, matching parchment panel and legible item rank. */
#modal #modalBody.km231inventory .km364detail{background:#f0e5d1!important;background-image:none!important;border:2px solid #967547!important;border-image:none!important;color:#30251c!important;box-sizing:border-box;max-width:calc(100% - 16px);max-height:calc(100dvh - 100px);overflow:auto}
#modal #modalBody.km231inventory .km364detail :is(h2,.info,.muted,.sep,.km3128compare,.km3128compare b,.km3128compare span,.km3128compare small){color:#30251c!important;text-shadow:none!important}
#modal #modalBody.km231inventory .km364detail h2{font-size:18px!important;line-height:1.3!important}
#modal #modalBody.km231inventory .km364detail :is(.info,.muted,.km3128compare small){font-size:12px!important;line-height:1.45!important}
#modal #modalBody.km231inventory .km364detail .km3128compare{background:#e3d2b6!important;border-color:#967547!important}
#modal #modalBody.km231inventory .km364detail .km-g01-gem{background:#dcebd9!important;color:#233e2a!important;white-space:normal!important;line-height:1.4!important}
#modal #modalBody.km231inventory .km364detail .acts{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr));gap:5px}
#modal #modalBody.km231inventory .km364detail .acts button{min-height:44px!important;color:#30251c!important}
#modal #modalBody.km231inventory .km364grid .km364cell.full small{background:#30251c!important;color:#fff2cc!important;font-size:10px!important;text-shadow:none!important}
#modal #modalBody.km231inventory .km364foot{padding-inline:7px!important;color:#30251c!important}
#modal #modalBody.km231inventory .km364grid .km364cell.km200locked{color:#e7d5b6!important;background:#4b453e!important}
/* The existing #app inventory theme has two :not() selectors and wins against lower-specificity rules. */
#app #modal:not(.km3114home):not(.km329create) #modalBody.km231inventory .km364grid .km364cell.full small{background:#30251c!important;background-image:none!important;color:#fff2cc!important;text-shadow:none!important;opacity:1!important}
#app #modal:not(.km3114home):not(.km329create) #modalBody.km231inventory .km364detail .info .km-g01-gem{display:inline-block;background:#dcebd9!important;background-image:none!important;color:#233e2a!important;text-shadow:none!important;opacity:1!important;padding:2px 4px;border-radius:3px}
#app #modal:not(.km3114home):not(.km329create) #modalBody.km231inventory .km364detail .acts button{background:#51402f!important;background-image:none!important;color:#fff4d6!important;text-shadow:none!important;min-height:44px!important}
#app #modal:not(.km3114home):not(.km329create) #modalBody.km231inventory .km364detail .acts button:disabled{background:#d1c4ad!important;color:#514438!important;opacity:1!important}
/* Popup action labels: win the legacy item-detail cascade, including WebKit text fill. */
#app #modal #modalBody.km231inventory .km364detail .acts button:not(#km-ref-unused):not(:disabled){background:#51402f!important;background-image:none!important;color:#fff4d6!important;-webkit-text-fill-color:#fff4d6!important;opacity:1!important;text-shadow:none!important;min-height:44px!important;min-width:44px!important}
#app #modal #modalBody.km231inventory .km364detail .acts button:not(#km-ref-unused):disabled{background:#d1c4ad!important;background-image:none!important;color:#514438!important;-webkit-text-fill-color:#514438!important;opacity:1!important;text-shadow:none!important;min-height:44px!important;min-width:44px!important}
#app #modal #modalBody.km231inventory .km364detail .acts button:not(#km-ref-unused) *{color:inherit!important;-webkit-text-fill-color:inherit!important;text-shadow:none!important}
/* Bag-first hierarchy: character is still accessible, but no longer occupies the default bag viewport. */
#app #modal #modalBody.km231inventory .kmRefInventoryCharacter{flex:0 0 auto!important;min-width:0!important;width:100%;margin:0!important;padding:0!important;border:1px solid #967547;background:#eee1c9;box-sizing:border-box}
#app #modal #modalBody.km231inventory .kmRefInventoryCharacter summary{cursor:pointer;min-height:44px;box-sizing:border-box;padding:12px 9px;color:#30251c!important;font-size:13px!important;font-weight:700;line-height:20px;text-shadow:none!important}
#app #modal #modalBody.km231inventory .kmRefInventoryCharacter:not([open])>:not(summary){display:none!important}
#app #modal #modalBody.km231inventory[data-ref-inventory=bag] .km364body{flex:1 1 auto!important;min-height:0!important}
#app #modal #modalBody.km231inventory[data-ref-inventory=bag] .km364grid{flex:1 1 auto!important;min-height:100px!important;max-height:none!important;overflow-y:auto!important;align-content:start}
</style>"""
s=s.replace(a,css+a,1)
out=s.encode('utf-8');Path(sys.argv[2]).write_bytes(out);print('Inventory UI SHA256',hashlib.sha256(out).hexdigest())
