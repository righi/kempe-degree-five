"""pi_verify.py: verifier for the Kempe-class witnesses of Paper III (standard library only, Python >= 3.8).

Usage: python -I pi_verify.py WITNESS [--conn] [--i6c] [--switchgraph] [--full4col FILE] [--expect N] [--limit N]

Witness format: "V n"; "E x y" (one line per edge, 0 <= x, y < n); "C t name s" (s = colours of vertices 1..n-1,
letters a,b,c,d); "#" comments.  The deleted vertex is v = 0.
Required checks (always): input well formed (see `read`); E = 3V-6; closed-surface triangulation (every edge in
exactly two triangles, every vertex link one cycle); G connected; Euler characteristic 2; deg v = 5; every listed
colouring proper; Kempe class of the first listed colouring computed completely (else INCONCLUSIVE); all members
proper and bad (four colours on N(v)); every listed colouring inside the class.
Optional checks: --conn (no vertex cut of size <= 4, brute force); --i6c (local tests for internal 6-connectivity);
--switchgraph (graph of colour-changing single Kempe changes on the class, up to colour names; must be connected);
--full4col FILE (a proper 4-colouring of the whole graph G, "F s" with s = colours of vertices 0..n-1);
--expect N (class size must be N); --limit N (class-size limit, default 200000).
Exit codes: 0 = every required check passed (last line "ALL CHECKS PASSED"); 1 = a check failed; 2 = malformed
input or usage; 3 = INCONCLUSIVE (class-size limit reached).  Failure messages go to stderr.
"""
import sys, itertools
from collections import deque

ALPHA = "abcd"            # the colour alphabet of the witness format
FAILED = []

def fail(msg):
    FAILED.append(msg); print("FAIL:", msg, file=sys.stderr)

def die(msg, code=2):
    print("ERROR:", msg, file=sys.stderr); sys.exit(code)

def parse_args(argv):
    opts = {"conn": False, "i6c": False, "switchgraph": False, "full4col": None, "expect": None, "limit": 200000}
    pos = []; i = 0
    while i < len(argv):
        a = argv[i]
        if a in ("--conn", "--i6c", "--switchgraph"): opts[a[2:]] = True
        elif a in ("--full4col", "--expect", "--limit"):
            if i + 1 >= len(argv): die("option %s needs a value" % a)
            i += 1; opts[a[2:]] = argv[i]
        elif a.startswith("--"): die("unknown option " + a)
        else: pos.append(a)
        i += 1
    if len(pos) != 1: die(__doc__.split("\n")[2])
    for k in ("expect", "limit"):
        if opts[k] is not None:
            try: opts[k] = int(opts[k])
            except ValueError: die("--%s needs an integer" % k)
            if opts[k] < 1: die("--%s needs a positive integer" % k)
    return pos[0], opts

def read(path):
    """Parse and validate the witness file; any defect is fatal (exit 2)."""
    n = None; E = set(); C = []
    try: lines = open(path, encoding="ascii").read().splitlines()
    except (OSError, UnicodeDecodeError) as e: die("cannot read %s: %s" % (path, e))
    for ln, line in enumerate(lines, 1):
        p = line.split()
        if not p or p[0].startswith("#"): continue
        where = "%s line %d" % (path, ln)
        if p[0] == "V":
            if n is not None: die(where + ": second V line")
            if len(p) != 2 or not p[1].isdigit() or int(p[1]) < 4: die(where + ": expected 'V n' with n >= 4")
            n = int(p[1])
        elif p[0] == "E":
            if len(p) != 3 or not (p[1].isdigit() and p[2].isdigit()): die(where + ": expected 'E x y'")
            a, b = int(p[1]), int(p[2])
            if a == b: die(where + ": loop %d-%d (graph must be simple)" % (a, b))
            e = (min(a, b), max(a, b))
            if e in E: die(where + ": repeated edge %d-%d (graph must be simple)" % e)
            E.add(e)
        elif p[0] == "C":
            if len(p) != 4: die(where + ": expected 'C t name colours'")
            bad = sorted(set(p[3]) - set(ALPHA))
            if bad: die(where + ": colour character(s) %s outside the alphabet %s" % ("".join(bad), ALPHA))
            C.append((p[2], p[3], where))
        else: die(where + ": unknown record type " + repr(p[0]))
    if n is None: die(path + ": no V line")
    for a, b in E:
        if b >= n: die("edge %d-%d: vertex outside 0..%d" % (a, b, n - 1))
    used = {x for e in E for x in e}
    if used != set(range(n)): die("vertex numbering not contiguous: vertices without edges: %s" % sorted(set(range(n)) - used)[:10])
    if not C: die(path + ": no colouring (C line)")
    for name, s, where in C:
        if len(s) != n - 1: die(where + ": colouring %s has %d colours, expected %d (vertices 1..%d)" % (name, len(s), n - 1, n - 1))
    return n, E, C

path, opt = parse_args(sys.argv[1:])
n, E, C = read(path)
adj = [set() for _ in range(n)]
for a, b in E: adj[a].add(b); adj[b].add(a)          # symmetric by construction (undirected edge list)
print("V", n, "E", len(E), "3V-6", 3 * n - 6, "degrees min/max", min(map(len, adj)), max(map(len, adj)))
if len(E) != 3 * n - 6: fail("E = %d is not 3V-6 = %d" % (len(E), 3 * n - 6))

def reach(start, allowed):
    seen = {start}; st = [start]
    while st:
        x = st.pop()
        for y in adj[x]:
            if y in allowed and y not in seen: seen.add(y); st.append(y)
    return seen

# closed-surface triangulation: every edge in exactly two triangles, every vertex link a single cycle
tri = 0; ok = True
for a, b in sorted(E):
    c = adj[a] & adj[b]
    if len(c) != 2: ok = False; print("edge", a, b, "common", len(c))
    tri += len(c)
F = tri // 3
for x in range(n):
    L = adj[x]
    if len(L) < 3 or any(len(adj[u] & L) != 2 for u in L) or reach(next(iter(L)), L) != L: ok = False
print("closed-surface triangulation:", ok, "F", F, "Euler", n - len(E) + F)
if not ok: fail("not a closed-surface triangulation")
conn = reach(0, set(range(n))) == set(range(n))
print("connected:", conn)
if not conn: fail("G is not connected")
if n - len(E) + F != 2: fail("Euler characteristic %d != 2" % (n - len(E) + F))

if opt["conn"]:
    def connected_without(S):
        S = set(S); rest = set(range(n)) - S; s = min(rest)
        return reach(s, rest) == rest
    bad = 0
    for k in (1, 2, 3, 4):
        for S in itertools.combinations(range(n), k):
            if not connected_without(S): bad += 1
    print("vertex cuts of size <=4:", bad)
    if bad: fail("%d vertex cuts of size <= 4" % bad)

if opt["i6c"]:
    # local tests for internal 6-connectivity of a 5-connected sphere triangulation
    e2 = all(len(adj[a] & adj[b]) == 2 for a, b in E)
    c4 = 0; c5 = 0; c5bad = 0
    for s in range(n):
        for a, b in itertools.combinations(sorted(y for y in adj[s] if y > s), 2):
            # 4-cycles s-a-x-b with x > s
            for x in (adj[a] & adj[b]) - {s}:
                if x > s and x not in adj[s] and b not in adj[a]: c4 += 1
            # 5-cycles s-a-x-y-b with x, y > s, chordless
            for x in adj[a]:
                if x <= s or x in (b,) or x in adj[s] or x in adj[b]: continue
                for y in adj[x] & adj[b]:
                    if y <= s or y in (a, s) or y in adj[s] or y in adj[a] or b in adj[a]: continue
                    c5 += 1; Z = {s, a, x, y, b}
                    if not any(Z <= adj[w] for w in range(n) if w not in Z): c5bad += 1
    i6c = n >= 7 and e2 and c4 == 0 and c5bad == 0
    print("i6c local tests: n>=7", n >= 7, "every edge in exactly 2 triangles", e2, "induced 4-cycles", c4,
          "induced 5-cycles", c5, "without a vertex adjacent to all five", c5bad)
    print("internally 6-connected (local tests):", i6c)
    if not i6c: fail("local tests for internal 6-connectivity fail")

v = 0; link = sorted(adj[v]); print("deg v", len(link), "link", link)
if len(link) != 5: fail("deg v = %d, expected 5" % len(link))
V = [x for x in range(n) if x != v]
idx = {x: i for i, x in enumerate(V)}
def norm(col):
    m = {}; out = []
    for x in V:
        c = col[x]
        if c not in m: m[c] = len(m)
        out.append(m[c])
    return tuple(out)
def proper(col): return all(col[a] != col[b] for a, b in E if a != v and b != v)
def nbrs(t, changing=False):
    col = dict(zip(V, t)); res = set()
    for c1, c2 in itertools.combinations(range(4), 2):
        seen = set()
        for s in V:
            if col[s] in (c1, c2) and s not in seen:
                comp = [s]; seen.add(s); i = 0
                while i < len(comp):
                    x = comp[i]; i += 1
                    for y in adj[x]:
                        if y != v and y not in seen and col[y] in (c1, c2): seen.add(y); comp.append(y)
                c = dict(col)
                for x in comp: c[x] = c1 + c2 - col[x]
                res.add(norm(c))
    if changing: res.discard(t)
    return res
start = []; improper = 0
for name, s, where in C:
    col = {i + 1: ALPHA.index(ch) for i, ch in enumerate(s)}
    if not proper(col): improper += 1; fail("given colouring %s (%s) is not proper" % (name, where))
    start.append(norm(col))
print("given colourings", len(C), "distinct mod names", len(set(start)))
if improper:
    print("%d check(s) failed; class not computed" % len(FAILED), file=sys.stderr); sys.exit(1)

seen = {start[0]}; dq = deque([start[0]]); LIMIT = opt["limit"]
while dq and len(seen) < LIMIT:
    t = dq.popleft()
    for u in nbrs(t):
        if u not in seen: seen.add(u); dq.append(u)
hit = bool(dq) and len(seen) >= LIMIT
print("Kempe class size", len(seen), "(limit hit)" if hit else "")
if hit:
    print("INCONCLUSIVE: class-size limit %d reached before the class was closed" % LIMIT, file=sys.stderr)
    print("INCONCLUSIVE"); sys.exit(3)
allbad = all(len({t[idx[u]] for u in link}) == 4 for t in seen)
allprop = all(proper(dict(zip(V, t))) for t in seen)
print("all proper:", allprop, " all use 4 colours on link of v (none extends):", allbad)
inside = sum(1 for s in set(start) if s in seen)
print("given colourings inside class:", inside)
if not allprop: fail("a member of the class is not proper")
if not allbad: fail("a member of the class uses at most three colours on N(v)")
if inside != len(set(start)): fail("%d listed colouring(s) outside the class" % (len(set(start)) - inside))
if opt["expect"] is not None and len(seen) != opt["expect"]:
    fail("class size %d, expected %d" % (len(seen), opt["expect"]))

if opt["switchgraph"]:
    mem = sorted(seen); num = {t: i for i, t in enumerate(mem)}
    G = {i: {num[u] for u in nbrs(t, True)} for i, t in enumerate(mem)}
    ne = sum(map(len, G.values())) // 2
    comp = {0}; st = [0]
    while st:
        x = st.pop()
        for y in G[x]:
            if y not in comp: comp.add(y); st.append(y)
    sgconn = len(comp) == len(mem)
    degs = sorted(len(G[i]) for i in G)
    print("switch graph:", len(mem), "vertices,", ne, "edges, degrees", {d: degs.count(d) for d in sorted(set(degs))}, "connected:", sgconn)
    # a Hamiltonian cycle through the member of the first listed colouring, if one exists (backtracking)
    s0 = num[start[0]]; path_ = [s0]; onp = {s0}
    def ham():
        if len(path_) == len(mem): return s0 in G[path_[-1]]
        for y in sorted(G[path_[-1]]):
            if y not in onp:
                path_.append(y); onp.add(y)
                if ham(): return True
                path_.pop(); onp.discard(y)
        return False
    if len(mem) <= 64 and ham():
        pos = {x: k for k, x in enumerate(path_)}
        chords = sorted(tuple(sorted((pos[a], pos[b]))) for a in G for b in G[a] if a < b and (pos[a] - pos[b]) % len(mem) not in (1, len(mem) - 1))
        print("switch graph = %d-cycle plus %d chords; members numbered along the cycle from the first listed colouring; chords:" % (len(mem), len(chords)),
              " ".join("%d-%d" % c for c in chords))
    else:
        print("switch graph: no Hamiltonian cycle found")
    if not sgconn: fail("switch graph not connected")

if opt["full4col"] is not None:
    try: rec = [l.split() for l in open(opt["full4col"], encoding="ascii").read().splitlines()]
    except (OSError, UnicodeDecodeError) as e: die("cannot read %s: %s" % (opt["full4col"], e))
    rec = [p for p in rec if p and not p[0].startswith("#")]
    fs = [p for p in rec if p[0] == "F"]
    if len(fs) != 1 or len(fs[0]) != 2 or any(p[0] not in ("F", "V") for p in rec): die(opt["full4col"] + ": expected one line 'F colours' (optional 'V n')")
    if any(p[0] == "V" and (len(p) != 2 or p[1] != str(n)) for p in rec): die(opt["full4col"] + ": V line does not match the witness")
    s = fs[0][1]
    if set(s) - set(ALPHA): die(opt["full4col"] + ": colour character(s) outside the alphabet " + ALPHA)
    if len(s) != n: die(opt["full4col"] + ": %d colours, expected %d (vertices 0..%d)" % (len(s), n, n - 1))
    okf = all(s[a] != s[b] for a, b in E)
    print("full 4-colouring of G (all %d vertices) proper:" % n, okf, "colours used", len(set(s)))
    if not okf: fail("full colouring is not proper")

if FAILED:
    print("%d check(s) failed" % len(FAILED), file=sys.stderr); sys.exit(1)
print("ALL CHECKS PASSED")
