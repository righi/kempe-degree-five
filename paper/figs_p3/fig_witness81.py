"""Figure 6: G_81 - v in the convex (Tutte) layout of avenues/witness81_structure/layout.json, coloured by X_0 = t_0,
with the common colour key of the Paper III figures (p3common.PREAMBLE). Marks: the patch inside p_0..p_4 (shaded),
the pentagon p_0..p_4 (thick), the chain {z,u_0} that misses the ring (thick edge), and the ac-chain through r_2, r_3
that is switched by the step t_0 -> t_1 (thick outlines). No caption is drawn inside the figure.
Checks: X_0 is proper, its ring word in normalised names is abacd, the ac-subgraph has exactly two chains, the marked
one contains r_2, r_3 and has 18 vertices, and {z,u_0} is a chain of X_0 missing the ring.
usage: python -I fig_witness81.py  -> fig_p3_witness81.tex (compile with tectonic; copy the pdf to paper/)"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p3common import *

n, adj, cols = load(W81)
pos = {int(k): v for k, v in json.load(open(os.path.join(REPL, 'avenues', 'witness81_structure', 'layout.json'))).items()}
name, word = cols[0]
assert name == 'X_0'
x0 = canon(word)
assert proper(adj, x0) and x0[:5] == 'abacd', x0[:5]
ac = chains(adj, x0, 'ac')
assert len(ac) == 2
AC = [c for c in ac if {3, 4} <= c][0]
assert len(AC) == 18 and 1 in [c for c in ac if c is not AC][0]
zu = [c for c in chains(adj, x0, 'ab') if c == {16, 11}]
assert zu, 'chain {z,u_0} not found'
P = [6, 7, 8, 9, 10]
NAMES = {}
for i in range(5):
    NAMES[1 + i] = 'r_%d' % i; NAMES[6 + i] = 'p_%d' % i; NAMES[11 + i] = 'u_%d' % i
NAMES[16] = 'z'

S = 0.9
# pass 16: ordinary vertices carry no number (Appendix B.1 lists them); the special vertices r_i, p_i, u_i, z carry
# readable labels beside their markers. Marker size: the largest that keeps all markers disjoint, capped (asserted);
# labels are placed clear of every marker and every other label (asserted).
cm = {x: (S * pos[x][0], S * pos[x][1]) for x in range(1, n)}
COLOUR = {x: x0[x - 1] for x in range(1, n)}
ms = min(max_marker_size(cm, COLOUR, 0.50), 0.50)
for x in cm:
    for y in cm:
        if x < y: assert dist(cm[x], cm[y]) >= (SHAPE_R[COLOUR[x]] + SHAPE_R[COLOUR[y]]) * ms - 1e-9
RADIUS = {x: SHAPE_R[COLOUR[x]] * ms + (0.03 if x in AC else 0.0) for x in cm}
FPT = 14.4     # \Large in the 10pt standalone class
def lbox(nm):
    main = nm.split('_')[0]; sub = nm.split('_')[1] if '_' in nm else ''
    return (0.0353 * FPT * (0.62 * len(main) + 0.45 * len(sub)) + 0.06, 0.0353 * FPT * 1.05 + 0.06)
LPOS, LCLEAR = place_labels(cm, RADIUS, NAMES, {x: lbox(nm) for x, nm in NAMES.items()}, adj)
assert LCLEAR > 0, 'a label overlaps a marker or another label (%.3f cm)' % LCLEAR
L = [PREAMBLE, r'\begin{document}', r'\begin{tikzpicture}[x=%.2fcm,y=%.2fcm]' % (S, S)]
L.append(r'\fill[black!10] %s -- cycle;' % ' -- '.join('(%.3f,%.3f)' % tuple(pos[x]) for x in P))
E = sorted({(a, b) for a in adj for b in adj[a] if 0 < a < b})
for a, b in E:
    if a in P and b in P and abs(P.index(a) - P.index(b)) in (1, 4):
        st = 'very thick'
    elif {a, b} == {11, 16}:
        st = 'line width=2.4pt'
    else:
        st = 'black!40'
    L.append(r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (st, *pos[a], *pos[b]))
for x in range(1, n):
    extra = ',line width=1.6pt' if x in AC else ''
    L.append(r'\node[k%s=%.2fmm%s] at (%.3f,%.3f) {};' % (COLOUR[x], 10 * ms, extra, *pos[x]))
for x, nm in NAMES.items():
    L.append(r'\node[font=\Large,inner sep=0.5pt,fill=white,fill opacity=0.85,text opacity=1] at (%.3f,%.3f) {$%s$};'
             % (LPOS[x][0] / S, LPOS[x][1] / S, nm))
L.append(legend(7.6, 9.6, '4mm', font=r'\small', dy=0.6))
L += [r'\end{tikzpicture}', r'\end{document}']
open(os.path.join(HERE, 'fig_p3_witness81.tex'), 'w').write('\n'.join(L) + '\n')
print('fig_witness81: X_0 proper, ring abacd, ac-chain through r_2,r_3 has %d vertices; {z,u_0} misses the ring' % len(AC))
print('markers %.2f mm; label clearance %.3f cm' % (10 * ms, LCLEAR))
