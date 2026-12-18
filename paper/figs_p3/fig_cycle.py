"""Figure 3: the Kempe class of G_87 (and, as a control, of G_81) as its single-switch graph.
Computes the class from the seed coloring X_0 of witness87.txt, quotients by color names, records every
single-chain switch, checks that the switch graph is a 20-cycle plus 5 antipodal chords, orders it as
t_0..t_19 (t_0 = X_0, t_1 = Y_0), names the members as in the paper (via the lift of the ten listed colorings
of G_81), and writes fig_p3_cycle.tex and fig_p3_cycle_data.txt.
usage: python -I fig_cycle.py"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p3common import *

NAMES_EVEN = ['X_0', 'X_1^*', 'X_2', 'X_3^*', 'X_4', 'X_0^*', 'X_1', 'X_2^*', 'X_3', 'X_4^*']
NAMES = []
for j in range(10):
    NAMES += [NAMES_EVEN[j], 'Y' + NAMES_EVEN[j][1:]]
LISTED_POS = {'X_0': 0, 'Y_0': 1, 'X_2': 4, 'Y_2': 5, 'X_4': 8, 'Y_4': 9, 'X_1': 12, 'Y_1': 13, 'X_3': 16, 'Y_3': 17}


def lift(w81):
    """lift of a coloring of G_81 - v to G_87 - v (paper, section 3 'The construction')"""
    c = {i + 1: ch for i, ch in enumerate(w81)}
    p, q, u, w, y = 10, 9, 15, 31, 17
    t = ({c[w], c[y]} - {c[u]}); assert len(t) == 1
    new = [c[p], c[q], c[p], c[q], t.pop(), c[y], c[y]]          # A B C D T L R = 80..86
    out = []
    for nv in range(1, 87):
        out.append(c[nv] if nv <= 16 else c[nv + 1] if nv <= 79 else new[nv - 80])
    return ''.join(out)


def analyze(adj, seed, tag, log):
    states, rec = closure(adj, seed)
    n = len(states)
    assert all(proper(adj, s) for s in states)
    ring = [canon(s[:5]) for s in states]
    assert all(len(set(r)) == 4 for r in ring), 'a good coloring in the class'
    E = {}
    for i, pr, comp, j in rec:
        if i != j: E.setdefault(frozenset((i, j)), []).append((i, pr, comp))
    deg = {i: sum(1 for e in E if i in e) for i in range(n)}
    nchains = {i: sum(1 for r in rec if r[0] == i) for i in range(n)}
    log.append('%s: class size %d, all proper, all bad; switch records %d (nontrivial %d, renamings %d); edges %d'
               % (tag, n, len(rec), sum(1 for r in rec if r[0] != r[3]), sum(1 for r in rec if r[0] == r[3]), len(E)))
    # structure: Y = degree 2, X = degree 3; cycle edges touch a Y; chords join two X
    Y = [i for i in range(n) if deg[i] == 2]; X = [i for i in range(n) if deg[i] == 3]
    assert len(X) == len(Y) == n // 2 and len(X) + len(Y) == n
    cyc = [e for e in E if any(deg[i] == 2 for i in e)]; chords = [e for e in E if all(deg[i] == 3 for i in e)]
    assert len(cyc) == n and len(chords) == n // 4
    return states, rec, E, deg, nchains, cyc, chords


def order_cycle(E, cyc, start, second):
    nb = {}
    for e in cyc:
        a, b = tuple(e); nb.setdefault(a, []).append(b); nb.setdefault(b, []).append(a)
    assert second in nb[start]
    t = [start, second]
    while len(t) < len(nb):
        a, b = nb[t[-1]]; t.append(a if a != t[-2] else b)
    assert t[0] in nb[t[-1]] and len(set(t)) == len(t)   # one Hamiltonian cycle
    return t


def main():
    log = []
    n87, adj87, cols87 = load(W87); n81, adj81, cols81 = load(W81)
    listed81 = {nm: canon(w) for nm, w in cols81}
    # control: G_81
    st81, rec81, E81, deg81, ch81, cyc81, cho81 = analyze(adj81, cols81[0][1], 'G_81', log)
    i81 = {s: i for i, s in enumerate(st81)}
    t81 = order_cycle(E81, cyc81, i81[listed81['X_0']], i81[listed81['Y_0']])
    for nm, k in LISTED_POS.items(): assert t81[k] == i81[listed81[nm]], nm
    for e in cho81:
        a, b = tuple(e); assert abs(t81.index(a) - t81.index(b)) == 10
    log.append('G_81: switch graph = 20-cycle t_0..t_19 + 5 antipodal chords; listed X_j, Y_j at the paper positions: yes')
    # G_87
    st87, rec, E, deg, nch, cyc, chords = analyze(adj87, cols87[0][1], 'G_87', log)
    idx = {s: i for i, s in enumerate(st87)}
    assert canon(cols87[0][1]) == st87[0]
    lifted = {nm: canon(lift(w)) for nm, w in listed81.items()}
    assert all(w in idx for w in lifted.values()), 'a lifted listed coloring is not in the class'
    assert lifted['X_0'] == st87[0]
    t = order_cycle(E, cyc, idx[lifted['X_0']], idx[lifted['Y_0']])
    for nm, k in LISTED_POS.items(): assert t[k] == idx[lifted[nm]], nm
    # the whole lifted class equals the class
    assert {canon(lift(s)) for s in st81} == set(st87)
    for e in chords:
        a, b = tuple(e); assert abs(t.index(a) - t.index(b)) == 10
    pos = {s: k for k, s in enumerate(t)}
    log.append('G_87: switch graph = 20-cycle t_0..t_19 + 5 antipodal chords t_2j t_2j+10; '
               'lifts of the 10 listed G_81 colorings sit at the paper positions; class = lifts of the G_81 class')
    log.append('degrees: t_even %s, t_odd %s; chains per member: t_even %s, t_odd %s'
               % (sorted({deg[t[k]] for k in range(0, 20, 2)}), sorted({deg[t[k]] for k in range(1, 20, 2)}),
                  sorted({nch[t[k]] for k in range(0, 20, 2)}), sorted({nch[t[k]] for k in range(1, 20, 2)})))
    log.append('')
    log.append('k  name    ring  chains  degree  coloring (canonical, vertices 1..86)')
    for k in range(20):
        s = st87[t[k]]
        log.append('%-2d %-7s %s %5d %6d    %s' % (k, NAMES[k], canon(s[:5]), nch[t[k]], deg[t[k]], s))
    log.append('')
    log.append('edge          kind   pair(names of the first)  sizes of the two chains switched (either gives the edge)')
    edges_out = []
    for e in sorted(E, key=lambda e: sorted(pos[i] for i in e)):
        a, b = sorted(e, key=lambda i: pos[i])
        kind = 'chord' if e in chords else 'cycle'
        if kind == 'cycle' and {pos[a], pos[b]} == {0, 19}: a, b = b, a
        recs = [r for r in E[e] if r[0] == a]
        pr = recs[0][1]; sizes = sorted(len(r[2]) for r in recs)
        assert len(recs) == 2 and all(r[1] == pr for r in recs)
        small = min((r[2] for r in recs), key=len)
        log.append('t_%-2d - t_%-2d  %s  %s                        %s%s' % (pos[a], pos[b], kind, pr, sizes,
                   ('   smaller chain = {%s}' % ','.join(map(str, sorted(small)))) if kind == 'chord' else ''))
        edges_out.append((pos[a], pos[b], kind, sorted(small), len(small)))
    log.append('')
    log.append('summary: 20 members, %d edges (%d cycle + %d chords), %d single-chain switches '
               '(%d change the coloring, %d are renamings)'
               % (len(E), len(cyc), len(chords), len(rec), sum(1 for r in rec if r[0] != r[3]),
                  sum(1 for r in rec if r[0] == r[3])))
    open(os.path.join(HERE, 'fig_p3_cycle_data.txt'), 'w', newline='\n').write(
        '# data for fig_p3_cycle (generated by fig_cycle.py from anc_p3/witness87.txt; control: G_81)\n'
        + '\n'.join(log) + '\n')
    print('\n'.join(log[:6]))

    # ---------------- TikZ ----------------
    R = 5.0; Rw = 6.8; ms = '3.1mm'
    L = [PREAMBLE, r'\begin{document}', r'\begin{tikzpicture}[font=\small]']
    ang = {k: 90 - 18 * k for k in range(20)}
    P = {k: (R * math.cos(math.radians(ang[k])), R * math.sin(math.radians(ang[k]))) for k in range(20)}
    for a, b, kind, small, sz in edges_out:
        if kind == 'cycle':
            L.append(r'\draw[line width=1.3pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (P[a] + P[b]))
    for a, b, kind, small, sz in edges_out:
        if kind == 'chord':
            L.append(r'\draw[line width=0.9pt,dash pattern=on 4pt off 2.5pt,black!70] (%.3f,%.3f) -- (%.3f,%.3f);'
                     % (P[a] + P[b]))
    # chord labels: the chain that is switched, written near the X_j end (t_0..t_8 side)
    vname = lambda x: {16: 'z', 11: 'u_0', 12: 'u_1', 13: 'u_2', 14: 'u_3', 15: 'u_4'}.get(x, str(x))
    for a, b, kind, small, sz in edges_out:
        if kind != 'chord': continue
        f = 0.24
        x = P[a][0] * (1 - f) + P[b][0] * f; y = P[a][1] * (1 - f) + P[b][1] * f
        lab = r'\{' + ','.join(vname(v) for v in sorted(small, key=lambda v: (v != 16, v))) + r'\}'
        L.append(r'\node[fill=white,inner sep=1pt,font=\large,rotate=%.1f] at (%.3f,%.3f) {$%s$};'
                 % ((ang[a] % 180) - (180 if ang[a] % 180 > 90 else 0), x, y, lab))
    for k in range(20):
        style = 'draw,fill=white,line width=0.8pt' + (',rounded corners=2pt' if k % 2 else ',circle,inner sep=0.5pt')
        # primary labels t_0..t_19 (the technical names X_j, Y_j, X_j^*, Y_j^* stay in the data file)
        L.append(r'\node[%s,minimum size=11.5mm,font=\Large] (t%d) at (%.3f,%.3f) {$t_{%d}$};' % (style, k, P[k][0], P[k][1], k))
        word = canon(st87[t[k]][:5])
        cx, cy = Rw * math.cos(math.radians(ang[k])), Rw * math.sin(math.radians(ang[k]))
        # pass 16: the ring word as five letters (color names in sans-serif, as in the paper)
        L.append(r'\node[font=\LARGE,inner sep=1pt] at (%.3f,%.3f) {$\mathsf{%s}$};' % (cx, cy, word))
    # legend
    lx, ly = 8.1, 7.2
    L.append(legend(lx, ly, '5mm', font=r'\large', title='colors', dy=0.72).replace(r'\scriptsize', r'\normalsize'))
    L.append(r'\node[anchor=west,font=\large,align=left] at (%.2f,%.2f) {members\\[2pt]'
             r'\tikz\node[draw,circle,inner sep=0.5pt,minimum size=5mm,line width=0.8pt]{};\ $t_{2j}$: 3 neighbors\\[1pt]'
             r'\tikz\node[draw,rounded corners=2pt,minimum size=5mm,line width=0.8pt]{};\ $t_{2j+1}$: 2 neighbors};' % (lx - 0.15, ly - 4.1))
    L.append(r'\draw[line width=1.3pt] (%.2f,%.2f) -- ++(0.7,0) node[right,font=\large,align=left,black]'
             r'{switch of a chain\\that meets the ring};' % (lx, ly - 6.2))
    L.append(r'\draw[line width=0.9pt,dash pattern=on 4pt off 2.5pt,black!70] (%.2f,%.2f) -- ++(0.7,0) '
             r'node[right,font=\large,align=left,black]{switch of the one chain\\that misses the ring};' % (lx, ly - 7.6))
    L.append(r'\node[anchor=west,font=\large,align=left] at (%.2f,%.2f) {outer label: ring word,\\colors of $r_0r_1r_2r_3r_4$};'
             % (lx - 0.15, ly - 9.0))
    L += [r'\end{tikzpicture}', r'\end{document}', '']
    open(os.path.join(HERE, 'fig_p3_cycle.tex'), 'w', newline='\n').write('\n'.join(L))
    # geometry check (pass 16): the ring-word labels (about 1.15 x 0.50 cm at \large) do not overlap each other
    # or the name nodes (circles of radius 0.45 cm at radius R)
    WW, WH = 1.15, 0.50
    rows = [(Rw * math.cos(math.radians(ang[k])), Rw * math.sin(math.radians(ang[k]))) for k in range(20)]
    gap = min(max(abs(rows[i][0] - rows[j][0]) - WW, abs(rows[i][1] - rows[j][1]) - WH)
              for i in range(20) for j in range(i + 1, 20))
    gap2 = min(math.hypot(max(abs(rows[i][0] - P[k][0]) - WW / 2, 0), max(abs(rows[i][1] - P[k][1]) - WH / 2, 0)) - 0.45
               for i in range(20) for k in range(20))
    assert gap > 0 and gap2 > 0, (gap, gap2)
    print('min clearance between ring words (cm):', round(gap, 3), '; between ring words and name nodes:', round(gap2, 3))


main()
