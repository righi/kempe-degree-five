# tree closures T_j of the witness pole; lifts of the 20-class; Kempe classes in T_j; marks; A colouring.
import sys
sys.path.insert(0, '.')
from collections import Counter, deque
from wit import load, Pole, canon

n, E, root, acol = load(); P = Pole(n, E)
L, sw = P.kclass(root)
PAIRS = ((0, 1), (0, 2), (1, 2))

def closure(j):
    """vertices: internal 0..n-1, tree z1=n,z2=n+1,z3=n+2. Stub k's inner end attaches.
    marks: edge from stub j to z1 (via suppressed z_j) and stub j+4 to z3 (via z_{j+4})."""
    stubv = {}
    Ec = []; stubidx = {}
    for i, (a, b) in enumerate(E):
        if a >= n or b >= n:
            k = (a if a >= n else b) - n; w = b if a >= n else a
            stubidx[k] = len(Ec); Ec.append([w, None])
        else: Ec.append([a, b])
    z1, z2, z3 = n, n + 1, n + 2
    for k, z in ((j, z1), ((j + 1) % 5, z1), ((j + 2) % 5, z2), ((j + 3) % 5, z3), ((j + 4) % 5, z3)):
        Ec[stubidx[k]][1] = z
    t12 = len(Ec); Ec.append([z1, z2]); t23 = len(Ec); Ec.append([z2, z3])
    marks = (stubidx[j], stubidx[(j + 4) % 5])
    return [tuple(e) for e in Ec], t12, t23, marks, stubidx

def extend(c, j, t12, t23):
    """extend pole colouring (indexed like E; stub edges keep index) to tree; None if impossible"""
    w = {k: c[P.stub[k]] for k in range(5)}
    a, b = w[j], w[(j + 1) % 5]
    if a == b: return None
    x12 = 3 - a - b
    a2, b2 = w[(j + 3) % 5], w[(j + 4) % 5]
    if a2 == b2: return None
    x23 = 3 - a2 - b2
    if len({x12, x23, w[(j + 2) % 5]}) != 3: return None
    d = list(c) + [x12, x23]
    return d

class Closed:
    def __init__(self, Ec, V):
        self.E = Ec; self.inc = [[] for _ in range(V)]
        for i, (a, b) in enumerate(Ec): self.inc[a].append(i); self.inc[b].append(i)
    def comps(self, c, a, b):
        seen = set(); res = []
        for e0 in range(len(self.E)):
            if c[e0] in (a, b) and e0 not in seen:
                st = [e0]; comp = []; seen.add(e0)
                while st:
                    e = st.pop(); comp.append(e)
                    for x in self.E[e]:
                        for f in self.inc[x]:
                            if f not in seen and c[f] in (a, b): seen.add(f); st.append(f)
                res.append(comp)
        return res
    def kclass(self, c0, cap=200):
        c0 = canon(c0); seen = {c0: 0}; Lc = [c0]; q = deque([c0])
        while q and len(Lc) < cap:
            c = q.popleft()
            for a, b in PAIRS:
                for comp in self.comps(c, a, b):
                    d = list(c)
                    for e in comp: d[e] = a + b - d[e]
                    d = canon(d)
                    if d not in seen: seen[d] = len(Lc); Lc.append(d); q.append(d)
        return Lc
    def h(self, c): return sum(len(self.comps(c, a, b)) for a, b in PAIRS) % 2
    def marks_common(self, c, marks):
        m1, m2 = marks
        out = []
        for a, b in PAIRS:
            if c[m1] in (a, b) and c[m2] in (a, b):
                for comp in self.comps(c, a, b):
                    if m1 in comp and m2 in comp: out.append((a, b))
        return out

for j in range(5):
    Ec, t12, t23, marks, stubidx = closure(j)
    C = Closed(Ec, n + 3)
    lifts = {}
    for i, c in enumerate(L):
        d = extend(c, j, t12, t23)
        if d is not None: lifts[canon(d)] = i
    # classes
    done = set(); cls = []
    for d in lifts:
        if d in done: continue
        K = C.kclass(d)
        done |= set(K)
        inside = all(x in lifts for x in K)
        hs = Counter(C.h(x) for x in K)
        mc = sum(1 for x in K if C.marks_common(x, marks))
        same = sum(1 for x in K if x[marks[0]] == x[marks[1]])
        cls.append((len(K), inside, dict(hs), 'marks same colour:', same, 'marks on common bicoloured cycle:', mc))
    print('T_%d: lifts %d, tails %s' % (j, len(lifts), sorted(Counter(P.wtype(L[i])[1] for i in lifts.values()).items())))
    for x in cls: print('   class', x)
    da = extend(acol, j, t12, t23)
    if da is not None:
        K = C.kclass(da, cap=5000)
        print('   A colouring extends: marks same colour', da[marks[0]] == da[marks[1]], 'common bicoloured cycle', C.marks_common(da, marks),
              'its T_j class size', len(K), '(capped 5000)')
