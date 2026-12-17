"""rs_lemma.py -- referee's independent brute-force test of Lemma 2.1 (separating triangle) of SMALLER.md.
For every triangulation of `plantri -a n` (third-party generator), every vertex v, every separating triangle T (or, with
--ctrl4, every separating induced 4-cycle) avoiding v: I = vertices strictly on the side away from v, G' = G - I.
Checks (a) G' is a triangulation (3n'-6 edges, every edge in exactly 2 triangles of G'), N_G'(v) = N_G(v);
(b) for every Kempe class K of LABELLED proper 4-colourings of G - v, {c|G'-v : c in K} is exactly one Kempe class of G'-v;
(c) for deg v = 5: K bad-only => restriction class bad-only.
Kempe classes: BFS over single-chain switches of all six colour pairs (labelled colourings; no quotient by colour names).
usage (WSL): python3 -I rs_lemma.py NMIN NMAX [--ctrl4]
"""
import sys, subprocess, os, itertools
PL = os.environ.get("PLANTRI", os.path.expanduser("~/thirdparty/plantri/src/plantri58/plantri"))

def all_cols(vs, adj):
    vs = list(vs); idx = {u: i for i, u in enumerate(vs)}
    nb = [[idx[w] for w in adj[u] if w in idx] for u in vs]
    out = []; col = [-1] * len(vs)
    def rec(i):
        if i == len(vs): out.append(tuple(col)); return
        for c in range(4):
            if all(col[j] != c for j in nb[i] if j < i):
                col[i] = c; rec(i + 1)
        col[i] = -1
    rec(0); return out, nb

def switches(c, nb):
    for p, q in itertools.combinations(range(4), 2):
        seen = set()
        for s in range(len(c)):
            if c[s] not in (p, q) or s in seen: continue
            comp = {s}; st = [s]
            while st:
                x = st.pop()
                for y in nb[x]:
                    if y not in comp and c[y] in (p, q): comp.add(y); st.append(y)
            seen |= comp
            d = list(c)
            for u in comp: d[u] = p + q - c[u]
            yield tuple(d)

def classes(cols, nb):
    cid = {}; k = 0
    for c in cols:
        if c in cid: continue
        cid[c] = k; st = [c]
        while st:
            x = st.pop()
            for y in switches(x, nb):
                if y not in cid: cid[y] = k; st.append(y)
        k += 1
    assert len(cid) == len(cols)
    return cid, k

def main():
    n0, n1 = int(sys.argv[1]), int(sys.argv[2]); ctrl = "--ctrl4" in sys.argv
    tot = fail = badonly = trifail = 0
    for n in range(n0, n1 + 1):
        r = subprocess.run([PL, "-a", str(n)], capture_output=True, text=True)
        for line in r.stdout.splitlines():
            rot = [[ord(ch) - 97 for ch in s] for s in line.split()[1].split(",")]
            adj = [set(x) for x in rot]
            E = sum(len(a) for a in adj) // 2
            faces = {frozenset((a, rot[a][k], rot[a][(k + 1) % len(rot[a])])) for a in range(n) for k in range(len(rot[a]))}
            assert E == 3 * n - 6 and len(faces) == 2 * n - 4
            cyc = []
            if ctrl:
                for q in itertools.permutations(range(n), 4):
                    a, b, c, d = q
                    if a == min(q) and b < d and b in adj[a] and c in adj[b] and d in adj[c] and a in adj[d] and c not in adj[a] and d not in adj[b]:
                        cyc.append(q)
            else:
                cyc = [t for t in itertools.combinations(range(n), 3) if t[1] in adj[t[0]] and t[2] in adj[t[0]] and t[2] in adj[t[1]] and frozenset(t) not in faces]
            if not cyc: continue
            for v in range(n):
                cyv = [t for t in cyc if v not in t]
                if not cyv: continue
                vs = [u for u in range(n) if u != v]
                cols, nb = all_cols(vs, adj); cid, nk = classes(cols, nb)
                link = sorted(adj[v])
                for t in cyv:
                    rest = set(range(n)) - set(t); comp = {v}; st = [v]
                    while st:
                        x = st.pop()
                        for y in adj[x]:
                            if y in rest and y not in comp: comp.add(y); st.append(y)
                    I = rest - comp
                    assert I  # separating
                    keep = [u for u in range(n) if u not in I]; adj2 = {u: adj[u] - I for u in keep}
                    n2 = len(keep); E2 = sum(len(adj2[u]) for u in keep) // 2
                    if not ctrl:
                        ok = E2 == 3 * n2 - 6 and adj2[v] == adj[v]
                        for a in keep:
                            for b in adj2[a]:
                                if a < b and len(adj2[a] & adj2[b]) < 2: ok = False
                        if not ok: trifail += 1
                    vs2 = [u for u in vs if u not in I]; pos = [vs.index(u) for u in vs2]
                    cols2, nb2 = all_cols(vs2, adj2); cid2, nk2 = classes(cols2, nb2)
                    img = {}
                    for c in cols: img.setdefault(cid[c], set()).add(cid2[tuple(c[i] for i in pos)])
                    size2 = {}
                    for c in cols2: size2[cid2[c]] = size2.get(cid2[c], 0) + 1
                    rset = {}
                    for c in cols: rset.setdefault(cid[c], set()).add(tuple(c[i] for i in pos))
                    for k in range(nk):
                        tot += 1
                        S = img[k]
                        good = len(S) == 1 and len(rset[k]) == size2[next(iter(S))]
                        if not good: fail += 1
                    if len(adj[v]) == 5:
                        lpos = [vs.index(u) for u in adj[v]]
                        for k in range(nk):
                            mem = [c for c in cols if cid[c] == k]
                            if all(len({c[i] for i in lpos}) == 4 for c in mem): badonly += 1
        print("n=%d done: (class,cycle,v) tests %d, failures %d, non-triangulation G' %d, bad-only classes seen %d" % (n, tot, fail, trifail, badonly), flush=True)

main()
