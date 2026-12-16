"""Tilley's Kempe-locking (Mathematics 6 (2018) 309) tested on G_81 and G_87.

T is Kempe-locked w.r.t. the edge xy if in EVERY 4-colouring of T - xy with c(x) = c(y) the three Kempe chains
through x (pairs {c(x), z}) all contain y.
 (i)  per edge: find one colouring of T - xy with c(x) = c(y) in which some chain through x misses y
      (then a single switch separates x and y, and the edge is not locked);
 (ii) "some class" weakening: a Kempe class of colourings of T - xy all with c(x) = c(y) is the same as a class
      in which every member has all three chains through x containing y.  Tested (a) for the five edges v r_i,
      from every member of our 20-class with c(r_i) unique on the ring and c(v) := c(r_i); (b) for every edge,
      from random colourings with c(x) = c(y).  BFS of the class up to colour names, stopped at the first member
      that separates, capped.
usage: python -I kit_lock.py witness81.txt witness87.txt [random starts per edge, default 5]
"""
import sys, random
sys.setrecursionlimit(10000)
sys.path.insert(0, __file__.rsplit('/', 1)[0] if '/' in __file__ else __file__.rsplit('\\', 1)[0])
from kit_ops import load, from_string, Near

CAP = 2000


class H:
    """the graph G - xy (all vertices kept)"""
    def __init__(self, n, adj, x, y):
        self.n = n; self.x = x; self.y = y
        self.adj = [set(a) for a in adj]
        self.adj[x].discard(y); self.adj[y].discard(x)

    def chain(self, c, a, b, s):
        seen = {s}; q = [s]
        while q:
            u = q.pop()
            for w in self.adj[u]:
                if w not in seen and c[w] in (a, b):
                    seen.add(w); q.append(w)
        return seen

    def separates(self, c):
        x, y = self.x, self.y
        assert c[x] == c[y]
        return any(y not in self.chain(c, c[x], z, x) for z in range(4) if z != c[x])

    def switches(self, c):
        for a in range(4):
            for b in range(a + 1, 4):
                seen = set()
                for s in range(self.n):
                    if c[s] in (a, b) and s not in seen:
                        S = self.chain(c, a, b, s); seen |= S
                        d = list(c)
                        for u in S:
                            d[u] = b if c[u] == a else a
                        yield tuple(d)


def canon(c):
    m = {}
    return tuple(m.setdefault(k, len(m)) for k in c)


def colour_equal(n, adj, x, y, rng, limit=20000):
    """random proper colouring of G - xy with c(x) = c(y): backtracking on G/xy in a randomised BFS order from x,
    restarted with a new order after 'limit' nodes"""
    nb = [set(a) for a in adj]
    for u in range(n):
        if y in nb[u]:
            nb[u] = (nb[u] - {y}) | {x}
    nb[x] = (adj[x] | adj[y]) - {x, y}; nb[y] = set()
    for u in nb[x]:
        nb[u].add(x)
    while True:
        order = [x]; seen = {x}; i = 0
        while i < len(order):
            w = list(nb[order[i]] - seen); rng.shuffle(w)
            for u in w:
                seen.add(u); order.append(u)
            i += 1
        assert len(order) == n - 1
        col = [-1] * n; cnt = [0]
        def rec(k):
            if k == len(order):
                return True
            cnt[0] += 1
            if cnt[0] > limit:
                return False
            u = order[k]
            cs = [c for c in range(4) if all(col[w] != c for w in nb[u])]
            rng.shuffle(cs)
            for c in cs:
                col[u] = c
                if rec(k + 1):
                    return True
            col[u] = -1
            return False
        if rec(0):
            col[y] = col[x]
            return tuple(col)


def class_locked(h, c0):
    """True if the Kempe class of c0 in G - xy keeps c(x)=c(y) throughout (within CAP), False if it separates,
    None if the cap is reached"""
    seen = {canon(c0)}; q = [c0]
    while q:
        c = q.pop()
        if c[h.x] != c[h.y] or h.separates(c):
            return False
        for d in h.switches(c):
            k = canon(d)
            if k not in seen:
                seen.add(k); q.append(d)
                if len(seen) > CAP:
                    return None
    return len(seen)


def run(path, starts):
    n, E, C = load(path)
    adj = [set() for _ in range(n)]
    for a, b in E:
        adj[a].add(b); adj[b].add(a)
    rng = random.Random(1)
    locked_edge = []; class_res = {}
    for (x, y) in E:
        h = H(n, adj, x, y)
        sep_found = False; res = []
        for t in range(starts):
            c = colour_equal(n, adj, x, y, rng)
            if h.separates(c):
                sep_found = True; res.append(False)
            else:
                res.append(class_locked(h, c))
        if not sep_found:
            locked_edge.append((x, y))
        class_res[(x, y)] = res
        print('.', end='', flush=True)
    print()
    print(f'== {path}: {len(E)} edges; edges with no separating colouring found among {starts} random '
          f'colourings with c(x)=c(y): {locked_edge}')
    bad = {e: r for e, r in class_res.items() if any(v is not False for v in r)}
    print(f'  random-start classes that never separate x,y (or hit the cap {CAP}): {bad if bad else "none"}')
    # (a) edges v r_i from the 20-class
    K = Near(n, E, 0, [1, 2, 3, 4, 5])
    c0 = from_string(n, 0, C[0])
    L = {c0}; q = [c0]
    while q:
        c = q.pop()
        for d in K.all_switches(c):
            if d not in L: L.add(d); q.append(d)
    out = []
    for i, ri in enumerate(K.ring):
        h = H(n, adj, 0, ri)
        tested = 0; results = set()
        done = set()
        for c in L:
            w = [c[r] for r in K.ring]
            if w.count(c[ri]) != 1:
                continue
            d = list(c); d[0] = c[ri]; d = tuple(d)
            if canon(d) in done:
                continue
            done.add(canon(d))
            tested += 1
            results.add(class_locked(h, d))
        out.append((f'v-r{i}', tested, sorted(map(str, results))))
        print(out[-1], flush=True)
    print('  edges v r_i, starts from the 20-class (c(v) := c(r_i), r_i of unique colour):', out)


if __name__ == '__main__':
    args = sys.argv[1:]
    starts = 5
    if args and args[-1].isdigit():
        starts = int(args.pop())
    for p in args:
        run(p, starts)
