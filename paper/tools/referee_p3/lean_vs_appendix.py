"""Referee P3: tie lean/Witness81.lean data to the printed appendix (paper3_tables.tex).
Usage: python -I lean_vs_appendix.py <paper3_tables.tex> <Witness81.lean>
"""
import sys, re, ast, itertools
from collections import deque
src = open(sys.argv[1], encoding="utf-8").read()
lean = open(sys.argv[2], encoding="utf-8").read()
rot = {}
for m in re.finditer(r"^(\d+)(?: \(\$[^$]*\$\))? & (\d+) & ([\d, ]+)\\\\", src, re.M):
    rot[int(m.group(1))] = [int(t) for t in m.group(3).split(",")]
E_app = {(min(a, b), max(a, b)) for a in rot for b in rot[a]}
E_lean = set(ast.literal_eval(re.search(r"def edges : List \(Nat × Nat\) := (\[.*?\])\n", lean).group(1)))
print("edge sets equal:", E_app == E_lean, len(E_app), len(E_lean))
listed = ast.literal_eval(re.search(r"def listed : List \(List Nat\) := (\[.*?\]\])", lean, re.S).group(1))
S = ast.literal_eval(re.search(r"def S : List \(List Nat\) := (\[.*?\]\])", lean, re.S).group(1))
cols = [s.replace(" ", "") for _, _, s in re.findall(r"^\$([XY])_\{(\d)\}\$ & \\texttt\{([abcd ]+)\}\\\\", src, re.M)]
app = [[0] + ["abcd".index(ch) for ch in s] for s in cols]
print("Lean 'listed' equals appendix colourings (entries 1..80):", [a[1:] for a in app] == [l[1:] for l in listed])
adj = {x: set(rot[x]) for x in rot}; V = list(range(1, 81))
def norm(c):
    m = {}; return tuple(m.setdefault(c[x], len(m)) for x in V)
def nbrs(t):
    col = dict(zip(V, t)); out = set()
    for p in itertools.combinations(range(4), 2):
        seen = set()
        for s in V:
            if col[s] in p and s not in seen:
                comp = {s}; dq = deque([s]); seen.add(s)
                while dq:
                    x = dq.popleft()
                    for y in adj[x]:
                        if y and y not in seen and col[y] in p: seen.add(y); comp.add(y); dq.append(y)
                cc = dict(col)
                for x in comp: cc[x] = p[0] + p[1] - col[x]
                out.add(norm(cc))
    return out
t0 = norm(app[0]); cls = {t0}; dq = deque([t0])
while dq:
    t = dq.popleft()
    for u in nbrs(t):
        if u not in cls: cls.add(u); dq.append(u)
print("Lean S equals class computed from the appendix:", {norm(s) for s in S} == cls, len(S))
