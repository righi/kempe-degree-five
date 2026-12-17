"""sm_shrink.py -- shrink a triangulation with a bad-only Kempe class at v = 0 by edge contractions (and flips).

Run in WSL:  python3 -I sm_shrink.py SEED.txt OUTDIR [--procs 6] [--seed S] [--flips K] [--maxeval N]
SEED.txt: "V n" / "E a b" lines (witness format; vertex 0 = v, degree 5, induced link).
Exact test of every candidate: sm_c64 / sm_c128 (= quick_dec15/r5_census.c unchanged) in mode W at vertex 0, which
computes the union U of ALL bad-only Kempe classes of G - v (any size).  A candidate "survives" iff |U| > 0.

Moves (G stays a simple plane triangulation, v keeps degree 5 and an induced link):
  contract xy  (x, y != v; not both on the link; x and y have exactly 2 common neighbours; if one end is on the link the
                merged vertex keeps the link label; afterwards the link must still be induced and every degree >= 3)
  flip ab -> cd (a, b != v, ab not a link edge, faces abc, abd, c d not adjacent, deg a, deg b >= 4)
A 3-connected planar graph has a unique embedding, so the faces at an edge with exactly 2 common neighbours are the two
triangles on those neighbours; contraction / flip of such an edge gives a simple triangulation.
Strategy: depth-first descent.  At the current graph all contraction candidates are tested in random order, in parallel
batches; every survivor is saved (OUTDIR/n<order>_<k>.txt); descend into the first survivor of the batch.  If no contraction
survives, do up to K random surviving flips (each tested) and try again; stop when a flip walk also fails.
"""
import sys, os, random, subprocess, hashlib
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))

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
    vs = sorted(adj); idx = {u: i for i, u in enumerate(vs)}  # vertex 0 stays 0 (it is the minimum)
    with open(path, "w") as f:
        if comment: f.write("# " + comment + "\n")
        f.write("V %d\n" % len(vs))
        for a in vs:
            for b in adj[a]:
                if a < b: f.write("E %d %d\n" % (idx[a], idx[b]))

def link_ok(adj):
    L = adj[0]
    if len(L) != 5: return False
    for x in L:
        if len(adj[x] & L) != 2: return False   # induced 5-cycle: every link vertex has exactly 2 link neighbours
    return min(len(adj[u]) for u in adj) >= 3

def contract(adj, x, y):
    """merge y into x"""
    new = {u: set(s) for u, s in adj.items() if u != y}
    for w in adj[y]:
        if w == x: continue
        new[w].discard(y); new[w].add(x); new[x].add(w)
    new[x].discard(y)
    return new

def contractions(adj):
    L = adj[0]; out = []
    for x in adj:
        for y in adj[x]:
            if x >= y or 0 in (x, y): continue
            if x in L and y in L: continue
            if len(adj[x] & adj[y]) != 2: continue
            keep, gone = (x, y) if (x in L or (y not in L and len(adj[x]) >= len(adj[y]))) else (y, x)
            g = contract(adj, keep, gone)
            if link_ok(g): out.append(((keep, gone), g))
    return out

def flips(adj):
    L = adj[0]; out = []
    for a in adj:
        for b in adj[a]:
            if a >= b or 0 in (a, b) or (a in L and b in L): continue
            cn = adj[a] & adj[b]
            if len(cn) != 2: continue
            c, d = sorted(cn)
            if d in adj[c] or len(adj[a]) < 4 or len(adj[b]) < 4: continue
            if 0 in (c, d): continue
            g = {u: set(s) for u, s in adj.items()}
            g[a].discard(b); g[b].discard(a); g[c].add(d); g[d].add(c)
            if link_ok(g): out.append(((a, b, c, d), g))
    return out

def key(adj):
    # Weisfeiler-Lehman style hash (3 rounds) rooted at v = 0, used only to avoid re-testing the same graph
    lab = {u: (u == 0, len(adj[u]), 0 in adj[u]) for u in adj}
    for _ in range(4):
        lab = {u: hashlib.md5(repr((lab[u], sorted(lab[w] for w in adj[u]))).encode()).hexdigest()[:16] for u in adj}
    return hashlib.md5(repr(sorted(lab.values())).encode()).hexdigest()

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
    args = sys.argv[1:]
    seed_file, outdir = args[0], args[1]
    procs = int(args[args.index("--procs") + 1]) if "--procs" in args else 6
    rs = int(args[args.index("--seed") + 1]) if "--seed" in args else 1
    K = int(args[args.index("--flips") + 1]) if "--flips" in args else 20
    maxeval = int(args[args.index("--maxeval") + 1]) if "--maxeval" in args else 10**9
    rng = random.Random(rs)
    os.makedirs(outdir, exist_ok=True); tmpdir = os.path.join(outdir, "tmp"); os.makedirs(tmpdir, exist_ok=True)
    log = open(os.path.join(outdir, "log.txt"), "a")
    def say(s):
        print(s, flush=True); log.write(s + "\n"); log.flush()
    cur = read(seed_file); seen = {key(cur)}; neval = 0; best = len(cur); cnt = 0
    say("seed %s n=%d rs=%d" % (seed_file, len(cur), rs))
    pool = ThreadPoolExecutor(procs)
    def run_batch(cands, kind):
        nonlocal neval, cnt, best
        hits = []
        for i in range(0, len(cands), procs):
            batch = cands[i:i + procs]
            res = list(pool.map(lambda t: test(t[1][1], tmpdir, "%d_%d" % (rs, t[0])), list(enumerate(batch))))
            neval += len(batch)
            for (mv, g), (U, sz) in zip(batch, res):
                if U > 0:
                    cnt += 1; fn = os.path.join(outdir, "n%d_%s_%d_%d.txt" % (len(g), kind, rs, cnt))
                    write(g, fn, "%s %s from n=%d; bad-only colourings at v: %d; class sizes: %s" % (kind, mv, len(cur), U, sz))
                    say("  SURV %s %s n=%d U=%d sizes=%s -> %s" % (kind, mv, len(g), U, sz, fn)); hits.append(g)
            if hits: return hits
        return hits
    if "--nbhd" in args:   # exhaustive one-move neighbourhood: every contraction and every flip, no descent
        for kind, cands in (("con", contractions(cur)), ("flip", flips(cur))):
            surv = 0
            for i in range(0, len(cands), procs):
                batch = cands[i:i + procs]
                res = list(pool.map(lambda t: test(t[1][1], tmpdir, "nb%d_%d" % (rs, t[0])), list(enumerate(batch))))
                for (mv, g), (U, sz) in zip(batch, res):
                    neval += 1
                    if U > 0:
                        surv += 1; cnt += 1; fn = os.path.join(outdir, "n%d_%s_nb_%d.txt" % (len(g), kind, cnt))
                        write(g, fn, "%s %s; bad-only colourings at v: %d; class sizes: %s" % (kind, mv, U, sz))
                        say("  SURV %s %s n=%d U=%d sizes=%s" % (kind, mv, len(g), U, sz))
            say("NBHD %s: %d candidates, %d keep a bad-only class" % (kind, len(cands), surv))
        return
    while neval < maxeval:
        cs = [c for c in contractions(cur) if key(c[1]) not in seen]
        rng.shuffle(cs)
        for c in cs: seen.add(key(c[1]))
        say("n=%d: %d new contraction candidates (evals so far %d)" % (len(cur), len(cs), neval))
        hits = run_batch(cs, "con")
        if hits:
            cur = hits[0]
            if len(cur) < best: best = len(cur); say("BEST n=%d" % best)
            continue
        moved = False
        for _ in range(K):
            fs = [f for f in flips(cur) if key(f[1]) not in seen]; rng.shuffle(fs)
            fs = fs[:procs * 4]
            for f in fs: seen.add(key(f[1]))
            h = run_batch(fs, "flip")
            if h:
                cur = h[0]; moved = True
                cs = [c for c in contractions(cur) if key(c[1]) not in seen]; rng.shuffle(cs)
                for c in cs: seen.add(key(c[1]))
                say("  after flip n=%d: %d contraction candidates" % (len(cur), len(cs)))
                hh = run_batch(cs, "con")
                if hh:
                    cur = hh[0]
                    if len(cur) < best: best = len(cur); say("BEST n=%d" % best)
                    break
            else:
                break
        else:
            pass
        if not moved: say("stuck at n=%d" % len(cur)); break
    say("end: best n=%d, evaluations %d" % (best, neval))

if __name__ == "__main__":
    main()
