"""Shared helpers for the Paper III figures (standard library only).
Loaded by the fig_*.py scripts in this folder, which are run as `python -I fig_<name>.py`."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
PAPER = os.path.dirname(HERE)
REPL = os.path.dirname(PAPER)
W87 = os.path.join(PAPER, 'anc_p3', 'witness87.txt')
W81 = os.path.join(REPL, 'avenues', 'quick_dec15', 'r3_witness_m64.txt')


def load(path):
    """-> n, adjacency dict (vertices 0..n-1), list of (name, colour string for vertices 1..n-1)"""
    n = None; adj = {}; cols = []
    for line in open(path):
        p = line.split()
        if not p or p[0].startswith('#'): continue
        if p[0] == 'V':
            n = int(p[1]); adj = {i: set() for i in range(n)}
        elif p[0] == 'E':
            a, b = int(p[1]), int(p[2]); assert a != b
            adj[a].add(b); adj[b].add(a)
        elif p[0] == 'C':
            cols.append((p[2], p[3]))
    return n, adj, cols


def canon(word):
    """rename colours by first occurrence (vertex 1 first)"""
    m = {}; out = []
    for ch in word:
        if ch not in m: m[ch] = 'abcd'[len(m)]
        out.append(m[ch])
    return ''.join(out)


def chains(adj, word, pair):
    """Kempe chains (vertex sets, vertices 1..n-1) of the colouring `word` for the colour pair"""
    verts = [i + 1 for i, ch in enumerate(word) if ch in pair]
    seen = set(); out = []
    for s in verts:
        if s in seen: continue
        comp = {s}; st = [s]; seen.add(s)
        while st:
            x = st.pop()
            for y in adj[x]:
                if y != 0 and y not in seen and word[y - 1] in pair:
                    seen.add(y); comp.add(y); st.append(y)
        out.append(comp)
    return out


def switch(word, comp, pair):
    a, b = pair; w = list(word)
    for x in comp:
        w[x - 1] = b if w[x - 1] == a else a
    return ''.join(w)


PAIRS = ['ab', 'ac', 'ad', 'bc', 'bd', 'cd']


def proper(adj, word):
    return all(word[a - 1] != word[b - 1] for a in adj for b in adj[a] if 0 < a < b)


def closure(adj, seed):
    """Kempe class of `seed` up to colour names. Returns (states list in BFS order, list of switch records
    (i, pair, component, j))"""
    s0 = canon(seed); idx = {s0: 0}; states = [s0]; rec = []; k = 0
    while k < len(states):
        w = states[k]
        for pr in PAIRS:
            for comp in chains(adj, w, pr):
                t = canon(switch(w, comp, pr))
                if t not in idx: idx[t] = len(states); states.append(t)
                rec.append((k, pr, frozenset(comp), idx[t]))
        k += 1
    return states, rec


# ---------- geometry ----------
def ccw(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def crossings(pos, edges):
    """number of pairs of vertex-disjoint edges whose straight segments cross (proper or touching)"""
    E = list(edges); cnt = 0
    for i in range(len(E)):
        a, b = E[i]
        for j in range(i + 1, len(E)):
            c, d = E[j]
            if len({a, b, c, d}) < 4: continue
            p, q, r, s = pos[a], pos[b], pos[c], pos[d]
            d1, d2, d3, d4 = ccw(p, q, r), ccw(p, q, s), ccw(r, s, p), ccw(r, s, q)
            if d1 * d2 <= 0 and d3 * d4 <= 0:
                # collinear disjoint segments do not count unless they overlap: check bounding boxes
                if d1 == d2 == 0:
                    if max(p[0], q[0]) < min(r[0], s[0]) or max(r[0], s[0]) < min(p[0], q[0]): continue
                    if max(p[1], q[1]) < min(r[1], s[1]) or max(r[1], s[1]) < min(p[1], q[1]): continue
                cnt += 1
    return cnt


def dist(p, q):
    return ((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2) ** 0.5


def point_seg(p, a, b):
    vx, vy = b[0] - a[0], b[1] - a[1]; L = vx * vx + vy * vy
    t = max(0.0, min(1.0, ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / L))
    return dist(p, (a[0] + t * vx, a[1] + t * vy))


def vertex_edge_clearance(pos, edges):
    """min distance from a vertex to an edge not incident with it"""
    best = (1e9, None)
    for x, px in pos.items():
        for a, b in edges:
            if x in (a, b): continue
            d = point_seg(px, pos[a], pos[b])
            if d < best[0]: best = (d, (x, a, b))
    return best


# ---------- TikZ ----------
PREAMBLE = r"""\documentclass[tikz,border=2mm]{standalone}
\usetikzlibrary{shapes.geometric,patterns,calc}
\usepackage[T1]{fontenc}
\usepackage{lmodern}
% four colours: distinguished by fill, by shape and (where large enough) by the letter
\definecolor{colA}{HTML}{F0E442}% a: yellow circle
\definecolor{colB}{HTML}{56B4E9}% b: sky-blue square
\definecolor{colC}{HTML}{D55E00}% c: vermillion diamond
\definecolor{colD}{HTML}{3B3B98}% d: dark-blue triangle
\tikzset{
  ka/.style={circle,draw=black,fill=colA,inner sep=0pt,minimum size=#1},
  kb/.style={rectangle,draw=black,fill=colB,inner sep=0pt,minimum size=0.86*#1},
  kc/.style={diamond,draw=black,fill=colC,inner sep=0pt,minimum size=1.15*#1,text=white},
  kd/.style={regular polygon,regular polygon sides=3,draw=black,fill=colD,inner sep=0pt,minimum size=1.3*#1,text=white},
}
"""


def legend(x, y, size, font=r'\small', dy=0.55, title='colours'):
    """TikZ code for a vertical legend of the four colours with top-left corner (x, y) (cm)"""
    out = [r'\node[anchor=west,font=%s] at (%.3f,%.3f) {%s};' % (font, x - 0.15, y, title)]
    for i, ch in enumerate('abcd'):
        yy = y - dy * (i + 1)
        out.append(r'\node[k%s=%s,font=\scriptsize\bfseries] at (%.3f,%.3f) {%s};' % (ch, size, x + 0.2, yy, ch))
    return '\n'.join(out)


# ---------- marker sizes and label placement (pass 16) ----------
# approximate radius of a marker of nominal size s (cm) for each colour shape: circle, square (half diagonal of
# 0.86 s), diamond (half diagonal of 1.15 s), triangle (circumradius of a triangle of size 1.3 s)
SHAPE_R = {'a': 0.5, 'b': 0.61, 'c': 0.575, 'd': 0.65}


def max_marker_size(pos, colour, cap):
    """largest nominal marker size s <= cap (cm) such that no two markers overlap (radii SHAPE_R * s)"""
    V = list(pos); best = cap
    for i, x in enumerate(V):
        for y in V[i + 1:]:
            best = min(best, dist(pos[x], pos[y]) / (SHAPE_R[colour[x]] + SHAPE_R[colour[y]]))
    return best


def _rect_point(c, w, h, p):
    dx = max(abs(p[0] - c[0]) - w / 2, 0.0); dy = max(abs(p[1] - c[1]) - h / 2, 0.0)
    return (dx * dx + dy * dy) ** 0.5


def _rect_rect(c1, w1, h1, c2, w2, h2):
    dx = max(abs(c1[0] - c2[0]) - (w1 + w2) / 2, 0.0); dy = max(abs(c1[1] - c2[1]) - (h1 + h2) / 2, 0.0)
    return (dx * dx + dy * dy) ** 0.5


def place_labels(pos, radius, labels, size, adj, fixed=None, gap=0.04):
    """Place each label next to its vertex, clear of every marker and of every label already placed.
    pos: vertex -> (x, y) in cm; radius: vertex -> marker radius (cm); labels: vertex -> text; size: vertex -> (w, h)
    of the label box (cm); fixed: vertex -> preferred direction (dx, dy) or None. Tries 24 directions and keeps the one
    with the largest clearance, preferring directions away from the neighbours. Returns (vertex -> centre, minimum
    clearance over all labels); a positive clearance means no label overlaps a marker or another label."""
    import math
    placed = {}; worst = 1e9
    for x in labels:
        w, h = size[x]
        nb = [pos[y] for y in adj[x] if y in pos]
        if fixed and fixed.get(x):
            pref = fixed[x]
        elif nb:
            cx = sum(p[0] for p in nb) / len(nb); cy = sum(p[1] for p in nb) / len(nb)
            pref = (pos[x][0] - cx, pos[x][1] - cy)
        else:
            pref = (0.0, 1.0)
        pl = math.hypot(*pref) or 1.0; pref = (pref[0] / pl, pref[1] / pl)
        best = None
        for k in range(24):
            a = 2 * math.pi * k / 24; u = (math.cos(a), math.sin(a))
            # distance from the vertex so that the box just clears its own marker
            reach = radius[x] + gap + 0.5 * (abs(u[0]) * w + abs(u[1]) * h)
            c = (pos[x][0] + reach * u[0], pos[x][1] + reach * u[1])
            cl = min([_rect_point(c, w, h, pos[y]) - radius[y] for y in pos if y != x]
                     + [_rect_rect(c, w, h, q, *size[y]) for y, q in placed.items()])
            score = min(cl, 0.25) + 0.02 * (u[0] * pref[0] + u[1] * pref[1])
            if best is None or score > best[0]: best = (score, c, cl)
        placed[x] = best[1]; worst = min(worst, best[2])
    return placed, worst
