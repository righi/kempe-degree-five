"""Part 2: the 20 colourings, their two-colour forests, the Kempe switch table, consecutive differences.
python -I classes.py > classes.out ; also writes switches.tsv and states.tsv"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json
from collections import Counter
import networkx as nx
from w81 import load, NAMES, canon, PAIRS, components, switch, kempe_class

G, C = load(); H = G.copy(); H.remove_node(0)
V = sorted(H); RIM = [1, 2, 3, 4, 5]; PATCH = {11, 12, 13, 14, 15, 16}
stored = [(nm, dict(zip(range(1, 81), s))) for nm, s in C]
for nm, col in stored:
    assert all(col[a] != col[b] for a, b in H.edges()), nm
cls, edges = kempe_class(H, stored[0][1])
print('class size', len(cls), ' all bad (4 colours on rim):', all(len({k[i - 1] for i in RIM}) == 4 for k in cls))
# ---- R-cycle order s_0..s_19: s_0..s_9 = stored X_0,Y_0,...,X_4,Y_4; s_{k+10} = the class member that agrees with s_k off the patch
key = {}
for k, (nm, col) in enumerate(stored): key[canon(col, V)] = k
offp = [x for x in V if x not in PATCH]
for kk in cls:
    if kk in key: continue
    c = canon(dict(zip(V, kk)), offp)
    m = [k for k, (nm, col) in enumerate(stored) if canon(col, offp) == c]
    assert len(m) == 1; key[kk] = m[0] + 10
assert sorted(key.values()) == list(range(20))
S0 = {key[k]: dict(zip(V, k)) for k in cls}
# R-cycle order (found from the Kempe graph, asserted below): t_i = S0[ORD[i]]
ORD = [0, 1, 12, 13, 4, 5, 16, 17, 8, 9, 10, 11, 2, 3, 14, 15, 6, 7, 18, 19]
S = {i: S0[ORD[i]] for i in range(20)}
key = {kk: ORD.index(key[kk]) for kk in key}
lab = {}
for i in range(20):
    o = ORD[i]; lab[i] = 't%d=%s%s' % (i, stored[o % 10][0], "'" if o >= 10 else '')
print('states t_0..t_19 in R-cycle order; name = stored colouring, primed = not stored: agrees off the patch with the stored one of that name')
for k in range(20):
    diff = [x for x in V if S[k][x] != S[(k + 10) % 20][x]]
    print('  %-10s rim %s  patch(z,u0..u4) %s  p0..p4 %s  differs from t_%d (both in canonical names) at %d vertices' % (
        lab[k], ''.join(S[k][i] for i in RIM), ''.join(S[k][i] for i in [16, 11, 12, 13, 14, 15]),
        ''.join(S[k][i] for i in range(6, 11)), (k + 10) % 20, len(diff)))
# ---- two-colour subgraphs per state
print('\nTwo-colour subgraphs (pair: #components; for each component: size, tree?, rim vertices it contains)')
tot = Counter()
rows = []
for k in range(20):
    col = S[k]; line = []; ntrees = 0; allforest = True
    for pr in PAIRS:
        comps = components(H, col, pr)
        desc = []
        for comp in comps:
            sub = H.subgraph(comp); tree = sub.number_of_edges() == len(comp) - 1
            allforest &= tree; ntrees += 1
            desc.append('%d%s{%s}' % (len(comp), '' if tree else '*', ','.join(NAMES[r] for r in comp if r in RIM)))
        line.append('%s:%s' % (''.join(pr), ' '.join(desc)))
    rows.append((k, ntrees, allforest))
    print('  %-10s forests:%s trees:%d | %s' % (lab[k], allforest, ntrees, ' | '.join(line)))
# ---- switch table
inv = {kk: key[kk] for kk in cls}
tsv = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'switches.tsv'), 'w')
tsv.write('state\tpair\tcomponent_size\trim_vertices\tcomponent\tresult_state\n')
nontriv = 0; adj = {k: set() for k in range(20)}
for kk, pr, comp, nk in edges:
    a, b = inv[kk], inv[nk]
    rimv = ','.join(NAMES[r] for r in comp if r in RIM)
    tsv.write('t%d\t%s\t%d\t%s\t%s\tt%d\n' % (a, ''.join(pr), len(comp), rimv, ' '.join(map(str, comp)), b))
    if a != b: nontriv += 1; adj[a].add(b)
tsv.close()
print('\nswitches: total component switches', len(edges), ' nontrivial (result != state)', nontriv)
print('Kempe graph on s_0..s_19 (neighbours):')
for k in range(20): print('  t%-2d -> %s' % (k, sorted(adj[k])))
print('undirected edges', sum(len(a) for a in adj.values()) // 2)
# ---- consecutive steps s_k -> s_{k+1}: which switch(es) realise it, sizes, nested/disjoint
print('\nR-steps s_k -> s_{k+1} (the switch(es) realising it; changed set = smaller of component / its pair-complement)')
steps = {}
for kk, pr, comp, nk in edges:
    a, b = inv[kk], inv[nk]
    if b == (a + 1) % 20: steps.setdefault(a, []).append((pr, comp))
chg = {}
for k in range(20):
    out = []
    for pr, comp in steps.get(k, []):
        out.append('%s size %d rim {%s}' % (''.join(pr), len(comp), ','.join(NAMES[r] for r in comp if r in RIM)))
    pr, comp = min(steps[k], key=lambda t: len(t[1]))
    chg[k] = set(comp)
    print('  t%-2d -> t%-2d via %s' % (k, (k + 1) % 20, ' / '.join(out)))
print('relation of consecutive switched sets (smallest realising component):')
for k in range(20):
    A, B = chg[k], chg[(k + 1) % 20]
    rel = 'disjoint' if not A & B else ('nested' if A <= B or B <= A else 'overlap %d' % len(A & B))
    print('  step %d (|%d|) vs step %d (|%d|): %s' % (k, len(A), (k + 1) % 20, len(B), rel))
# vertex-level: how many vertices change colour between s_k and s_{k+1} after best renaming
import itertools
def dist(c1, c2):
    best = None
    for perm in itertools.permutations('abcd'):
        m = dict(zip('abcd', perm)); d = sum(1 for x in V if m[c1[x]] != c2[x])
        best = d if best is None else min(best, d)
    return best
print('min Hamming distance (over renamings) s_k vs s_{k+1}:', [dist(S[k], S[(k + 1) % 20]) for k in range(20)])
print('min Hamming distance s_k vs s_{k+10}:', [dist(S[k], S[(k + 10) % 20]) for k in range(10)])
assert all((k+1)%20 in adj[k] for k in range(20))
json.dump({str(k): ''.join(S[k][x] for x in V) for k in range(20)}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'states.json'), 'w'), indent=0)
