"""sm_septri_check.py -- brute-force test of the separating-triangle lemma of SMALLER.md.
Lemma: G a plane triangulation, v a vertex, T a separating triangle not through v, I the vertices strictly on the side of T away
from v, G' = G - I.  Then for every Kempe class K of 4-colourings of G - v (up to colour names), the set of restrictions
{c|G'-v : c in K} is EXACTLY one Kempe class of G' - v.  (Hence a bad-only class of G - v at a degree-5 v gives a bad-only class
of G' - v.)
Test: all triangulations from `plantri -a n` (n = 7..NMAX), every vertex v (any degree), every separating triangle T avoiding v;
all colourings enumerated, classes by union-find over all single Kempe-chain switches.  Run in WSL: python3 -I sm_septri_check.py NMAX [ctrl4]   (ctrl4: negative control with separating induced 4-cycles)
"""
import sys, subprocess, os, itertools
PL = os.environ.get("PLANTRI", os.path.expanduser("~/thirdparty/plantri/src/plantri58/plantri"))

def colourings(vs, adj):
    vs = list(vs); out = []; col = {}
    order = []; seen = set()
    for s in vs:                       # BFS order per component for good pruning
        if s in seen: continue
        q = [s]; seen.add(s)
        while q:
            x = q.pop(0); order.append(x)
            for y in adj[x]:
                if y in vs_set_glob and y not in seen: seen.add(y); q.append(y)
    def rec(i, used):
        if i == len(order):
            out.append(tuple(col[u] for u in vs)); return
        u = order[i]
        for c in range(min(used + 1, 4)):
            if all(col.get(w) != c for w in adj[u] if w in col):
                col[u] = c; rec(i + 1, max(used, c + 1)); del col[u]
    rec(0, 0)
    return out

def canon(t):
    mp = {}; return tuple(mp.setdefault(c, len(mp)) for c in t)

def classes(vs, adj, cols):
    vs = list(vs); pos = {u: i for i, u in enumerate(vs)}; idx = {c: i for i, c in enumerate(cols)}
    par = list(range(len(cols)))
    def f(x):
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    for i, c in enumerate(cols):
        for p, q in itertools.combinations(range(4), 2):
            sub = [u for u in vs if c[pos[u]] in (p, q)]; done = set()
            for s in sub:
                if s in done: continue
                comp = {s}; st = [s]
                while st:
                    x = st.pop()
                    for y in adj[x]:
                        if y in pos and y not in comp and c[pos[y]] in (p, q): comp.add(y); st.append(y)
                done |= comp
                d = list(c)
                for u in comp: d[pos[u]] = q if c[pos[u]] == p else p
                j = idx[canon(d)]; a, b = f(i), f(j)
                if a != b: par[a] = b
    return [f(i) for i in range(len(cols))]

vs_set_glob = set(); CTRL4 = False
def main():
    global vs_set_glob
    global CTRL4
    NMAX = int(sys.argv[1]); tested = 0; fails = 0; CTRL4 = len(sys.argv) > 2 and sys.argv[2] == "ctrl4"
    for n in range(7, NMAX + 1):
        r = subprocess.run([PL, "-a", str(n)], capture_output=True, text=True)
        for line in r.stdout.splitlines():
            p = line.split(); rot = [[ord(ch) - 97 for ch in s] for s in p[1].split(",")]
            adj = {i: set(rot[i]) for i in range(n)}
            faces = set()
            for a in range(n):
                for k in range(len(rot[a])):
                    b, c = rot[a][k], rot[a][(k + 1) % len(rot[a])]; faces.add(frozenset((a, b, c)))
            if CTRL4:   # control: induced 4-cycles (the lemma is NOT claimed for them; failures expected)
                tris = []
                for q in itertools.permutations(range(n), 4):
                    a, b, c, d = q
                    if a == min(q) and b < d and b in adj[a] and c in adj[b] and d in adj[c] and a in adj[d] and c not in adj[a] and d not in adj[b]:
                        tris.append(q)
            else:
                tris = [t for t in itertools.combinations(range(n), 3) if t[1] in adj[t[0]] and t[2] in adj[t[0]] and t[2] in adj[t[1]] and frozenset(t) not in faces]
            if not tris: continue
            for v in range(n):
                vs = [u for u in range(n) if u != v]; vs_set_glob = set(vs)
                colsG = [canon(c) for c in colourings(vs, adj)]
                clsG = classes(vs, adj, colsG)
                for t in tris:
                    if v in t: continue
                    rest = set(range(n)) - set(t); comp = {v}; st = [v]
                    while st:
                        x = st.pop()
                        for y in adj[x]:
                            if y in rest and y not in comp: comp.add(y); st.append(y)
                    I = rest - comp
                    if not I: continue
                    vs2 = [u for u in vs if u not in I]; vs_set_glob = set(vs2)
                    adj2 = {u: adj[u] - I for u in vs2}
                    cols2 = [canon(c) for c in colourings(vs2, adj2)]; cls2 = classes(vs2, adj2, cols2)
                    vs_set_glob = set(vs)
                    i2 = {c: k for k, c in enumerate(cols2)}; posG = {u: i for i, u in enumerate(vs)}
                    img = {}
                    for k, c in enumerate(colsG):
                        rc = canon(tuple(c[posG[u]] for u in vs2)); img.setdefault(clsG[k], set()).add(i2[rc])
                    for K, S in img.items():
                        full = {k for k in range(len(cols2)) if cls2[k] == cls2[next(iter(S))]}
                        tested += 1
                        if S != full:
                            fails += 1
                            if fails <= 3: print("FAIL n=%d v=%d T=%s" % (n, v, t), line)
        print("n=%d done: (class, T) pairs tested so far %d, failures %d" % (n, tested, fails), flush=True)

if __name__ == "__main__":
    main()
