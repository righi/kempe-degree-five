"""Self-contained replay of the Kempe-Kittell algorithm on the 81-vertex witness G with the
labelling given in certificate.txt.  Does not import the search code.

  python -I replay.py [witness] [certificate] [kittell_steps]

Checks, in order:
 (1) Gadget relabel / Kempe order: with label(REMOVAL[i]) = i+1, repeatedly removing the
     LOWEST-LABELLED vertex of degree <= 5 in the current graph reproduces REMOVAL exactly
     (so v = 0 is removed first and re-inserted last);
 (2) Gadget greed: re-inserting in reverse order with the lowest-index available colour in
     C = (R,G,B,Y) never meets four colours on the earlier neighbours (no Kempe switch is ever
     needed before v) and yields the TARGET colouring of G - v;
 (3) that colouring has four colours on N(v), and its Kempe class in G - v (closure under all
     single Kempe-chain switches, up to colour names) has exactly 20 members, contains
     colouring X_0 of the witness file, and has NO member with <= 3 colours on N(v).
     Hence every Kempe step and every Kittell switch at v stays in the class: the algorithm
     can never colour v, whatever rule or random choice selects the switches.
 (4) illustration only: kittell_steps uniformly random Kittell switches at v (random ordered
     pair of differently coloured neighbours of v, switch the chain through the first one),
     checking after each that v is still uncolourable.
"""
import sys, itertools, random
from collections import deque

wit = sys.argv[1] if len(sys.argv) > 1 else '../quick_dec15/r3_witness_m64.txt'
cert = sys.argv[2] if len(sys.argv) > 2 else 'certificate.txt'
steps = int(sys.argv[3]) if len(sys.argv) > 3 else 100000

E = set(); W = []; n = None
for line in open(wit):
    p = line.split()
    if not p or p[0].startswith('#'): continue
    if p[0] == 'V': n = int(p[1])
    elif p[0] == 'E': a, b = int(p[1]), int(p[2]); E.add((min(a, b), max(a, b)))
    elif p[0] == 'C': W.append(p[-1])
adj = [set() for _ in range(n)]
for a, b in E: adj[a].add(b); adj[b].add(a)
assert len(E) == 3 * n - 6 and len(adj[0]) == 5
REM = TGT = None
for line in open(cert):
    p = line.split()
    if p and p[0] == 'REMOVAL': REM = list(map(int, p[1:]))
    if p and p[0] == 'TARGET': TGT = p[1]
assert sorted(REM) == list(range(n)) and REM[0] == 0
label = {x: i + 1 for i, x in enumerate(REM)}

# (1) Gadget relabel
alive = set(range(n)); order = []
while len(alive) > 1:
    x = min((y for y in alive if len(adj[y] & alive) <= 5), key=label.get)
    order.append(x); alive.remove(x)
order.append(alive.pop())
assert order == REM, 'Kempe order differs from certificate'
print('(1) lowest-label degree<=5 removal reproduces the certificate order; v = 0 removed first')

# (2) Gadget greed in reverse order on G - v
col = [None] * n; present = set()
for x in reversed(REM[1:]):
    used = {col[u] for u in adj[x] if u in present}
    assert len(used) <= 3 and len(adj[x] & present) <= 5
    col[x] = min(set(range(4)) - used)
    present.add(x)
s = ''.join('RGBY'[col[x]] for x in range(1, n))
assert s == TGT, 'first-fit colouring differs from TARGET'
assert all(col[a] != col[b] for a, b in E if 0 not in (a, b))
print('(2) first-fit re-insertion of all 80 vertices of G - v: no impasse, reproduces TARGET')

# (3) Kempe class of the reached colouring
V = list(range(1, n))
def norm(c):
    m = {}; return tuple(m.setdefault(c[x], len(m)) for x in V)
def chain(c, s, a, b):
    seen = {s}; st = [s]
    while st:
        x = st.pop()
        for y in adj[x]:
            if y and y not in seen and c[y] in (a, b): seen.add(y); st.append(y)
    return seen
def full(t):
    return [None] + list(t)
t0 = norm(col); cls = {t0}; q = deque([t0])
while q:
    c = full(q.popleft())
    for a, b in itertools.combinations(range(4), 2):
        for x in V:
            if c[x] in (a, b):
                ch = chain(c, x, a, b); c2 = list(c)
                for y in ch: c2[y] = a + b - c2[y]
                t2 = norm(c2)
                if t2 not in cls: cls.add(t2); q.append(t2)
x0 = norm([None] + ['abcd'.index(ch) for ch in W[0]])
bad = all(len({t[u - 1] for u in adj[0]}) == 4 for t in cls)
print('(3) Kempe class of reached colouring: size', len(cls), '| contains X_0:', x0 in cls,
      '| every member has 4 colours on N(v):', bad)
assert len(cls) == 20 and x0 in cls and bad

# (4) random Kittell switches at v (illustration)
rng = random.Random(2026); c = list(col); N = sorted(adj[0])
for i in range(steps):
    u, w = rng.sample(N, 2)
    if c[u] == c[w]: continue
    a, b = c[u], c[w]
    for y in chain(c, u, a, b): c[y] = a + b - c[y]
    assert len({c[z] for z in N}) == 4, 'v became colourable?!'
    assert norm(c) in cls
print('(4) %d random Kittell switch attempts at v: v never colourable, colouring never leaves the class' % steps)
print('VERDICT: this run of the Kempe-Kittell algorithm never halts.')
