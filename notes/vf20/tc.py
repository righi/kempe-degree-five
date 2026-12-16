# Task C statistics: per D-only component, layers carrying closed/majority violations (CL) and
# pentagram edges carrying singleton violations (SE). |R(K)|=2 <=> CL={t}, SE subset of edges at t.
import sys, random
sys.path.insert(0, '.')
import networkx as nx
from collections import Counter
from pl import pentagons
from st import analyse, components, build_pole, comps, PAIRS

def comp_stats(G, Z):
    S, st, adj = analyse(G, Z)
    N, E, inc = build_pole(G, Z)
    H = [sum(len(comps(E, inc, c, a, b)) for a, b in PAIRS) % 2 for c in S]
    out = []
    for K in components(S, adj):
        if any(st[i][0] is None or st[i][0][0] != 'D' for i in K): continue
        CL = set(); SE = set(); clkinds = Counter()
        for i in K:
            tail = st[i][0][1]; maj = st[i][0][3]
            for j, (a, b), stubs in adj[i]:
                tj = st[j][0][1]; r = int(tj != tail)
                if (H[i] ^ H[j]) == r: continue
                if tj == tail:
                    CL.add(tail)
                    pres = 3 - a - b
                    if not stubs:
                        # type of closed cycle
                        tc = S[i][tail]
                        ty = 'P' if pres == maj else ('t' if pres == tc else 'h')
                    else: ty = 'mj'
                    clkinds[ty] += 1
                else:
                    SE.add(frozenset((tail, tj)))
        out.append((len(K), CL, SE, clkinds))
    return out

if __name__ == '__main__':
    path, k, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    lines = open(path).read().split()
    random.seed(seed)
    idxs = random.sample(range(len(lines)), min(k, len(lines)))
    stat = Counter(); ex = []
    for li in idxs:
        G = nx.from_graph6_bytes(lines[li].encode())
        for Z in pentagons(G):
            for sz, CL, SE, ck in comp_stats(G, Z):
                # R(K): closures killed: singleton edge {a,b} kills a,b; CL at t kills t,t+2,t+3
                killed = set()
                for e in SE: killed |= set(e)
                for t in CL: killed |= {t, (t + 2) % 5, (t + 3) % 5}
                RK = 5 - len(killed)
                key = (sz if sz <= 40 else '>40', len(CL), len(SE), RK)
                stat[key] += 1
                if len(CL) == 1 and len(ex) < 30: ex.append((li, Z, sz, sorted(CL), sorted(tuple(sorted(e)) for e in SE), dict(ck)))
    for kk, v in sorted(stat.items(), key=str): print(kk, v)
    print('examples |CL|=1:')
    for e in ex: print(e)
