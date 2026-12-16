"""Items Q-S, small facts: Birkhoff diamond {11,12,13,16} of Remark F.1 and its neighbourhoods; ring colourings of
Prop. 6.2(4).  usage: python -I misc.py ANC_DIR"""
import sys, os, itertools
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fam_family as F
from common import load, from_string, labelled_closure
ANC = sys.argv[1]
n, adj, C = load(ANC + '/witness81.txt')
print('G81: N(11)', sorted(adj[11]), 'N(12)', sorted(adj[12]), 'N(13)', sorted(adj[13]), 'N(16)', sorted(adj[16]))
print('     degrees 11,12,13,16:', [len(adj[x]) for x in (11, 12, 13, 16)], '| 11~10', 10 in adj[11], '11~15', 15 in adj[11],
      '16~15', 16 in adj[15])
D = (11, 12, 13, 16)
base_adj, base_col = F.load(ANC + '/witness81.txt')
for k in (1, 2, 3, 6, 10):
    H, _ = F.build(base_adj, base_col, k)
    same = all(H[x] == base_adj[x] for x in D)
    print('H_%d: N(x) unchanged for x in {11,12,13,16}: %s; degrees %s' % (k, same, [len(H[x]) for x in D]))
# ring colourings
ring5 = [s for s in itertools.product(range(4), repeat=5) if all(s[i] != s[(i + 1) % 5] for i in range(5))]
print('proper 4-colourings of C5:', len(ring5), '| using 4 colours:', sum(len(set(s)) == 4 for s in ring5),
      '| using exactly 3:', sum(len(set(s)) == 3 for s in ring5))
for name in ('witness81.txt', 'witness87.txt'):
    n, adj, C = load(ANC + '/' + name)
    lab = labelled_closure(adj, from_string(C[0]), list(range(1, n)))
    from collections import Counter
    rc = Counter(tuple(c[r] for r in (1, 2, 3, 4, 5)) for c in lab)
    print(name, 'labelled members', len(lab), 'distinct ring colourings', len(rc), 'multiplicities', set(rc.values()),
          'all use 4 colours', all(len(set(s)) == 4 for s in rc))
# Birkhoff diamonds: an edge xy with both common neighbours a,b, all four of degree 5 (two adjacent faces)
for name in ('witness81.txt', 'witness87.txt'):
    n, adj, C = load(ANC + '/' + name)
    dia = set()
    for x in adj:
        for y in adj[x]:
            if x < y:
                com = adj[x] & adj[y]
                if len(com) == 2 and all(len(adj[z]) == 5 for z in (x, y, *com)):
                    dia.add(frozenset((x, y, *com)))
    print(name, 'Birkhoff diamonds (4 degree-5 vertices on two adjacent faces):', len(dia),
          'containing v=0:', sum(1 for d in dia if 0 in d))
