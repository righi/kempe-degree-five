"""rm_monodromy.py -- referee checks of MONODROMY.md claims, own code (stdlib only), run with python -I.

usage: python -I rm_monodromy.py witnessA.txt [witnessB.txt ...]
For each graph and each of the two boundary orientations: Kempe class, persistence, covering H_B(C) -> Gamma,
Thm 3.3/3.6 checks, M, lambda-circuits, monodromy group G of the fibre over w0 = abacd, blocks, deck group,
the 4-step loop Z F U R, isomorphism with the twisted model E_l, and (if |Q| = 16) the deck quotient.
Thm 5.4 (1)-(6) hypotheses are checked once per graph.
"""
import sys
import os
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rm_core import *  # noqa: E402,F401,F403

W0 = (0, 1, 0, 2, 3)            # abacd = (r,a,r,b,d), r=a=0, a=b=1, b=c=2, d=d=3
PI = (3, 2, 0, 1)               # pi = (r d a b): r->d, d->a, a->b, b->r
PI_INV = pinv(PI)


def e_model_perm(labs, l):
    """Monodromy of a closed walk in the twisted model E_l: F,Q: x+1; R,P: x-1; V,W,Z: id; U: x -> -x."""
    p = tuple(range(l))
    for lab in labs:
        if lab in ("F", "Q"):
            s = tuple((x + 1) % l for x in range(l))
        elif lab in ("R", "P"):
            s = tuple((x - 1) % l for x in range(l))
        elif lab == "U":
            s = tuple((-x) % l for x in range(l))
        else:
            s = tuple(range(l))
        p = pmul(p, s)
    return p


def d_model_perm(labs, l):
    """Ueno's D_l restricted to the fibre over w0 (z in 5Z/5lZ ~ Z/l): type i->i+2 steps +1 on z; on the fibre
    over w0 a closed walk has net z-change divisible by 5; returned as translation by (net/5) mod l."""
    net = sum(1 if lab in ("F", "Q") else -1 if lab in ("R", "P") else 0 for lab in labs)
    assert net % 5 == 0
    t = (net // 5) % l
    return tuple((x + t) % l for x in range(l))


def intertwiner(gensA, gensB, k):
    """Bijection s with s(A_i(x)) = B_i(s(x)) for all i, if one exists (A transitive)."""
    for t in range(k):
        s = {0: t}
        st = [0]
        ok = True
        while st and ok:
            x = st.pop()
            for a, b in zip(gensA, gensB):
                y, z = a[x], b[s[x]]
                if y in s:
                    if s[y] != z:
                        ok = False
                        break
                else:
                    s[y] = z
                    st.append(y)
        if ok and len(s) == k and len(set(s.values())) == k:
            return tuple(s[x] for x in range(k))
    return None


def thm54(adj, nedges, cyc):
    n = len(adj)
    out = []
    tris, ok = sphere_check(adj, nedges)
    out.append(f"G: N={n}, E={nedges} (3N-6={3*n-6}), triangles={len(tris)} (2N-4={2*n-4}), simplicial sphere: {ok}")
    out.append(f"B = N(v) induced 5-cycle in G-v: {induced_boundary(adj, cyc)}")
    dtris = [t for t in tris if 0 not in t]
    nint = n - 6
    out.append(f"disk G-v: n = {nint} interior vertices, {len(dtris)} triangles (2N-4-5 = {2*n-9} = 2n+3 = {2*nint+3})")
    ddeg = {u: len(adj[u] - {0}) for u in range(1, n)}
    bdeg = [ddeg[b] for b in cyc]
    ideg = [ddeg[u] for u in range(1, n) if u not in cyc]
    out.append(f"(1) every 3-cycle of G-v a face: {ok} (all triangles of G are faces); min interior deg {min(ideg)}")
    out.append(f"(2) boundary degrees in G-v {bdeg}; min interior degree {min(ideg)}; all >= 4: {min(bdeg+ideg) >= 4}")
    out.append(f"(3) T = G has no separating triangle: {ok and len(tris) == 2*n-4}")
    odd = [u for u in range(1, n) if u not in cyc and ddeg[u] % 2 == 1]
    pair = None
    for i, u in enumerate(odd):
        for w in odd[i+1:]:
            if not (({u} | adj[u]) & ({w} | adj[w])):
                pair = (u, w)
                break
        if pair:
            break
    out.append(f"(4) odd-degree interior vertices (odd wheels => not 3-colourable): {len(odd)}; "
               f"two vertex-disjoint odd wheels at {pair} => not 4-critical: {pair is not None}")
    s5 = sum(5 - d for d in bdeg) + sum(6 - d for d in ideg)
    out.append(f"(5) degree identity sum(5-deg b_i)+sum(6-deg u) = {s5}")
    return out


def analyse(path, cyc, adj, col, X, E, loops):
    disk = Disk(adj, cyc)
    out = []
    pr = out.append
    pr(f"boundary b0..b4 = {cyc}")
    pr(f"seed full: {full(disk.word(col))}, word {disk.word(col)}")
    C = kempe_class(disk, col)
    nonfull = sum(1 for c in C if not full(disk.word(c)))
    CS = {canon(c) for c in C}
    import itertools as it
    s4 = list(it.permutations(range(4)))
    closed = all(permute(c, g) in C for c in C for g in s4)
    pr(f"|C| labelled = {len(C)}, up to colour names = {len(CS)}, non-full members = {nonfull}, S4-closed: {closed}")
    cov = Cover(disk, C)
    pr(f"covering check: bad = {len(cov.bad)}, lifted edge-ends = {len(cov.lift)} (8|C| = {8*len(C)}), "
       f"interior exchanges = {cov.interior}")
    # connectivity of H_B(C)
    comp = {}
    for c in C:
        if c in comp:
            continue
        comp[c] = c
        st = [c]
        while st:
            u = st.pop()
            for lab in "UVWZRPFQ":
                v = cov.lift[(u, lab)]
                if v not in comp:
                    comp[v] = c
                    st.append(v)
    ncomp = len(set(comp.values()))
    pr(f"H_B(C): {len(C)} vertices, {len(cov.lift)//2} edges, components = {ncomp}")
    # Thm 3.3
    FR = all(cov.R(cov.F(c)) == c for c in C)
    seen = set()
    fcyc = Counter()
    for c in C:
        if c in seen:
            continue
        l = 0
        d = c
        while True:
            seen.add(d)
            d = cov.F(d)
            l += 1
            if d == c:
                break
        fcyc[l] += 1
    sgn = 1
    for l, m in fcyc.items():
        if (l - 1) * m % 2:
            sgn = -sgn
    pr(f"Thm 3.3: R F = id: {FR}; F-cycle lengths {dict(fcyc)}; sgn(F|C) = {sgn}")
    Q = cov.fibre(W0)
    k = len(Q)
    idx = {c: i for i, c in enumerate(Q)}
    pr(f"|Q| = {k}; |C| = 120|Q|: {len(C) == 120*k}")
    Mp = []
    for c in Q:
        d = c
        for _ in range(5):
            d = cov.F(d)
        assert disk.word(d) == permute(W0, PI)
        Mp.append(idx[permute(d, PI_INV)])
    M = tuple(Mp)
    pr(f"M = pi^-1 F^5 on Q: cycle type {cycle_type(M)}; M^4 = 1: {pmul(pmul(M, M), pmul(M, M)) == tuple(range(k))}")
    # lambda circuits: R-orbits mod S4
    lam = Counter()
    seen = set()
    rep = {canon(c): c for c in C}
    for cc in CS:
        if cc in seen:
            continue
        l = 0
        d = rep[cc]
        while True:
            seen.add(canon(d))
            d = cov.R(d)
            l += 1
            if canon(d) == cc:
                break
        lam[l] += 1
    pr(f"lambda-circuits (R-orbits on C/S4): lengths {dict(lam)}")
    # Thm 3.6 parity
    Jp = {c: disk.J(c) % 2 for c in C}
    viol = 0
    nint = 0
    for c in C:
        w = disk.word(c)
        for (x, y), comp_, c2, meets in disk.exchanges(c):
            if not meets:
                nint += 1
                viol += Jp[c] != Jp[c2]
            else:
                tc = wtype(w) != wtype(disk.word(c2))
                viol += (Jp[c] != Jp[c2]) != tc
    pr(f"Thm 3.6: parity rule violations = {viol} (over all directed exchanges; {nint} interior)")
    par = [Jp[c] for c in Q]
    pr(f"J mod 2 on Q: {par}; M swaps parity: {all(par[M[i]] != par[i] for i in range(k))}")
    # monodromy group
    gens = []
    for labs in loops:
        ws = walk_words(E, W0, labs)
        assert ws[-1] == W0
        gens.append(tuple(idx[lift_walk(cov, c, labs)] for c in Q))
    G = closure(gens, k)
    pr(f"fundamental loops: {len(loops)}; non-trivial: {sum(g != tuple(range(k)) for g in gens)}")
    pr(f"monodromy group |G| = {len(G)}; transitive: {len(orbit(gens, 0)) == k}; M in G: {M in G}")
    abel = all(pmul(a, b) == pmul(b, a) for a in gens for b in gens)
    pr(f"abelian: {abel}; cycle types: {dict(Counter(cycle_type(g) for g in G))}" if len(G) <= 64 else
       f"abelian: {abel}; element orders: {dict(sorted(Counter(len(closure([g], k)) for g in G).items()))}")
    stab = [g for g in G if g[0] == 0]
    pr(f"point stabiliser order {len(stab)}; regular: {len(G) == k}")
    if len(stab) <= 4:
        pr(f"  stabiliser = {[cycles(g) for g in stab]}; normal: "
           f"{all(pmul(pmul(pinv(h), s), h) in stab for s in stab for h in G)}")
    cent = [g for g in G if all(pmul(g, h) == pmul(h, g) for h in gens)]
    pr(f"centre order {len(cent)}: {[cycles(g) for g in cent] if len(cent) <= 4 else ''}")
    deck = centralizer_in_sym(G, k)
    deck_abel = all(pmul(a, b) == pmul(b, a) for a in deck for b in deck)
    deck_exp2 = all(pmul(a, a) == tuple(range(k)) for a in deck)
    pr(f"deck group (centraliser in Sym(Q)) order {len(deck)}, abelian {deck_abel}, exponent<=2 {deck_exp2}; "
       f"elements {[cycles(g) for g in deck] if k <= 4 else ''}")
    if k <= 4:
        pr(f"  M^2 = {cycles(pmul(M, M))}; M = {cycles(M)}")
    systems = all_block_systems(gens, k)
    mins = minimal_block_systems(systems)
    pr(f"non-trivial block systems: {len(systems)}; minimal: {len(mins)} with block sizes "
       f"{[sorted(len(b) for b in s)[0] for s in mins]}")
    parsys = frozenset([frozenset(i for i in range(k) if par[i] == 0), frozenset(i for i in range(k) if par[i] == 1)])
    pr(f"Tutte parity classes form a block system: {parsys in systems}; systems = "
       f"{[sorted(sorted(b) for b in s) for s in systems] if k <= 4 else ''}")
    if len(G) <= 2048:
        ug = list(set(gens))
        derived = closure([pmul(pmul(pinv(a), pinv(b)), pmul(a, b)) for a in ug for b in ug], k)
        while True:
            new = {pmul(pmul(pinv(g), s), g) for g in ug for s in derived} - derived
            if not new:
                break
            derived = closure(list(derived) + list(new), k)
        pr(f"derived subgroup order: {len(derived)}")
    # 4-step loop
    labs = ["Z", "F", "U", "R"]
    ws = walk_words(E, W0, labs)
    word = lambda w: "".join("abcd"[x] for x in w)
    p4 = tuple(idx[lift_walk(cov, c, labs)] for c in Q)
    pr(f"loop {' -> '.join(word(w) for w in ws)}: monodromy {cycles(p4)}; fixed points {sum(p4[i]==i for i in range(k))}"
       f"; non-trivial {p4 != tuple(range(k))}; net type-change z = "
       f"{sum(1 if l in 'FQ' else -1 if l in 'RP' else 0 for l in labs)}")
    # type-preserving subgraph Gamma_0 at type 0
    g0 = []
    # loops in Gamma_0: BFS tree on type-0 words via U,V,W,Z
    from collections import deque
    parent = {W0: None}
    dq = deque([W0])
    while dq:
        u = dq.popleft()
        for lab in "UVWZ":
            v = E[u][lab]
            if v not in parent:
                parent[v] = (u, lab)
                dq.append(v)

    def rootpath(v):
        l = []
        while parent[v] is not None:
            u, lab = parent[v]
            l.append(lab)
            v = u
        return l[::-1]
    for u in parent:
        for lab in "UVWZ":
            v = E[u][lab]
            walk = rootpath(u) + [lab] + rootpath(v)[::-1]
            g0.append(tuple(idx[lift_walk(cov, c, walk)] for c in Q))
    G0 = closure(g0, k)
    pr(f"Gamma_0 (type-0, type-preserving) loops: {len(parent)} words; group order {len(G0)}"
       f"{'; ' + str([cycles(g) for g in G0]) if len(G0) <= 4 else ''}")
    # models
    for l in sorted({4, k}):
        eg = [e_model_perm(lb, l) for lb in loops]
        if l == k:
            s = intertwiner(gens, eg, k)
            pr(f"E_{l} isomorphic over Gamma to H_B(C): {s is not None}; |G(E_{l})| = {len(closure(eg, l))}")
            dg = [d_model_perm(lb, l) for lb in loops]
            pr(f"D_{l} (Ueno Thm 4.7) isomorphic over Gamma to H_B(C): {intertwiner(gens, dg, k) is not None}; "
               f"|G(D_{l})| = {len(closure(dg, l))}")
    quot = None
    if len(deck) > 1 and k > 4:
        dg_orbits = []
        seen = set()
        for i in range(k):
            if i not in seen:
                o = sorted({d[i] for d in deck})
                seen |= set(o)
                dg_orbits.append(o)
        oi = {i: j for j, o in enumerate(dg_orbits) for i in o}
        qg = [tuple(oi[g[o[0]]] for o in dg_orbits) for g in gens]
        kq = len(dg_orbits)
        quot = qg
        eg = [e_model_perm(lb, kq) for lb in loops]
        pr(f"deck quotient: {kq} sheets; |G| = {len(closure(qg, kq))}; isomorphic to E_{kq}: "
           f"{intertwiner(qg, eg, kq) is not None}; M-image cycle type "
           f"{cycle_type(tuple(oi[M[o[0]]] for o in dg_orbits))}")
    return out, gens, k, quot


def main():
    X, E = build_gamma()
    nedges = sum(len(v) for v in E.values()) // 2
    simple = all(len(set(v.values())) == 8 and w not in v.values() for w, v in E.items())
    sym = all(E[E[w][l]][INVERSE_LABEL[l]] == w for w in X for l in E[w])
    # connectivity
    seen = {X[0]}
    st = [X[0]]
    while st:
        u = st.pop()
        for v in E[u].values():
            if v not in seen:
                seen.add(v)
                st.append(v)
    print(f"Gamma: {len(X)} words, {nedges} edges, simple 8-regular {simple}, labels reverse-consistent {sym}, "
          f"connected {len(seen) == len(X)}")
    loops = spanning_loops(X, E, W0)
    covers = {}
    for path in sys.argv[1:]:
        adj, ne, col = read_graph(path)
        cyc = boundary_cycle(adj)
        print(f"\n===== {os.path.basename(path)} =====")
        for line in thm54(adj, ne, cyc):
            print("  " + line)
        for orient in (cyc, [cyc[0]] + cyc[:0:-1]):
            print(f"  --- orientation {orient}")
            out, gens, k, quot = analyse(path, orient, adj, col, X, E, loops)
            for line in out:
                print("    " + line)
            covers[(os.path.basename(path), tuple(orient))] = (gens, k, quot)
    # cross comparisons: same orientation convention (first orientation) between graphs
    keys = list(covers)
    print("\n===== cross-graph isomorphism over Gamma (same base point, same tree) =====")
    for i, a in enumerate(keys):
        for b in keys[i+1:]:
            ga, ka, qa = covers[a]
            gb, kb, qb = covers[b]
            A, kA = (ga, ka) if ka == 4 else (qa, 4) if qa else (None, 0)
            Bq, kB = (gb, kb) if kb == 4 else (qb, 4) if qb else (None, 0)
            if A and Bq and kA == kB:
                print(f"  {a[0]} {list(a[1])} vs {b[0]} {list(b[1])} (4-sheet level): "
                      f"{intertwiner(A, Bq, 4) is not None}")


if __name__ == "__main__":
    main()
