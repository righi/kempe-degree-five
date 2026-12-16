# (1) contract the witness's triangles (3-cut lemma) and recheck the 20-class;
# (2) Kempe component of the A colouring in F (capped): types, violations of D-D switches;
# (3) Hamming distance from the A colouring to the 20-class (min over S3).
import sys, itertools
sys.path.insert(0, '.')
from collections import Counter, deque
from wit import load, Pole, canon
import networkx as nx

n, E, root, acol = load()
PAIRS = ((0, 1), (0, 2), (1, 2))

def analyse_class(n, E, root, tag):
    P = Pole(n, E); P.check(root)
    L, sw = P.kclass(root)
    hs = [sum(len(P.comps(c, a, b)) for a, b in PAIRS) % 2 for c in L]
    v = 0
    for i, j, ab, comp in sw:
        r = int(P.wtype(L[i])[1] != P.wtype(L[j])[1]); v += int((hs[i] ^ hs[j]) != r)
    print(tag, 'n', n, 'class size', len(L), 'switches', len(sw), 'violations', v, 'types', Counter(P.wtype(c)[0] for c in L), flush=True)
    return P, L

P, L = analyse_class(n, E, root, 'original')
# find triangles among internal vertices
Gi = nx.Graph([(a, b) for a, b in E if a < n and b < n])
tris = [c for c in nx.enumerate_all_cliques(Gi) if len(c) == 3]
print('triangles', tris)
# contract each triangle to a vertex (colour of external edges preserved: a triangle's 3 external edges get 3 distinct colours)
E2 = list(E); col = list(root); acol2 = list(acol)
for T in tris:
    T = set(T); new = min(T)
    keep = []; kc = []; ka = []
    for i, (a, b) in enumerate(E2):
        if a in T and b in T: continue
        a2 = new if a in T else a; b2 = new if b in T else b
        keep.append((a2, b2)); kc.append(col[i]); ka.append(acol2[i])
    E2, col, acol2 = keep, kc, ka
# relabel vertices to 0..n'-1, stubs n'..n'+4 in order
internal = sorted({x for e in E2 for x in e if x < n})
stubs = [n + k for k in range(5)]
mp = {x: i for i, x in enumerate(internal)}; n2 = len(internal)
for k, s in enumerate(stubs): mp[s] = n2 + k
E3 = [(mp[a], mp[b]) for a, b in E2]
P2, L2 = analyse_class(n2, E3, col, 'triangles contracted')
P2.check(acol2); print('A colouring survives contraction:', P2.wtype(acol2))

# (2) A colouring component
cap = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
c0 = canon(acol); seen = {c0: 0}; LL = [c0]; q = deque([c0]); sw = []
while q and len(LL) < cap:
    c = q.popleft(); i = seen[c]
    for a, b in PAIRS:
        for comp in P.comps(c, a, b):
            d = list(c)
            for e in comp: d[e] = a + b - d[e]
            d = canon(d)
            if d not in seen: seen[d] = len(LL); LL.append(d); q.append(d)
            sw.append((i, seen[d]))
ty = [P.wtype(c) for c in LL]
print('A component: explored', len(LL), '(cap %d)' % cap, 'types', Counter(t[0] if t else None for t in ty))
hs = {}
def H(i):
    if i not in hs: hs[i] = sum(len(P.comps(LL[i], a, b)) for a, b in PAIRS) % 2
    return hs[i]
dd = Counter()
for i, j in sw[:20000]:
    if ty[i] and ty[j] and ty[i][0] == 'D' and ty[j][0] == 'D':
        r = int(ty[i][1] != ty[j][1]); dd['DD viol' if (H(i) ^ H(j)) != r else 'DD ok'] += 1
print('A component D-D switches (first 20000 switches):', dict(dd))
# (3) Hamming distance
best = None
for c in L:
    for p in itertools.permutations(range(3)):
        d = sum(1 for e in range(len(E)) if p[c[e]] != acol[e])
        best = d if best is None or d < best else best
print('min Hamming distance A colouring to class:', best, 'of', len(E))
