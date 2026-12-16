"""Kittell's eight impasse operations on the bad-only Kempe classes of G_81 and G_87.

usage:  python -I kit_check.py ../../paper/anc_p3/witness81.txt ../../paper/anc_p3/witness87.txt
Needs kit_ops.py (same folder); sympy only for the group orders (skipped if absent).
"""
import sys
from collections import Counter
sys.path.insert(0, __file__.rsplit('/', 1)[0] if '/' in __file__ else __file__.rsplit('\\', 1)[0])
from kit_ops import load, Near, OPS, canon, from_string

try:
    from sympy.combinatorics import Permutation, PermutationGroup
except ImportError:
    PermutationGroup = None


def cycle_type(perm):
    n = len(perm); seen = [False] * n; ct = Counter()
    for i in range(n):
        if not seen[i]:
            L = 0; j = i
            while not seen[j]:
                seen[j] = True; j = perm[j]; L += 1
            ct[L] += 1
    return dict(sorted(ct.items()))


def order(perm):
    from math import lcm
    o = 1
    for L in cycle_type(perm):
        o = lcm(o, L)
    return o


def run(path):
    n, E, C = load(path)
    K = Near(n, E, 0, [1, 2, 3, 4, 5])
    c0 = from_string(n, 0, C[0])
    assert K.proper(c0)
    # labelled Kempe class of c0
    L = {c0}; q = [c0]
    while q:
        c = q.pop()
        for d in K.all_switches(c):
            if d not in L:
                L.add(d); q.append(d)
    L = sorted(L); idx = {c: i for i, c in enumerate(L)}
    cls = sorted({canon(c, K.V) for c in L}); cidx = {x: i for i, x in enumerate(cls)}
    cof = [cidx[canon(c, K.V)] for c in L]
    print(f'== {path}: n={n}, |E|={len(E)}, labelled class {len(L)}, up to names {len(cls)}')
    assert all(K.proper(c) for c in L)
    print('  every member bad (4 colours on ring):', all(K.roles(c) is not None for c in L))
    for c in L[:]:  # closure under every Kempe change (labelled)
        assert K.all_switches(c) <= set(L)
    print('  labelled set closed under every single Kempe change: True')
    tri = {tuple(sorted((a, b, x))) for a, b in E for x in K.adj[a] & K.adj[b]}
    print(f'  triangles of G: {len(tri)}, faces 2n-4 = {2*n-4}: separating triangles {len(tri) - (2*n-4)}')
    res = {}
    for orient in (1, -1):
        for mode in ('H2', 'H3'):
            K.mode = mode
            okm = all(K.is_impasse(c, orient) for c in L) and all(
                K.is_impasse(K.op(o, c, orient), orient) for c in L for o in OPS)
            print(f'  orient {orient:+d}, impasse reading {mode}: every member and every one-operation result '
                  f'is an impasse: {okm}')
        K.mode = 'H1'
        imp = all(K.is_impasse(c, orient) for c in L)
        perms = {}
        ok_all = True
        for o in OPS:
            pm = []
            for c in L:
                d = K.op(o, c, orient)
                if d not in idx or not K.is_impasse(d, orient):
                    ok_all = False
                pm.append(idx.get(d, -1))
            assert sorted(pm) == list(range(len(L))), (o, 'not a permutation')
            perms[o] = pm
        print(f'  orient {orient:+d}: every member an impasse: {imp}; every operation possible on every member '
              f'(result in the class and an impasse): {ok_all}')
        # induced action on the classes up to names (well defined?)
        cperm = {}
        for o, pm in perms.items():
            m = {}
            for i, j in enumerate(pm):
                assert m.setdefault(cof[i], cof[j]) == cof[j], 'not well defined on classes'
            cperm[o] = [m[i] for i in range(len(cls))]
        res[orient] = (perms, cperm)
        for o in OPS:
            print(f'    {o:5s}: order on {len(L)} labelled = {order(perms[o]):3d} cycle type {cycle_type(perms[o])}; '
                  f'on {len(cls)} classes = {order(cperm[o])} {cycle_type(cperm[o])}')
        comp = lambda p, r: [p[r[i]] for i in range(len(r))]  # p after r
        ident = list(range(len(L)))
        rel = {'gamma^2': comp(perms['gamma'], perms['gamma']) == ident,
               'delta^2': comp(perms['delta'], perms['delta']) == ident,
               'eps^2': comp(perms['eps'], perms['eps']) == ident,
               'theta^2': comp(perms['theta'], perms['theta']) == ident,
               'beta.alpha': comp(perms['beta'], perms['alpha']) == ident,
               'alpha.beta': comp(perms['alpha'], perms['beta']) == ident,
               'eta.zeta': comp(perms['eta'], perms['zeta']) == ident,
               'zeta.eta': comp(perms['zeta'], perms['eta']) == ident}
        print('    Kittell p. 409 relations (= identity on the labelled class):', rel)
        if PermutationGroup is not None:
            G = PermutationGroup([Permutation(perms[o]) for o in OPS])
            H = PermutationGroup([Permutation(cperm[o]) for o in OPS])
            print(f'    impasse group on the {len(L)} labelled colourings: order {G.order()}, transitive '
                  f'{G.is_transitive()}, orbits {len(G.orbits())}')
            print(f'    impasse group on the {len(cls)} classes: order {H.order()}, transitive {H.is_transitive()}, '
                  f'dihedral {H.is_dihedral}; point stabiliser order {H.stabilizer(0).order()}')
            print(f'    labelled group: abelian {G.is_abelian}, centre order {G.center().order()}, '
                  f'point stabiliser order {G.stabilizer(0).order()}')
            for sub in (['alpha', 'beta', 'gamma', 'delta', 'zeta', 'eta'],):
                Gs = PermutationGroup([Permutation(perms[o]) for o in sub])
                print(f'    subgroup <{",".join(sub)}> on labelled: order {Gs.order()}, orbits {len(Gs.orbits())}')
    # ring patterns
    rw = Counter(tuple(c[r] for r in K.ring) for c in L)
    print(f'  distinct labelled ring colourings among the {len(L)}: {len(rw)} (of the 120 with four colours); '
          f'multiplicities {sorted(Counter(rw.values()).items())}')
    # orbit of c0 under alpha: ring arrangements
    perms = res[1][0]
    i = idx[c0]; seq = [i]
    while True:
        i = perms['alpha'][i]
        if i == seq[0]:
            break
        seq.append(i)
    print(f'  alpha-orbit of the listed colouring: length {len(seq)}; distinct ring colourings on it '
          f'{len({tuple(L[j][r] for r in K.ring) for j in seq})}; distinct up to names {len({cof[j] for j in seq})}')
    # compare with R
    for side in ('head', 'tail'):
        Rl = [idx.get(K.R(c, side), -1) for c in L]
        assert -1 not in Rl and sorted(Rl) == list(range(len(L)))
        Rc = {}
        for i2, j in enumerate(Rl):
            assert Rc.setdefault(cof[i2], cof[j]) == cof[j]
        Rc = [Rc[x] for x in range(len(cls))]
        out = []
        for orient in (1, -1):
            for o in ('alpha', 'beta'):
                out.append(f'R({side})=={o}[orient {orient:+d}]: labelled {Rl == res[orient][0][o]}, '
                           f'classes {Rc == res[orient][1][o]}')
        print(f'  R ({side} side switched): order labelled {order(Rl)} cycle type {cycle_type(Rl)}; on classes '
              f'{cycle_type(Rc)}')
        print('    ' + '; '.join(out))


if __name__ == '__main__':
    for p in sys.argv[1:]:
        run(p)
