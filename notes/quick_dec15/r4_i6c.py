# Round 4: internal 6-connectivity of a planar triangulation G in the plain witness format (own code, shares nothing with the search).
# Checks: minimum degree >= 5; no separating cycle of length 3 or 4 (G - C connected for every 3- and 4-cycle C); for every 5-cycle C,
# G - C is connected or has exactly two components one of which is a single vertex.  In a plane triangulation every minimal vertex cut
# induces a cycle, so this is: G is 5-connected and every 5-cut is the link of a degree-5 vertex.
# usage: python -I r4_i6c.py witness.txt
import sys
E = set(); n = None
for l in open(sys.argv[1]):
    p = l.split()
    if not p or p[0].startswith('#'): continue
    if p[0] == 'V': n = int(p[1])
    elif p[0] == 'E': a, b = int(p[1]), int(p[2]); E.add((min(a, b), max(a, b)))
adj = [set() for _ in range(n)]
for a, b in E: adj[a].add(b); adj[b].add(a)
def comps(S):
    seen = set(S); out = []
    for s in range(n):
        if s in seen: continue
        c = [s]; seen.add(s); i = 0
        while i < len(c):
            x = c[i]; i += 1
            for y in adj[x]:
                if y not in seen: seen.add(y); c.append(y)
        out.append(len(c))
    return sorted(out)
cyc = {3: set(), 4: set(), 5: set()}
def ext(path, k):
    x = path[-1]
    if len(path) == k:
        if path[0] in adj[x] and path[1] < path[-1]: cyc[k].add(tuple(path))
        return
    for y in adj[x]:
        if y > path[0] and y not in path: ext(path + [y], k)
for k in (3, 4, 5):
    for s in range(n): ext([s], k)
print('V %d E %d; minimum degree %d; cycles of length 3 / 4 / 5: %d / %d / %d' % (n, len(E), min(map(len, adj)), len(cyc[3]), len(cyc[4]), len(cyc[5])))
bad = {3: [], 4: [], 5: []}; single = 0; seen5 = set()
for k in (3, 4, 5):
    for c in cyc[k]:
        fs = frozenset(c)
        if k == 5:
            if fs in seen5: continue
            seen5.add(fs)
        cs = comps(c)
        if len(cs) == 1: continue
        if k == 5 and len(cs) == 2 and cs[0] == 1: single += 1; continue
        bad[k].append((c, cs))
print('separating 3-cycles: %d; separating 4-cycles: %d; separating 5-vertex cycles isolating one vertex: %d (degree-5 vertices: %d); other separating 5-cycles: %d' % (len(bad[3]), len(bad[4]), single, sum(1 for a in adj if len(a) == 5), len(bad[5])))
for k in (3, 4, 5):
    for c, cs in bad[k][:6]: print('   separating %d-cycle %s, component sizes %s' % (k, c, cs))
ok = min(map(len, adj)) >= 5 and not bad[3] and not bad[4] and not bad[5]
print('INTERNALLY 6-CONNECTED:', ok)
