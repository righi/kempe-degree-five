"""Figure 2: G_87 - v drawn with straight lines, the ring r_0..r_4 as outer pentagon (v at infinity), coloured by X_0.
Layout, in three stages, each keeping a planar straight-line drawing:
 1. weighted Tutte (Floater) drawings with the ring fixed on a regular pentagon: interior vertex x is a positive
    weighted mean of its neighbours, which is planar for any positive (even asymmetric) weights. Plain Tutte fixes
    the orientation of each of the 165 faces. Damping the springs to r_2, r_3, r_4 puts z near the middle; the
    candidate with the best spacing score (min vertex distance, face heights, distance of z from the centre) is kept.
 2. relaxation by single-vertex moves (springs, repulsion, push away from thin faces, z held near the centre); a move
    is accepted only if no face at the moved vertex changes orientation or becomes thinner than a threshold.
 3. clean-up of thin faces by small group moves with the same test.
Final checks (asserted): every face keeps its orientation, 0 crossings among all pairs of edges, and the face areas
add up to the area of the outer pentagon. Statistics go to fig_p3_g87_layout.txt.
usage: python -I fig_g87.py   -> fig_p3_g87.tex, fig_p3_g87_layout.txt"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p3common import *

n, adj, cols = load(W87)
X0 = canon(cols[0][1])
V = list(range(1, n)); OUT = [1, 2, 3, 4, 5]
EDGES = [(a, b) for a in V for b in adj[a] if 0 < a < b]
RAD = 8.0                                   # cm, circumradius of the outer pentagon
DISK_IN = list(range(80, 87))               # A B C D T L R
DISK_BD = [15, 10, 17, 19, 23, 30, 34, 36, 9]   # u, p, P1 (18,20,24 in G_81), w, P2 (35,37), q   (87 labels)
PATCH = [11, 12, 13, 14, 15]
NAME = {16: 'z', 11: 'u_0', 12: 'u_1', 13: 'u_2', 14: 'u_3', 15: 'u_4', 6: 'p_0', 7: 'p_1', 8: 'p_2', 9: 'p_3', 10: 'p_4',
        1: 'r_0', 2: 'r_1', 3: 'r_2', 4: 'r_3', 5: 'r_4', 80: 'A', 81: 'B', 82: 'C', 83: 'D', 84: 'T', 85: 'L', 86: 'R',
        30: 'w'}


def barycentric(fixed, W, iters=40000):
    """vertices not in `fixed` sit at the W[x]-weighted mean of their neighbours (Gauss-Seidel)"""
    pos = dict(fixed)
    for x in V:
        if x not in pos: pos[x] = (0.0, 0.0)
    free = [x for x in V if x not in fixed]
    for it in range(iters):
        delta = 0.0
        for x in free:
            sw = sum(W[x].values())
            nx = sum(pos[y][0] * c for y, c in W[x].items()) / sw; ny = sum(pos[y][1] * c for y, c in W[x].items()) / sw
            delta = max(delta, abs(nx - pos[x][0]) + abs(ny - pos[x][1])); pos[x] = (nx, ny)
        if delta < 1e-11: break
    return pos


def mindist(pos):
    return min(dist(pos[a], pos[b]) for i, a in enumerate(V) for b in V[i + 1:])


RING = {}
for k, x in enumerate(OUT):
    a = math.radians(90 + 72 * k); RING[x] = (RAD * math.cos(a), RAD * math.sin(a))
W1 = {x: {y: 1.0 for y in adj[x] if y} for x in V}
# 1. plain Tutte drawing (planar by Tutte's theorem): fixes the orientation SIGN of every face of G - v
pos = barycentric(RING, W1)
TRIS = sorted({tuple(sorted((a, b, c))) for a in V for b in adj[a] for c in adj[a] & adj[b] if 0 not in (a, b, c)})
assert len(TRIS) == 2 * 86 - 7          # no separating triangles: every triangle of G - v is a face
SIGN = {f: (1 if ccw(pos[f[0]], pos[f[1]], pos[f[2]]) > 0 else -1) for f in TRIS}
INC = {x: [f for f in TRIS if x in f] for x in V}


def oriented(pos, amin=0.0):
    return all(SIGN[f] * ccw(pos[f[0]], pos[f[1]], pos[f[2]]) > amin for f in TRIS)


assert oriented(pos)
DZ = {16: 0}; fr = [16]
while fr:
    nf = []
    for x in fr:
        for y in adj[x]:
            if y and y not in DZ: DZ[y] = DZ[x] + 1; nf.append(y)
    fr = nf
# 1b. weighted Tutte (Floater) drawings, still planar for any positive weights, possibly asymmetric: vertex x is
#     the W[x]-weighted mean of its neighbours. Start: lam^(d(y,z)-d(x,z)) (pulls towards neighbours farther from z,
#     which opens up the region around z) and damped springs to ring vertices; then 40 rounds of reweighting by the
#     local spacing (as in witness81_structure/layout.py). Keep the drawing with the best spacing score.
def spacing(p):
    md = mindist(p)
    cl = min(abs(ccw(p[a], p[b], p[x])) / dist(p[a], p[b]) for f in TRIS for x in f for a, b in [[y for y in f if y != x]])
    return md, cl


NECK = (3, 4, 5)     # r_2, r_3, r_4: damping these springs moves z to the middle
best = None
for lam in (1.0, 1.2):
    for ringw in (0.3, 0.2, 0.14):
        W = {x: {y: lam ** (DZ[y] - DZ[x]) * (ringw if y in NECK else 1.0) for y in adj[x] if y} for x in V}
        for it in range(12):
            p = barycentric(RING, W, iters=4000)
            md, cl = spacing(p)
            sc = min(md, 2 * cl) - 0.15 * math.hypot(*p[16])
            if it % 3 == 0: print('   lam %.1f ringw %.2f it %d md %.3f cl %.3f |z| %.2f' % (lam, ringw, it, md, cl, math.hypot(*p[16])))
            if best is None or sc > best[0]: best = (sc, lam, ringw, it, md, cl, p)
            nn = {x: min(dist(p[x], p[y]) for y in V if y != x) for x in V}
            for x in V:
                for y in W[x]: W[x][y] *= ((nn[x] + nn[y]) / 2) ** 0.5
best_sc, LAM, RINGW, IT, md1, cl1, pos = best
print('stage 1b: lam %.1f ring weight %.2f round %d: min vertex distance %.3f, min face height %.3f, |z| %.2f'
      % (LAM, RINGW, IT, md1, cl1, math.hypot(*pos[16])))
assert oriented(pos)
INNER = [x for x in V if x not in OUT]
L0 = float(sys.argv[1]) if len(sys.argv) > 1 else 1.9; REP = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0; AMIN = 0.3; ZPULL = float(sys.argv[3]) if len(sys.argv) > 3 else 20.0; RINGSPRING = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0; rounds = int(sys.argv[5]) if len(sys.argv) > 5 else 500      # target edge length (cm), minimum doubled face area allowed during relaxation
hist = [(0, mindist(pos), min(dist(pos[a], pos[b]) for a, b in EDGES), max(dist(pos[a], pos[b]) for a, b in EDGES))]


def ok(x, p):
    old = pos[x]
    before = [SIGN[f] * ccw(pos[f[0]], pos[f[1]], pos[f[2]]) for f in INC[x]]
    pos[x] = p
    after = [SIGN[f] * ccw(pos[f[0]], pos[f[1]], pos[f[2]]) for f in INC[x]]
    pos[x] = old
    return all(a > 0 and (a > AMIN or a >= b) for a, b in zip(after, before))


# 2. relaxation (the ring is fixed): springs of natural length L0 on edges, repulsion between
#    non-adjacent vertices closer than 1.6 L0, and repulsion of a vertex from the opposite side of each of its faces
#    when the face is thin. A move is accepted only if every face at the moved vertex keeps its orientation and does
#    not become thinner than AMIN, so the drawing stays an embedding throughout.
for rnd in range(1, rounds + 1):
    for x in INNER:
        fx = fy = 0.0
        for y in adj[x]:
            if y == 0: continue
            dx, dy = pos[y][0] - pos[x][0], pos[y][1] - pos[x][1]; d = math.hypot(dx, dy)
            g = L0 * math.log(d / L0) * (RINGSPRING if y in OUT else 1.0); fx += g * dx / d; fy += g * dy / d      # Eades spring
        for y in V:
            if y == x or y in adj[x]: continue
            dx, dy = pos[x][0] - pos[y][0], pos[x][1] - pos[y][1]; d = math.hypot(dx, dy)
            if d < REP * L0: fx += (REP * L0 - d) * dx / d; fy += (REP * L0 - d) * dy / d
        for f in INC[x]:
            a, b = [y for y in f if y != x]
            ex, ey = pos[b][0] - pos[a][0], pos[b][1] - pos[a][1]; le = math.hypot(ex, ey)
            h = abs(ccw(pos[a], pos[b], pos[x])) / le
            if h < 0.55 * L0:
                nx_, ny_ = -ey / le, ex / le
                # the side of ab on which x must lie is fixed by the orientation of the face, not by where x is now
                q = {a: pos[a], b: pos[b], x: (pos[a][0] + nx_, pos[a][1] + ny_)}
                if SIGN[f] * ccw(q[f[0]], q[f[1]], q[f[2]]) < 0: nx_, ny_ = -nx_, -ny_
                fx += 6 * (0.55 * L0 - h) * nx_; fy += 6 * (0.55 * L0 - h) * ny_
        if x == 16: fx -= ZPULL * pos[x][0]; fy -= ZPULL * pos[x][1]     # keep z in the middle
        step = 0.08
        sx, sy = fx * step, fy * step; m = math.hypot(sx, sy)
        if m > 0.25: sx, sy = sx * 0.25 / m, sy * 0.25 / m
        for _ in range(6):
            p = (pos[x][0] + sx, pos[x][1] + sy)
            if ok(x, p): pos[x] = p; break
            sx /= 2; sy /= 2
    if rnd % 50 == 0:
        hist.append((rnd, mindist(pos), min(dist(pos[a], pos[b]) for a, b in EDGES), max(dist(pos[a], pos[b]) for a, b in EDGES)))
# 3. clean-up of thin faces: while some vertex is closer than HMIN to the opposite side of one of its faces, push it
#    (and, if that is blocked, it together with its inner neighbours) away from that side, with the same check.
HMIN = 0.3; STUCK = set()
for sweep in range(600):
    worst = None
    for f in TRIS:
        for x in f:
            if x in OUT: continue
            a, b = [y for y in f if y != x]
            h = abs(ccw(pos[a], pos[b], pos[x])) / dist(pos[a], pos[b])
            if h < HMIN and (x, f) not in STUCK and (worst is None or h < worst[0]): worst = (h, x, a, b, f)
    if worst is None: break
    h, x, a, b, f = worst
    ex, ey = pos[b][0] - pos[a][0], pos[b][1] - pos[a][1]; le = math.hypot(ex, ey)
    nx_, ny_ = -ey / le, ex / le
    q = {a: pos[a], b: pos[b], x: (pos[a][0] + nx_, pos[a][1] + ny_)}
    if SIGN[f] * ccw(q[f[0]], q[f[1]], q[f[2]]) < 0: nx_, ny_ = -nx_, -ny_
    moved = False
    N1 = [y for y in adj[x] if y and y not in OUT and y not in (a, b)]
    N2 = sorted({w for y in N1 for w in adj[y] if w and w not in OUT and w not in (a, b)} | set(N1) | {x})
    for group in ([x], [x] + N1, N2):
        for st in (0.05, 0.02):
            save = {y: pos[y] for y in group}
            FF = {g for y in group for g in INC[y]}
            before = {g: SIGN[g] * ccw(pos[g[0]], pos[g[1]], pos[g[2]]) for g in FF}
            for y in group: pos[y] = (pos[y][0] + st * nx_, pos[y][1] + st * ny_)
            after = {g: SIGN[g] * ccw(pos[g[0]], pos[g[1]], pos[g[2]]) for g in FF}
            if all(after[g] > 0 and (after[g] > AMIN or after[g] >= before[g]) for g in FF): moved = True; break
            pos.update(save)
        if moved: break
    if not moved: STUCK.add((x, f)); print('  stuck: vertex', x, 'face', f, 'height %.3f' % h)
print('clean-up sweeps', sweep)
assert oriented(pos)
rnd = rounds; md = mindist(pos)
cr = crossings(pos, EDGES)
clear = vertex_edge_clearance(pos, EDGES)
Lmin = min(dist(pos[a], pos[b]) for a, b in EDGES); Lmax = max(dist(pos[a], pos[b]) for a, b in EDGES)
# orientation of every triangle of G - v must be the same in a planar straight-line drawing of a triangulated disk
tris = {tuple(sorted((a, b, c))) for a in V for b in adj[a] for c in adj[a] & adj[b] if 0 not in (a, b, c)}
sg = [ccw(pos[a], pos[b], pos[c]) for a, b, c in tris]
# orient each facial triangle consistently: use the rotation from the cyclic order of neighbours around a vertex is
# not available here, so we test the stronger fact: the sum of |areas| of all triangles = area of the outer pentagon
area_out = 0.5 * abs(sum(pos[OUT[i]][0] * pos[OUT[(i + 1) % 5]][1] - pos[OUT[(i + 1) % 5]][0] * pos[OUT[i]][1] for i in range(5)))
area_tri = 0.5 * sum(abs(x) for x in sg)
nfaces = len(tris)
rep = ['fig_g87.py: relaxation rounds %d; min vertex distance %.3f cm; edge length %.3f..%.3f cm' % (rnd, md, Lmin, Lmax),
       'edge crossings (all %d edge pairs tested): %d' % (len(EDGES) * (len(EDGES) - 1) // 2, cr),
       'min distance vertex - non-incident edge: %.3f cm (vertex %s, edge %s-%s)' % ((clear[0],) + clear[1]),
       'triangles of G - v: %d (expected 2*86-5-2 = %d); sum of their areas %.6f, area of outer pentagon %.6f'
       % (nfaces, 2 * 86 - 5 - 2, area_tri, area_out),
       'rounds (round, min vertex distance, min edge, max edge):'] + ['  %d %.3f %.3f %.3f' % h for h in hist]
assert cr == 0 and abs(area_tri - area_out) < 1e-6 and nfaces == 2 * 86 - 7
open(os.path.join(HERE, 'fig_p3_g87_layout.txt'), 'w', newline='\n').write(
    '\n'.join(rep) + '\n# vertex x y (cm)\n' + '\n'.join('%d %.4f %.4f' % (x, pos[x][0], pos[x][1]) for x in V) + '\n')
print('\n'.join(rep[:4]))

# ---------------- TikZ ----------------
# pass 16: no numbers on the ordinary vertices (Appendix B.2 lists them); the special vertices carry readable labels.
# Marker sizes: the largest that keeps all markers disjoint (asserted), and larger markers for the special vertices
# where they still clear every other marker (asserted). Labels are placed clear of all markers and labels (asserted).
COLOUR = {x: X0[x - 1] for x in V}
ms = min(max_marker_size(pos, COLOUR, 0.30), 0.30)          # cm
SPECIAL = [x for x in NAME]
size = {x: ms for x in V}
for x in SPECIAL:
    others = min(dist(pos[x], pos[y]) - SHAPE_R[COLOUR[y]] * size[y] for y in V if y != x)
    size[x] = max(ms, min(0.42, others / SHAPE_R[COLOUR[x]] - 0.01))
for x in V:
    for y in V:
        if x < y: assert dist(pos[x], pos[y]) >= SHAPE_R[COLOUR[x]] * size[x] + SHAPE_R[COLOUR[y]] * size[y] - 1e-9, (x, y)
RADIUS = {x: SHAPE_R[COLOUR[x]] * size[x] for x in V}
FPT = 14.4     # \Large in the 10pt standalone class
def lbox(nm):
    main = nm.split('_')[0]; sub = nm.split('_')[1] if '_' in nm else ''
    return (0.0353 * FPT * (0.62 * len(main) + 0.45 * len(sub)) + 0.06, 0.0353 * FPT * 1.05 + 0.06)
LPOS, LCLEAR = place_labels(pos, RADIUS, NAME, {x: lbox(nm) for x, nm in NAME.items()}, adj,
                            fixed={x: pos[x] for x in OUT})
assert LCLEAR > 0, 'a label overlaps a marker or another label (%.3f cm)' % LCLEAR
print('markers: ordinary %.2f mm, special %.2f..%.2f mm; label clearance %.3f cm' % (10 * ms, 10 * min(size[x] for x in SPECIAL), 10 * max(size[x] for x in SPECIAL), LCLEAR))
T = [PREAMBLE, r'\begin{document}', r'\begin{tikzpicture}[font=\small]']
P = lambda x: '(%.3f,%.3f)' % pos[x]
T.append(r'\fill[black!13] ' + ' -- '.join(P(x) for x in PATCH) + ' -- cycle;')
T.append(r'\fill[pattern=north east lines,pattern color=black!45] ' + ' -- '.join(P(x) for x in DISK_BD) + ' -- cycle;')
T.append(r'\draw[black!60,line width=0.6pt,dash pattern=on 2pt off 1pt] ' + ' -- '.join(P(x) for x in DISK_BD) + ' -- cycle;')
for a, b in EDGES:
    if a in OUT and b in OUT: continue
    T.append(r'\draw[black!55,line width=0.35pt] %s -- %s;' % (P(a), P(b)))
T.append(r'\draw[line width=1.6pt] ' + ' -- '.join(P(x) for x in OUT) + ' -- cycle;')
for x in V:
    T.append(r'\node[k%s=%.2fmm] (n%d) at %s {};' % (COLOUR[x], 10 * size[x], x, P(x)))
for x, nm in NAME.items():
    T.append(r'\node[font=\Large,inner sep=0.5pt,fill=white,fill opacity=0.85,text opacity=1] at (%.3f,%.3f) {$%s$};'
             % (LPOS[x][0], LPOS[x][1], nm))
# v at infinity
T.append(r'\node[font=\Large,align=center] at (0,%.2f) {$v$ (at infinity) is adjacent to $r_0,\dots,r_4$};' % (RAD + 1.0))
# legend
lx, ly = RAD + 0.4, RAD * 0.55
T.append(legend(lx, ly, '3.4mm', title=r'colours in $X_0$'))
T.append(r'\fill[black!13] (%.2f,%.2f) rectangle ++(0.5,0.35);' % (lx - 0.05, ly - 3.05))
T.append(r'\node[anchor=west,font=\small,align=left] at (%.2f,%.2f) {centre patch: star of $z$};' % (lx + 0.55, ly - 2.88))
T.append(r'\fill[pattern=north east lines,pattern color=black!45] (%.2f,%.2f) rectangle ++(0.5,0.35);' % (lx - 0.05, ly - 3.75))
T.append(r'\draw[black!60,line width=0.6pt,dash pattern=on 2pt off 1pt] (%.2f,%.2f) rectangle ++(0.5,0.35);' % (lx - 0.05, ly - 3.75))
T.append(r'\node[anchor=west,font=\small,align=left] at (%.2f,%.2f) {disk that replaces\\the star of $y$ and the\\face $u_4p_4p_3$ of $G_{81}$};' % (lx + 0.55, ly - 3.95))
T.append(r'\draw[line width=1.6pt] (%.2f,%.2f) -- ++(0.5,0) node[right,font=\small,black] {ring $N(v)$};' % (lx - 0.05, ly - 5.2))
T += [r'\end{tikzpicture}', r'\end{document}', '']
open(os.path.join(HERE, 'fig_p3_g87.tex'), 'w', newline='\n').write('\n'.join(T))
