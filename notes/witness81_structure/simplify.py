"""Part 5: try to shrink the witness while keeping a bad-only Kempe class of 20 colourings.
Moves (all on the annulus 17..80, rim/pentagon/patch kept):
  DEL  delete an annulus vertex x (deg <= 7) and retriangulate its link polygon without new vertices, keeping the
       restrictions of all 20 states proper (necessary for the class to survive with the same states);
  FLIP replace edge xy (faces xyw, xyw') by ww' when ww' is a non-edge and w, w' differ in all 20 states.
Acceptance: G' simple plane triangulation, Kempe class of (t_0 restricted) in G' - v has exactly 20 members, all bad.
Greedy: apply any DEL that is accepted; if none, try FLIPs (one at a time, each followed by a DEL round). Time cap.
python -I simplify.py > simplify.out"""
import os, sys, time, json, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import networkx as nx
from w81 import load, canon, PAIRS, components, switch
from collections import deque

D = os.path.dirname(os.path.abspath(__file__))
T0 = time.time(); CAP = float(sys.argv[1]) if len(sys.argv) > 1 else 900
G, C = load()
St = {int(k): dict(zip(range(1, 81), s)) for k, s in json.load(open(os.path.join(D, 'states.json'))).items()}
KEEP = set(range(17))


def link_cycle(G, x):
    ok, emb = nx.check_planarity(G)
    return list(emb.neighbors_cw_order(x))


def triangulations(poly):
    if len(poly) <= 3: yield []; return
    a, b = poly[0], poly[-1]
    for i in range(1, len(poly) - 1):
        c = poly[i]
        for t1 in triangulations(poly[:i + 1]):
            for t2 in triangulations(poly[i:]):
                ch = []
                if i > 1: ch.append((a, c))
                if i < len(poly) - 2: ch.append((c, b))
                yield ch + t1 + t2


def accept(G2):
    if not nx.check_planarity(G2)[0]: return False
    n = G2.number_of_nodes()
    if G2.number_of_edges() != 3 * n - 6: return False
    if min(d for _, d in G2.degree()) < 3: return False
    H = G2.copy(); H.remove_node(0)
    col0 = {x: St[0][x] for x in H}
    cls = capped_class(H, col0, 20)
    if cls is None or len(cls) != 20: return False
    Vs = sorted(H); rimidx = [Vs.index(r) for r in (1, 2, 3, 4, 5)]
    return all(len({k[i] for i in rimidx}) == 4 for k in cls)


def capped_class(H, col0, cap):
    verts = sorted(H); rim = [verts.index(r) for r in (1, 2, 3, 4, 5)]
    k0 = canon(col0, verts); seen = {k0}; q = deque([k0])
    while q:
        k = q.popleft(); col = dict(zip(verts, k))
        for pr in PAIRS:
            for comp in components(H, col, pr):
                nk = canon(switch(col, comp, pr), verts)
                if nk not in seen:
                    if len({nk[i] for i in rim}) < 4 or len(seen) >= cap: return None   # good state or too many: reject early
                    seen.add(nk); q.append(nk)
    return seen


def proper_all(G2, edges):
    return all(St[k][a] != St[k][b] for a, b in edges for k in range(20))


log = []
def try_dels(G):
    for x in sorted(set(G) - KEEP, key=lambda v: G.degree(v)):
        if time.time() - T0 > CAP: return None
        if G.degree(x) > 7: continue
        cyc = link_cycle(G, x)
        if not cyc: continue
        for ch in triangulations(cyc):
            if any(G.has_edge(a, b) for a, b in ch): continue
            if not proper_all(G, ch): continue
            global ndel; ndel += 1
            G2 = G.copy(); G2.remove_node(x); G2.add_edges_from(ch)
            if accept(G2): return G2, ('DEL', x, ch)
    return None


tested_flips = 0; ndel = 0
while time.time() - T0 < CAP:
    r = try_dels(G)
    if r: G, mv = r; log.append(mv); print('accepted', mv, 'n =', G.number_of_nodes(), flush=True); continue
    done = False
    for x, y in list(G.edges()):
        if time.time() - T0 > CAP: break
        if x in KEEP and y in KEEP: continue
        w = list(set(G[x]) & set(G[y]))
        if len(w) != 2 or G.has_edge(*w) or not proper_all(G, [tuple(w)]): continue
        G2 = G.copy(); G2.remove_edge(x, y); G2.add_edge(*w); tested_flips += 1
        if not accept(G2): continue
        r = try_dels(G2)
        if r: G, mv = r; log.append(('FLIP', x, y, tuple(w))); log.append(mv); print('accepted flip+del', log[-2:], 'n =', G.number_of_nodes(), flush=True); done = True; break
    if not done: break
print('DEL candidates proper in all 20 states (tested):', ndel, ' flips tested (proper in all 20 states):', tested_flips)
print('final n =', G.number_of_nodes(), 'moves', log, 'time', round(time.time() - T0))
if log:
    n = G.number_of_nodes(); m = n - 17
    relabel = {x: x for x in range(17)}; nxt = 17
    for x in sorted(set(G) - set(range(17))): relabel[x] = nxt; nxt += 1
    G3 = nx.relabel_nodes(G, relabel)
    inv = {v: k for k, v in relabel.items()}
    fn = os.path.join(D, 'witness_m%d.txt' % m)
    with open(fn, 'w') as f:
        f.write('# reduced from quick_dec15/r3_witness_m64.txt by simplify.py; moves (old labels): %s\n' % log)
        f.write('# same conventions; C lines = the 10 stored colourings restricted\nV %d\n' % n)
        for a, b in sorted(tuple(sorted(e)) for e in G3.edges()): f.write('E %d %d\n' % (a, b))
        for t, (nm, s) in enumerate(C):
            col = dict(zip(range(1, 81), s))
            f.write('C %d %s %s\n' % (t, nm, ''.join(col[inv[i]] for i in range(1, n))))
    print('wrote', fn)
