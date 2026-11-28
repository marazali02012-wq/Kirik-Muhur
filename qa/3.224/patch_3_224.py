from pathlib import Path
import sys
p=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('index.html')
s=p.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a))
 s=s.replace(a,b)
rep('<p class="sub">${r.npc} • ${r.title}</p><div class="rewardGrid" id="km325RewardGrid">','<p class="sub">${/^lv335-\\d+$/.test(r.id)?r.title:r.npc+\' • \'+r.title}</p><div class="rewardGrid" id="km325RewardGrid">')
rep("${tile('✦','+'+r.xp,'XP')}","${r.xp>0?tile('✦','+'+r.xp,'XP'):''}")
rep('Kırık Mühür 3.223 — Seviye Ödülleri TEST','Kırık Mühür 3.224 — Ödül Görsel Düzeni TEST')
rep(' · 3.223 TEST</p>',' · 3.224 TEST</p>')
p.write_text(s)
