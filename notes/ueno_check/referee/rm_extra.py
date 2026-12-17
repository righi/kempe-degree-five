"""rm_extra.py -- is the monodromy of Ueno's rotation loop L_w0 (5 F-steps, then a type-preserving path back to w0)
well defined?  Computes the set of its monodromies over all type-preserving return paths.  Own code, stdlib only.
usage: python -I rm_extra.py witness.txt
"""
import sys
import os
from collections import deque

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rm_core import *  # noqa: E402,F401,F403

W0 = (0, 1, 0, 2, 3)
PI = (3, 2, 0, 1)

adj, ne, col = read_graph(sys.argv[1])
cyc = boundary_cycle(adj)
disk = Disk(adj, cyc)
C = kempe_class(disk, col)
cov = Cover(disk, C)
X, E = build_gamma()
Q = cov.fibre(W0)
idx = {c: i for i, c in enumerate(Q)}
k = len(Q)
start = permute(W0, PI)
# all sheets-permutations realised by type-preserving walks from start to W0: BFS over (word, perm) states
init = {c: c for c in cov.fibre(start)}
states = {(start, tuple(sorted(init.items())))}
dq = deque(states)
results = set()
while dq:
    w, mp = dq.popleft()
    if w == W0:
        results.add(mp)
    for lab in "UVWZ":
        w2 = E[w][lab]
        mp2 = tuple(sorted((c0, cov.lift[(c, lab)]) for c0, c in mp))
        if (w2, mp2) not in states:
            states.add((w2, mp2))
            dq.append((w2, mp2))
M = []
for c in Q:
    d = c
    for _ in range(5):
        d = cov.F(d)
    M.append(idx[permute(d, pinv(PI))])
print("M =", cycles(tuple(M)))
for mp in sorted(results):
    m = dict(mp)
    perm = []
    for c in Q:
        d = c
        for _ in range(5):
            d = cov.F(d)
        perm.append(idx[m[d]])
    print("L_w0 monodromy for one class of return paths:", cycles(tuple(perm)), "cycle type", cycle_type(tuple(perm)))
