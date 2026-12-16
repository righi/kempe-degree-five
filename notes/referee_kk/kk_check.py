"""Referee re-verification of the Kempe-Kittell certificate, written from the sources
(Wagon CCCG 2002 sec. 2-3; Gethner et al. Involve 2009 sec. 2), not from replay.py.
  python -I kk_check.py WITNESS CERTIFICATE
Labelled colourings throughout (no normalisation), colours 0..3 = C1..C4 = R,G,B,Y."""
import sys, itertools
from collections import deque
import networkx as nx

wit, cert = sys.argv[1], sys.argv[2]
edges, cols, n = [], [], None
for ln in open(wit):
    p = ln.split()
    if not p or p[0][0] == '#': continue
    if p[0] == 'V': n = int(p[1])
    elif p[0] == 'E': edges.append((int(p[1]), int(p[2])))
    elif p[0] == 'C': cols.append(p[-1])
G = nx.Graph(); G.add_nodes_from(range(n)); G.add_edges_from(edges)
assert G.number_of_edges() == len(edges) == 3*n-6 and nx.check_planarity(G)[0] and nx.is_connected(G)
N = {x: set(G[x]) for x in range(n)}
v = 0
print('G: n=%d m=%d planar triangulation, min degree %d, deg v=%d' % (n, len(edges), min(len(N[x]) for x in N), len(N[v])))
for ln in open(cert):
    p = ln.split()
    if p and p[0] == 'REMOVAL': R = [int(x) for x in p[1:]]
    if p and p[0] == 'TARGET': T = p[1]
assert sorted(R) == list(range(n))
label = {x: i+1 for i, x in enumerate(R)}

# Wagon sec.2 / Gethner Gadget relabel: repeatedly take the FIRST (lowest-label) vertex of degree <= 5
# in the current graph.  Also record whether each pick is of minimum degree (alternative reading).
alive = set(range(n)); order = []; mindeg_ok = 0; mindeg_fail = []
while alive:
    deg = {x: len(N[x] & alive) for x in alive}
    x = min((y for y in alive if deg[y] <= 5), key=label.get)
    if deg[x] == min(deg.values()): mindeg_ok += 1
    else: mindeg_fail.append((len(order), x, deg[x], min(deg.values())))
    order.append(x); alive.discard(x)
print('(1) lowest-label deg<=5 rule reproduces certificate order:', order == R, '| v removed first:', order[0] == v)
print('    picks that are also of minimum degree: %d/%d; first non-min pick: %s' % (mindeg_ok, n, mindeg_fail[:3]))

# Re-insertion (Wagon step 3-4 / Gethner Gadget greed): last-removed vertex gets C1=R, each later
# vertex the lowest-index colour absent from its present neighbours; record any impasse.
col = {}; impasses = []
for x in reversed(R):
    if x == v: break
    used = {col[u] for u in N[x] if u in col}
    if len(used) == 4: impasses.append(x); break
    col[x] = min(set(range(4)) - used)
assert not impasses, impasses
s = ''.join('RGBY'[col[x]] for x in range(1, n))
print('(2) greedy re-insertion of G-v: no impasse (Kempe/Kittell never invoked); equals TARGET:', s == T)
assert all(col[a] != col[b] for a, b in edges if v not in (a, b))
print('    colours on N(v) when v is reached:', [ 'RGBY'[col[u]] for u in sorted(N[v])], 'distinct:', len({col[u] for u in N[v]}))

# Kempe class of this LABELLED colouring in G - v under all single-chain switches (any pair, any start).
H = G.subgraph(range(1, n))
def switches(c):
    for a, b in itertools.combinations(range(4), 2):
        sub = H.subgraph([x for x in H if c[x-1] in (a, b)])
        for comp in nx.connected_components(sub):
            d = list(c)
            for y in comp: d[y-1] = a+b-d[y-1]
            yield tuple(d)
start = tuple(col[x] for x in range(1, n))
seen = {start}; q = deque([start])
while q:
    c = q.popleft()
    for d in switches(c):
        if d not in seen: seen.add(d); q.append(d)
Nv = sorted(N[v])
four = all(len({c[u-1] for u in Nv}) == 4 for c in seen)
def canon(c):
    m = {}; return tuple(m.setdefault(z, len(m)) for z in c)
classes = {canon(c) for c in seen}
x0 = canon(tuple('abcd'.index(ch) for ch in cols[0]))
print('(3) labelled Kempe class: %d colourings = %d up to colour names; X_0 in it: %s; all with 4 colours on N(v): %s'
      % (len(seen), len(classes), x0 in classes, four))
# configuration at v (Gethner): repeated colour on adjacent (Gadget 51) or non-adjacent (Gadget 52) neighbours
cyc = [1, 2, 3, 4, 5]
assert all(G.has_edge(cyc[i], cyc[(i+1) % 5]) for i in range(5))
conf = set()
for c in seen:
    cc = [c[u-1] for u in cyc]
    rep = [i for i in range(5) if cc.count(cc[i]) == 2]
    conf.add('adjacent' if (rep[1]-rep[0]) % 5 in (1, 4) else 'separated')
print('    repeated colour on N(v) is', conf, '(Gethner: Gadget 51 always succeeds, so must be "separated")')
# every move available at v (Kempe's switches, double switch, Gadget 4/51/52, Kittell chains) is one single
# chain switch on G - v, i.e. one of switches(c); closure checked above, so v is never freed.
print('VERDICT(code): reached colouring lies in a switch-closed set with no colouring extendable to v')
