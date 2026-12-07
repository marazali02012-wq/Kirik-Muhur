"""UI-only first pilot. Source: verified depot candidate, no combat/save changes."""
from pathlib import Path
import hashlib,sys
raw=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(raw).hexdigest()=='c5cbe86ae4bcc9673f4169e057c0ddd74594a2a3fa97bb21ab183273a9d792cc'
s=raw.decode('utf-8')
start=s.index('function km3132Detail(def){')
end=s.index('function km3132Result(){',start)
old=s[start:end];new=old
def rep(a,b):
 global new
 assert new.count(a)==1,(a[:100],new.count(a))
 new=new.replace(a,b,1)
rep('<section class="km3126screen" data-domain="${key}">','<section class="km3126screen kmRefXP" data-domain="${key}">')
# Keep the original gameplay expressions byte-identical; move only presentation blocks.
a=new.index('<dt>Normal av XP</dt>')
b=new.index('<button class="outlined" id="km3132Back">',a)
chunk=new[a:b]
cut=chunk.index('</dl>')
facts=chunk[:cut]
after=chunk[cut+5:]
note_end=after.index('</p>')+4
note=after[:note_end];actions=after[note_end:]
assert note.startswith('<p class="km3126note">')
assert 'id="km3132Enter"' in actions and 'id="km1105Go2"' in actions
new=new[:a]+'</dl><div class="kmRefXPActions">'+actions+'</div><details class="kmRefXPRules"><summary>Kurallar ve ayrıntılar</summary><dl class="km3126facts">'+facts+'</dl>'+note+'</details>'+new[b:]
s=s[:start]+new+s[end:]
# Ticket panel is secondary except when a valid extra entry is available.
a=s.index('function km1103Box(){')
b=s.index('function km1103UI(',a)
old=s[a:b]
new=old.replace('<div class="km1103box"><p>',"""<details class="km1103box kmRefXPTicket"${can?' open':''}><summary>""",1).replace('</p><button class="primary" id="km1103Enter"','</summary><button class="primary" id="km1103Enter"',1).replace('BİLET ÜRET ›</button></div>','BİLET ÜRET ›</button></details>',1)
assert old!=new and '<summary>' in new and '</details>' in new
s=s[:a]+new+s[b:]

css="""
<style id="km-ref-ui-xp">
#modalBody .kmRefXP .km3126head{margin-bottom:6px!important}
#modalBody .kmRefXP .km3126arenaHero{min-height:0!important;padding:9px 8px!important;margin:6px 0!important}
#modalBody .kmRefXP .km3126arenaHero span{font-size:22px!important;line-height:1!important}
#modalBody .kmRefXP .km3126arenaHero p{font-size:11px!important;margin:3px 0!important}
#modalBody .kmRefXP .km3132diff{gap:4px!important}
#modalBody .kmRefXP .km3132diff button{min-height:48px!important}
#modalBody .kmRefXP .km3126facts{margin:6px 0!important;gap:5px 8px!important}
#modalBody .kmRefXP .kmRefXPActions{display:grid;gap:5px;margin:8px 0}
#modalBody .kmRefXP .kmRefXPActions button,#modalBody .kmRefXP #km3132Back{width:100%!important;min-height:44px!important;margin:0!important}
#modalBody .kmRefXP .kmRefXPRules{margin:8px 0;padding:0 8px;border:1px solid #9c7943;border-radius:5px;background:#382a20;color:#f5e5c5}
#modalBody .kmRefXP .kmRefXPRules summary{cursor:pointer;min-height:44px;display:list-item;align-content:center;font-size:13px;font-weight:700}
#modalBody .kmRefXP .kmRefXPRules[open] summary{border-bottom:1px solid #9c7943}
#modalBody .kmRefXP .kmRefXPRules .km3126note{margin:8px 0!important}
#modalBody .kmRefXP .kmRefXPTicket{display:block!important;margin:5px 0!important;padding:0 8px!important;border-radius:5px!important}
#modalBody .kmRefXP .kmRefXPTicket summary{cursor:pointer;min-height:44px;align-content:center;font-size:12px;line-height:1.3}
#modalBody .kmRefXP .kmRefXPTicket[open]>button{display:block;width:100%;margin:4px 0!important;min-height:44px}
#modalBody .kmRefXP .km3126arenaHero span{display:none!important}
#modalBody .kmRefXP .km3126arenaHero b{font-size:16px!important;line-height:1.25!important}
#modalBody .kmRefXP .km3126head h1{font-size:20px!important}
</style>
"""
assert s.count('</head>')==1
s=s.replace('</head>',css+'</head>',1)
out=s.encode('utf-8')
Path(sys.argv[2]).write_bytes(out)
print('UI pilot SHA256',hashlib.sha256(out).hexdigest())
