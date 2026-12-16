# Canonical rotation R (lock81/TEN.md line 32) on a full Kempe class at vertex 0; prints cycle lengths.
# usage: python -I fam_rcycle.py witness.txt
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fam_family import load, kempe_closure
adj, col = load(sys.argv[1])
link = [1, 2, 3, 4, 5]
assert all(link[(i + 1) % 5] in adj[link[i]] for i in range(5)), 'link not cyclic 1..5'
seen, V, bad, allprop, norm = kempe_closure(adj, col)
def R(t):
    c = dict(zip(V, t)); L = [c[x] for x in link]
    rep = [i for i in range(5) if L[i] == L[(i + 2) % 5]]
    assert len(rep) == 1; i = rep[0]
    a, b = L[i], L[(i + 3) % 5]
    comp = {link[i]}; st = [link[i]]
    while st:
        z = st.pop()
        for w in adj[z]:
            if w != 0 and w not in comp and c[w] in (a, b): comp.add(w); st.append(w)
    for z in comp: c[z] = a + b - c[z]
    newL = [c[x] for x in link]
    assert sum(1 for j in range(5) if newL[j] != L[j]) == 1, 'R changes more than one link site'
    return norm(c)
img = {t: R(t) for t in seen}
assert set(img.values()) == seen, 'R not a permutation of the class'
lens = []; done = set()
for t in seen:
    if t in done: continue
    n = 0; s = t
    while s not in done: done.add(s); s = img[s]; n += 1
    lens.append(n)
print(sys.argv[1], 'class', len(seen), 'bad', bad, 'R cycle lengths', sorted(lens))
