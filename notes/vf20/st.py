# structure of D-only Kempe components: per-state closed-cycle profile, R-cycles, lift classes, violations.
# usage: python -I st.py <g6file> <line,...|all> [maxsize]   (run from this folder; -I => add '.' manually)
import sys
sys.path.insert(0, '.')
import networkx as nx
from pl import pentagons, build_pole, pole_colourings, comps, PAIRS, word_type
from kc import canon
from collections import Counter

def analyse(G, Z):
    N, E, inc = build_pole(G, Z)
    S = pole_colourings(N, E, inc); ix = {c: i for i, c in enumerate(S)}
    st = []
    for c in S:
        t = word_type(tuple(c[:5]))
        cl = {}
        for a, b in PAIRS:
            cs = comps(E, inc, c, a, b)
            cl[(a, b)] = [x for x in cs if not any(e < 5 for e in x)]
        st.append((t, cl))
    adj = [[] for _ in S]
    for i, c in enumerate(S):
        t, cl = st[i]
        for a, b in PAIRS:
            for comp in comps(E, inc, c, a, b):
                d = list(c)
                for e in comp: d[e] = a + b - d[e]
                j = ix[canon(d)]
                stubs = tuple(sorted(e for e in comp if e < 5))
                adj[i].append((j, (a, b), stubs))
    return S, st, adj

def profile(S, st, i):
    t, cl = st[i]
    if t is None or t[0] != 'D': return None
    tail, head, maj = t[1], t[2], t[3]
    tc = S[i][tail]; hc = S[i][head]
    def pr(x, y): return (min(x, y), max(x, y))
    mt = len(cl[pr(hc, maj)]); mh = len(cl[pr(tc, maj)]); mP = len(cl[pr(tc, hc)])
    return tail, mt, mh, mP

def hval(S, st, i, E=None):
    pass

def components(S, adj):
    par = list(range(len(S)))
    def f(x):
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    for i in range(len(S)):
        for j, _, _ in adj[i]: par[f(i)] = f(j)
    cs = {}
    for i in range(len(S)): cs.setdefault(f(i), []).append(i)
    return list(cs.values())

def report(G, Z, maxsize=40, out=print):
    S, st, adj = analyse(G, Z)
    N, E, inc = build_pole(G, Z)
    # h = parity of total components
    H = []
    for i, c in enumerate(S):
        H.append(sum(len(comps(E, inc, c, a, b)) for a, b in PAIRS) % 2)
    res = []
    for K in components(S, adj):
        prof = [profile(S, st, i) for i in K]
        if any(p is None for p in prof): continue  # not D-only
        if len(K) > maxsize: res.append((len(K), None)); continue
        Kset = set(K)
        # R: tailp switch on path containing stub tail+3
        R = {}
        viol = Counter()
        for i in K:
            tail = st[i][0][1]; maj = st[i][0][3]
            for j, (a, b), stubs in adj[i]:
                tj = st[j][0][1]
                r = int(tj != tail)
                v = int((H[i] ^ H[j]) != r)
                pres = 3 - a - b
                if not stubs: kind = 'cl'
                elif pres == maj: kind = 'mj'
                elif pres == S[i][tail]: kind = 'tp'
                else: kind = 'hp'
                if kind == 'tp' and (tail + 3) % 5 in stubs: R[i] = j
                if v: viol[(kind, tail, tj)] += 1
        seen = set(); cyc = []
        for i in K:
            if i in seen: continue
            x = i; L = 0
            while x not in seen: seen.add(x); x = R[x]; L += 1
            cyc.append(L)
        pc = Counter((p[1], p[2], p[3]) for p in prof)
        layerh = {t: Counter(H[i] for i in K if st[i][0][1] == t) for t in range(5)}
        res.append((len(K), dict(pc), sorted(cyc), {t: dict(v) for t, v in layerh.items()}, sum(viol.values()), dict(viol)))
    return res

if __name__ == '__main__':
    path = sys.argv[1]; which = sys.argv[2]; maxsize = int(sys.argv[3]) if len(sys.argv) > 3 else 40
    lines = open(path).read().split()
    idxs = range(len(lines)) if which == 'all' else [int(x) for x in which.split(',')]
    for li in idxs:
        G = nx.from_graph6_bytes(lines[li].encode())
        for Z in pentagons(G):
            for r in report(G, Z, maxsize):
                if r[1] is None: continue
                print(li, Z, r, flush=True)
