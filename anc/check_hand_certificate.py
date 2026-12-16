"""Check the hand-checkable closure certificate of Appendix A (Paper III) for the 81-vertex example.

Usage:  python -I check_hand_certificate.py witness81.txt certificate81_hand.txt

Reads only the edge list (E lines) of the witness file and the certificate. Standard library only.
Certificate format (see its header): W x w = colours of vertex x in t_0..t_9; P x w = colours of patch vertex x in
t_10..t_19 (other vertices: t_{k+10} = t_k); K k pair 2 | A -> t_m = in t_k the pair subgraph has exactly two
components, A is the smaller one, and switching it gives t_m up to colour names.
Performs the five checks of Appendix A: properness, four colours on the ring 1..5, the component structure of
every pair subgraph (one component, or exactly two with the listed smaller one), every listed switch, distinctness;
and the connectivity of the switch graph. Prints the counts of elementary checks.
"""
import sys

wit, certf = sys.argv[1], sys.argv[2]
E = []
for line in open(wit):
    p = line.split()
    if p and p[0] == 'E':
        a, b = int(p[1]), int(p[2])
        if a and b:                      # edges of G - v, v = 0
            E.append((a, b))
V = sorted({x for e in E for x in e})
assert V == list(range(1, 81)) and len(E) == 232, (len(V), len(E))

W, Pt, K = {}, {}, []
for line in open(certf):
    p = line.split()
    if not p or p[0].startswith('#'):
        continue
    if p[0] == 'W':
        W[int(p[1])] = p[2]
    elif p[0] == 'P':
        Pt[int(p[1])] = p[2]
    elif p[0] == 'K':
        bar, arrow = p.index('|'), p.index('->')
        K.append((int(p[1]), p[2], [int(t) for t in p[bar + 1:arrow]], int(p[arrow + 1][2:])))
T = {k: {x: (W[x][k] if k < 10 else (Pt[x][k - 10] if x in Pt else W[x][k - 10])) for x in V} for k in range(20)}
PAIRS = ['ab', 'cd', 'ac', 'bd', 'ad', 'bc']
cnt = {'edge inspections': 0, 'rim checks': 0, 'switch comparisons (vertices)': 0, 'distinctness': 0}

for k in range(20):
    c = T[k]
    par = {}

    def f(x):
        while par.setdefault(x, x) != x:
            x = par[x]
        return x
    for a, b in E:                       # checks 1 and 3 in one pass: properness, union-find per pair
        cnt['edge inspections'] += 1
        assert c[a] != c[b], (k, a, b)
        key = ''.join(sorted(c[a] + c[b]))
        par[f((key, a))] = f((key, b))
    listed = {pr: A for kk, pr, A, m in K if kk == k}
    for pr in PAIRS:
        roots = {}
        for x in V:
            if c[x] in pr:
                roots.setdefault(f((pr, x)), []).append(x)
        if pr in listed:
            assert len(roots) == 2 and sorted(listed[pr]) in [sorted(r) for r in roots.values()], (k, pr)
        else:
            assert len(roots) == 1, (k, pr, len(roots))
    cnt['rim checks'] += 1               # check 2
    assert len({c[r] for r in (1, 2, 3, 4, 5)}) == 4

for k, pr, A, m in K:                    # check 4
    c = dict(T[k])
    a, b = pr
    for x in A:
        c[x] = b if c[x] == a else a
    ren = {}
    for x in V:
        cnt['switch comparisons (vertices)'] += 1
        assert ren.setdefault(c[x], T[m][x]) == T[m][x], (k, pr, m)


def canon(c):
    m = {}
    for x in V:
        if c[x] not in m:
            m[c[x]] = 'abcd'[len(m)]
    return ''.join(m[c[x]] for x in V)


keys = [canon(T[k]) for k in range(20)]  # check 5
assert len(set(keys)) == 20
cnt['distinctness'] = 190
adj = {k: {m for kk, pr, A, m in K if kk == k} for k in range(20)}
seen, st = {0}, [0]
while st:
    x = st.pop()
    for y in adj[x]:
        if y not in seen:
            seen.add(y)
            st.append(y)
assert len(seen) == 20
print('all checks passed:', cnt)
print('listed switches:', len(K), '| switch graph connected on', len(seen), 'members')
