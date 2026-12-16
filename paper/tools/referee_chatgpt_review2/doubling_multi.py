"""Items M/N, harder random test: random graphs (mostly non-planar) with SEVERAL Kempe classes of 4-colourings
(up to names). For every class C and a new vertex w adjacent to the ends of an edge xy, the extensions of C must form
exactly one Kempe class of K+w, of size 2|C| - |C_2| (C_2 = members using two colours).
usage: python -I doubling_multi.py NTRIALS SEED"""
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from doubling_lib import classes, rand_graph
from common import norm
N, SEED = int(sys.argv[1]), int(sys.argv[2])
rnd = random.Random(SEED)
st = dict(tried=0, multi=0, classes=0, ok=0, nontriv=0, fail=0, maxclasses=0)
for _ in range(N):
    nv = rnd.randint(8, 11); p = rnd.uniform(0.4, 0.62)
    E = rand_graph(rnd, nv, p)
    if not E: continue
    st['tried'] += 1
    cl, adj = classes(nv, E)
    if len(cl) < 2: continue
    st['multi'] += 1; st['maxclasses'] = max(st['maxclasses'], len(cl))
    for x, y in rnd.sample(E, min(3, len(E))):
        cl2, _ = classes(nv + 1, E + [(x, nv), (y, nv)])
        where = {t: i for i, S in enumerate(cl2) for t in S}
        V2 = list(range(nv + 1))
        for S in cl:
            ext = {norm(list(t) + [k], V2) for t in S for k in range(4) if k not in (t[x], t[y])}
            ids = {where[e] for e in ext}
            n2 = sum(1 for t in S if len(set(t)) == 2)
            good = len(ids) == 1 and cl2[next(iter(ids))] == ext and len(ext) == 2 * len(S) - n2
            st['classes'] += 1; st['ok'] += good; st['fail'] += (not good)
            st['nontriv'] += (len(ids) == 1 and len(cl2) > 1)
print(st)
