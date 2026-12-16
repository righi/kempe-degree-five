"""Kittell's (1935) impasse operations on a 4-coloured near-triangulation K = G - v, v of degree 5.

Library for kit_check.py and kit_errera.py (standard library only).

Kittell, Bull. AMS 41 (1935) 407-413, p. 407-408 (our reading, see KITTELL_CHECK.md):
  ring of the uncoloured region coloured D B A B C in cyclic order; A = the "vertex" (between the two B's);
  C on the left of A, D on the right.  Positions (indices mod 5, k = vertex):
      A = r[k], B_L = r[k+1] (between A and C), C = r[k+2], D = r[k-2], B_R = r[k-1] (between A and D).
  impasse:  the AC chain through A contains C  and  the AD chain through A contains D.
  alpha: BD chain through B_L ("left-hand chain")        beta: BC chain through B_R ("right-hand chain")
  gamma: AC chain through A ("left-hand circuit")         delta: AD chain through A ("right-hand circuit")
  eps:   CD chain through C and D ("end tangent chain")   zeta: BC chain through B_L and C ("left-hand tangent")
  eta:   BD chain through B_R and D ("right-hand tangent") theta: AB chain through A ("osculating chain")
  Each operation transposes the two colours on that one chain; afterwards the roles are re-read from the new ring
  (Kittell p. 408-409: "any second operation is referred to this vertex").
  'orient' = +1 is the convention above; orient = -1 mirrors left and right.
"""
from collections import deque

OPS = ['alpha', 'beta', 'gamma', 'delta', 'eps', 'zeta', 'eta', 'theta']


def load(path):
    n = None; E = set(); C = []
    for line in open(path):
        p = line.split()
        if not p or p[0].startswith('#'):
            continue
        if p[0] == 'V':
            n = int(p[1])
        elif p[0] == 'E':
            a, b = int(p[1]), int(p[2]); E.add((min(a, b), max(a, b)))
        elif p[0] == 'C':
            C.append(p[-1])
    return n, sorted(E), C


class Near:
    """K = G - v; ring = neighbours of v in cyclic order (list of 5 vertices)."""

    def __init__(self, n, E, v, ring):
        self.n = n; self.v = v; self.ring = list(ring)
        self.adj = [set() for _ in range(n)]
        for a, b in E:
            self.adj[a].add(b); self.adj[b].add(a)
        assert set(self.ring) == self.adj[v], 'ring != N(v)'
        for i in range(5):
            assert self.ring[(i + 1) % 5] in self.adj[self.ring[i]], 'ring not a cycle in this order'
        self.V = [x for x in range(n) if x != v]
        self.Kadj = {x: [y for y in self.adj[x] if y != v] for x in self.V}
        # triangles of K (all triangles of G avoiding v; G has no separating triangle in our uses -> faces)
        tri = set()
        for a in self.V:
            for b in self.Kadj[a]:
                for c in self.Kadj[a]:
                    if b < c and c in self.adj[b]:
                        tri.add(tuple(sorted((a, b, c))))
        self.tri = sorted(tri)
        self.etri = {}
        for t in self.tri:
            for e in ((t[0], t[1]), (t[0], t[2]), (t[1], t[2])):
                self.etri.setdefault(e, []).append(t)

    # colourings are tuples indexed by vertex (entry at v ignored, set to -1), colours 0..3
    def proper(self, c):
        return all(c[a] != c[b] for a in self.V for b in self.Kadj[a])

    def chain(self, c, x, y, s):
        """vertex set of the {x,y}-Kempe chain containing s (c[s] in {x,y})"""
        assert c[s] in (x, y)
        seen = {s}; q = [s]
        while q:
            a = q.pop()
            for b in self.Kadj[a]:
                if b not in seen and c[b] in (x, y):
                    seen.add(b); q.append(b)
        return seen

    @staticmethod
    def switch(c, S, x, y):
        c = list(c)
        for a in S:
            c[a] = y if c[a] == x else x
        return tuple(c)

    def roles(self, c, orient=1):
        """Kittell's roles, or None if the ring does not carry exactly four colours."""
        w = [c[r] for r in self.ring]
        if len(set(w)) != 4:
            return None
        ks = [k for k in range(5) if w[(k - 1) % 5] == w[(k + 1) % 5]]
        assert len(ks) == 1
        k = ks[0]
        R = lambda j: self.ring[(k + orient * j) % 5]
        return dict(k=k, rA=R(0), rBL=R(1), rC=R(2), rD=R(-2), rBR=R(-1),
                    A=c[R(0)], B=c[R(1)], C=c[R(2)], D=c[R(-2)])

    def is_impasse(self, c, orient=1, mode=None):
        """mode 'H1': four colours on the ring, the AC chain of A contains C and the AD chain of A contains D.
        mode 'H2': H1 and the two chains ("circuits") share a vertex other than A itself ("intersecting").
        mode 'H3': H1 and Kempe's sequential double switch fails both ways: the results of alpha and of beta
                   (the left-hand / right-hand chain switch) are again H1.
        Default: self.mode (set by the caller; 'H1' if unset)."""
        mode = mode or getattr(self, 'mode', 'H1')
        r = self.roles(c, orient)
        if r is None:
            return False
        A, C, D = r['A'], r['C'], r['D']
        ac = self.chain(c, A, C, r['rA']); ad = self.chain(c, A, D, r['rA'])
        h1 = (r['rC'] in ac) and (r['rD'] in ad)
        if mode == 'H1' or not h1:
            return h1
        if mode == 'H2':
            return len(ac & ad) > 1
        if mode == 'H3':
            return all(self.is_impasse(self.op(o, c, orient), orient, 'H1') for o in ('alpha', 'beta'))
        raise ValueError(mode)

    def op(self, name, c, orient=1):
        """apply one of Kittell's operations to an impasse colouring c (roles must exist)"""
        r = self.roles(c, orient)
        assert r is not None
        A, B, C, D = r['A'], r['B'], r['C'], r['D']
        spec = {'alpha': (B, D, r['rBL']), 'beta': (B, C, r['rBR']), 'gamma': (A, C, r['rA']),
                'delta': (A, D, r['rA']), 'eps': (C, D, r['rC']), 'zeta': (B, C, r['rBL']),
                'eta': (B, D, r['rBR']), 'theta': (A, B, r['rA'])}[name]
        x, y, s = spec
        S = self.chain(c, x, y, s)
        if name == 'eps': assert r['rD'] in S
        if name == 'zeta': assert r['rC'] in S
        if name == 'eta': assert r['rD'] in S
        return self.switch(c, S, x, y)

    def all_switches(self, c):
        """all colourings obtained from c by one Kempe change (labelled)"""
        out = set()
        for x in range(4):
            for y in range(x + 1, 4):
                seen = set()
                for s in self.V:
                    if c[s] in (x, y) and s not in seen:
                        S = self.chain(c, x, y, s); seen |= S
                        out.add(self.switch(c, S, x, y))
        return out

    # ---- the move R of Paper III, Sec. 5 (dual five-pole), computed in the triangulation ----
    def R(self, c, side='head'):
        """Switch the two-coloured dual path of the tail and majority classes that starts at the tail stub.
        Stub i = ring edge r_i r_{i+1}; its colour is c(r_i) XOR c(r_{i+1}) (colours as elements of Z_2^2).
        Tail/head rule as in the project's pole code: singleton stubs p0 < p1; tail = p0 if (p1-p0)%5 in (1,3).
        The path cuts K in two parts; the part not containing r_tail ('head') or containing it ('tail') is
        translated by N = the head colour class (a Kempe switch of the dual path)."""
        rg = self.ring
        s = [c[rg[i]] ^ c[rg[(i + 1) % 5]] for i in range(5)]
        cnt = {x: s.count(x) for x in set(s)}
        single = sorted(i for i in range(5) if cnt[s[i]] == 1)
        assert len(single) == 2 and sorted(cnt.values()) == [1, 1, 3]
        p0, p1 = single
        tail, head = (p0, p1) if (p1 - p0) % 5 in (1, 3) else (p1, p0)
        M, N = s[tail], s[head]
        P = [x for x in cnt if cnt[x] == 3][0]
        ringedges = {tuple(sorted((rg[i], rg[(i + 1) % 5]))) for i in range(5)}
        e = tuple(sorted((rg[tail], rg[(tail + 1) % 5])))
        cut = [e]
        t = self.etri[e][0]
        while True:
            es = [f for f in ((t[0], t[1]), (t[0], t[2]), (t[1], t[2])) if f != e and (c[f[0]] ^ c[f[1]]) in (M, P)]
            assert len(es) == 1
            e = es[0]; cut.append(e)
            if e in ringedges:
                break
            ts = [u for u in self.etri[e] if u != t]
            assert len(ts) == 1
            t = ts[0]
        cutset = set(cut)
        start = rg[tail] if side == 'tail' else rg[(tail + 1) % 5]
        seen = {start}; q = [start]
        while q:
            a = q.pop()
            for b in self.Kadj[a]:
                if b not in seen and tuple(sorted((a, b))) not in cutset:
                    seen.add(b); q.append(b)
        assert rg[(tail + 1) % 5 if side == 'tail' else tail] not in seen
        out = list(c)
        for a in seen:
            out[a] = c[a] ^ N
        return tuple(out)


def canon(c, V):
    """normal form up to colour names (first occurrence along V)"""
    m = {}
    for a in V:
        if c[a] not in m:
            m[c[a]] = len(m)
    return tuple(m[c[a]] for a in V)


def from_string(n, v, s, alphabet='abcd'):
    """character i-1 of s = colour of vertex i (vertex v = 0 skipped)"""
    assert v == 0 and len(s) == n - 1
    return tuple([-1] + [alphabet.index(ch) for ch in s])
