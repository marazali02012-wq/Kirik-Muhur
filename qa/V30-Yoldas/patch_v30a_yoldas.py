"""V30a (TASLAK O41): pet / binek / kanat uzun soluklu gelişim. V29d (3bdb8a39…) üzerine.
Kök neden: KM334_CMAX=10 ve KM3134_MAX=10 sabit; Sv10 civarında yoldaş/kanat gelişimi tamamen bitiyordu.
Kural:
  * Mutlak tavan 100. Açık tavan = clamp(floor(Sv/5), 10, 100): Sv50→10 … Sv250→50 … Sv500→100.
  * Evrim kapısı: 10,20,…,90. seviyeden çıkarken 3·evre adet öz (pet_evo / mount_evo / wing_essence) tüketilir (toplam 135).
  * Sv1–9 maliyet, bonus ve öz-yerine-toz kuralı V29d ile AYNI (eski denge korunur).
  * 10+ maliyet: altın 40·l·(1+⌊l/10⌋), toz 2l+(l−9)² (fazla ruh tozu için kalıcı tüketim). Kanat: 60n·(1+⌊n/10⌋), 5n+(n−9)².
  * 10+ etki azalan: pet hasar çarpanı +0,03/sv (≤10: +0,15), binek hızı Sv10'da donar, binek can +%0,6/sv, kanat 10 üstü +1 atk/+0,5 def/+4 can.
JS kayıt anahtarı ve kayıt biçimi değişmez (petLv/mountLv/wings sayıları; eski kayıt ≤10 geçerli kalır).
usage: patch_v30a_yoldas.py <v29d.html> <v30a.html>"""
import hashlib, sys
BASE = '3bdb8a39b6ba'
HELP = r"""const KM334_CMAX=100;
// V30a (TASLAK O41): açık tavan Sv/5, her 10 seviyede evrim kapısı. Sv1-9 kuralları V29d ile aynıdır.
function km30Cap(){return Math.min(100,Math.max(10,Math.floor((state.level||1)/5)))}
function km30Gate(l){return l>=10&&l%10===0?3*(l/10):0}
function km30Stage(l){return Math.floor((Math.max(1,l)-1)/10)}
function km30Star(l){return l<1?0:((l-1)%10)+1}
function km30Sq(l){return Math.max(0,l-9)**2}
function km30PetMul(l){return l<=10?1+.15*(l-1):2.35+.03*(l-10)}
function km30MHp(l){return .02*(Math.min(l,10)-1)+.006*Math.max(0,l-10)}
function km30EssKey(kind){return kind==='pet'?'pet_evo':kind==='mount'?'mount_evo':'wing_essence'}
function km30EssOk(kind,c){return !c.ess||km29MatSan(state.mat29)[km30EssKey(kind)]>=c.ess}
function km30WBonus(n){const a=Math.min(n,10),b=Math.max(0,n-10);return {atk:2*a+b,def:a+Math.floor(b/2),hp:8*a+4*b}}
function km30WCap(){return Math.min(KM3134_MAX,km30Cap())}
"""
R = [
 ('const KM334_CMAX=10;\n', HELP),
 ('function km334PetDmg(){return Math.round((4+state.level*2)*(1+.15*((state.petLv||1)-1)))}',
  'function km334PetDmg(){return Math.round((4+state.level*2)*km30PetMul(state.petLv||1))}'),
 ('function km334MountMul(){return 1.55+.03*((state.mountLv||1)-1)}',
  'function km334MountMul(){return 1.55+.03*(Math.min(10,state.mountLv||1)-1)}'),
 ('return Math.round((c?c.hp:150)*.02*((state.mountLv||1)-1))',
  'return Math.round((c?c.hp:150)*km30MHp(state.mountLv||1))'),
 ('return {gold:40*l,toz:2*l}}',
  'return {gold:40*l*(1+Math.floor(l/10)),toz:2*l+km30Sq(l),ess:km30Gate(l)}}'),
 ("""l<KM334_CMAX&&l<state.level&&!!km213WalletPlan(state,"companion",c.gold,km29Has(kind==='pet'?'pet_evo':'mount_evo')?0:c.toz)""",
  """l<km30Cap()&&l<state.level&&km30EssOk(kind,c)&&!!km213WalletPlan(state,"companion",c.gold,l<10&&km29Has(km30EssKey(kind))?0:c.toz)"""),
 ("""if(l>=KM334_CMAX){notify(nm+' en yüksek seviyede');return false}""",
  """if(l>=KM334_CMAX){notify(nm+' en yüksek seviyede');return false}if(l>=km30Cap()){notify(nm+' Sv'+(l+1)+' için karakter Sv'+5*(l+1)+' gerekir');return false}if(!km30EssOk(kind,c)){notify('Evrim kapısı: '+c.ess+' '+KM29_MAT[km30EssKey(kind)]+' gerekir');return false}"""),
 ("""ess=km29Has(mk),plan=km213WalletPlan(state,'companion',c.gold,ess?0:c.toz)""",
  """ess=l<10&&km29Has(mk),plan=km213WalletPlan(state,'companion',c.gold,ess?0:c.toz)"""),
 ("""if(ess)km29Take(state,mk);state[key]=l+1;""",
  """if(ess)km29Take(state,mk);if(c.ess)km29Take(state,mk,c.ess);state[key]=l+1;"""),
 ('cap=Math.min(KM334_CMAX,state.level)', 'cap=Math.min(km30Cap(),state.level)'),
 ("""speed=l=>Math.round((.55+.03*(l-1))*100),hp=l=>Math.round(c.hp*.08)+Math.round(c.hp*.02*(l-1));""",
  """speed=l=>Math.round((.55+.03*(Math.min(10,l)-1))*100),hp=l=>Math.round(c.hp*.08)+Math.round(c.hp*km30MHp(l));"""),
 ("""dmg=l=>Math.round((4+state.level*2)*(1+.15*(l-1)))""", """dmg=l=>Math.round((4+state.level*2)*km30PetMul(l))"""),
 ("""lv>=KM334_CMAX?'En yüksek seviyede':""",
  """lv>=KM334_CMAX?'En yüksek seviyede':lv>=km30Cap()?'Sonraki seviye için karakter Sv'+5*(lv+1)+' gerekir':!km30EssOk(kind,cost)?'Evrim kapısı: '+cost.ess+' '+KM29_MAT[km30EssKey(kind)]+' gerekir':"""),
 ("""${cost.gold} altın · ${cost.toz} ruh tozu</small>""",
  """${cost.gold} altın · ${cost.toz} ruh tozu${cost.ess?' · '+cost.ess+' öz':''}</small>"""),
 ("""Array.from({length:KM334_CMAX},(_,i)=>`<span class="${open&&i<lv?'lit':''}">★</span>`)""",
  """Array.from({length:10},(_,i)=>`<span class="${open&&i<km30Star(lv)?'lit':''}">★</span>`)"""),
 ("""SEVİYE ${lv} / ${KM334_CMAX}</div><progress max="${KM334_CMAX}\"""",
  """SEVİYE ${lv} / ${km30Cap()} · EVRE ${km30Stage(lv)+1}</div><progress max="${km30Cap()}\""""),
 ("""Sv${state.petLv||1}/${KM334_CMAX}</em>""", """Sv${state.petLv||1}/${km30Cap()}</em>"""),
 ("""'/'+KM334_CMAX+'</em> Hareket""", """'/'+km30Cap()+'</em> Hareket"""),
 # kanat
 ('const KM3134_MAX=10;', 'const KM3134_MAX=100;'),
 ('return {atk:2*n+(set?3:0),def:n+(set?2:0),hp:8*n+(set?16:0)}',
  'const w30=km30WBonus(n);return {atk:w30.atk+(set?3:0),def:w30.def+(set?2:0),hp:w30.hp+(set?16:0)}'),
 ('return {gold:60*n,dust:5*n};}', 'return {gold:60*n*(1+Math.floor(n/10)),dust:5*n+km30Sq(n),ess:km30Gate(n)};}'),
 ("""if(!wing||!bag[id]||bag[id]>=KM3134_MAX)return false;const p=km3134Price(id,bag[id]),ess=km29Has('wing_essence');""",
  """if(!wing||!bag[id]||bag[id]>=km30WCap())return false;const p=km3134Price(id,bag[id]);if(!km30EssOk('wing',p))return false;const ess=bag[id]<10&&km29Has('wing_essence');"""),
 ("""if(ess)km29Take(state,'wing_essence');bag[id]++;""", """if(ess)km29Take(state,'wing_essence');if(p.ess)km29Take(state,'wing_essence',p.ess);bag[id]++;"""),
 ("""Sv ${own}/${KM3134_MAX} · +${2*own} Saldırı / +${own} Savunma / +${8*own} Can""",
  """Sv ${own}/${km30WCap()} · +${km30WBonus(own).atk} Saldırı / +${km30WBonus(own).def} Savunma / +${km30WBonus(own).hp} Can"""),
 ("""own>=KM3134_MAX||state.coins<p.gold""", """own>=km30WCap()||!km30EssOk('wing',p)||state.coins<p.gold"""),
 ("""[['Saldırı',2],['Savunma',1],['Can',8]].map(([label,k])=>`<div><small>${label}</small><b>+${n*k}</b><em>${n<KM3134_MAX?'→ +'+(n+1)*k:'AZAMİ'}</em></div>`)""",
  """[['Saldırı','atk'],['Savunma','def'],['Can','hp']].map(([label,k])=>`<div><small>${label}</small><b>+${km30WBonus(n)[k]}</b><em>${n<km30WCap()?'→ +'+km30WBonus(n+1)[k]:'AZAMİ'}</em></div>`)"""),
 ("""'Sv '+n+'/'+KM3134_MAX+' · bonus""", """'Sv '+n+'/'+km30WCap()+' · bonus"""),
 ('<title>Kırık Mühür FBX15-P0-Dirilme-Rotası — TEST', '<title>Kırık Mühür V30a Yoldaş-Gelişim — TEST'),
]
def main(a, b):
    s = open(a, encoding='utf-8').read()
    h = hashlib.sha256(s.encode()).hexdigest()
    assert h.startswith(BASE), 'taban V29d değil: ' + h
    for old, new in R:
        n = s.count(old)
        assert n == 1, f'{n} eşleşme: {old[:70]!r}'
        s = s.replace(old, new)
    open(b, 'w', encoding='utf-8').write(s)
    print('V30a', hashlib.sha256(s.encode()).hexdigest())
if __name__ == '__main__':
    main(*sys.argv[1:3])
