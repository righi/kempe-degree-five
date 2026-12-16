"""Referee P3: check Table 1 (profile) of the paper on the printed example, from the appendix only.
Usage: python -I profile.py <paper3_tables.tex>
"""
import sys, re, itertools
from collections import deque
src = open(sys.argv[1], encoding="utf-8").read()
rot = {}
for m in re.finditer(r"^(\d+)(?: \(\$[^$]*\$\))? & (\d+) & ([\d, ]+)\\\\", src, re.M):
    rot[int(m.group(1))] = [int(t) for t in m.group(3).split(",")]
adj = {x: set(rot[x]) for x in rot}
cols = {t + j: s.replace(" ", "") for t, j, s in re.findall(r"^\$([XY])_\{(\d)\}\$ & \\texttt\{([abcd ]+)\}\\\\", src, re.M)}
patch = {11, 12, 13, 14, 15, 16}
ann = [x for x in range(1, 81) if x not in patch]   # annulus incl. ring and inner pentagon
R = [1, 2, 3, 4, 5]; P = [6, 7, 8, 9, 10]
def relabel(s, j, ringword, pentword):
    col = {i + 1: ch for i, ch in enumerate(s)}
    m = {}
    for k in range(5):
        m[col[R[(k + j) % 5]]] = ringword[k]
    for k in range(5):
        c = col[P[(k + j) % 5]]
        if c in m: assert m[c] == pentword[k], (s, j)
        else: m[c] = pentword[k]
    return {x: m[c] for x, c in col.items()}, {("r%d" % k): R[(k + j) % 5] for k in range(5)} | {("p%d" % k): P[(k + j) % 5] for k in range(5)}
def comps(col, pair, S):
    seen = set(); out = []
    for s in S:
        if col[s] in pair and s not in seen:
            c = {s}; dq = deque([s]); seen.add(s)
            while dq:
                x = dq.popleft()
                for y in adj[x]:
                    if y in S and y not in seen and col[y] in pair: seen.add(y); c.add(y); dq.append(y)
            out.append(c)
    return out
Sset = set(ann)
for name, rw, pw in (("X", "abacd", "dbabc"), ("Y", "acdab", "bcdcd")):
    for j in range(5):
        col, lab = relabel(cols[name + str(j)], j, rw, pw)
        inv = {v: k for k, v in lab.items()}
        line = []
        for pair in ("ab", "ac", "ad", "bc", "bd", "cd"):
            cs = comps(col, pair, Sset)
            ne = sum(1 for a in Sset for b in adj[a] if b in Sset and a < b and col[a] in pair and col[b] in pair)
            nv = sum(len(c) for c in cs)
            cyc = ne - nv + len(cs)
            desc = ["{" + ",".join(sorted(inv[x] for x in c if x in inv)) + "}" for c in cs]
            line.append("%s:%s%s" % (pair, " ".join(desc), "" if cyc == 0 else " CYCLES=%d" % cyc))
        print(name + str(j), " | ".join(line))
