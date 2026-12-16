# Test Lemma 3CUT-VF: replace an internal vertex v of a pole by X - w (X closed cubic, w in X).
# Prediction: states(F) = states(F') x states(X); every D-only component K of F equals K' x Q
# (K' component of F', Q Kempe class of X); type-(i) switches = switches of Q not through w;
# K violation-free <=> K' violation-free and Q h-pure; and if Q is h-pure then
# #viol(K) = |Q| * #viol(K') (each switch of K' lifts to |Q| switches).
import sys, random
sys.path.insert(0, '.')
import networkx as nx
from collections import Counter
from pl import pentagons
from st import analyse, components, build_pole, comps, PAIRS
import kc

def hvec(G, Z):
    S, st, adj = analyse(G, Z)
    N, E, inc = build_pole(G, Z)
    H = [sum(len(comps(E, inc, c, a, b)) for a, b in PAIRS) % 2 for c in S]
    return S, st, adj, H

def viol_comp(S, st, adj, H):
    res = []
    for K in components(S, adj):
        D = all(st[i][0] is not None and st[i][0][0] == 'D' for i in K)
        v = 0
        for i in K:
            if not D: break
            tail = st[i][0][1]
            for j, _, _ in adj[i]:
                r = int(st[j][0][1] != tail)
                v += int((H[i] ^ H[j]) != r)
        res.append((len(K), D, v))
    return sorted(res)

def classes_X(X):
    n = X.number_of_nodes(); nodes = sorted(X.nodes()); idx = {x: i for i, x in enumerate(nodes)}
    E = sorted(tuple(sorted((idx[a], idx[b]))) for a, b in X.edges())
    S, Hh, cl, sw, inc = kc.analyse(n, E)
    out = []
    for c in cl:
        cs = set(c)
        pure = all(Hh[i] == Hh[j] for i, j, _, _ in sw if i in cs)
        out.append((len(c), pure))
    return sorted(out)

def substitute(G, v, X, w):
    G2 = nx.Graph(G); nb = list(G2[v]); G2.remove_node(v)
    m = max(G2.nodes()) + 1
    rel = {x: m + i for i, x in enumerate(y for y in X.nodes() if y != w)}
    for a, b in X.edges():
        if w not in (a, b): G2.add_edge(rel[a], rel[b])
    for k, y in enumerate(X[w]): G2.add_edge(nb[k], rel[y])
    return G2

if __name__ == '__main__':
    random.seed(5)
    lines = open('../edgeT/data/c5_20.g6').read().split() + open('../edgeT/data/c5_22.g6').read().split()
    Xs = {'K33': nx.complete_bipartite_graph(3, 3), 'prism': nx.circular_ladder_graph(3), 'cube': nx.convert_node_labels_to_integers(nx.hypercube_graph(3)), 'pprism5': nx.circular_ladder_graph(5)}
    # random small cubic graphs with impure classes
    for n in (8, 10):
        for sd in range(40):
            X = nx.random_regular_graph(3, n, seed=sd)
            if not nx.is_connected(X): continue
            cx = classes_X(X)
            if cx and any(not p for _, p in cx):
                Xs['rand%d_%d' % (n, sd)] = X; break
    for name, X in Xs.items():
        cx = classes_X(X)
        print('X', name, 'classes (size,pure):', cx, flush=True)
        for li in range(min(3, len(lines))):
            G = nx.from_graph6_bytes(lines[li].encode())
            Z = pentagons(G)[0]
            v = [x for x in G.nodes() if x not in Z][0]
            S1, st1, adj1, H1 = hvec(G, Z)
            G2 = substitute(G, v, X, 0)
            S2, st2, adj2, H2 = hvec(G2, Z)
            nX = sum(s for s, _ in cx)
            c1 = viol_comp(S1, st1, adj1, H1); c2 = viol_comp(S2, st2, adj2, H2)
            # predicted multiset: for each K' and each class Q: (|K'||Q|, D, viol)
            pred = []
            for (k1, D, v1) in c1:
                for (q, pure) in cx:
                    pred.append((k1 * q, D, (q * v1) if pure else None))
            ok_states = len(S2) == len(S1) * nX
            # compare sizes/D flags; violation counts where Q pure
            cs2 = Counter((a, b) for a, b, _ in c2); csp = Counter((a, b) for a, b, _ in pred)
            vio_ok = True
            if all(p for _, p in cx):
                vio_ok = sorted(c2) == sorted(pred)
            else:
                # impure Q: every D component built on an impure Q must have violations
                pass
            print(' graph', li, 'Z', Z, 'states', len(S1), '->', len(S2), 'product ok', ok_states,
                  'components ok', cs2 == csp, 'viol ok', vio_ok,
                  'D comps with 0 viol (F, F\')', sum(1 for a, b, c in c2 if b and c == 0), sum(1 for a, b, c in c1 if b and c == 0), flush=True)
            if not all(p for _, p in cx):
                # check: D components of F with Q impure all have violations: count D comps of F with viol>0 vs predicted
                print('   F D-comps (size,viol):', [(a, c) for a, b, c in c2 if b][:12])
                print('   F\' D-comps (size,viol):', [(a, c) for a, b, c in c1 if b][:12])
