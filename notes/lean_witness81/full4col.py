"""Find a proper 4-colouring of the WHOLE witness graph G (vertex 0 included) by DSATUR backtracking.
Usage: python -I full4col.py witness.txt out.txt   (standard library only; deterministic).
Writes "V n" and "F s" (s = colours a..d of vertices 0..n-1), the input of pi_verify.py --full4col."""
import sys
sys.setrecursionlimit(10000)
src, out = sys.argv[1], sys.argv[2]
n = None; E = []
for line in open(src):
    p = line.split()
    if p and p[0] == 'V': n = int(p[1])
    elif p and p[0] == 'E': E.append((int(p[1]), int(p[2])))
adj = [set() for _ in range(n)]
for a, b in E: adj[a].add(b); adj[b].add(a)
col = [-1] * n
def go(k):
    if k == n: return True
    best = max((x for x in range(n) if col[x] < 0), key=lambda x: (len({col[y] for y in adj[x] if col[y] >= 0}), len(adj[x]), -x))
    used = {col[y] for y in adj[best]}
    for c in range(4):
        if c not in used:
            col[best] = c
            if go(k + 1): return True
            col[best] = -1
    return False
assert go(0)
assert all(col[a] != col[b] for a, b in E)
s = ''.join('abcd'[c] for c in col)
open(out, 'w', newline='\n').write('# proper 4-colouring of the whole graph G of %s (vertex 0 included), found by full4col.py (DSATUR backtracking)\n'
    '# F s: character i of s is the colour of vertex i, i = 0..%d. Check: python -I pi_verify.py %s --full4col %s\nV %d\nF %s\n'
    % (src.replace('\\', '/').split('/')[-1], n - 1, src.replace('\\', '/').split('/')[-1], out.replace('\\', '/').split('/')[-1], n, s))
print('wrote', out)
