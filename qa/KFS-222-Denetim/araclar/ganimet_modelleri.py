"""ALT3 ganimet modelleri (paket 05 §1) — B3 R10, hedef: belirli yuva Kadim 1★. 10 000 sanal oyuncu, tohumlu. TASLAK."""
import random, json, sys
p_any = .70 * .05 * 5500 / 9700          # B3 R10 Kadim 1★ herhangi yuva (KM27_LOOT.3, KM27_STAR)
p_slot = p_any / 10
def run(model, N=None, pity=None, seed=1):
    r = random.Random(seed); out = []
    for _ in range(10000):
        k = frag = since = 0
        while True:
            k += 1; since += 1
            if r.random() < p_any:
                if r.randrange(10) == 0: break
                if model == 'B':
                    frag += 1
                    if frag >= N: break
            if model == 'C' and since >= pity: break
        out.append(k)
    out.sort(); q = lambda x: out[int(x * len(out)) - 1]
    return {'model': model, 'N': N, 'pity': pity, 'P10_gun': -(-q(.1) // 2), 'P50_gun': -(-q(.5) // 2), 'P90_gun': -(-q(.9) // 2), 'ort_gun': round(sum(out) / len(out) / 2, 1)}
res = [run('A'), run('B', N=3), run('B', N=5), run('C', pity=40), run('C', pity=80)]
for x in res: print(x)
json.dump({'p_any': p_any, 'p_slot': p_slot, 'giris_gun': 2, 'oyuncu': 10000, 'tohum': 1, 'not': 'TASLAK; gerçek oynanış değil', 'sonuc': res}, open(sys.argv[1], 'w'), ensure_ascii=False, indent=1)
