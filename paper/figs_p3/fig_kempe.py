"""Figure 1: a Kempe change at a vertex v of degree 5 (schematic, hand-designed).
Ring r_0..r_4 colored a b a c d (the ring word of X_0). Left: the b-d chain through r_1 reaches r_4 (the obstacle:
switching it keeps four colors on the ring); the b-c chain through r_3 does not reach r_1. Right: after switching
that b-c chain the ring reads a b a b d and color c is free at v. Both panels are checked to be proper colorings
of the drawn graph, the drawn chains are checked to be whole Kempe chains of the drawn graph, and the drawing is
checked for edge crossings.
usage: python -I fig_kempe.py  -> fig_p3_kempe.tex"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p3common import *


def polar(deg, r):
    return (r * math.cos(math.radians(deg)), r * math.sin(math.radians(deg)))


POS = {'v': (0.0, 0.0)}
for i in range(5): POS['r%d' % i] = polar(90 + 72 * i, 1.45)
POS.update({'x1': polar(140, 2.95), 'x2': polar(40, 2.95), 'y1': polar(-54, 2.75), 'y2': polar(-40, 3.95),
            'e': polar(-100, 2.85)})
EDGES = [('v', 'r%d' % i) for i in range(5)] + [('r%d' % i, 'r%d' % ((i + 1) % 5)) for i in range(5)] + [
    ('r1', 'x1'), ('x1', 'x2'), ('x2', 'r4'), ('r0', 'x1'), ('r0', 'x2'),
    ('r3', 'y1'), ('y1', 'y2'), ('r2', 'e'), ('r3', 'e'), ('e', 'y1'), ('e', 'y2')]
BEFORE = {'r0': 'a', 'r1': 'b', 'r2': 'a', 'r3': 'c', 'r4': 'd', 'x1': 'd', 'x2': 'b', 'y1': 'b', 'y2': 'c', 'e': 'd'}
SW = {'r3', 'y1', 'y2'}                     # the b-c chain through r_3
AFTER = dict(BEFORE)
for x in SW: AFTER[x] = {'b': 'c', 'c': 'b'}[AFTER[x]]
BD = {'r1', 'x1', 'x2', 'r4'}               # the b-d chain through r_1


def chain(col, start, pair):
    comp = {start}; st = [start]
    while st:
        x = st.pop()
        for a, b in EDGES:
            for p, q in ((a, b), (b, a)):
                if p == x and q != 'v' and q not in comp and col.get(q) in pair: comp.add(q); st.append(q)
    return comp


for col in (BEFORE, AFTER):
    assert all(col[a] != col[b] for a, b in EDGES if 'v' not in (a, b)), 'not proper'
assert chain(BEFORE, 'r1', 'bd') == BD and chain(BEFORE, 'r3', 'bc') == SW and 'r1' not in SW
assert len({AFTER['r%d' % i] for i in range(5)}) == 3 and 'c' not in {AFTER['r%d' % i] for i in range(5)}
idx = {k: i for i, k in enumerate(POS)}
cr = crossings({idx[k]: p for k, p in POS.items()}, [(idx[a], idx[b]) for a, b in EDGES])
md = min(dist(POS[a], POS[b]) for a in POS for b in POS if a < b)
print('fig_kempe: proper before and after; chains as drawn; crossings %d; min vertex distance %.2f' % (cr, md))
assert cr == 0

LAB = {'r%d' % i: 'r_%d' % i for i in range(5)}
SHIFT = 10.9
T = [PREAMBLE, r'\begin{document}', r'\begin{tikzpicture}[font=\Large]']


def panel(col, dx, chains_, vcol, title):
    out = []
    P = lambda k: '(%.3f,%.3f)' % (POS[k][0] + dx, POS[k][1])
    out.append(r'\draw[black!35,dash pattern=on 1pt off 1.5pt] (%.3f,0.1) circle (4.55);' % dx)
    for a, b in EDGES:
        style = 'black!45,line width=0.6pt'
        for comp, st in chains_:
            if a in comp and b in comp: style = st
        out.append(r'\draw[%s] %s -- %s;' % (style, P(a), P(b)))
    for k in POS:
        if k == 'v':
            if vcol is None:
                out.append(r'\node[circle,draw,fill=white,minimum size=9mm,inner sep=0pt] at %s {$v$};' % P(k))
            else:
                out.append(r'\node[k%s=9mm,font=\Large\bfseries] at %s {%s};' % (vcol, P(k), vcol))
            continue
        out.append(r'\node[k%s=8.5mm,font=\Large\bfseries] at %s {%s};' % (col[k], P(k), col[k]))
    for k, nm in LAB.items():
        x, y = POS[k]; r = math.hypot(x, y)
        ang = math.degrees(math.atan2(y, x)) + 24
        out.append(r'\node[font=\large] at (%.3f,%.3f) {$%s$};' % (0.98 * math.cos(math.radians(ang)) * r + dx,
                                                                         0.98 * math.sin(math.radians(ang)) * r, nm))
    out.append(r'\node[align=center] at (%.3f,-5.25) {%s};' % (dx, title))
    return out


BDstyle = 'line width=2.6pt,black'
BCstyle = 'line width=2.6pt,black,dash pattern=on 5pt off 2.5pt'
T += panel(BEFORE, 0.0, [(BD, BDstyle), (SW, BCstyle)], None,
           r'before: ring $a\,b\,a\,c\,d$, no color free at $v$')
T += panel(AFTER, SHIFT, [(BD, BDstyle), (SW, BCstyle)], 'c',
           r'after switching the dashed $bc$-chain:\\ring $a\,b\,a\,b\,d$, color $c$ free at $v$')
T.append(r'\draw[-{Latex[length=3.5mm]},line width=1.1pt] (4.75,0.1) -- (%.2f,0.1);' % (SHIFT - 4.75))
# chain annotations
T.append(r'\node[font=\large,align=center,fill=white,inner sep=1pt] at (0,3.75) {$bd$-chain from $r_1$ reaches $r_4$\\(switching it keeps 4 colors)};')
T.append(r'\node[font=\large,align=center,anchor=north,fill=white,inner sep=1pt] at (0.2,-3.35) {$bc$-chain from $r_3$\\misses $r_1$};')
T.append(legend(SHIFT + 5.1, 2.0, '8mm', font=r'\large', title='colors', dy=1.05).replace(r'\scriptsize', r'\large'))
T += [r'\end{tikzpicture}', r'\end{document}', '']
src = '\n'.join(T).replace(r'\usetikzlibrary{shapes.geometric,patterns,calc}', r'\usetikzlibrary{shapes.geometric,patterns,calc,arrows.meta}')
open(os.path.join(HERE, 'fig_p3_kempe.tex'), 'w', newline='\n').write(src)
