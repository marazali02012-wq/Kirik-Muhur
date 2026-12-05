"""Kule büyük boss'u Mühür Devi: özgün zırhlı mühür devi. Ödünç varlık yok.
Kimlik eski kod modelinden korunur: mor levha zırh, altın üçlü taç, menekşe mühür çekirdeği."""
import sys
from pathlib import Path
SRC=Path(sys.argv[sys.argv.index('--')+2]) if '--src' not in sys.argv else Path(sys.argv[sys.argv.index('--src')+1])
src=(SRC/'ancient.py').read_text()
import os;os.chdir(SRC)
exec(compile(src[:src.index('def ancient(')].replace("Path(__file__).with_name('base_builder.py')","(SRC/'base_builder.py')"),'ancient.py','exec'))
def lin(h):return tuple(int(h[i:i+2],16)/255 for i in (0,2,4))  # mevcut kadro gibi doğrudan değer
def create(name):
 plate=mat('Mor mühür levhası',lin('6c4a86'),.22);light=mat('Açık eflatun kenar',lin('bf98d8'),.18)
 dark=mat('Koyu mor iç zırh',lin('3c2c56'),.10);gold=mat('Mühür altını',lin('e6c585'),.55)
 glow=mat('Menekşe mühür çekirdeği',lin('e9acff'));black=mat('Vizör boşluğu',(.025,.018,.035))
 n=glow.node_tree.nodes.get('Principled BSDF');n.inputs['Emission Color'].default_value=glow.diffuse_color;n.inputs['Emission Strength'].default_value=.6
 r=j('Dev kök mafsalı',(0,0,0));body=j('Zırhlı gövde',(0,.03,1.12),r);neck=j('Taç miğfer',(0,-.06,2.12),body);core=j('Göğüs mühür çekirdeği',(0,-.50,1.62),body)
 # Gövde: geniş göğüs, dar bel, iç zırh ve üstte levhalar
 rings('Koyu iç zırh gövdesi',[(1.02,0,.06,.40,.30),(1.20,0,.05,.46,.33),(1.52,0,.04,.66,.43),(1.86,0,.04,.74,.45),(2.08,0,.06,.52,.36),(2.16,0,.07,.30,.24)],dark,body,12)
 slab('Göğüs levhası',(0,-.26,1.70),(1.12,.42,.62),plate,body,11,.0)
 slab('Karın levhası',(0,-.22,1.30),(.78,.36,.30),plate,body,12,.0)
 slab('Bel kemeri',(0,-.06,1.08),(.92,.62,.18),gold,body,13,.0)
 plaque('Göğüs mühür yuvası',(0,-.48,1.62),[(-.20,-.20),(.0,-.28),(.20,-.20),(.28,0),(.20,.20),(0,.28),(-.20,.20),(-.28,0)],.06,black,body)
 for k in range(8):
  import math as _m;a=k*_m.tau/8
  rod('Mühür altın halkası',(.27*_m.cos(a),-.53,1.62+.27*_m.sin(a)),(.27*_m.cos(a+_m.tau/8),-.53,1.62+.27*_m.sin(a+_m.tau/8)),.032,.032,gold,body,6)
 q=ico('Menekşe mühür taşı',(0,-.56,1.62),(.19,.08,.19),glow,core,2)
 for si in (-1,1):
  plaque('Yan göğüs nervürü',(si*.40,-.47,1.70),[(-.07,.22),(.07,.22),(.05,-.22),(-.05,-.22)],.04,light,body)
 # Önde kısa kalça levhaları (uzun etek yok)
 for si,x in ((-1,-.24),(0,0),(1,.24)):
  slab('Kısa kalça levhası',(x,-.34,.90),(.24,.10,.30),plate if si else light,body,20+si,.05*si)
 # Sırt mühür tableti
 slab('Sırttaki mühür tableti',(0,.50,1.80),(.86,.18,.92),plate,body,31,.0)
 slab('Tablet altın kenarı',(0,.56,2.27),(.92,.20,.10),gold,body,32,.0)
 ico('Tablet rün taşı',(0,.62,1.82),(.10,.05,.13),glow,body,1)
 # Miğfer ve üçlü taç
 slab('Kare miğfer',(0,-.06,2.34),(.52,.50,.46),plate,neck,41,.0)
 plaque('Vizör yarığı',(0,-.32,2.33),[(-.20,-.035),(.20,-.035),(.17,.035),(-.17,.035)],.05,black,neck)
 for si in (-1,1):
  ico('Menekşe göz',(si*.095,-.355,2.335),(.05,.02,.025),glow,neck,1)
  slab('Yanak koruyucu',(si*.22,-.22,2.20),(.10,.22,.24),light,neck,43+si,.2*si)
 slab('Taç bandı',(0,-.06,2.58),(.58,.54,.08),gold,neck,45,.0)
 cone('Orta taç sivrisi',(0,-.20,2.82),.11,.0,.42,gold,neck,6)
 for si in (-1,1):
  o=cone('Yan taç boynuzu',(si*.22,-.10,2.76),.09,.0,.36,light,neck,6);o.rotation_euler=(0,-.32*si,0)
 arms=[];legs=[]
 for sign in (-1,1):
  xx=sign*.30;lp=j('Kalça mafsalı',(xx,.05,1.00),r);legs.append(lp)
  slab('Kalın uyluk zırhı',(xx,.05,.78),(.34,.38,.40),dark,lp,60+sign,.0)
  slab('Diz kalkanı',(xx,-.16,.56),(.30,.16,.22),gold,lp,62+sign,.0)
  slab('Baldır levhası',(xx,.02,.36),(.34,.40,.40),plate,lp,64+sign,.0)
  slab('Ağır çizme',(xx,-.10,.12),(.40,.58,.24),dark,lp,66+sign,.0)
  slab('Çizme burnu',(xx,-.36,.10),(.30,.14,.14),light,lp,68+sign,.0)
  x=sign*.80;a=j('Omuz mafsalı',(x,.02,1.92),body);arms.append(a)
  slab('Büyük omuzluk',(x+sign*.04,.0,2.02),(.56,.62,.36),plate,a,70+sign,.12*sign)
  slab('Omuzluk altın başlığı',(x+sign*.04,-.02,2.20),(.40,.46,.08),gold,a,72+sign,.12*sign)
  for k in range(2):
   o=cone('Omuz menekşe kristali',(x+sign*(.04+k*.14),.0,2.34+k*.02),.06,.0,.26-.05*k,glow,a,5);o.rotation_euler=(0,.35*sign,0)
  rod('Üst kol',(x+sign*.06,.0,1.86),(x+sign*.14,-.04,1.46),.15,.13,dark,a,8)
  slab('Dirsek kalkanı',(x+sign*.16,.02,1.44),(.26,.30,.18),light,a,74+sign,.1*sign)
  slab('Ön kol zırhı',(x+sign*.16,-.10,1.20),(.34,.36,.40),plate,a,76+sign,.08*sign)
  slab('Altın bilezik',(x+sign*.16,-.12,1.02),(.36,.38,.08),gold,a,78+sign,.08*sign)
  slab('Zırhlı yumruk',(x+sign*.16,-.16,.86),(.30,.34,.26),dark,a,80+sign,.08*sign)
 return r,{'tor':body,'head':neck,'core':core,'arms':arms,'legs':legs},3.9
render=base.split('def run(',1)[1].split("names=[(n,'npc')",1)[0]
render=render.replace("r,rig,orth=person(name) if role=='npc' else animal(name) if role in ('pet','wolf') else golem(name)","r,rig,orth=create(name)")
assert "dim=144 if role=='boss' else 114" in render
render=render.replace("dim=144 if role=='boss' else 114","dim=216")  # 229 px çizimde bulanıklığı azaltmak için 1,5 kat çözünürlük
assert 'create(name)' in render
exec('def run('+render)
run('muhur-devi','boss')
