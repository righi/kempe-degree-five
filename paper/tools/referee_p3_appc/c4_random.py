# Referee test of Lemma C.4 (local tests) of paper3_counterexample.tex, Appendix C.
# Random simple sphere triangulations (vertex insertion + Metropolis edge flips biased towards
# degree 5/6), compared: brute-force internal 6-connectivity over ALL vertex sets of size <= 5
# versus the three local tests (T1) (T2) (T3).
# usage: python -I c4_random.py [ngraphs] [seed]
import sys, random, itertools

def icosa():
    # icosahedron faces
    top, bot = 0, 11
    up = [1, 2, 3, 4, 5]; dn = [6, 7, 8, 9, 10]
    F = []
    for i in range(5):
        a, b = up[i], up[(i + 1) % 5]; c, d = dn[i], dn[(i + 1) % 5]
        F += [(top, a, b), (bot, c, d), (a, b, c), (b, c, d)]
    return F

def stack(m):
    # m pentagonal layers between two caps (m=2: icosahedron); layer i vertex j = 1+5*i+j
    top, bot = 0, 5 * m + 1
    L = lambda i, j: 1 + 5 * i + (j % 5)
    F = []
    for j in range(5):
        F += [(top, L(0, j), L(0, j + 1)), (bot, L(m - 1, j), L(m - 1, j + 1))]
        for i in range(m - 1):
            F += [(L(i, j), L(i, j + 1), L(i + 1, j)), (L(i, j + 1), L(i + 1, j), L(i + 1, j + 1))]
    return F

def tetra():
    return [(0, 1, 2), (0, 1, 3), (0, 2, 3), (1, 2, 3)]

class Tri:
    def __init__(self, faces):
        self.F = set(frozenset(f) for f in faces)
        self.adj = {}
        for f in self.F:
            for a, b in itertools.combinations(f, 2):
                self.adj.setdefault(a, set()).add(b); self.adj.setdefault(b, set()).add(a)
    def faces_of(self, x, y):
        return [z for z in self.adj[x] & self.adj[y] if frozenset((x, y, z)) in self.F]
    def insert(self, f):
        a, b, c = tuple(f); n = max(self.adj) + 1
        self.F.remove(f)
        for g in ((a, b, n), (b, c, n), (a, c, n)): self.F.add(frozenset(g))
        self.adj[n] = {a, b, c}
        for x in (a, b, c): self.adj[x].add(n)
    def flip(self, x, y):
        fs = self.faces_of(x, y)
        assert len(fs) == 2
        a, b = fs
        if b in self.adj[a] or len(self.adj[x]) <= 3 or len(self.adj[y]) <= 3: return False
        self.F -= {frozenset((x, y, a)), frozenset((x, y, b))}
        self.F |= {frozenset((a, b, x)), frozenset((a, b, y))}
        self.adj[x].discard(y); self.adj[y].discard(x); self.adj[a].add(b); self.adj[b].add(a)
        return True
    def check(self):
        n = len(self.adj); E = sum(map(len, self.adj.values())) // 2
        assert E == 3 * n - 6 and len(self.F) == 2 * n - 4
        for x in self.adj:
            for y in self.adj[x]: assert len(self.faces_of(x, y)) == 2

def energy(t):
    return sum((len(s) - 6) ** 2 + (25 if len(s) < 5 else 0) for s in t.adj.values())

def brute_i6c(adj):
    V = sorted(adj); n = len(V); idx = {v: i for i, v in enumerate(V)}
    N = [0] * n
    for v in V:
        for w in adj[v]: N[idx[v]] |= 1 << idx[w]
    full = (1 << n) - 1
    def disconnected(S):
        rest = full & ~S
        if rest == 0: return False
        start = rest & -rest; seen = start; front = start
        while front:
            nb = 0; f = front
            while f:
                b = f & -f; f ^= b; nb |= N[b.bit_length() - 1]
            nb &= rest & ~seen; seen |= nb; front = nb
        return seen != rest
    if n < 6: return False, 'n<6'
    for k in range(1, 5):
        for S in itertools.combinations(range(n), k):
            if disconnected(sum(1 << i for i in S)): return False, 'cut%d' % k
    nbsets = {N[i] for i in range(n)}
    for S in itertools.combinations(range(n), 5):
        m = sum(1 << i for i in S)
        if disconnected(m) and m not in nbsets: return False, 'cut5'
    return True, 'i6c'

def local_tests(adj):
    V = sorted(adj)
    t1 = all(len(adj[x] & adj[y]) == 2 for x in V for y in adj[x])
    t2 = True
    for a in V:
        for c in V:
            if c <= a or c in adj[a]: continue
            com = sorted(adj[a] & adj[c])
            if any(d not in adj[b] for b, d in itertools.combinations(com, 2)): t2 = False
    t3 = True
    # all 5-cycles (as sequences from min vertex), induced check, dominating vertex check
    for s in V:
        def ext(path):
            nonlocal t3
            if len(path) == 5:
                if s in adj[path[-1]] and path[1] < path[-1]:
                    chords = any(path[j] in adj[path[i]] for i in range(5) for j in range(i + 2, 5) if not (i == 0 and j == 4))
                    if not chords:
                        dom = set(V)
                        for x in path: dom &= adj[x]
                        if not dom: t3 = False
                return
            for w in adj[path[-1]]:
                if w > s and w not in path: ext(path + [w])
        ext([s])
    return t1, t2, t3

def main():
    ng = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
    rnd = random.Random(int(sys.argv[2]) if len(sys.argv) > 2 else 1)
    stats = {}; mism = 0; tested = 0
    for g in range(ng):
        n = rnd.choice([4, 5, 6] if g < 30 else list(range(7, 23)))
        opts = [tetra()] + [stack(m) for m in (2, 3, 4) if 5 * m + 2 <= n] + ([icosa()] if n >= 12 else [])
        base = rnd.choice(opts)
        t = Tri(base)
        while len(t.adj) < n:
            t.insert(rnd.choice(sorted(t.F, key=sorted)))
        beta = rnd.choice([0.0, 0.3, 1.0, 3.0])
        e = energy(t)
        for _ in range(rnd.choice([0, 20, 200, 1000])):
            x = rnd.choice(sorted(t.adj)); y = rnd.choice(sorted(t.adj[x]))
            a, b = t.faces_of(x, y)
            if not t.flip(x, y): continue
            e2 = energy(t)
            if e2 > e and rnd.random() > pow(2.718281828, -beta * (e2 - e)):
                t.flip(a, b)  # undo
            else:
                e = e2
        t.check()
        adj = {v: set(s) for v, s in t.adj.items()}
        bi, why = brute_i6c(adj)
        lt = local_tests(adj)
        lok = all(lt)
        key = (len(adj) >= 7, why, lt)
        stats[key] = stats.get(key, 0) + 1
        if len(adj) >= 7:
            tested += 1
            if bi != lok: mism += 1; print('MISMATCH', sorted((v, sorted(s)) for v, s in adj.items()), why, lt)
    for k in sorted(stats, key=repr): print(k, stats[k])
    print('graphs with n>=7:', tested, 'mismatches:', mism)
    print('i6c (brute) with n>=7:', sum(c for k, c in stats.items() if k[0] and k[1] == 'i6c'))

main()
