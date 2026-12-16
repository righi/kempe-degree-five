"""Figure 4: the disk replacement G_81 -> G_87.
The two sub-disks are derived from the data, not typed in: G_81 is renumbered as in the paper (vertex 17 = y is
deleted, labels above 17 drop by one, the new vertices A,B,C,D,T,L,R are 80..86 of G_87), the symmetric difference of
the two edge sets is computed, the faces (triangles) containing a changed edge or a deleted/new vertex form the disk
on each side, and the boundary of the disk (edges in exactly one disk face) is checked to be the same 9-cycle on both
sides. Both disks are drawn with that 9-cycle on a regular nonagon and the interior by Tutte's barycentric method;
every drawing is checked for edge crossings. Vertices are coloured by X_0 of the respective file.
usage: python -I fig_disk.py  -> fig_p3_disk.tex"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p3common import *

n81, adj81, c81 = load(W81); n87, adj87, c87 = load(W87)
f = lambda x: x if x <= 16 else (None if x == 17 else x - 1)       # G_81 label -> G_87 label
finv = lambda x: x if x <= 16 else x + 1                             # G_87 label (< 80) -> G_81 label
E81 = {frozenset((a, b)) for a in adj81 for b in adj81[a]}
E87 = {frozenset((a, b)) for a in adj87 for b in adj87[a]}
E81m = {frozenset(map(f, e)) for e in E81 if 17 not in e}
removed = {e for e in E81 if 17 in e or frozenset(map(f, e)) not in E87}     # in G_81 labels
added = E87 - E81m                                                           # in G_87 labels
assert {x for e in added for x in e} >= set(range(80, 87))
print('removed edges (G_81 labels):', sorted(tuple(sorted(e)) for e in removed))
print('added edges (G_87 labels):', len(added))


def faces(adj):
    return {frozenset((a, b, c)) for a in adj for b in adj[a] for c in adj[a] & adj[b]}


def disk(adj, changed, newv):
    D = [t for t in faces(adj) if (t & newv) or any(frozenset(e) in changed for e in [(a, b) for a in t for b in t if a < b])]
    cnt = {}
    for t in D:
        for a in t:
            for b in t:
                if a < b: cnt[frozenset((a, b))] = cnt.get(frozenset((a, b)), 0) + 1
    bd = [e for e, k in cnt.items() if k == 1]
    verts = {x for t in D for x in t}
    return D, bd, verts


D81, bd81, V81 = disk(adj81, removed, {17})
D87, bd87, V87 = disk(adj87, added, set(range(80, 87)))
assert {frozenset(map(f, e)) for e in bd81} == set(bd87), 'boundaries differ'
# order the boundary cycle, starting at u = u_4 = 15, then p = p_4 = 10
nb = {}
for e in bd87:
    a, b = tuple(e); nb.setdefault(a, []).append(b); nb.setdefault(b, []).append(a)
assert all(len(v) == 2 for v in nb.values())
cyc = [15, 10]
while len(cyc) < len(nb):
    a, b = nb[cyc[-1]]; cyc.append(a if a != cyc[-2] else b)
assert cyc[0] in nb[cyc[-1]] and len(cyc) == 9
in81 = sorted(V81 - {finv(x) for x in cyc}); in87 = sorted(V87 - set(cyc))
print('boundary 9-cycle (G_87 labels):', cyc, ' (G_81 labels):', [finv(x) for x in cyc])
print('interior: G_81', in81, ' G_87', in87, '; faces', len(D81), len(D87))
assert in81 == [17] and in87 == list(range(80, 87))
assert len(D81) == 9 + 2 * 1 - 2 and len(D87) == 9 + 2 * 7 - 2       # Euler for a triangulated disk

X81 = canon(c81[0][1]); X87 = canon(c87[0][1])
col81 = lambda x: X81[x - 1]; col87 = lambda x: X87[x - 1]
assert all(col81(finv(x)) == col87(x) for x in cyc), 'X_0 differs on the boundary'

RN = 3.1
bpos = {}
for i, x in enumerate(cyc):
    a = math.radians(90 + 40 * i)       # u_4 at the top, counter-clockwise
    bpos[x] = (RN * math.cos(a), RN * math.sin(a))


def tutte(adj, boundary_pos, inner):
    pos = dict(boundary_pos)
    for x in inner: pos[x] = (0.0, 0.0)
    for it in range(20000):
        d = 0.0
        for x in inner:
            nbx = [y for y in adj[x]]
            nx = sum(pos[y][0] for y in nbx) / len(nbx); ny = sum(pos[y][1] for y in nbx) / len(nbx)
            d = max(d, abs(nx - pos[x][0]) + abs(ny - pos[x][1])); pos[x] = (nx, ny)
        if d < 1e-12: break
    return pos


# G_81 side, in G_81 labels
b81 = {finv(x): p for x, p in bpos.items()}
sub81 = {x: (adj81[x] & V81) for x in V81}
pos81 = tutte(sub81, b81, [17])
Ed81 = {tuple(sorted(e)) for t in D81 for e in [(a, b) for a in t for b in t if a < b]}
sub87 = {x: (adj87[x] & V87) for x in V87}
pos87 = tutte(sub87, bpos, in87)
Ed87 = {tuple(sorted(e)) for t in D87 for e in [(a, b) for a in t for b in t if a < b]}
# even out the G_87 disk: springs of length L0 and repulsion, a move is kept only if no face of the disk changes
# orientation or becomes thinner than 0.5 (doubled area, cm^2)
TR87 = [tuple(t) for t in D87]
SG = {t: ccw(pos87[t[0]], pos87[t[1]], pos87[t[2]]) > 0 for t in TR87}
def good(p):
    if not all((ccw(p[t[0]], p[t[1]], p[t[2]]) > 0) == SG[t] for t in TR87): return False
    return vertex_edge_clearance(p, Ed87)[0] > min(0.6, CL0)
CL0 = vertex_edge_clearance(pos87, Ed87)[0]
assert good(pos87)
L0 = 2.0
for rnd in range(400):
    for x in in87:
        fx = fy = 0.0
        for y in V87:
            if y == x: continue
            dx, dy = pos87[y][0] - pos87[x][0], pos87[y][1] - pos87[x][1]; d = math.hypot(dx, dy)
            if y in sub87[x]: fx += (d - L0) * dx / d; fy += (d - L0) * dy / d
            if d < 1.6: fx -= (1.6 - d) * dx / d * 2; fy -= (1.6 - d) * dy / d * 2
        old = pos87[x]; pos87[x] = (old[0] + 0.05 * fx, old[1] + 0.05 * fy)
        if not good(pos87): pos87[x] = old
    CL0 = max(CL0, vertex_edge_clearance(pos87, Ed87)[0])
cr81 = crossings(pos81, Ed81); cr87 = crossings(pos87, Ed87)
md81 = min(dist(pos81[a], pos81[b]) for a in pos81 for b in pos81 if a < b)
md87 = min(dist(pos87[a], pos87[b]) for a in pos87 for b in pos87 if a < b)
cl87 = vertex_edge_clearance(pos87, Ed87)
print('crossings: G_81 disk %d, G_87 disk %d; min vertex distance %.3f / %.3f cm; G_87 vertex-edge clearance %.3f'
      % (cr81, cr87, md81, md87, cl87[0]))
assert cr81 == 0 and cr87 == 0

BNAME = {15: 'u_4', 10: 'p_4', 9: 'p_3', 30: 'w'}
k = 1
for x in cyc:
    if x not in BNAME: BNAME[x] = 's_%d' % k; k += 1
INAME = {17: 'y', 80: 'A', 81: 'B', 82: 'C', 83: 'D', 84: 'T', 85: 'L', 86: 'R'}
SHIFT = 8.6
T = [PREAMBLE, r'\begin{document}', r'\begin{tikzpicture}[font=\small]']


def panel(pos, edges, col, lab_of, inner, dx, title, changed):
    out = []
    P = lambda x: '(%.3f,%.3f)' % (pos[x][0] + dx, pos[x][1])
    out.append(r'\fill[black!6] ' + ' -- '.join(P(lab_of(x)) for x in cyc) + ' -- cycle;')
    for a, b in sorted(edges):
        out.append(r'\draw[black!60,line width=0.7pt] %s -- %s;' % (P(a), P(b)))
    out.append(r'\draw[line width=1.6pt] ' + ' -- '.join(P(lab_of(x)) for x in cyc) + ' -- cycle;')
    for x in pos:
        out.append(r'\node[k%s=6.2mm,font=\footnotesize] at %s {%d};' % (col(x), P(x), x))
    for x in cyc:
        y = lab_of(x); px, py = pos[y]; r = math.hypot(px, py)
        out.append(r'\node at (%.3f,%.3f) {$%s$};' % (px * (r + 0.62) / r + dx, py * (r + 0.62) / r, BNAME[x]))
    for y in inner:
        out.append(r'\node[font=\small,anchor=south west,inner sep=0.6pt,fill=white,fill opacity=0.85,text opacity=1] at ($%s+(0.2,0.18)$) {$%s$};' % (P(y), INAME[y]))
    out.append(r'\node[font=\normalsize] at (%.3f,%.3f) {%s};' % (dx, -RN - 1.25, title))
    return out


T += panel(pos81, Ed81, col81, finv, [17], 0.0, r'$G_{81}$: the star of $y$ and the face $u_4p_4p_3$', removed)
T += panel(pos87, Ed87, col87, lambda x: x, in87, SHIFT, r'$G_{87}$: seven new vertices $A,B,C,D,T,L,R$', added)
T.append(r'\draw[-{Latex[length=3mm]},line width=1pt] (%.2f,0) -- (%.2f,0);' % (RN + 1.0, SHIFT - RN - 1.0))
T.append(legend(SHIFT + RN + 1.4, 1.9, '4.2mm', title=r'colours in $X_0$', dy=0.62))
T.append(r'\draw[line width=1.6pt] (%.2f,-1.4) -- ++(0.6,0) node[right,align=left,font=\small] {common boundary\\(same in both graphs)};' % (SHIFT + RN + 1.25))
T += [r'\end{tikzpicture}', r'\end{document}', '']
src = '\n'.join(T).replace(r'\usetikzlibrary{shapes.geometric,patterns,calc}', r'\usetikzlibrary{shapes.geometric,patterns,calc,arrows.meta}')
open(os.path.join(HERE, 'fig_p3_disk.tex'), 'w', newline='\n').write(src)
