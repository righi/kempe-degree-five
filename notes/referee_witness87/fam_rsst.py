# Which of the 633 RSST configurations appear in G (RSST "appears": interior induced subgraph, degrees equal).
# usage: python -I fam_rsst.py base81.txt k1,k2,...  [extra witness files]
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fam_family import load, build
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '..', 'rsst633'))
from parse import parse
confs = parse(os.path.join(here, '..', 'rsst633', 'data', 'b.conf'))

def appears(G, c):
    r, n, cadj = c['r'], c['n'], c['adj']
    I = list(range(r + 1, n + 1))
    deg = {v: len(cadj[v]) for v in I}
    nb = {v: set(cadj[v]) & set(I) for v in I}
    order = [I[0]]
    while len(order) < len(I):
        best = max((v for v in I if v not in order), key=lambda v: (len(nb[v] & set(order)), deg[v]))
        order.append(best)
    Gdeg = {x: len(G[x]) for x in G}
    m = {}; used = set()
    def rec(i):
        if i == len(order): return True
        v = order[i]
        prev = [w for w in order[:i] if w in nb[v]]
        cand = set(G[m[prev[0]]]) if prev else set(G)
        for w in prev[1:]: cand &= G[m[w]]
        for x in cand:
            if x in used or Gdeg[x] != deg[v]: continue
            if any((m[w] in G[x]) != (w in nb[v]) for w in order[:i]): continue
            m[v] = x; used.add(x)
            if rec(i + 1): return True
            used.discard(x); del m[v]
        return False
    return dict(m) if rec(0) else None

base_adj, base_col = load(sys.argv[1])
graphs = [('G_%s' % k, build(base_adj, base_col, int(k))[0]) for k in sys.argv[2].split(',')]
graphs += [(f, load(f)[0]) for f in sys.argv[3:]]
for name, G in graphs:
    hits = []
    for c in confs:
        mm = appears(G, c)
        if mm: hits.append((c['r'], c['n'] - c['r'], c['name'], sorted(map(repr, mm.values()))))
    hits.sort()
    print(name, 'n=%d' % len(G), 'configurations appearing:', len(hits))
    for h in hits[:6]: print('   ring %d, %d interior, %s -> %s' % h)
