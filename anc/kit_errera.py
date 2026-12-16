"""Control: Kittell's statements about Errera's map (Bull. AMS 41 (1935) pp. 409-411).

Errera's map = the 17-region map of Kittell's Fig. 2: centre pentagon, a ring of 5 pentagons, a belt of 5 hexagons,
a ring of 5 pentagons (the ring), the outside pentagon (uncoloured).  Its dual is the plane triangulation built here
(17 vertices, 45 edges; the dual of the D5h C30 fullerene, i.e. the Errera graph).  v = 0 is the outside region.

usage:  python -I kit_errera.py
"""
import sys
from collections import Counter
sys.path.insert(0, __file__.rsplit('/', 1)[0] if '/' in __file__ else __file__.rsplit('\\', 1)[0])
from kit_ops import Near, OPS, canon

v = 0; r = [1, 2, 3, 4, 5]; h = [6, 7, 8, 9, 10]; a = [11, 12, 13, 14, 15]; c = 16
E = set()
add = lambda x, y: E.add((min(x, y), max(x, y)))
for i in range(5):
    j = (i + 1) % 5
    add(v, r[i]); add(r[i], r[j]); add(h[i], h[j]); add(a[i], a[j]); add(c, a[i])
    add(r[i], h[i]); add(r[j], h[i])          # band ring/hexagons: triangles r_i r_j h_i and h_i h_j r_j
    add(h[i], a[i]); add(h[j], a[i])          # band hexagons/inner: triangles h_i h_j a_i and a_i a_j h_j
E = sorted(E)
n = 17
assert len(E) == 45
deg = Counter(x for e in E for x in e)
print('Errera graph: V 17, E', len(E), 'degree sequence', sorted(Counter(deg.values()).items()))
try:
    import networkx as nx
    Gx = nx.Graph(E)
    print('  planar:', nx.check_planarity(Gx)[0], ' node connectivity:', nx.node_connectivity(Gx),
          ' |Aut| (vf2 count):', sum(1 for _ in nx.algorithms.isomorphism.GraphMatcher(Gx, Gx).isomorphisms_iter()))
except ImportError:
    pass
K = Near(n, E, v, r)
print('  triangles of G - v:', len(K.tri), '(expected 2*17-4-5 =', 2 * 17 - 4 - 5, ')')

# all proper colourings of K (labelled)
order = K.V
cols = []
col = [-1] * n
def rec(i):
    if i == len(order):
        cols.append(tuple(col)); return
    x = order[i]
    for k in range(4):
        if all(col[y] != k for y in K.Kadj[x]):
            col[x] = k; rec(i + 1); col[x] = -1
rec(0)
bad = [x for x in cols if K.roles(x) is not None]
imp = [x for x in bad if K.is_impasse(x)]
print(f'  colourings of G - v: {len(cols)} labelled ({len(cols)//24} up to names); bad {len(bad)//24}; '
      f'Kittell-impasse {len(imp)//24} (up to names)')

# Kempe classes of K: is any bad-only?
seen = {}
classes = []
for x in cols:
    if x in seen: continue
    S = {x}; q = [x]
    while q:
        y = q.pop()
        for z in K.all_switches(y):
            if z not in S: S.add(z); q.append(z)
    for y in S: seen[y] = len(classes)
    classes.append(S)
print(f'  Kempe classes (labelled): {len(classes)}; bad-only classes: '
      f'{sum(1 for S in classes if all(K.roles(y) is not None for y in S))}')

SIX = ['alpha', 'beta', 'gamma', 'delta', 'zeta', 'eta']
for mode, orient in [(m, o) for m in ('H1', 'H2', 'H3') for o in (1, -1)]:
    K.mode = mode
    imp = [x for x in bad if K.is_impasse(x, orient)]
    print(f'-- impasse reading {mode}, orientation {orient:+d}: {len(imp)//24} impasse colourings up to names')
    done = set(); comps = []
    for x in imp:
        if x in done: continue
        S = {x}; q = [x]; closed = True
        while q:
            y = q.pop()
            for o in SIX:
                z = K.op(o, y, orient)
                if not K.is_impasse(z, orient):
                    closed = False; continue
                if z not in S: S.add(z); q.append(z)
        done |= S
        comps.append((S, closed))
    good = [S for S, cl in comps if cl]
    print(f'  components of impasse colourings under the six operations: {len(comps)}; '
          f'on which all six are possible in any combination: {len(good)} (sizes {sorted(len(S) for S in good)})')
    for S in good:
        L = sorted(S); idx = {y: i for i, y in enumerate(L)}
        # alpha orbit
        y0 = L[0]; seq = [y0]; y = K.op('alpha', y0, orient)
        while y != y0:
            seq.append(y); y = K.op('alpha', y, orient)
        ring_arr = {tuple(z[t] for t in r) for z in seq}
        epsok = [K.is_impasse(K.op('eps', y, orient), orient) for y in L]
        thok = [K.is_impasse(K.op('theta', y, orient), orient) for y in L]
        excl = all(e != t for e, t in zip(epsok, thok))
        nm = len({canon(y, K.V) for y in L})
        print(f'   set of {len(L)} labelled ({nm} up to names): alpha-period {len(seq)}, all steps impasse; '
              f'{len(ring_arr)} ring arrangements on the alpha-orbit; eps possible on {sum(epsok)}, theta on '
              f'{sum(thok)}; exactly one of eps, theta possible at every member: {excl}')
        # up to names and the 20 automorphisms of the Errera graph fixing v (incl. reflections)
        try:
            auts = [m for m in nx.algorithms.isomorphism.GraphMatcher(Gx, Gx).isomorphisms_iter() if m[v] == v]
            orbs = set()
            for y in L:
                orbs.add(min(canon(tuple(y[m_inv] if m_inv != v else -1 for m_inv in
                                         [dict((b, a_) for a_, b in m.items())[t] for t in range(n)]), K.V)
                             for m in auts))
            print(f'   essentially different (up to names and the {len(auts)} symmetries fixing v): {len(orbs)}')
            # Kittell: 'eps is possible on two of the three different colorings but not on the third'
            ess = {}
            for y, e, t in zip(L, epsok, thok):
                key = min(canon(tuple(y[dict((b, a_) for a_, b in m.items())[t2]] if t2 != v else -1
                                      for t2 in range(n)), K.V) for m in auts)
                ess.setdefault(key, set()).add((e, t))
            print('   per essentially different colouring, (eps possible, theta possible):',
                  sorted(tuple(sorted(s)) for s in ess.values()))
        except NameError:
            pass
        # the group generated by all eight on this set, if eps/theta map into impasse sets only partly: report
    if orient == 1:
        # eps and theta both break the impasse somewhere in each good set (Kittell Figs. 8, 9)
        pass
