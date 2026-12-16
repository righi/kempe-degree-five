"""Alternative reading: removal must take a vertex of MINIMUM degree in the current graph (ties by label).
Search for such an order, v removed first, whose lowest-index greedy re-insertion lands in the bad class.
Peeling condition for removing x (target colouring T): every colour below T(x) is on an alive neighbour of x.
  python -I mindeg_search.py WITNESS CERTIFICATE [tries] [seed]"""
import sys, itertools, random
from collections import deque
import networkx as nx
wit, cert = sys.argv[1], sys.argv[2]
tries = int(sys.argv[3]) if len(sys.argv) > 3 else 2000
rng = random.Random(int(sys.argv[4]) if len(sys.argv) > 4 else 1)
edges = []; n = None
for ln in open(wit):
    p = ln.split()
    if p and p[0] == 'V': n = int(p[1])
    if p and p[0] == 'E': edges.append((int(p[1]), int(p[2])))
G = nx.Graph(edges); N = {x: set(G[x]) for x in G}; v = 0
for ln in open(cert):
    p = ln.split()
    if p and p[0] == 'TARGET': T0 = tuple('RGBY'.index(ch) for ch in p[1])
H = G.subgraph(range(1, n))
def switches(c):
    for a, b in itertools.combinations(range(4), 2):
        for comp in nx.connected_components(H.subgraph([x for x in H if c[x-1] in (a, b)])):
            d = list(c)
            for y in comp: d[y-1] = a+b-d[y-1]
            yield tuple(d)
seen = {T0}; q = deque([T0])
while q:
    c = q.popleft()
    for d in switches(c):
        if d not in seen: seen.add(d); q.append(d)
targets = sorted(seen); print('targets (labelled):', len(targets))

def attempt(T):
    col = {x: T[x-1] for x in range(1, n)}
    alive = set(range(n)); alive.discard(v); order = [v]
    deg = {x: len(N[x] & alive) for x in alive}
    while alive:
        md = min(deg[x] for x in alive)
        cand = [x for x in alive if deg[x] == md and
                set(range(col[x])) <= {col[u] for u in N[x] if u in alive}]
        if not cand: return None
        mx = max(col[x] for x in cand)            # prefer high colours (hardest to satisfy later)
        x = rng.choice([y for y in cand if col[y] == mx] if rng.random() < 0.7 else cand)
        order.append(x); alive.discard(x)
        for u in N[x]:
            if u in alive: deg[u] -= 1
    return order

def replay(order):
    # independent re-check: min-degree rule with label = position, greedy colours
    label = {x: i for i, x in enumerate(order)}; alive = set(range(n)); got = []
    while alive:
        deg = {x: len(N[x] & alive) for x in alive}; md = min(deg.values())
        x = min((y for y in alive if deg[y] == md), key=label.get); got.append(x); alive.discard(x)
    assert got == order
    col = {}
    for x in reversed(order[1:]):
        used = {col[u] for u in N[x] if u in col}; assert len(used) < 4
        col[x] = min(set(range(4)) - used)
    return tuple(col[x] for x in range(1, n))

best = 0; hits = 0
for t in range(tries):
    T = rng.choice(targets); o = attempt(T)
    if o:
        c = replay(o); assert c == T and c in seen
        hits += 1
        if hits == 1:
            print('FOUND min-degree order:', ' '.join(map(str, o)))
            print('TARGET', ''.join('RGBY'[z] for z in c))
        break
print('tries', t+1, 'hits', hits)
