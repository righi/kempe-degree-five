"""Items A-E of the second ChatGPT review: the dual move R versus Kittell's alpha (labelled and up to names),
and primal versus dual single switches on the class of 20.
usage: python -I ab_dual.py ANC_DIR
Own implementation of the dual (faces = triangles of K = G-v, stubs = ring edges); kit_ops.py (ours) is imported
read-only only for the comparison with Kittell's alpha and with its own R."""
import sys, itertools, os
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit_ops as KO
from common import load, from_string, norm, all_switches, closure_names, expand, labelled_closure, pair_components

ANC = sys.argv[1]


class Dual:
    def __init__(self, n, adj):
        self.n = n; self.adj = adj
        self.verts = list(range(1, n))
        self.ring = [1, 2, 3, 4, 5]
        assert adj[0] == set(self.ring) and all(self.ring[(i + 1) % 5] in adj[self.ring[i]] for i in range(5))
        tri = set()
        for a in self.verts:
            for b in adj[a]:
                if b == 0: continue
                for c in adj[a] & adj[b]:
                    if c != 0: tri.add(tuple(sorted((a, b, c))))
        self.tri = sorted(tri)
        assert len(self.tri) == 2 * n - 4 - 5, (len(self.tri), 2 * n - 9)   # no separating triangle: faces only
        self.edges = sorted({(min(a, b), max(a, b)) for a in self.verts for b in adj[a] if b != 0})
        self.etri = {e: [] for e in self.edges}
        for t in self.tri:
            for e in ((t[0], t[1]), (t[0], t[2]), (t[1], t[2])):
                self.etri[e].append(t)
        self.ringedges = {tuple(sorted((self.ring[i], self.ring[(i + 1) % 5]))): i for i in range(5)}
        for e, ts in self.etri.items():
            assert len(ts) == (1 if e in self.ringedges else 2)

    def ecol(self, c, e):
        return c[e[0]] ^ c[e[1]]

    def components(self, c, cols):
        """components (sets of K-edges) of the dual subgraph of edges with colour in cols.
        Dual vertices: triangles; a ring edge is a stub (its own end)."""
        E = [e for e in self.edges if self.ecol(c, e) in cols]
        parent = {e: e for e in E}
        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]; x = parent[x]
            return x
        bytri = {}
        for e in E:
            for t in self.etri[e]:
                bytri.setdefault(t, []).append(e)
        for t, es in bytri.items():
            assert len(es) in (0, 2), 'two-coloured subgraph must have degree 0 or 2 at each cubic vertex'
            for e in es[1:]:
                parent[find(e)] = find(es[0])
        comps = {}
        for e in E:
            comps.setdefault(find(e), set()).add(e)
        return list(comps.values())

    def sides(self, cutedges):
        """components of K minus the edge set cutedges"""
        rem = set(self.verts); out = []
        while rem:
            s = rem.pop(); comp = {s}; st = [s]
            while st:
                a = st.pop()
                for b in self.adj[a]:
                    if b != 0 and b in rem and (min(a, b), max(a, b)) not in cutedges:
                        rem.discard(b); comp.add(b); st.append(b)
            out.append(comp)
        return out

    def dual_switch(self, c, comp, cols):
        """switch the two colours cols on the dual component comp; return the vertex colouring obtained by
        integrating from vertex 1 (colour of vertex 1 kept), checking consistency."""
        f, g = cols
        newe = {}
        for e in self.edges:
            x = self.ecol(c, e)
            newe[e] = (g if x == f else f) if e in comp else x
        d = [-1] * self.n; d[1] = c[1]; st = [1]
        while st:
            a = st.pop()
            for b in self.adj[a]:
                if b == 0: continue
                val = d[a] ^ newe[(min(a, b), max(a, b))]
                if d[b] == -1:
                    d[b] = val; st.append(b)
                else:
                    assert d[b] == val, 'inconsistent integration'
        return tuple(d)

    def stubs(self, c):
        rg = self.ring
        return [c[rg[i]] ^ c[rg[(i + 1) % 5]] for i in range(5)]

    def move_R(self, c):
        """returns dict with tail, head, M, N, P, the dual path, the end stub, and the two side choices"""
        s = self.stubs(c)
        cnt = {x: s.count(x) for x in set(s)}
        single = [i for i in range(5) if cnt[s[i]] == 1]
        assert len(single) == 2 and sorted(cnt.values()) == [1, 1, 3]
        i, j = single
        tail, head = (i, j) if (j - i) % 5 in (1, 3) else (j, i)     # Paper I: (head - tail) mod 5 in {1,3}
        M, N = s[tail], s[head]; P = [x for x in cnt if cnt[x] == 3][0]
        tailedge = [e for e, k in self.ringedges.items() if k == tail][0]
        path = [comp for comp in self.components(c, (M, P)) if tailedge in comp]
        assert len(path) == 1
        path = path[0]
        endstubs = sorted(self.ringedges[e] for e in path if e in self.ringedges)
        assert len(endstubs) == 2 and tail in endstubs
        end = [k for k in endstubs if k != tail][0]
        sd = self.sides(path)
        assert len(sd) == 2
        rg = self.ring
        hs = [S for S in sd if rg[head] in S]
        assert len(hs) == 1 and rg[(head + 1) % 5] in hs[0]      # both ends of the head stub on one side
        headside = hs[0]; other = [S for S in sd if S is not headside][0]
        def translate(S):
            d = list(c)
            for a in S: d[a] = c[a] ^ N
            return tuple(d)
        # side containing r_{tail+1} (kit_ops 'head') and r_tail (kit_ops 'tail')
        s_rt1 = [S for S in sd if rg[(tail + 1) % 5] in S][0]
        return dict(tail=tail, head=head, M=M, N=N, P=P, path=path, end=end,
                    R_headstubside=translate(headside), R_otherside=translate(other),
                    rt1_is_headstubside=(s_rt1 is headside), switched=self.dual_switch(c, path, (M, P)))


def ringword(c):
    return ''.join('abcd'[x] for x in norm(c, [1, 2, 3, 4, 5]))


def ringword_lab(c):
    return ''.join('abcd'[c[r]] for r in [1, 2, 3, 4, 5])


for name in ('witness81.txt', 'witness87.txt'):
    n, adj, C = load(ANC + '/' + name)
    D = Dual(n, adj)
    verts = D.verts
    c0 = from_string(C[0])
    print('=' * 20, name, 'n =', n)
    lab = labelled_closure(adj, c0, verts)
    cls = {norm(c, verts) for c in lab}
    print('labelled class', len(lab), 'up to names', len(cls))
    near = KO.Near(n, sorted((a, b) for a in adj for b in adj[a] if a < b), 0, [1, 2, 3, 4, 5])
    # ---------------- A/B ----------------
    stats = dict(alpha_eq_headstubside=0, alpha_eq_otherside=0, alpha_eq_names_all_four=0, kit_head_eq_alpha=0,
                 kit_tail_eq_alpha=0, rt1_headstub=0, ends=set(), total=0)
    for c in sorted(lab):
        r = D.move_R(c)
        a = near.op('alpha', c, orient=-1)
        stats['total'] += 1
        stats['alpha_eq_headstubside'] += (a == r['R_headstubside'])
        stats['alpha_eq_otherside'] += (a == r['R_otherside'])
        stats['alpha_eq_names_all_four'] += (norm(a, verts) == norm(r['R_headstubside'], verts) == norm(r['R_otherside'], verts)
                                    == norm(r['switched'], verts))
        stats['kit_head_eq_alpha'] += (near.R(c, 'head') == a)
        stats['kit_tail_eq_alpha'] += (near.R(c, 'tail') == a)
        stats['rt1_headstub'] += r['rt1_is_headstubside']
        stats['ends'].add((r['end'] - r['tail']) % 5)
        # the two side choices differ by the global translation by N
        assert all((r['R_headstubside'][x] ^ r['R_otherside'][x]) == r['N'] for x in verts)
    print('A (480 labelled members, alpha with left/right exchanged = kit_ops orient -1):')
    for k, v in stats.items():
        print('   ', k, v)
    # t0 example
    r = D.move_R(c0); a = near.op('alpha', c0, orient=-1)
    print('B t0: ring (labelled)', ringword_lab(c0), 'stubs', D.stubs(c0), 'tail', r['tail'], 'head', r['head'],
          'M,N,P', r['M'], r['N'], r['P'], 'path ends at stub', r['end'], '| path length', len(r['path']))
    print('   reversed alpha ring:', ringword_lab(a), '| R, side of head stub:', ringword_lab(r['R_headstubside']),
          '| R, other side:', ringword_lab(r['R_otherside']), '| all normalise to', ringword(a),
          ringword(r['R_headstubside']), ringword(r['R_otherside']))
    # ---------------- C/D/E ----------------
    reps = sorted(cls); idx = {t: i for i, t in enumerate(reps)}
    prim = dict(total=0, renaming=0, nontrivial=0, disc_compl=0, disc_compl_renaming=0)
    pedges = set()
    for t in reps:
        c = expand(t, verts, n)
        for (x, y), S, d in all_switches(adj, c, verts):
            prim['total'] += 1
            nd = norm(d, verts)
            assert nd in idx
            ren = nd == t
            prim['renaming'] += ren; prim['nontrivial'] += (not ren)
            if not ren: pedges.add(frozenset((idx[t], idx[nd])))
            rest = [z for z in verts if z not in S]
            # connectivity of K - S
            seen = {rest[0]}; st = [rest[0]]; R = set(rest)
            while st:
                q = st.pop()
                for w in adj[q]:
                    if w in R and w not in seen: seen.add(w); st.append(w)
            if len(seen) != len(rest):
                prim['disc_compl'] += 1; prim['disc_compl_renaming'] += ren
    dual = dict(total=0, renaming=0, nontrivial=0)
    dedges = set(); percount = {}
    for t in reps:
        c = expand(t, verts, n)
        per = []
        for cols in itertools.combinations((1, 2, 3), 2):
            comps = D.components(c, cols)
            per.append(len(comps))
            for comp in comps:
                d = D.dual_switch(c, comp, cols)
                assert all(d[a] != d[b] for a, b in D.edges)
                nd = norm(d, verts)
                assert nd in idx, 'dual switch left the class'
                dual['total'] += 1
                ren = nd == t
                dual['renaming'] += ren; dual['nontrivial'] += (not ren)
                if not ren: dedges.add(frozenset((idx[t], idx[nd])))
        percount[tuple(sorted(per))] = percount.get(tuple(sorted(per)), 0) + 1
    print('C primal single switches:', prim, 'distinct undirected nontrivial edges', len(pedges))
    print('C dual single switches:', dual, 'distinct undirected nontrivial edges', len(dedges),
          '| components per partition (sorted) -> #members:', percount)
    print('C simple quotient graphs equal:', pedges == dedges)
    # structure: 20-cycle + 5 antipodal chords
    deg = {i: sum(1 for e in pedges if i in e) for i in range(20)}
    chords = [e for e in pedges if all(deg[i] == 3 for i in e)]
    cyc = [e for e in pedges if e not in chords]
    nb = {i: [j for e in cyc if i in e for j in e if j != i] for i in range(20)}
    walk = [0]; prev = None
    while True:
        nxt = [j for j in nb[walk[-1]] if j != prev][0] if prev is not None else nb[0][0]
        if nxt == 0: break
        prev = walk[-1]; walk.append(nxt)
    pos = {x: k for k, x in enumerate(walk)}
    print('C structure: degrees', sorted(deg.values()).count(2), 'x2,', sorted(deg.values()).count(3), 'x3; cycle length',
          len(walk), '; chords at cycle distance', sorted({min((pos[a] - pos[b]) % 20, (pos[b] - pos[a]) % 20) for a, b in map(tuple, chords)}))
