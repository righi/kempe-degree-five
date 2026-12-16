"""Count how many of the 20 x 24 labelled targets (class member, colour order C) are produced by
first-fit under some Kempe order with v first (randomised peeling, 30 tries each; a lower bound)."""
import sys, os, random, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kk_common import load, kempe_class
n, adj, cols = load(); cls = kempe_class(n, adj, cols[0]); rng = random.Random(7); VV = range(1, n)
def attempt(c):
    rem = set(VV); deg = {x: len(adj[x] - {0}) for x in VV}
    while rem:
        cand = [w for w in rem if deg[w] <= 5 and all(k in {c[u] for u in adj[w] if u in rem} for k in range(c[w]))]
        if not cand: return False
        top = max(c[w] for w in cand); w = rng.choice([x for x in cand if c[x] == top]); rem.remove(w)
        for u in adj[w]:
            if u in rem: deg[u] -= 1
    return True
ok = 0; per = []
for t in sorted(cls):
    k = sum(any(attempt([None] + [p[i] for i in t]) for _ in range(30)) for p in itertools.permutations(range(4)))
    per.append(k); ok += k
print('reachable labelled targets', ok, 'of', 24 * len(cls), 'per class member', per)
