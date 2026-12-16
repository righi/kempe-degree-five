# anatomy of the VF witness
import sys, random
sys.path.insert(0, '.')
from collections import Counter, deque
from wit import load, Pole, canon
import networkx as nx

n, E, root, acol = load(); P = Pole(n, E)
L, sw = P.kclass(root)
print('class size', len(L), 'switches', len(sw))
PAIRS = ((0, 1), (0, 2), (1, 2))
info = []
for c in L:
    t = P.wtype(c)
    cs = {ab: P.comps(c, *ab) for ab in PAIRS}
    h = sum(len(v) for v in cs.values()) % 2
    tail, head, maj = t[1], t[2], t[3]
    tc, hc = c[P.stub[tail]], c[P.stub[head]]
    cl = []
    for ab, v in cs.items():
        for x in v:
            if not any(e in P.isstub for e in x):
                ty = 'P' if set(ab) == {tc, hc} else ('t' if tc not in ab else 'h')
                cl.append((ty, len(x)))
    info.append((t, h, cl))
print('types', Counter(i[0][0] for i in info))
print('per state (tail,h,closed cycles):', [(i[0][1], i[1], i[2]) for i in info])
viol = 0; kinds = Counter(); R = {}
for i, j, ab, comp in sw:
    ti, tj = info[i][0][1], info[j][0][1]
    r = int(ti != tj); v = int((info[i][1] ^ info[j][1]) != r); viol += v
    st = [P.isstub[e] for e in comp if e in P.isstub]
    pres = 3 - ab[0] - ab[1]; c = L[i]
    kind = 'cl' if not st else ('mj' if pres == info[i][0][3] else ('tp' if pres == c[P.stub[ti]] else 'hp'))
    kinds[kind] += 1
    if kind == 'tp' and (ti + 3) % 5 in st: R[i] = j
print('violations', viol, 'kinds', dict(kinds))
seen = set(); cyc = []
for i in range(len(L)):
    if i in seen: continue
    x = i; k = 0
    while x not in seen: seen.add(x); x = R[x]; k += 1
    cyc.append(k)
print('R cycles', cyc)
# active edges: union of all switched components (non-trivial)
active = set()
for i, j, ab, comp in sw:
    if i != j: active |= set(comp)
print('active edges', len(active), 'of', len(E))
# closed cycles lengths
print('closed cycle lengths', Counter(l for i in info for _, l in i[2]))
# graph: merge stub ends into vertex INF
G = nx.MultiGraph()
INF = n
for a, b in E:
    a = INF if a >= n else a; b = INF if b >= n else b
    G.add_edge(a, b)
Gi = nx.Graph([(a, b) for a, b in E if a < n and b < n])
print('internal simple?', Gi.number_of_edges() == sum(1 for a, b in E if a < n and b < n), 'girth', nx.girth(Gi))
print('internal connected', nx.is_connected(Gi), 'edge conn internal', nx.edge_connectivity(Gi))
# cut detection by random cycle-space labels on G (with INF)
Gs = G
T = nx.minimum_spanning_tree(nx.Graph(G))
lab = {}
random.seed(1)
edges = list(G.edges(keys=True))
tree = set()
for a, b in T.edges():
    # pick one key
    k = min(G[a][b].keys()); tree.add((min(a, b), max(a, b), k))
par = {}; depth = {}; root_v = 0
dq = deque([root_v]); par[root_v] = None; depth[root_v] = 0
while dq:
    x = dq.popleft()
    for y in T[x]:
        if y not in par: par[y] = x; depth[y] = depth[x] + 1; dq.append(y)
up = Counter()  # xor accumulated at vertex for edge (v,par v)
acc = {v: 0 for v in G.nodes()}
elab = {}
for a, b, k in edges:
    key = (min(a, b), max(a, b), k)
    if key in tree: continue
    r = random.getrandbits(62); elab[key] = r
    acc[a] ^= r; acc[b] ^= r
# tree edge label = xor of acc over subtree
order = sorted(par, key=lambda v: -depth[v])
sub = dict(acc)
for v in order:
    if par[v] is not None:
        elab[(min(v, par[v]), max(v, par[v]), min(G[v][par[v]].keys()))] = sub[v]
        sub[par[v]] ^= sub[v]
keys = list(elab); vals = [elab[k] for k in keys]
pos = {}
for i, v in enumerate(vals): pos.setdefault(v, []).append(i)
cuts2 = [(i, j) for v, l in pos.items() for i in l for j in l if i < j]
cuts3 = []
for i in range(len(vals)):
    for j in range(i + 1, len(vals)):
        x = vals[i] ^ vals[j]
        for k in pos.get(x, []):
            if k > j: cuts3.append((i, j, k))
def sides(cut):
    H = nx.MultiGraph(G)
    for idx in cut:
        a, b, k = keys[idx]; H.remove_edge(a, b, key=k)
    return [c for c in nx.connected_components(H)]
print('bridges', sum(1 for v in vals if v == 0), '2-cuts', len(cuts2))
nontriv = []
for c in cuts3:
    sd = sides(c)
    small = min(sd, key=len)
    if len(small) > 1: nontriv.append((len(small), INF in small))
print('3-cuts', len(cuts3), 'non-trivial (small side size, contains stubs):', Counter(nontriv))
