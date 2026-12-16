"""Monte-Carlo run of the Kempe-Kittell algorithm on the witness G (Wagon 2002 / Gethner et al. 2009):
uniformly random labelling, Gadget relabel (lowest-labelled vertex of degree <= 5), first-fit
re-insertion with C = (0,1,2,3); at a vertex seeing 4 colours: liberal Kempe step (any single
switch that frees a colour, then any pair of switches), then random Kittell switches (cap).
Records: how often v = 0 is removed first; how often the colouring of G - v reached when v is
re-inserted last lies in the bad class; how many Kittell switches were needed elsewhere.
  python -I experiment.py runs seed [force_v_first]"""
import sys, os, random, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kk_common import load, kempe_class, norm, chain

n, adj, cols = load()
cls = kempe_class(n, adj, cols[0])
runs = int(sys.argv[1]); rng = random.Random(int(sys.argv[2]))
force = len(sys.argv) > 3 and sys.argv[3] == '1'
CAP = 2000


def run():
    lab = list(range(n)); rng.shuffle(lab)
    if force:
        i = lab.index(min(lab)); j = 0
        lab[i], lab[j] = lab[j], lab[i]   # give v the smallest label
    alive = set(range(n)); order = []
    while len(alive) > 1:
        x = min((y for y in alive if len(adj[y] & alive) <= 5), key=lambda y: lab[y])
        order.append(x); alive.remove(x)
    order.append(alive.pop())
    col = [None] * n; present = set(); kit = 0
    for x in reversed(order):
        N = [u for u in adj[x] if u in present]
        sub = lambda u: u in present
        def free(c):
            return set(range(4)) - {c[u] for u in N}
        if not free(col):
            # liberal Kempe step on the current graph (present vertices only)
            def ch(c, s, a, b):
                seen = {s}; st = [s]
                while st:
                    y = st.pop()
                    for z in adj[y]:
                        if z in present and z not in seen and c[z] in (a, b): seen.add(z); st.append(z)
                return seen
            def sw(c, s, a, b):
                c = list(c)
                for y in ch(c, s, a, b): c[y] = a + b - c[y]
                return c
            mv = lambda c: [(s, c[s], b) for s in N for b in range(4) if b != c[s]]
            if x == 0 and order[0] == 0:
                vin = norm(col, n) in cls
            done = False
            for m in mv(col):
                c2 = sw(col, *m)
                if free(c2): col = c2; done = True; break
            if not done:
                for m1 in mv(col):
                    c1 = sw(col, *m1)
                    for m2 in mv(c1):
                        c2 = sw(c1, *m2)
                        if free(c2): col = c2; done = True; break
                    if done: break
            if not done and x == 0 and order[0] == 0 and vin:
                return 'v-last-in-class', True, kit
            while not done:
                u, w = rng.sample(N, 2)
                if col[u] != col[w]:
                    col = sw(col, u, col[u], col[w]); kit += 1
                if free(col): done = True
                elif kit > CAP:
                    return 'stuck-at-%d' % x, None, kit
        col[x] = min(free(col)); present.add(x)
    return ('ok-vfirst' if order[0] == 0 else 'ok'), None, kit


stats = {}
inclass = 0; vfirst = 0; kits = []
for r in range(runs):
    res, ic, kit = run()
    stats[res] = stats.get(res, 0) + 1
    if ic: inclass += 1
    kits.append(kit)
print('runs', runs, 'force_v_first', force, stats, 'v-last impasse in bad class:', inclass,
      'max kittell elsewhere', max(kits))
