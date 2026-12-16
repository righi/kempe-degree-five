"""Item O: number of proper 4-colourings of G-v and of G (labelled), by a frontier dynamic program whose states are
set partitions of the frontier (colourings of the frontier up to colour names); own code, independent of
avenues/witness81_counts/dp.c.  Colourings of G-v up to names = P(G-v,4)/24, extendable ones = P(G,4)/24 (a ring
colouring extends iff it uses 3 colours, and then uniquely), bad = difference.
usage: python -I count.py ANC_DIR test|run WITNESS [seed]"""
import sys, os, random, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import load


def canon(t):
    m = {}
    return tuple(m.setdefault(x, len(m)) for x in t)


def count(adj, verts, order):
    verts = set(verts)
    assert sorted(order) == sorted(verts)
    pos = {x: i for i, x in enumerate(order)}
    last = {x: max([pos[y] for y in adj[x] if y in verts] + [pos[x]]) for x in order}
    frontier = []; states = {(): 1}; width = 0
    for i, u in enumerate(order):
        nb = [j for j, z in enumerate(frontier) if z in adj[u]]
        new = {}
        for t, f in states.items():
            b = (max(t) + 1) if t else 0
            bad = {t[j] for j in nb}
            for blk in range(b):
                if blk not in bad:
                    s = t + (blk,); new[s] = new.get(s, 0) + f
            if b < 4:
                s = t + (b,); new[s] = new.get(s, 0) + f
        frontier = frontier + [u]; states = new
        # forget vertices whose neighbours are all placed
        while True:
            gone = [j for j, z in enumerate(frontier) if last[z] <= i]
            if not gone: break
            j = gone[0]
            nxt = {}
            for t, f in states.items():
                b = max(t) + 1
                single = t.count(t[j]) == 1
                mult = (4 - (b - 1)) if single else 1
                s = canon(t[:j] + t[j + 1:])
                nxt[s] = nxt.get(s, 0) + f * mult
            states = nxt; frontier = frontier[:j] + frontier[j + 1:]
        width = max(width, len(frontier))
    assert list(states) in ([()], [])
    return states.get((), 0), width


def good_order(adj, verts, tries, seed):
    rnd = random.Random(seed); verts = list(verts); vs = set(verts); best = None
    for _ in range(tries):
        placed = set(); order = []; unpl = {x: sum(1 for y in adj[x] if y in vs) for x in verts}
        front = set(); w = 0
        start = rnd.choice(verts)
        while len(order) < len(verts):
            if not order:
                u = start
            else:
                cand = {y for z in front for y in adj[z] if y in vs and y not in placed} or (vs - placed)
                def cost(y):
                    f = len(front) + 1 - sum(1 for z in adj[y] if z in front and unpl[z] == 1)
                    if unpl[y] - sum(1 for z in adj[y] if z in placed) == 0: f -= 1
                    return (f, rnd.random())
                u = min(cand, key=cost)
            placed.add(u); order.append(u)
            for z in adj[u]:
                if z in vs: unpl[z] -= 1
            front.add(u); front = {z for z in front if unpl[z] > 0}
            w = max(w, len(front))
        if best is None or w < best[0]:
            best = (w, order)
    return best


def brute(adj, verts):
    verts = sorted(verts); c = {}
    def rec(i):
        if i == len(verts): return 1
        x = verts[i]; tot = 0
        for k in range(4):
            if all(c.get(y) != k for y in adj[x]):
                c[x] = k; tot += rec(i + 1); del c[x]
        return tot
    return rec(0)


def rand_tri(rnd, nv):
    F = [(0, 1, 2), (0, 2, 1)]; adj = {i: set() for i in range(nv)}
    for a, b in ((0, 1), (0, 2), (1, 2)): adj[a].add(b); adj[b].add(a)
    for x in range(3, nv):
        a, b, c = F.pop(rnd.randrange(len(F)))
        F += [(a, b, x), (b, c, x), (c, a, x)]
        for y in (a, b, c): adj[x].add(y); adj[y].add(x)
    return adj


if __name__ == '__main__':
    mode = sys.argv[2]
    if mode == 'test':
        rnd = random.Random(1)
        for t in range(40):
            nv = rnd.randint(7, 11)
            if t % 2:
                adj = rand_tri(rnd, nv)
                for _ in range(200):   # random edge flips keep a simple triangulation
                    a = rnd.randrange(nv); b = rnd.choice(sorted(adj[a])); com = sorted(adj[a] & adj[b])
                    if len(com) != 2 or len(adj[a]) <= 3 or len(adj[b]) <= 3: continue
                    c, d = com
                    if d in adj[c]: continue
                    adj[a].discard(b); adj[b].discard(a); adj[c].add(d); adj[d].add(c)
            else:
                p = rnd.uniform(0.25, 0.45)
                adj = {i: set() for i in range(nv)}
                for i in range(nv):
                    for j in range(i + 1, nv):
                        if rnd.random() < p: adj[i].add(j); adj[j].add(i)
            verts = [x for x in adj if not (t % 4 == 1 and x == 0)]
            w, order = good_order(adj, verts, 5, t)
            a = count(adj, verts, order)[0]; b = brute(adj, verts)
            print('test', t, 'n', len(verts), 'dp', a, 'brute', b, 'OK' if a == b else 'MISMATCH')
    else:
        n, adj, _ = load(sys.argv[3]); seed = int(sys.argv[4]) if len(sys.argv) > 4 else 0
        res = {}
        for name, verts in (('G-v', [x for x in range(n) if x != 0]), ('G', list(range(n)))):
            sub = {x: {y for y in adj[x] if y in verts} for x in verts}
            w, order = good_order(sub, verts, 30, seed)
            P, width = count(sub, verts, order)
            assert P % 24 == 0
            res[name] = P // 24
            print(name, 'order width', w, 'labelled P(.,4) =', P, 'up to names =', P // 24, flush=True)
        print('all %s  extendable %s  bad %s' % (format(res['G-v'], ','), format(res['G'], ','), format(res['G-v'] - res['G'], ',')))
