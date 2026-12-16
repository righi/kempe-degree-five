"""Search for a Kempe order of G (v = 0 removed first) under which the strictest reading of the
Kempe(-Kittell) algorithm -- greedy 'lowest-index available colour' at every re-insertion
(Gethner et al. 2009, Gadget greed), no Kempe switches needed before v -- produces a colouring
of G - v lying in the 20-element bad Kempe class.

For a labelled target c (colours 0..3 = C1..C4) we need a removal order of G - v such that the
removed vertex w has degree <= 5 in the current graph and its current neighbours carry every
colour 0..c(w)-1 (then first-fit gives w exactly c(w), and never sees 4 colours).
Peeling heuristic: remove a removable vertex of highest colour first (removing colour k only
hurts vertices of colour > k), random tie-break, random restarts.
Usage: python -I search_firstfit.py [tries_per_target] [seed]
Writes certificate.txt on first success."""
import sys, random, itertools, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kk_common import load, kempe_class, norm, HERE

n, adj, cols = load()
cls = kempe_class(n, adj, cols[0])
print('class size', len(cls))
assert len(cls) == 20
tries = int(sys.argv[1]) if len(sys.argv) > 1 else 200
rng = random.Random(int(sys.argv[2]) if len(sys.argv) > 2 else 1)
VV = list(range(1, n))


def attempt(c):
    rem = set(VV)
    deg = {x: len(adj[x] - {0}) for x in VV}
    order = []
    while rem:
        cand = []
        for w in rem:
            if deg[w] <= 5:
                have = {c[u] for u in adj[w] if u in rem}
                if all(k in have for k in range(c[w])):
                    cand.append(w)
        if not cand:
            return None, len(rem)
        top = max(c[w] for w in cand)
        w = rng.choice([x for x in cand if c[x] == top])
        rem.remove(w); order.append(w)
        for u in adj[w]:
            if u in rem:
                deg[u] -= 1
    return order, 0


best = None
for t in sorted(cls):
    for perm in itertools.permutations(range(4)):
        c = [None] + [perm[k] for k in t]
        for _ in range(tries):
            order, left = attempt(c)
            if order is not None:
                removal = [0] + order
                with open(os.path.join(HERE, 'certificate.txt'), 'w') as f:
                    f.write('# Kempe-order certificate for G (r3_witness_m64.txt); see NOTES.md\n')
                    f.write('# REMOVAL line = vertices in removal order (each of degree <= 5 in the current graph); v = 0 first\n')
                    f.write('# labelling: give vertex REMOVAL[i] the label i+1; colour order C = (R,G,B,Y) = (0,1,2,3)\n')
                    f.write('# TARGET line = first-fit colouring of vertices 1..80 that the replay must reproduce\n')
                    f.write('REMOVAL ' + ' '.join(map(str, removal)) + '\n')
                    f.write('TARGET ' + ''.join('RGBY'[c[x]] for x in VV) + '\n')
                print('FOUND', t[:10], perm)
                sys.exit(0)
            if best is None or left < best:
                best = left
    print('target done, best remaining so far', best, flush=True)
print('no certificate; best remaining', best)
