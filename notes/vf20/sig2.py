# Local test of the size-20 model at rigid states u (no closed bicoloured cycle):
# P1: Ru and R^{-1}u each have exactly one closed bicoloured cycle, of P type ({tail,head} colours).
# then sigma+(u) = R^{-1} kappa R u, sigma-(u) = R kappa R^{-1} u (kappa = switch of that cycle).
# P2: sigma+ == sigma-, rigid, != u.   Also h checks.
import sys, random
sys.path.insert(0, '.')
import networkx as nx
from collections import Counter
from pl import pentagons, word_type
from st import analyse, build_pole, comps, PAIRS
from kc import canon

def run(G, Z, stat, ex, li):
    S, st, adj = analyse(G, Z)
    N, E, inc = build_pole(G, Z)
    ix = {c: i for i, c in enumerate(S)}
    def D(i): return st[i][0] is not None and st[i][0][0] == 'D'
    def ncl(i): return sum(len(v) for v in st[i][1].values())
    def Rf(i):
        tail = st[i][0][1]; maj = st[i][0][3]; tc = S[i][tail]
        for j, (a, b), stubs in adj[i]:
            if 3 - a - b == tc and (tail + 3) % 5 in stubs: return j
    def Rb(i):
        # headp switch on the {tail,maj} path through the tail stub
        tail = st[i][0][1]; hc = S[i][st[i][0][2]]
        for j, (a, b), stubs in adj[i]:
            if 3 - a - b == hc and tail in stubs: return j
    def kappa(i):
        t, cl = st[i]; tail, head, maj = t[1], t[2], t[3]
        tc, hc = S[i][tail], S[i][head]
        cy = [(ab, x) for ab, xs in cl.items() for x in xs]
        if len(cy) != 1: return None, len(cy)
        ab, x = cy[0]
        if set(ab) != {tc, hc}: return None, 'nonP'
        d = list(S[i]); a, b = ab
        for e in x: d[e] = a + b - d[e]
        return ix[canon(d)], 'P'
    for u in range(len(S)):
        if not D(u) or ncl(u) != 0: continue
        f = Rf(u); g = Rb(u)
        if f is None or g is None or not D(f) or not D(g): stat['R undefined/not D'] += 1; continue
        kf, tf = kappa(f); kg, tg = kappa(g)
        key1 = (tf, tg)
        if kf is None or kg is None:
            stat[('P1 fails', str(tf), str(tg))] += 1; continue
        if not (D(kf) and D(kg)): stat['kappa leaves D'] += 1; continue
        sp = Rb(kf); sm = Rf(kg)
        if sp is None or sm is None: stat['sigma undefined'] += 1; continue
        if sp == sm:
            stat[('P1 ok', 'sigma+=sigma-', 'rigid' if ncl(sp) == 0 else 'cl%d' % ncl(sp), 'eq u' if sp == u else 'ne u')] += 1
            cyc_u = [(ab, frozenset(x)) for ab, xs in st[sp][1].items() for x in xs]
            Cf = frozenset(next(x for ab, xs in st[f][1].items() for x in xs))
            Cg = frozenset(next(x for ab, xs in st[g][1].items() for x in xs))
            t2 = st[sp][0]; tcol, hcol = S[sp][t2[1]], S[sp][t2[2]]
            for ab, x in cyc_u:
                ty = 'P' if set(ab) == {tcol, hcol} else ('t' if tcol not in ab else 'h')
                rel = ('=C' if x == Cf else '') + ('=C-' if x == Cg else '') + ('=CdC-' if x == (Cf ^ Cg) else '')
                rel += ' inCuC-' if x <= (Cf | Cg) else ' notin'
                rel += ' meetsC' if x & Cf else ''
                rel += ' meetsC-' if x & Cg else ''
                stat[('u+ cycle', ty, rel)] += 1
            stat[('C,C- share edges', bool(Cf & Cg), 'CdC- len', len(Cf ^ Cg) > 0)] += 1
            if len(ex) < 10: ex.append((li, Z, u, sp))
        else:
            # how do they differ: shared matchings?
            ws, wm = S[sp], S[sm]
            same = canon(ws) == canon(wm)
            # tail/head comparisons
            ts, tm = st[sp][0], st[sm][0]
            def cls(c, col): return frozenset(e for e in range(len(c)) if c[e] == col)
            Ts = cls(ws, ws[ts[1]]); Tm = cls(wm, wm[tm[1]])
            Hs = cls(ws, ws[ts[2]]); Hm = cls(wm, wm[tm[2]])
            stat[('P1 ok', 'sigma+!=sigma-', 'tail eq' if Ts == Tm else 'tail ne', 'head eq' if Hs == Hm else 'head ne')] += 1

if __name__ == '__main__':
    path, k, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    lines = open(path).read().split()
    random.seed(seed)
    idxs = random.sample(range(len(lines)), min(k, len(lines)))
    stat = Counter(); ex = []
    for li in idxs:
        G = nx.from_graph6_bytes(lines[li].encode())
        for Z in pentagons(G):
            run(G, Z, stat, ex, li)
    for kk, v in sorted(stat.items(), key=str): print(kk, v)
    print('examples sigma+=sigma-:', ex)
