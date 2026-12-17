"""rs_labelled.py WITNESS -- size of the LABELLED Kempe class (no quotient by colour names) of colouring 0 of G - v, v = 0,
and of the class up to names; checks all members bad (4 colours on N(v)).  Tests whether the labelled class is closed under
all 24 colour permutations (labelled size = 24 x unlabelled)."""
import sys, itertools
E = []; C = None; n = None
for l in open(sys.argv[1]):
    p = l.split()
    if not p: continue
    if p[0] == 'V': n = int(p[1])
    elif p[0] == 'E': E.append((int(p[1]), int(p[2])))
    elif p[0] == 'C' and C is None: C = p[-1]
adj = {i: set() for i in range(n)}
for a, b in E: adj[a].add(b); adj[b].add(a)
names = sorted(set(C)); c0 = tuple(names.index(ch) for ch in C)   # colour of vertex i+1 = c0[i]
vs = list(range(1, n)); nb = [[w - 1 for w in adj[u] if w != 0] for u in vs]; L = [u - 1 for u in adj[0]]
assert all(c0[i] != c0[j] for i in range(n - 1) for j in nb[i])
def sw(c):
    for p, q in itertools.combinations(range(4), 2):
        seen = set()
        for s in range(len(c)):
            if c[s] not in (p, q) or s in seen: continue
            comp = {s}; st = [s]
            while st:
                x = st.pop()
                for y in nb[x]:
                    if y not in comp and c[y] in (p, q): comp.add(y); st.append(y)
            seen |= comp; d = list(c)
            for u in comp: d[u] = p + q - c[u]
            yield tuple(d)
def canon(c):
    m = {}; return tuple(m.setdefault(x, len(m)) for x in c)
S = {c0}; st = [c0]
while st:
    x = st.pop()
    for y in sw(x):
        if y not in S: S.add(y); st.append(y)
U = {canon(c) for c in S}
print("labelled class size", len(S), "; up to names", len(U), "; all bad:", all(len({c[i] for i in L}) == 4 for c in S),
      "; closed under S4:", all(tuple(s[x] for x in c) in S for c in S for s in itertools.permutations(range(4))))
