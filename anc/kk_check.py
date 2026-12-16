"""Referee re-verification of the Kempe-Kittell certificate, written from the sources
(Wagon CCCG 2002 sec. 2-3; Gethner et al. Involve 2009 sec. 2), not from replay.py.
  python -I kk_check.py WITNESS CERTIFICATE [--limit N]
Labelled colourings throughout (no normalisation), colours 0..3 = C1..C4 = R,G,B,Y.
Exit codes: 0 = every required check passed (last line "ALL CHECKS PASSED"); 1 = a check failed ("FAIL: ..." on
stderr); 2 = malformed input or usage; 3 = INCONCLUSIVE (class-size limit N reached, default 200000).
Required checks: graph = planar triangulation (E = 3V-6, simple, connected), deg v = 5, link of v = 1..5 a cycle;
the lowest-label deg<=5 rule reproduces the certificate's removal order and removes v first; greedy re-insertion
has no impasse and its colouring is proper and equals TARGET; the Kempe class of that colouring is computed
completely, contains the listed colouring X_0 and has four colours on N(v) for every member."""
import sys, itertools
from collections import deque

FAILED = []

def fail(msg):
    FAILED.append(msg); print("FAIL:", msg, file=sys.stderr)

def die(msg, code=2):
    print("ERROR:", msg, file=sys.stderr); sys.exit(code)

def int_(tok, where):
    if not tok.isdigit(): die("%s: expected a non-negative integer, got %r" % (where, tok))
    return int(tok)

args = sys.argv[1:]; limit = 200000; pos = []
i = 0
while i < len(args):
    if args[i] == '--limit':
        if i + 1 >= len(args): die("option --limit needs a value")
        i += 1; limit = int_(args[i], "--limit")
        if limit < 1: die("--limit needs a positive integer")
    elif args[i].startswith('--'): die("unknown option " + args[i])
    else: pos.append(args[i])
    i += 1
if len(pos) != 2: die("usage: python -I kk_check.py WITNESS CERTIFICATE [--limit N]")
wit, cert = pos
edges, cols, n = [], [], None
try: wlines = open(wit, encoding='ascii').read().splitlines()
except (OSError, UnicodeDecodeError) as e: die("cannot read %s: %s" % (wit, e))
for k, ln in enumerate(wlines, 1):
    p = ln.split(); where = "%s line %d" % (wit, k)
    if not p or p[0][0] == '#': continue
    if p[0] == 'V':
        if n is not None or len(p) != 2: die(where + ": expected a single 'V n'")
        n = int_(p[1], where)
    elif p[0] == 'E':
        if len(p) != 3: die(where + ": expected 'E x y'")
        edges.append((int_(p[1], where), int_(p[2], where)))
    elif p[0] == 'C':
        if len(p) != 4 or set(p[-1]) - set('abcd'): die(where + ": expected 'C t name s' with s over abcd")
        cols.append(p[-1])
    else: die(where + ": unknown record type " + repr(p[0]))
if n is None or n < 7: die(wit + ": missing or too small V line")
if not cols: die(wit + ": no C line (the colouring X_0 is needed)")
if any(len(c) != n-1 for c in cols): die(wit + ": a C line whose colouring does not have length n-1")
if any(a == b or a >= n or b >= n for a, b in edges): die(wit + ": loop or vertex outside 0..n-1")
N = {x: set() for x in range(n)}
for a, b in edges: N[a].add(b); N[b].add(a)
def _components(verts, nb):
    verts = set(verts); out = []
    while verts:
        x = verts.pop(); comp = {x}; st = [x]
        while st:
            y = st.pop()
            for z in nb(y):
                if z in verts: verts.discard(z); comp.add(z); st.append(z)
        out.append(comp)
    return out
def _sphere():
    # simple, E = 3V-6, connected, and the neighbours of every vertex induce one cycle through all of them:
    # then G is a triangulation of a closed surface of Euler characteristic 2, i.e. of the sphere (planar).
    if len({frozenset(e) for e in edges}) != len(edges) or len(edges) != 3*n-6: return False
    if len(_components(range(n), lambda y: N[y])) != 1: return False
    for x in range(n):
        L = N[x]
        if len(L) < 3 or any(len(N[y] & L) != 2 for y in L): return False
        if len(_components(L, lambda y: N[y] & L)) != 1: return False
    return True
if not _sphere():
    fail("graph is not a simple connected planar graph with E = 3V-6"); sys.exit(1)
v = 0
print('G: n=%d m=%d planar triangulation, min degree %d, deg v=%d' % (n, len(edges), min(len(N[x]) for x in N), len(N[v])))
R = T = None
try: clines = open(cert, encoding='ascii').read().splitlines()
except (OSError, UnicodeDecodeError) as e: die("cannot read %s: %s" % (cert, e))
for k, ln in enumerate(clines, 1):
    p = ln.split(); where = "%s line %d" % (cert, k)
    if p and p[0] == 'REMOVAL': R = [int_(x, where) for x in p[1:]]
    if p and p[0] == 'TARGET':
        if len(p) != 2: die(where + ": expected 'TARGET string'")
        T = p[1]
if R is None or T is None: die(cert + ": needs a REMOVAL line and a TARGET line")
if sorted(R) != list(range(n)): die(cert + ": REMOVAL is not a permutation of 0..%d (length %d)" % (n-1, len(R)))
if len(T) != n-1 or set(T) - set('RGBY'): die(cert + ": TARGET must have length n-1 over RGBY")
if len(N[v]) != 5: fail("deg v is %d, not 5" % len(N[v])); sys.exit(1)
label = {x: i+1 for i, x in enumerate(R)}

# Wagon sec.2 / Gethner Gadget relabel: repeatedly take the FIRST (lowest-label) vertex of degree <= 5
# in the current graph.  Also record whether each pick is of minimum degree (alternative reading).
alive = set(range(n)); order = []; mindeg_ok = 0; mindeg_fail = []
while alive:
    deg = {x: len(N[x] & alive) for x in alive}
    cand = [y for y in alive if deg[y] <= 5]
    if not cand: fail("no vertex of degree <= 5 left after %d removals" % len(order)); sys.exit(1)
    x = min(cand, key=label.get)
    if deg[x] == min(deg.values()): mindeg_ok += 1
    else: mindeg_fail.append((len(order), x, deg[x], min(deg.values())))
    order.append(x); alive.discard(x)
print('(1) lowest-label deg<=5 rule reproduces certificate order:', order == R, '| v removed first:', order[0] == v)
if order != R: fail("the lowest-label deg<=5 rule does not reproduce the certificate's removal order")
if order[0] != v: fail("the vertex v = 0 is not removed first")
print('    picks that are also of minimum degree: %d/%d; first non-min pick: %s' % (mindeg_ok, n, mindeg_fail[:3]))

# Re-insertion (Wagon step 3-4 / Gethner Gadget greed): last-removed vertex gets C1=R, each later
# vertex the lowest-index colour absent from its present neighbours; record any impasse.
col = {}; impasses = []
for x in reversed(R):
    if x == v: break
    used = {col[u] for u in N[x] if u in col}
    if len(used) == 4: impasses.append(x); break
    col[x] = min(set(range(4)) - used)
if impasses: fail("greedy re-insertion reaches an impasse at vertex %d before v" % impasses[0]); sys.exit(1)
s = ''.join('RGBY'[col[x]] for x in range(1, n))
print('(2) greedy re-insertion of G-v: no impasse (Kempe/Kittell never invoked); equals TARGET:', s == T)
if s != T: fail("the colouring reached by re-insertion is not TARGET")
if not all(col[a] != col[b] for a, b in edges if v not in (a, b)): fail("the re-inserted colouring is not proper"); sys.exit(1)
print('    colours on N(v) when v is reached:', [ 'RGBY'[col[u]] for u in sorted(N[v])], 'distinct:', len({col[u] for u in N[v]}))

# Kempe class of this LABELLED colouring in G - v under all single-chain switches (any pair, any start).
def switches(c):
    for a, b in itertools.combinations(range(4), 2):
        sub = {x for x in range(1, n) if c[x-1] in (a, b)}
        for comp in _components(sub, lambda y: N[y] & sub):
            d = list(c)
            for y in comp: d[y-1] = a+b-d[y-1]
            yield tuple(d)
start = tuple(col[x] for x in range(1, n))
seen = {start}; q = deque([start])
while q:
    c = q.popleft()
    for d in switches(c):
        if d not in seen: seen.add(d); q.append(d)
    if len(seen) > limit:
        print("INCONCLUSIVE: Kempe class larger than the limit %d" % limit)
        print("INCONCLUSIVE: Kempe class larger than the limit %d" % limit, file=sys.stderr); sys.exit(3)
Nv = sorted(N[v])
four = all(len({c[u-1] for u in Nv}) == 4 for c in seen)
def canon(c):
    m = {}; return tuple(m.setdefault(z, len(m)) for z in c)
classes = {canon(c) for c in seen}
x0 = canon(tuple('abcd'.index(ch) for ch in cols[0]))
print('(3) labelled Kempe class: %d colourings = %d up to colour names; X_0 in it: %s; all with 4 colours on N(v): %s'
      % (len(seen), len(classes), x0 in classes, four))
if x0 not in classes: fail("the listed colouring X_0 is not in the Kempe class of the reached colouring")
if not four: fail("some member of the class does not have four colours on N(v) (it would extend to v)")
# configuration at v (Gethner): repeated colour on adjacent (Gadget 51) or non-adjacent (Gadget 52) neighbours
cyc = [1, 2, 3, 4, 5]
if sorted(N[v]) != cyc or not all((cyc[(i+1) % 5] in N[cyc[i]]) for i in range(5)):
    fail("N(v) is not the 5-cycle 1-2-3-4-5"); sys.exit(1)
conf = set()
for c in seen:
    cc = [c[u-1] for u in cyc]
    rep = [i for i in range(5) if cc.count(cc[i]) == 2]
    conf.add('adjacent' if (rep[1]-rep[0]) % 5 in (1, 4) else 'separated')
print('    repeated colour on N(v) is', conf, '(Gethner: Gadget 51 always succeeds, so must be "separated")')
# every move available at v (Kempe's switches, double switch, Gadget 4/51/52, Kittell chains) is one single
# chain switch on G - v, i.e. one of switches(c); closure checked above, so v is never freed.
if FAILED:
    print("%d check(s) failed" % len(FAILED), file=sys.stderr); sys.exit(1)
print('VERDICT(code): reached colouring lies in a switch-closed set with no colouring extendable to v')
print('ALL CHECKS PASSED')
