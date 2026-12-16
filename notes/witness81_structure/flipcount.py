"""Part 5 addendum: which single flips (proper in all 20 states) keep the bad-only 20-class; and DEL up to degree 9.
python -I flipcount.py > flipcount.out"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.argv = ['simplify.py', '0']
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'simplify.py')).read().split('log = []')[0]
exec(src)
ok = []; tested = 0
for x, y in list(G.edges()):
    if x in KEEP and y in KEEP: continue
    w = list(set(G[x]) & set(G[y]))
    if len(w) != 2 or G.has_edge(*w) or not proper_all(G, [tuple(w)]): continue
    G2 = G.copy(); G2.remove_edge(x, y); G2.add_edge(*w); tested += 1
    if accept(G2): ok.append((x, y, tuple(w)))
print('flips proper in all 20 states:', tested, ' keeping the bad-only 20-class:', len(ok), ok)
nd = 0; acc = []
for x in sorted(set(G) - KEEP):
    if G.degree(x) > 9: continue
    for ch in triangulations(link_cycle(G, x)):
        if any(G.has_edge(a, b) for a, b in ch) or not proper_all(G, ch): continue
        nd += 1
        G2 = G.copy(); G2.remove_node(x); G2.add_edges_from(ch)
        if accept(G2): acc.append((x, ch))
print('vertex deletions (deg <= 9) with a proper retriangulation:', nd, ' accepted:', acc)
# depth 2: each class-preserving flip followed by all deletions
for f in ok:
    G2 = G.copy(); G2.remove_edge(f[0], f[1]); G2.add_edge(*f[2])
    for x in sorted(set(G2) - KEEP):
        if G2.degree(x) > 9: continue
        for ch in triangulations(link_cycle(G2, x)):
            if any(G2.has_edge(a, b) for a, b in ch) or not proper_all(G2, ch): continue
            G3 = G2.copy(); G3.remove_node(x); G3.add_edges_from(ch)
            if accept(G3): print('ACCEPT flip', f, 'then delete', x, ch)
print('done')
