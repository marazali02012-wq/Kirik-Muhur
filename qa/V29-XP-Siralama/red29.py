"""RED: V29 yamasından bir düzenlemeyi geri çeken mutantlar üretir; test_v29.js her birini YAKALAMALI (en az bir FAIL).
usage: python3 red29.py <v27.html> <outdir>   → <outdir>/m_<ad>.html"""
import importlib.util, os, sys
spec = importlib.util.spec_from_file_location('p', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'patch_v29_xp.py'))
P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
MUT = {  # ad → geri alınan düzenlemenin eski metninde geçen parça
    'gunluk_sinir': 'function km1106CapAt(born,today){return Math.min(',
    'av_butcesi': ' const budget=same?km3131Int(r.budget',
    'kref_yok': 'function km1106PerKill(def,lv,i){const dm=',
    'olcek_yok': 'state.xp=state.level>=KM3132_CAP?0:Math.min(old.xp||0',
    'yenileyici': "if(dd[4])dd[4].textContent=d.used+'/'+d.budget",
}
base, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
src = open(base, encoding='utf-8').read()
for name, key in MUT.items():
    s = src; skipped = 0
    for a, b in P.edits():
        if key in a: skipped += 1; continue
        assert s.count(a) == 1, a[:60]; s = s.replace(a, b)
    if name == 'olcek_yok':   # eski XP ham alınır (ölçeksiz) ama yeni eğri ile kırpılır
        s = s.replace('state.xp=state.level>=KM3132_CAP?0:Math.min(old.xp||0,state.level*95-1);',
                      'state.xp=state.level>=KM3132_CAP?0:Math.min(old.xp||0,km29Need(state.level)-1);')
    assert skipped == 1, (name, skipped)
    open(os.path.join(out, 'm_' + name + '.html'), 'w', encoding='utf-8').write(s); print(name)
