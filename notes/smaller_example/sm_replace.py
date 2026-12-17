"""sm_replace.py -- region replacement around a witness: for every induced separating cycle C of length L (4..LMAX) not through v,
with k vertices on the side away from v, replace that side by every triangulated disk with boundary L and k' < k interior
vertices (k' <= KMAX), glued in all 2L ways; keep simple triangulations in which v = 0 has degree 5, an induced link and every
degree >= 3.  Each distinct result (WL hash) is tested exactly by sm_c64 / sm_c128 (= r5_census.c, mode W at vertex 0: union of
all bad-only Kempe classes, any size).

Run in WSL:  python3 -I sm_replace.py SEED.txt OUTDIR LMAX KMAX [--procs 6] [--count] [--range LO HI]
Disks: plantri -P<L> -c2m2 -a <L+k'>  (triangulations of a disk with outer face L, chords and boundary degree 2 allowed).
"""
import sys, os, subprocess, hashlib, itertools
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
PLANTRI = os.environ.get("PLANTRI", os.path.expanduser("~/thirdparty/plantri/src/plantri58/plantri"))

def read(path):
    n = None; E = set()
    for line in open(path):
        p = line.split()
        if not p: continue
        if p[0] == 'V': n = int(p[1])
        elif p[0] == 'E': a, b = int(p[1]), int(p[2]); E.add((min(a, b), max(a, b)))
    adj = {i: set() for i in range(n)}
    for a, b in E: adj[a].add(b); adj[b].add(a)
    return adj

def write(adj, path, comment=""):
    vs = sorted(adj); idx = {u: i for i, u in enumerate(vs)}
    with open(path, "w") as f:
        if comment: f.write("# " + comment + "\n")
        f.write("V %d\n" % len(vs))
        for a in vs:
            for b in sorted(adj[a]):
                if a < b: f.write("E %d %d\n" % (idx[a], idx[b]))

def key(adj):
    lab = {u: (u == 0, len(adj[u]), 0 in adj[u]) for u in adj}
    for _ in range(4):
        lab = {u: hashlib.md5(repr((lab[u], sorted(lab[w] for w in adj[u]))).encode()).hexdigest()[:16] for u in adj}
    return hashlib.md5(repr(sorted(lab.values())).encode()).hexdigest()

def link_ok(adj):
    L = adj[0]
    if len(L) != 5: return False
    if any(len(adj[x] & L) != 2 for x in L): return False
    return min(len(adj[u]) for u in adj) >= 3

def is_triangulation(adj):
    n = len(adj); m = sum(len(s) for s in adj.values()) // 2
    if m != 3 * n - 6: return False
    for a in adj:   # every edge in exactly two triangles
        for b in adj[a]:
            if a < b and len(adj[a] & adj[b]) < 2: return False
    for u in adj:   # link of every vertex is a single cycle
        L = adj[u]
        if any(len(adj[x] & L) != 2 for x in L): return False
        start = next(iter(L)); seen = {start}; stack = [start]
        while stack:
            x = stack.pop()
            for y in adj[x] & L:
                if y not in seen: seen.add(y); stack.append(y)
        if len(seen) != len(L): return False
    return True

def side(adj, C):
    """vertices of the component of G - C not containing 0; None if G - C is connected"""
    Cs = set(C); rest = set(adj) - Cs
    comp = {0}; stack = [0]
    while stack:
        x = stack.pop()
        for y in adj[x]:
            if y not in Cs and y not in comp: comp.add(y); stack.append(y)
    other = rest - comp
    return other if other else None

def induced_cycles(adj, LMAX):
    """induced cycles of length 4..LMAX not through 0, each once (as a tuple in cyclic order)"""
    out = set(); vs = sorted(u for u in adj if u != 0)
    def ext(path, pset):
        a, last = path[0], path[-1]
        if len(path) >= 4 and a in adj[last]:
            cyc = tuple(path); i = cyc.index(min(cyc)); c1 = cyc[i:] + cyc[:i]; c2 = (c1[0],) + tuple(reversed(c1[1:]))
            out.add(min(c1, c2))
        if len(path) == LMAX: return
        for y in adj[last]:
            if y == 0 or y in pset or y < a: continue
            # induced: y adjacent to no inner path vertex except last (and possibly a, which closes the cycle)
            if any(y in adj[p] for p in path[1:-1]): continue
            if y in adj[a] and len(path) >= 2 and len(path) + 1 < 4: continue
            ext(path + [y], pset | {y})
    for a in vs:
        for y in adj[a]:
            if y != 0 and y > a: ext([a, y], {a, y})
    res = []
    for c in out:
        # check inducedness fully
        cs = set(c); ok = all(len(adj[x] & cs) == 2 for x in c)
        if ok: res.append(c)
    return res

_disk_cache = {}
def disks(L, kp):
    if (L, kp) in _disk_cache: return _disk_cache[(L, kp)]
    r = subprocess.run([PLANTRI, "-P%d" % L, "-c2m2", "-a", str(L + kp)], capture_output=True, text=True)
    out = []
    for line in r.stdout.splitlines():
        p = line.split()
        if len(p) != 2: continue
        nn = int(p[0]); rot = [[ord(ch) - 97 for ch in s] for s in p[1].split(",")]
        assert len(rot) == nn
        # trace faces: next of directed (u,w) is (w, x) with x = successor of u in rot[w]
        used = set(); outer = None
        for u in range(nn):
            for w in rot[u]:
                if (u, w) in used: continue
                face = []; a, b = u, w
                while (a, b) not in used:
                    used.add((a, b)); face.append(a)
                    rw = rot[b]; x = rw[(rw.index(a) + 1) % len(rw)]
                    a, b = b, x
                if len(face) == L and L > 3:
                    assert outer is None; outer = face
        assert outer is not None
        out.append((nn, rot, outer))
    _disk_cache[(L, kp)] = out
    return out

def glue(adj, C, I, disk):
    nn, rot, outer = disk; L = len(C)
    res = []
    for shift in range(L):
        for refl in (False, True):
            ob = outer[::-1] if refl else outer
            mp = {ob[(i + shift) % L]: C[i] for i in range(L)}
            g = {u: set(s) for u, s in adj.items() if u not in I}
            for u in g: g[u] -= I
            nxt = max(adj) + 1
            for x in range(nn):
                if x not in mp: mp[x] = nxt; nxt += 1; g[mp[x]] = set()
            ok = True
            for x in range(nn):
                for y in rot[x]:
                    a, b = mp[x], mp[y]
                    if x < y:
                        if x in outer and y in outer and b in g[a] and not (abs(outer.index(x) - outer.index(y)) in (1, L - 1)):
                            ok = False   # chord of the disk duplicates an existing outside edge
                        g[a].add(b); g[b].add(a)
            if not ok: continue
            if not link_ok(g): continue
            # relabel to 0..n-1 keeping 0
            vs = sorted(g); idx = {u: i for i, u in enumerate(vs)}
            g2 = {idx[u]: {idx[w] for w in g[u]} for u in g}
            if not is_triangulation(g2): continue
            res.append(g2)
    return res

def test(adj, tmpdir, tag):
    path = os.path.join(tmpdir, "cand_%s.txt" % tag)
    write(adj, path)
    exe = os.path.join(HERE, "sm_c64" if len(adj) <= 64 else "sm_c128")
    r = subprocess.run([exe, "W", path, "0"], capture_output=True, text=True)
    os.remove(path)
    U = None; sizes = ""
    for line in r.stdout.splitlines():
        if "class sizes" in line: sizes = line.split(":")[1].strip()
        if "colourings in bad-only classes" in line: U = int(line.rsplit(" ", 1)[1])
    if U is None: raise RuntimeError("bad output: " + r.stdout + r.stderr)
    return U, sizes

def main():
    a = sys.argv[1:]
    seed, outdir, LMAX, KMAX = a[0], a[1], int(a[2]), int(a[3])
    procs = int(a[a.index("--procs") + 1]) if "--procs" in a else 6
    os.makedirs(outdir, exist_ok=True); tmp = os.path.join(outdir, "tmp"); os.makedirs(tmp, exist_ok=True)
    log = open(os.path.join(outdir, "log.txt"), "a")
    def say(s): print(s, flush=True); log.write(s + "\n"); log.flush()
    G = read(seed); n0 = len(G); base = key(G)
    cyc = induced_cycles(G, LMAX)
    cands = {}; ncyc = 0
    for C in cyc:
        I = side(G, C)
        if not I or 0 in I: continue
        k = len(I); ncyc += 1
        for kp in range(0, min(k - 1, KMAX) + 1):
            for d in disks(len(C), kp):
                for g in glue(G, C, I, d):
                    kk = key(g)
                    if kk not in cands and kk != base: cands[kk] = (g, "C=%s k=%d k'=%d" % (C, k, kp))
    say("seed %s n=%d: %d separating induced cycles (L<=%d) with v outside, %d distinct candidates" % (seed, n0, ncyc, LMAX, len(cands)))
    from collections import Counter
    say("candidate orders: %s" % sorted(Counter(len(g) for g, _ in cands.values()).items()))
    if "--count" in a: return
    items = list(cands.values()); pool = ThreadPoolExecutor(procs); surv = 0
    if "--range" in a:   # test only items[lo:hi] (the candidate order is deterministic)
        lo, hi = int(a[a.index("--range") + 1]), int(a[a.index("--range") + 2]); items = items[lo:hi]
        say("range %d..%d: %d candidates" % (lo, hi, len(items)))
    res = pool.map(lambda t: (t[1], test(t[1][0], tmp, str(t[0]))), list(enumerate(items)))
    for i, ((g, desc), (U, sz)) in enumerate(res):
        if U > 0:
            surv += 1; fn = os.path.join(outdir, "n%d_rep_%d.txt" % (len(g), surv))
            write(g, fn, "%s; bad-only colourings at v: %d; class sizes: %s" % (desc, U, sz))
            say("SURV n=%d %s U=%d sizes=%s -> %s" % (len(g), desc, U, sz, fn))
        if (i + 1) % 200 == 0: say("  tested %d" % (i + 1))
    say("done: %d candidates tested, %d keep a bad-only class" % (len(items), surv))

if __name__ == "__main__":
    main()
