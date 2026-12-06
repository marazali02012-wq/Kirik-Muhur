"""QA only: run with python test_budget_v30.py; no game data required."""
import ast
from pathlib import Path
import numpy as np

source = Path(__file__).with_name("sim_ekonomi.py")
tree = ast.parse(source.read_text(encoding="utf-8"))
names = {"fusion_affordable", "dust_upgrade_limit"}
nodes = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in names]
assert {node.name for node in nodes} == names
exec(compile(ast.Module(body=nodes, type_ignores=[]), str(source), "exec"))

# RED: old formula spends the same wallet once per slot.
c = np.ones((1, 10), dtype=np.int64)
gold = np.array([200.]); unit = np.array([200])
old = np.minimum(c, np.floor(gold[:, None] / unit[:, None])).astype(np.int64)
assert (old * unit[:, None]).sum() == 2000
assert (fusion_affordable(c, gold, unit) * unit[:, None]).sum() == 200

# RED: old inverse claims a 110-dust upgrade is affordable with 10 dust.
e = np.array([10.]); d = np.array([10.])
old_dmax = np.floor((-1 + np.sqrt(1 + 8 * (e*(e+1)/2 + e + d/10))) / 2)
assert old_dmax[0] == 11
assert dust_upgrade_limit(e, d)[0] == 10

rng = np.random.default_rng(20261207)
n = 10000
c = rng.integers(0, 101, (n,10))
gold = rng.integers(0, 500000,n)
unit = rng.integers(1,10000,n)
a = fusion_affordable(c,gold,unit)
spent = (a*unit[:,None]).sum(1)
assert np.all(a>=0) and np.all(a<=c) and np.all(spent<=gold)
assert np.all((a==c).all(1) | (gold-spent<unit))

e = rng.integers(0,101,n).astype(float)
dust = rng.integers(0,100000,n)
t = dust_upgrade_limit(e,dust)
cost = lambda t: 10*(t*(t+1)/2-e*(e+1)/2)
assert np.all(t>=e) and np.all(cost(t)<=dust) and np.all(cost(t+1)>dust)
for old_level in range(101):
    for step in range(1,101):
        new = old_level+step
        need = 5*(new*(new+1)-old_level*(old_level+1))
        assert dust_upgrade_limit(np.array([old_level]),np.array([need]))[0]==new
        assert dust_upgrade_limit(np.array([old_level]),np.array([need-1]))[0]==new-1
print("RED 2/2; wallet 10,000; dust 10,000; exact dust thresholds 20,200; PASS")
