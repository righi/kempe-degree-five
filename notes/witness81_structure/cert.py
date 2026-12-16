"""Part 2/3: write the compact hand-checkable certificate (certificate.txt) and check it with code that uses only
the certificate and the edge list, counting the elementary checks of the proof outline in NOTES.md.
python -I cert.py > cert.out"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, itertools
from w81 import load, NAMES, PAIRS, components, switch, canon

D = os.path.dirname(os.path.abspath(__file__))
G, C = load(); H = G.copy(); H.remove_node(0); V = list(range(1, 81))
St = {int(k): dict(zip(V, s)) for k, s in json.load(open(os.path.join(D, 'states.json'))).items()}
RIM = [1, 2, 3, 4, 5]; PATCH = [16, 11, 12, 13, 14, 15]
stored = {nm: s for nm, s in C}

# ---------- write
L = ['# Certificate for Theorem 1 (81-vertex witness, quick_dec15/r3_witness_m64.txt). States t_0..t_19 in R-cycle order,',
     '# colour names canonical (first occurrence along vertices 1..80, so r0 r1 = a b).',
     '# W x w : vertex x has colour w[k] in t_k, k = 0..9; for k = 10..19 t_k = t_{k-10} except on the patch (P lines).',
     '# P x w : patch vertex x, colours in t_10..t_19.',
     '# K k pair n | A -> t_m : in t_k the pair subgraph has n = 2 components; A is the smaller one (vertex list);',
     '#   switching A (or the other component) gives t_m up to colour names. Pairs not listed for t_k are connected (1 component).']
diffs = {k: [x for x in V if St[k][x] != St[k + 10][x]] for k in range(10)}
assert all(set(d) <= set(PATCH) for d in diffs.values())
for x in V:
    L.append('W %d %s' % (x, ''.join(St[k][x] for k in range(10))))
for x in PATCH:
    L.append('P %d %s' % (x, ''.join(St[k][x] for k in range(10, 20))))
inv = {''.join(St[k][x] for x in V): k for k in range(20)}
for k in range(20):
    col = St[k]
    for pr in PAIRS:
        comps = components(H, col, pr)
        assert len(comps) <= 2
        if len(comps) == 2:
            A = min(comps, key=len)
            m = inv[canon(switch(col, A, pr), V)]
            L.append('K %d %s 2 | %s -> t_%d' % (k, ''.join(pr), ' '.join(map(str, A)), m))
open(os.path.join(D, 'certificate.txt'), 'w').write('\n'.join(L) + '\n')
print('certificate.txt lines:', len(L), ' K lines:', sum(1 for l in L if l.startswith('K')))

# ---------- check, from certificate.txt and the edge list only; count elementary checks
W = {}; Pt = {}; K = []
for l in open(os.path.join(D, 'certificate.txt')):
    p = l.split()
    if not p or p[0].startswith('#'): continue
    if p[0] == 'W': W[int(p[1])] = p[2]
    elif p[0] == 'P': Pt[int(p[1])] = p[2]
    elif p[0] == 'K':
        bar = p.index('|'); arrow = p.index('->')
        K.append((int(p[1]), p[2], [int(t) for t in p[bar + 1:arrow]], int(p[arrow + 1][2:])))
T = {}
for k in range(20):
    T[k] = {x: (W[x][k] if k < 10 else (Pt[x][k - 10] if x in Pt else W[x][k - 10])) for x in V}
E = [(a, b) for a, b in G.edges() if a and b]
cnt = {'edge inspections': 0, 'rim checks': 0, 'switch comparisons (vertices)': 0, 'distinctness': 0}
# (i)+(iii) one pass over the 232 edges per state: properness and union-find per pair
for k in range(20):
    c = T[k]; par = {}
    def f(x):
        while par.setdefault(x, x) != x: x = par[x]
        return x
    for a, b in E:
        cnt['edge inspections'] += 1
        assert c[a] != c[b]
        key = frozenset((c[a], c[b]))
        par[f((key, a))] = f((key, b))
    # components of each pair = classes of (pair, vertex) for vertices coloured in the pair
    listed = {pr: A for kk, pr, A, m in K if kk == k for pr in [pr]}
    for pr in PAIRS:
        key = frozenset(pr); vs = [x for x in V if c[x] in pr]
        roots = {}
        for x in vs: roots.setdefault(f((key, x)), []).append(x)
        n = len(roots); pname = ''.join(pr)
        if pname in listed:
            assert n == 2 and sorted(listed[pname]) in [sorted(r) for r in roots.values()], (k, pname)
        else:
            assert n == 1, (k, pname, n)
    cnt['rim checks'] += 1
    assert len({c[r] for r in RIM}) == 4
# (iv) each listed switch gives the listed state up to renaming
for k, pr, A, m in K:
    c = dict(T[k]); a, b = pr
    for x in A: c[x] = b if c[x] == a else a
    ren = {}
    for x in V:
        cnt['switch comparisons (vertices)'] += 1
        assert ren.setdefault(c[x], T[m][x]) == T[m][x]
# (v) distinct: canonical strings pairwise different
keys = [''.join(T[k][x] for x in V) for k in range(20)]
assert all(canon(T[k], V) == keys[k] for k in range(20)) and len(set(keys)) == 20
cnt['distinctness'] = 190
# closure and connectivity of the 25-edge graph
adj = {k: {m for kk, pr, A, m in K if kk == k} for k in range(20)}
seen = {0}; st = [0]
while st:
    x = st.pop()
    for y in adj[x]:
        if y not in seen: seen.add(y); st.append(y)
assert len(seen) == 20
print('all checks passed:', cnt)
print('K lines per state:', [sum(1 for kk, *_ in K if kk == k) for k in range(20)])
print('sizes of the listed smaller components:', [len(A) for k, pr, A, m in K])
print('total vertices in listed components:', sum(len(A) for k, pr, A, m in K))
