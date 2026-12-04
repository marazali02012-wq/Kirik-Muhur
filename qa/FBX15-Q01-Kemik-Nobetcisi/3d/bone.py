"""Hand-built fantasy bone sentry for the Sealed Tower, with model-space animation."""
from pathlib import Path
src=Path(__file__).with_name('ancient.py').read_text()
exec(src[:src.index('def ancient(')])
def create(name):
    bone=mat('Sıcak kemik porseleni',(.95,.87,.69))
    pale=mat('Dayanıklı açık kireçtaşı',(1,.96,.85))
    peat=mat('Gölge boşlukları',(.13,.19,.23))
    cloth=mat('Çam ve keten',(.22,.55,.42))
    green=mat('Koyu eski yeşim',(.16,.45,.31),.13)
    iron=mat('Bakır levha',(.83,.54,.26),.28)
    glow=mat('Limon yeşili mühür ışığı',(.79,1,.40))
    n=glow.node_tree.nodes.get('Principled BSDF');n.inputs['Emission Color'].default_value=glow.diffuse_color;n.inputs['Emission Strength'].default_value=.62
    root=j('Kemik nöbetçisi kökü',(0,0,0))
    waist=j('Kavisli bel mafsalı',(0,.028,.97),root)
    chest=j('Göğüs kafesi dönüşü',(0,.01,1.27),waist)
    rod('Omurga iç mili',(0,.073,.95),(0,.079,1.68),.067,.059,bone,chest,8)
    rings('Koyu iç göğüs hacmi',[(1.05,0,.052,.18,.14),(1.22,0,.063,.234,.16),(1.54,0,.077,.295,.169),(1.65,0,.053,.20,.11)],peat,chest,9)
    rings('Yarım yeşim kemer',[(.88,0,.018,.22,.153),(.96,0,.027,.247,.162),(1.02,0,.047,.245,.15)],green,waist,9)
    for sg in (-1,1):
        for i in range(4):
            z=1.17+i*.114;x=.20+i*.028
            rod('Sırt kafesi dalı',(sg*.048,.037,z),(sg*x,-.022,z+.045),.039,.033,bone,chest,7)
            rod('Öne kıvrılan açık kaburga',(sg*x,-.022,z+.045),(sg*.117,-.151,z+.013),.034,.031,pale,chest,7)
            rod('Kesik kaburga ucu',(sg*.117,-.151,z+.013),(sg*.047,-.132,z-.023),.031,.022,bone,chest,6)
        slab('Kemik kalça başı',(sg*.172,.028,.95),(.20,.28,.23),bone,waist,112+sg,.19*sg)
    plaque('Beldeki kurdele',(.004,-.145,.842),[(-.12,.146),(.14,.137),(.122,-.18),(.038,-.273),(-.096,-.19)],.047,cloth,waist)
    plaque('Ön pirinç toka',(0,-.18,.978),[(0,.079),(-.082,.022),(-.049,-.066),(.048,-.067),(.084,.022)],.035,iron,waist)
    skull=j('Kafatası ve başlık',(0,-.025,1.81),chest)
    slab('Yontulmuş uzun kafatası',(0,-.065,1.875),(.423,.39,.429),bone,skull,152)
    plaque('Öne çıkan açık yüz levhası',(0,-.262,1.867),[(-.197,.10),(-.145,.198),(.129,.205),(.20,.106),(.152,-.075),(.093,-.157),(-.104,-.152),(-.158,-.071)],.078,pale,skull)
    jaw=j('Çene mafsalı',(0,-.076,1.78),skull)
    plaque('Dişleri taşıyan çene',(.001,-.246,1.713),[(-.147,.043),(-.10,-.083),(.096,-.084),(.15,.049),(.091,.022),(-.091,.023)],.101,bone,jaw)
    for dx in (-.063,0,.063):
        rod('Açık kısa kemik dişi',(dx,-.302,1.749),(dx,-.301,1.777),.016,.015,pale,jaw,5)
    for side in (-1,1):
        plaque('Derin koyu göz yuvası',(side*.087,-.275,1.875),[(-.061,.067),(-.058,-.024),(-.020,-.049),(.052,-.037),(.063,.059),(.011,.077)],.024,peat,skull)
        rod('Göz içinde yeşil çizgi',(side*.083-.039,-.300,1.884),(side*.083+.042,-.303,1.875),.018,.016,glow,skull,6)
    plaque('Burun boşluğu',(0,-.273,1.805),[(0,.031),(-.026,-.019),(0,-.027),(.029,-.019)],.023,peat,skull)
    plaque('Kırık bronz alın başlığı',(0,-.223,2.014),[(-.207,.001),(-.190,.118),(-.128,.097),(-.092,.178),(-.050,.107),(.061,.085),(.127,.149),(.166,.071),(.205,-.014)],.093,iron,skull)
    crest=j('Yırtık yan sancak',(0,.167,2.01),skull)
    plaque('Yeşil kumaş düğümü',(0,.126,2.084),[(-.078,-.025),(-.062,.082),(.076,.066),(.093,-.031)],.103,green,crest)
    arms=[];fore=[];legs=[];feet=[]
    for sg in (-1,1):
        l=j('Kalça mafsalı '+str(sg),(sg*.15,.028,.93),waist);legs.append(l)
        rod('Uzun oyuncak kemik uyluk',(sg*.159,.034,.91),(sg*.20,-.040,.50),.069,.056,pale,l,8)
        f=j('Diz ve çift kemik incik '+str(sg),(sg*.2,-.038,.51),l);feet.append(f)
        ico('Eklemli diz başı',(sg*.20,-.047,.501),(.087,.073,.092),bone,f,1)
        for dx in [-.030,.030]:
            rod('Çift açık incik',(sg*.206+dx,-.033,.49),(sg*.229+dx,.010,.16),.034,.030,bone,f,6)
        slab('Asimetrik yeşim ayakkabı',(sg*.23,-.078,.088),(.182,.32,.183),green if sg>0 else peat,f,160+sg,.14*sg)
        for dx in [-.042,.027]:
            rod('Kemik burun ucu',(sg*.23+dx,-.171,.107),(sg*.23+dx,-.238,.080),.028,.019,bone,f,5)
        a=j('Ayrık omuz '+str(sg),(sg*.317,.011,1.55),chest);arms.append(a)
        ico('Omuz soketi',(sg*.327,.018,1.56),(.153,.165,.141),iron if sg<0 else bone,a,1)
        rod('Oyuk ön kol mafsalı',(sg*.347,.021,1.505),(sg*.457,-.09,1.255),.062,.043,bone,a,7)
        e=j('Dirsek + el '+str(sg),(sg*.449,-.088,1.25),a);fore.append(e)
        for dx in [-.029,.029]:
            rod('İkili el bağlantısı',(sg*.46+dx,-.068,1.25),(sg*.512+dx,-.22,1.075),.036,.025,pale,e,6)
        for i in range(3):
            xx=sg*.515+(i-1)*.038
            rod('Parmak ucu',(xx,-.206,1.098),(xx+sg*.034,-.271,1.027+.018*i),.025,.016,bone,e,5)
        if sg<0:
            plaque('Kule nöbeti asimetrik yaprak omuzu',(sg*.385,-.098,1.575),[(-.18,-.028),(-.177,.147),(-.031,.20),(.138,.105),(.155,-.129),(.018,-.18)],.18,green,a)
        if sg>0:
            # Oversized ceremonial stone key as its recognizable fantasy prop.
            rod('Taş anahtarın yeşim sapı',(.54,-.262,.835),(.61,-.277,1.62),.05,.045,green,e,8)
            plaque('Törensel kemik anahtar halkası',(.627,-.328,1.70),[(-.09,-.116),(-.159,.045),(-.086,.171),(.078,.157),(.17,.047),(.1,-.138)],.131,iron,e)
            plaque('Anahtar yüzü mühür gözü',(.627,-.348,1.72),[(0,-.088),(-.08,0),(0,.10),(.083,0)],.039,glow,e)
            plaque('Çatal anahtar ayağı',(.552,-.307,.933),[(-.01,.111),(.11,.107),(.152,.082),(.148,-.033),(.044,-.062),(.044,-.011),(-.02,-.034)],.094,bone,e)
    return root,{'waist':waist,'chest':chest,'skull':skull,'jaw':jaw,'crest':crest,'arms':arms,'fore':fore,'legs':legs,'feet':feet},3.32
def setup_anim(role,v):
    r=v['root'];p=v['waist'];b=v['chest'];sk=v['skull'];jaw=v['jaw'];k=v['crest'];nxt=1;clips={}
    for act,n in {'idle':29,'walk':29,'attack':25,'hit':15,'death':29}.items():
        clips[act]=(nxt,n)
        for i in range(13):
            t=i/12;w=sin(t*math.tau);walk=w if act=='walk' else 0
            pulse=sin(math.pi*t);atk=pulse if act=='attack' else 0;swing=atk*math.cos(math.pi*t);hit=pulse if act=='hit' else 0;d=t if act=='death' else 0
            f=nxt+round((n-1)*t)
            r.location=(.049*walk,-.24*atk+.11*hit,.075*abs(walk)-.39*d)
            r.rotation_euler=(-.16*atk+.30*hit+.91*d,.58*d,.072*walk+.66*d)
            p.rotation_euler=(.035*w,.084*walk,.107*walk)
            b.rotation_euler=(.048*w-.27*atk,.21*swing,.32*swing+.24*d)
            sk.rotation_euler=(.035*w+.22*hit-.09*atk,.07*w+.38*d,.072*walk)
            jaw.rotation_euler=(.27*atk+.09*abs(w)+.29*d,0,0)
            k.rotation_euler=(.13*w+.22*atk,.1*walk,.35*d)
            for sg,a,e,l,ft in zip((-1,1),v['arms'],v['fore'],v['legs'],v['feet']):
                a.rotation_euler=(-.42*sg*walk-.70*atk*sg+.35*d,.67*swing*sg+.2*hit,.53*atk*sg+.52*d*sg)
                e.rotation_euler=(-.22*sg*walk-.64*atk+.36*d,.47*swing*sg,.19*atk*sg)
                l.rotation_euler=(.39*sg*walk+.19*d,-.21*d*sg,.046*sg*walk)
                ft.rotation_euler=(-.33*abs(walk)+.36*d,.05*sg*walk,.055*sg*d)
                for o in (a,e,l,ft):o.keyframe_insert(data_path='rotation_euler',frame=f)
            for o in (r,p,b,sk,jaw,k):o.keyframe_insert(data_path='rotation_euler',frame=f)
            r.keyframe_insert(data_path='location',frame=f)
        nxt+=n+1
    return clips
render=base.split('def run(',1)[1].split("names=[(n,'npc')",1)[0]
render=render.replace("r,rig,orth=person(name) if role=='npc' else animal(name) if role in ('pet','wolf') else golem(name)","r,rig,orth=create(name)").replace(".56 if role in ('pet','wolf')","1.12 if role in ('pet','wolf')")
exec('def run('+render)
run('kemik-nobetcisi','wolf')
