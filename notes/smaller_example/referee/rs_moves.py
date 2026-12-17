"""rs_moves.py WITNESS OUTDIR SEED K -- referee's own generation of one-step neighbours of G_67 (vertex 0 = v), random sample.
 contraction xy: x, y != 0, not both in N(v), |N(x) & N(y)| = 2; a link endpoint keeps its label (v keeps degree 5);
                 result must have N(v) an induced 5-cycle and min degree >= 3.
 flip ab -> cd:  a, b != 0, ab not a link edge, N(a) & N(b) = {c, d}, cd not an edge, deg a, deg b >= 4.
 replacement:    the interior {11..16} of the patch pentagon 6..10 replaced by the 5 fan triangulations (0 interior vertices)
                 and by a single wheel centre (1 interior vertex), when simple.
Writes K random contractions, K random flips, and all valid replacements; prints the candidate counts."""
import sys, os, random
def read(f):
    E = set(); n = None
    for l in open(f):
        p = l.split()
        if p and p[0] == 'V': n = int(p[1])
        if p and p[0] == 'E': a, b = int(p[1]), int(p[2]); E.add((min(a, b), max(a, b)))
    adj = {i: set() for i in range(n)}
    for a, b in E: adj[a].add(b); adj[b].add(a)
    return adj
def write(adj, f):
    vs = sorted(adj); idx = {u: i for i, u in enumerate(vs)}
    with open(f, 'w') as o:
        o.write("V %d\n" % len(vs))
        for a in vs:
            for b in adj[a]:
                if a < b: o.write("E %d %d\n" % (idx[a], idx[b]))
def ok(adj):
    L = adj[0]; n = len(adj); E = sum(len(s) for s in adj.values()) // 2
    if E != 3 * n - 6 or len(L) != 5: return False
    if any(len(adj[x] & L) != 2 for x in L): return False
    if min(len(s) for s in adj.values()) < 3: return False
    return all(len(adj[a] & adj[b]) >= 2 for a in adj for b in adj[a])
adj = read(sys.argv[1]); out = sys.argv[2]; rnd = random.Random(int(sys.argv[3])); K = int(sys.argv[4]); L = adj[0]
cons, flips = [], []
for a in adj:
    for b in adj[a]:
        if a < b and 0 not in (a, b):
            cn = adj[a] & adj[b]
            if not (a in L and b in L) and len(cn) == 2:
                x, y = (b, a) if a in L else (a, b)        # merge y into x (the merged graph is the same whichever label survives; vertex 0 stays v)
                new = {u: set(s) for u, s in adj.items() if u != y}
                for w in adj[y]:
                    if w != x: new[w].discard(y); new[w].add(x); new[x].add(w)
                new[x].discard(y)
                if ok(new): cons.append(((x, y), new))
            if not (a in L and b in L) and len(cn) == 2:
                c, d = sorted(cn)
                if d not in adj[c] and len(adj[a]) >= 4 and len(adj[b]) >= 4:
                    new = {u: set(s) for u, s in adj.items()}
                    new[a].discard(b); new[b].discard(a); new[c].add(d); new[d].add(c)
                    if ok(new): flips.append(((a, b), new))
print("contractions", len(cons), "flips", len(flips))
for tag, lst in (("con", cons), ("flip", flips)):
    for (e, g) in rnd.sample(lst, K):
        write(g, os.path.join(out, "mv_%s_%d_%d.txt" % (tag, e[0], e[1])))
for (e, g) in [t for t in cons if t[0][0] in L or t[0][1] in L][:2]:      # plus two contractions with a link endpoint
    write(g, os.path.join(out, "mv_con_%d_%d.txt" % (e[0], e[1])))
P = [6, 7, 8, 9, 10]; inner = set(range(11, 17))
assert all(P[(i + 1) % 5] in adj[P[i]] for i in range(5))
base = {u: set(s) - inner for u, s in adj.items() if u not in inner}
# check the region: inner is exactly a component of G - P not containing v
reps = 0
for r in range(5):
    g = {u: set(s) for u, s in base.items()}
    for j in (2, 3):
        a, b = P[r], P[(r + j) % 5]
        if b in g[a]: g = None; break
        g[a].add(b); g[b].add(a)
    if g and ok(g): write(g, os.path.join(out, "mv_rep_fan%d.txt" % r)); reps += 1
g = {u: set(s) for u, s in base.items()}; c = 11; g[c] = set(P)
for p in P: g[p].add(c)
if ok(g): write(g, os.path.join(out, "mv_rep_wheel.txt")); reps += 1
print("replacements written", reps)
