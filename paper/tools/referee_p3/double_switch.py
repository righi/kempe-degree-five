"""Referee P3: Kempe's double switch applied SIMULTANEOUSLY (chains computed in the original
colouring, Heawood's reading of Kempe 1879) on the 20 members of the class, from the appendix only.
Usage: python -I double_switch.py <paper3_tables.tex>
"""
import sys, re, itertools
from collections import deque
src = open(sys.argv[1], encoding="utf-8").read()
rot = {}
for m in re.finditer(r"^(\d+)(?: \(\$[^$]*\$\))? & (\d+) & ([\d, ]+)\\\\", src, re.M):
    rot[int(m.group(1))] = [int(t) for t in m.group(3).split(",")]
n = len(rot); adj = {x: set(rot[x]) for x in rot}
E = {(min(a, b), max(a, b)) for a in rot for b in rot[a] if a and b}
V = list(range(1, n)); ring = [1, 2, 3, 4, 5]
cols = re.findall(r"^\$([XY])_\{(\d)\}\$ & \\texttt\{([abcd ]+)\}\\\\", src, re.M)
def norm(col):
    m = {}; return tuple(m.setdefault(col[x], len(m)) for x in V)
def chain(col, s, pair):
    comp = {s}; dq = deque([s])
    while dq:
        x = dq.popleft()
        for y in adj[x]:
            if y and y not in comp and col[y] in pair: comp.add(y); dq.append(y)
    return comp
def allnbrs(t):
    col = dict(zip(V, t)); out = set()
    for p in itertools.combinations(range(4), 2):
        seen = set()
        for s in V:
            if col[s] in p and s not in seen:
                c = chain(col, s, p); seen |= c
                cc = dict(col)
                for x in c: cc[x] = p[0] + p[1] - col[x]
                out.add(norm(cc))
    return out
t0 = norm({i + 1: "abcd".index(ch) for i, ch in enumerate(cols[0][2].replace(" ", ""))})
S = {t0}; dq = deque([t0])
while dq:
    t = dq.popleft()
    for u in allnbrs(t):
        if u not in S: S.add(u); dq.append(u)
print("class size", len(S))
stats = {"single_free": 0, "seq_in_S": 0, "sim_overlap": 0, "sim_improper": 0, "sim_proper_freed": 0, "sim_proper_bad": 0}
for t in S:
    col = dict(zip(V, t))
    w = [col[r] for r in ring]
    # repeated colour at positions i and i+2
    i = next(i for i in range(5) if w[i] == w[(i + 2) % 5])
    v5, v1, v2, v3, v4 = [ring[(i + k) % 5] for k in range(5)]
    c1, c2, c3, c4 = col[v1], col[v2], col[v3], col[v4]
    assert col[v5] == c2 and len({c1, c2, c3, c4}) == 4
    # single switches must fail (13 chain from v1 reaches v3, 14 chain reaches v4)
    if v3 not in chain(col, v1, (c1, c3)) or v4 not in chain(col, v1, (c1, c4)):
        stats["single_free"] += 1
    A = chain(col, v2, (c2, c4)); B = chain(col, v5, (c2, c3))
    # sequential
    cs = dict(col)
    for x in A: cs[x] = c2 + c4 - col[x]
    B2 = chain(cs, v5, (c2, c3))
    for x in B2: cs[x] = c2 + c3 - cs[x]
    if norm(cs) in S: stats["seq_in_S"] += 1
    # simultaneous
    if A & B:
        stats["sim_overlap"] += 1; continue
    cm = dict(col)
    for x in A: cm[x] = c2 + c4 - col[x]
    for x in B: cm[x] = c2 + c3 - col[x]
    if any(cm[a] == cm[b] for a, b in E):
        stats["sim_improper"] += 1
    elif len({cm[r] for r in ring}) < 4:
        stats["sim_proper_freed"] += 1
    else:
        stats["sim_proper_bad"] += 1
print(stats)
