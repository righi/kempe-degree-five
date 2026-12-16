"""Generate the appendix tables of paper3_counterexample.tex from the two witness files, and re-check the
facts about the witnesses that the paper states as [computed].

Usage (from the repository root; -I so nothing is imported from the data folders):
    python -I replication/paper/tools/p3_tables.py

Reads only plain-text data:
  replication/avenues/quick_dec15/r3_witness_m64.txt   the 81-vertex example (System A)
  replication/paper/tools/witness87.txt                the 87-vertex example (System B; a byte-identical copy of
                                                       replication/avenues/lock87/witness87.txt, SHA256 checked below)
  replication/avenues/referee_kk/certificate_mindeg.txt  Kempe--Kittell certificate (81-vertex graph)
  replication/avenues/kempe_kittell/certificate87_mindeg.txt  Kempe--Kittell certificate (87-vertex graph)
  lean/Witness87.lean                                  (only the literal list S)
  replication/avenues/witness81_structure/certificate.txt  hand-checkable certificate (cross-check of the 20 strings)
  lean/Witness81.lean                                  (only the literal list S, cross-checked against the class)
  replication/paper/anc_p3/pi_verify.py                (only its SHA-256, checked against anc_p3/SHA256SUMS; not printed)
No script from any of those folders is run or imported.
Writes
    replication/paper/paper3_tables.tex        (\\input by paper3_counterexample.tex)
    replication/paper/tools/p3_tables.out      (summary of the checks)

Pure Python, no third-party modules, a few seconds.
"""
import hashlib
import itertools
import os
from collections import deque, Counter

HERE = os.path.dirname(os.path.abspath(__file__))
REPL = os.path.normpath(os.path.join(HERE, '..', '..'))
ROOT = os.path.normpath(os.path.join(REPL, '..'))
WIT81 = os.path.join(REPL, 'avenues', 'quick_dec15', 'r3_witness_m64.txt')
WIT87 = os.path.join(HERE, 'witness87.txt')
WIT87_SHA = '72bdd75795b79ce9a1f96b30ae737359a1e7b68111fcac3a3b1802202e5c3c34'
# SHA-256 of the sorted 480 named colourings of the 87-vertex class, as announced in lock87/README.md (read as data)
NAMED87_SHA = '568835299cdc4853945e803f2fb0635b8e9ff2a52fdd3d63942183a15d29f574'
VER = os.path.join(REPL, 'paper', 'anc_p3', 'pi_verify.py')
VER_SUMS = os.path.join(REPL, 'paper', 'anc_p3', 'SHA256SUMS')
KK = os.path.join(REPL, 'avenues', 'referee_kk', 'certificate_mindeg.txt')
CERT81 = os.path.join(REPL, 'avenues', 'witness81_structure', 'certificate.txt')
LEAN81 = os.path.join(ROOT, 'lean', 'Witness81.lean')
OUT_TEX = os.path.join(REPL, 'paper', 'paper3_tables.tex')
OUT_LOG = os.path.join(HERE, 'p3_tables.out')

log_lines = []


def log(*a):
    s = ' '.join(str(x) for x in a)
    log_lines.append(s)
    print(s)


LETTERS = 'abcd'
PAIRS = list(itertools.combinations(range(4), 2))
PNAME = {p: LETTERS[p[0]] + LETTERS[p[1]] for p in PAIRS}
RIM = [1, 2, 3, 4, 5]


class Witness:
    def __init__(self, path, tag):
        self.tag = tag
        n = None
        E = set()
        COL = []
        for line in open(path):
            p = line.split()
            if not p or p[0].startswith('#'):
                continue
            if p[0] == 'V':
                n = int(p[1])
            elif p[0] == 'E':
                a, b = int(p[1]), int(p[2])
                assert a != b
                E.add((min(a, b), max(a, b)))
            elif p[0] == 'C':
                COL.append((int(p[1]), p[2], p[3]))
        self.n, self.E, self.COL = n, E, COL
        adj = [set() for _ in range(n)]
        for a, b in E:
            adj[a].add(b)
            adj[b].add(a)
        self.adj = adj
        self.V = list(range(1, n))
        self.EK = [(a, b) for a, b in E if a and b]
        log('[%s] vertices' % tag, n, 'edges', len(E), '3n-6', 3 * n - 6)
        assert len(E) == 3 * n - 6

    # ------------------------------------------------------------ rotation system
    def rotation(self):
        n, adj = self.n, self.adj

        def link_cycle(x):
            L = adj[x]
            for y in L:
                assert len(adj[y] & L) == 2, ('link not a cycle', x, y)
            start = min(L)
            cyc = [start]
            prev, cur = None, start
            while True:
                w = sorted(w for w in adj[cur] & L if w != prev)[0]
                if w == start:
                    break
                cyc.append(w)
                prev, cur = cur, w
            assert len(cyc) == len(L), ('link not a single cycle', x)
            return cyc

        rot = {x: link_cycle(x) for x in range(n)}

        def succ(x, y):
            c = rot[x]
            return c[(c.index(y) + 1) % len(c)]

        if succ(0, 1) != 2:
            rot[0] = rot[0][::-1]
        assert [rot[0][(rot[0].index(1) + k) % 5] for k in range(5)] == RIM
        oriented = {0}
        dq = deque([0])
        while dq:
            x = dq.popleft()
            for y in rot[x]:
                if y in oriented:
                    continue
                w = succ(x, y)
                if succ(y, w) != x:
                    rot[y] = rot[y][::-1]
                assert succ(y, w) == x
                oriented.add(y)
                dq.append(y)
        assert len(oriented) == n
        bad = 0
        for x in range(n):
            for y in rot[x]:
                w = succ(x, y)
                if succ(y, w) != x or succ(w, x) != y:
                    bad += 1
        F = sum(len(rot[x]) for x in range(n)) // 3
        log('[%s] rotation system consistent on all darts:' % self.tag, bad == 0, '; faces', F,
            '; Euler V-E+F =', n - len(self.E) + F)
        assert bad == 0 and n - len(self.E) + F == 2
        self.rot = rot
        self.deg = [len(adj[x]) for x in range(n)]
        log('[%s] degree sequence' % self.tag, sorted(Counter(self.deg).items()))
        log('[%s] degrees of v, r_0..r_4:' % self.tag, self.deg[0], [self.deg[i] for i in range(1, 6)],
            'p_0..p_4 (6..10):', [self.deg[i] for i in range(6, 11)], 'u_0..u_4 (11..15):',
            [self.deg[i] for i in range(11, 16)], 'z (16):', self.deg[16])

    # ------------------------------------------------------------ short cycles
    def comp_sizes(self, S):
        S = set(S)
        seen = set()
        out = []
        for s in range(self.n):
            if s in S or s in seen:
                continue
            c = [s]
            seen.add(s)
            i = 0
            while i < len(c):
                x = c[i]
                i += 1
                for y in self.adj[x]:
                    if y not in S and y not in seen:
                        seen.add(y)
                        c.append(y)
            out.append(len(c))
        return sorted(out)

    def short_cycles(self):
        adj, n = self.adj, self.n
        cyc = {3: set(), 4: set(), 5: set()}

        def ext(path):
            k = len(path)
            if k >= 3 and path[0] in adj[path[-1]]:
                cyc[k].add(frozenset(path))
            if k == 5:
                return
            for y in adj[path[-1]]:
                if y > path[0] and y not in path:
                    ext(path + [y])

        for s in range(n):
            ext([s])
        res = {}
        for k in (3, 4, 5):
            sep = [(sorted(c), self.comp_sizes(c)) for c in cyc[k]]
            sep = [s for s in sep if len(s[1]) > 1]
            res[k] = (len(cyc[k]), sep)
        self.sep3 = res[3][1]
        self.sep4 = res[4][1]
        self.n5 = res[5][0]
        self.sep5 = res[5][1]
        self.sep5_one = [s for s in self.sep5 if s[1][0] == 1 and len(s[1]) == 2]
        self.sep5_nontriv = [s for s in self.sep5 if not (s[1][0] == 1 and len(s[1]) == 2)]
        log('[%s] 3-cycles (vertex sets): %d, separating %d; 4-cycles: %d, separating %d'
            % (self.tag, res[3][0], len(self.sep3), res[4][0], len(self.sep4)))
        log('[%s] 5-cycles (vertex sets): %d; separating: %d, of which %d cut off one vertex; others: %s'
            % (self.tag, self.n5, len(self.sep5), len(self.sep5_one), self.sep5_nontriv))
        assert not self.sep3 and not self.sep4
        self.i6c = not self.sep5_nontriv
        log('[%s] => 5-connected; internally 6-connected:' % self.tag, self.i6c)

    def bfs(self, s):
        d = {s: 0}
        q = deque([s])
        while q:
            x = q.popleft()
            for y in self.adj[x]:
                if y not in d:
                    d[y] = d[x] + 1
                    q.append(y)
        return d

    # ------------------------------------------------------------ colourings
    def norm(self, col):
        m = {}
        return tuple(m.setdefault(col[x], len(m)) for x in self.V)

    def components(self, col, pair):
        seen = set()
        comps = []
        for s in self.V:
            if col[s] in pair and s not in seen:
                comp = [s]
                seen.add(s)
                i = 0
                while i < len(comp):
                    x = comp[i]
                    i += 1
                    for y in self.adj[x]:
                        if y != 0 and y not in seen and col[y] in pair:
                            seen.add(y)
                            comp.append(y)
                comps.append(comp)
        return comps

    def switched(self, col, pair, comp):
        c = dict(col)
        for x in comp:
            c[x] = pair[0] + pair[1] - col[x]
        return self.norm(c)

    def klass(self):
        V = self.V
        given = []
        for idx, name, s in self.COL:
            col = {i + 1: LETTERS.index(ch) for i, ch in enumerate(s)}
            assert all(col[a] != col[b] for a, b in self.EK), name
            given.append((name, self.norm(col), s))
        self.given = given
        start = given[0][1]
        cls = {start}
        dq = deque([start])
        nb = {}
        while dq:
            t = dq.popleft()
            col = dict(zip(V, t))
            nb[t] = set()
            for pair in PAIRS:
                for comp in self.components(col, pair):
                    u = self.switched(col, pair, comp)
                    if u != t:
                        nb[t].add(u)
                    if u not in cls:
                        cls.add(u)
                        dq.append(u)
        self.cls, self.nb = cls, nb
        idx = {x: i for i, x in enumerate(V)}
        self.allbad = all(len({t[idx[r]] for r in RIM}) == 4 for t in cls)
        nedges = sum(len(s) for s in nb.values()) // 2
        log('[%s] Kempe class of the first listed colouring: size %d; single-switch edges %d; all bad: %s; '
            'listed colourings in it: %d of %d' % (self.tag, len(cls), nedges, self.allbad,
                                                   sum(1 for g in given if g[1] in cls), len(given)))
        assert len(cls) == 20 and self.allbad and nedges == 25
        # 480 named colourings and their SHA-256 (format of lock87/README.md)
        named = set()
        for t in cls:
            for perm in itertools.permutations(range(4)):
                named.add(''.join(LETTERS[perm[c]] for c in t))
        self.named_sha = hashlib.sha256(''.join(s + '\n' for s in sorted(named)).encode()).hexdigest()
        log('[%s] named colourings: %d; SHA-256 of the sorted list: %s' % (self.tag, len(named), self.named_sha))

    def order(self, second=None):
        """t_0..t_19: t_0 = first listed colouring if it has degree 3 (else a degree-3 neighbour); walk the
        20-cycle through the degree-2 members, starting towards `second` if given, else towards the degree-2
        neighbour with the smaller canonical string."""
        nb = self.nb
        t0 = self.given[0][1]
        if len(nb[t0]) != 3:
            t0 = min(u for u in nb[t0] if len(nb[u]) == 3)
        cands = sorted(u for u in nb[t0] if len(nb[u]) == 2)
        t1 = second if second is not None else cands[0]
        assert t1 in cands
        cyc = [t0, t1]
        while True:
            prev, cur = cyc[-2], cyc[-1]
            if len(nb[cur]) == 2:
                u = [w for w in nb[cur] if w != prev][0]
            else:
                u = [w for w in nb[cur] if w != prev and len(nb[w]) == 2][0]
            if u == t0:
                break
            cyc.append(u)
        assert len(cyc) == 20
        pos = {t: i for i, t in enumerate(cyc)}
        chords = sorted((pos[a], pos[b]) for a in cyc for b in nb[a]
                        if pos[a] < pos[b] and (pos[b] - pos[a]) % 20 not in (1, 19))
        log('[%s] 20-cycle through the degree-2 members; chords:' % self.tag, chords)
        assert chords == [(2 * j, 2 * j + 10) for j in range(5)]
        assert all(len(nb[cyc[k]]) == (3 if k % 2 == 0 else 2) for k in range(20))
        self.t = cyc
        self.pos = pos

    def table_data(self):
        """per member: chains and cycle rank per pair; switch targets; rim-missing chain and its cut."""
        V, E = self.V, self.EK
        rimset = set(RIM)
        self.rows = []
        self.cuts = {}
        for k, t in enumerate(self.t):
            col = dict(zip(V, t))
            row = {}
            tot_c = tot_r = 0
            for pair in PAIRS:
                cs = self.components(col, pair)
                rk = 0
                for c_ in cs:
                    S_ = set(c_)
                    rk += sum(1 for a, b in E if a in S_ and b in S_) - len(c_) + 1
                tot_c += len(cs)
                tot_r += rk
                tgt = None
                small = None
                if len(cs) >= 2:
                    assert len(cs) == 2
                    targets = {self.pos[self.switched(col, pair, c_)] for c_ in cs}
                    assert len(targets) == 1
                    tgt = targets.pop()
                    small = sorted(min(cs, key=lambda c_: (len(c_), sorted(c_))))
                miss = [sorted(c_) for c_ in cs if not set(c_) & rimset]
                for S in miss:
                    cut = sum(1 for a, b in E if (a in S) != (b in S))
                    self.cuts.setdefault(tuple(S), set()).add(k)
                    row.setdefault('miss', []).append((PNAME[pair], S, cut))
                row[pair] = (len(cs), rk, tgt, small)
            row['tot'] = (tot_c, tot_r)
            self.rows.append(row)
            cyc_pairs = [PNAME[p] for p in PAIRS if row[p][1]]
            log('[%s] t_%d chains %d, cycle rank %d, pairs with a cycle %s, rim-missing %s' %
                (self.tag, k, tot_c, tot_r, cyc_pairs,
                 [(nm, S, cut) for nm, S, cut in row.get('miss', [])]))
            assert tot_c - tot_r == 8
            if k % 2:
                assert tot_c == 8 and tot_r == 0 and 'miss' not in row
            else:
                assert tot_c == 9 and tot_r == 1 and len(row['miss']) == 1 and len(cyc_pairs) == 1
        cutlist = sorted((sorted(ks), list(S), self.rows[min(ks)]['miss'][0][2]) for S, ks in self.cuts.items())
        log('[%s] the five rim-missing chains (members, vertex set, cut length):' % self.tag, cutlist)
        assert len(cutlist) == 5 and all(ks[1] - ks[0] == 10 for ks, _, _ in cutlist)
        self.cutlist = cutlist


# ======================================================================== the 81-vertex example
W81 = Witness(WIT81, '81')
W81.rotation()
W81.short_cycles()
assert [s[0] for s in W81.sep5_nontriv] == [[6, 7, 8, 9, 10]] and W81.sep5_nontriv[0][1] == [6, 70]
log('[81] dist(v, z) =', W81.bfs(0)[16])
W81.klass()
W81.order(second=W81.given[1][1])
W81.table_data()
# names: X_j, Y_j listed; X*_j = X_j switched on its rim-missing chain; Y*_j the remaining neighbour of X*_j
mname = {g[1]: g[0] for g in W81.given}
for gname, t, s in W81.given:
    if gname.startswith('X'):
        k = W81.pos[t]
        mname[W81.t[(k + 10) % 20]] = 'X*' + gname[1:]
for t in W81.cls:
    if t not in mname:
        xs = [mname[u] for u in W81.nb[t] if mname.get(u, '').startswith('X*')]
        assert len(xs) == 1
        mname[t] = 'Y*' + xs[0][2:]
W81.names = [mname[t] for t in W81.t]
log('[81] t_0..t_19 =', W81.names)
# cross-check 1: the 20 canonical strings equal those of witness81_structure/certificate.txt
Wc, Pc = {}, {}
for line in open(CERT81):
    p = line.split()
    if p and p[0] == 'W':
        Wc[int(p[1])] = p[2]
    elif p and p[0] == 'P':
        Pc[int(p[1])] = p[2]
cert_states = [''.join(Wc[x][k] if k < 10 else (Pc[x][k - 10] if x in Pc else Wc[x][k - 10]) for x in W81.V)
               for k in range(20)]
ours = [''.join(LETTERS[c] for c in t) for t in W81.t]
log('[81] t_k equal the states t_k of witness81_structure/certificate.txt:', ours == cert_states)
assert ours == cert_states
# cross-check 2: the class equals the Lean list S (up to colour names)
txt = open(LEAN81, encoding='utf-8').read()
i0 = txt.index('def S : List (List Nat) := [')
i1 = txt.index(']]', i0)
body = txt[txt.index('[', i0 + 26) + 1:i1 + 1]
leanS = []
for chunk in body.split(']'):
    nums = [int(x) for x in chunk.replace('[', ' ').replace(',', ' ').split()]
    if nums:
        if len(nums) == W81.n:
            nums = nums[1:]
        assert len(nums) == W81.n - 1
        leanS.append(W81.norm(dict(zip(W81.V, nums))))
log('[81] Lean list S: %d members; equal to the computed class: %s' % (len(leanS), set(leanS) == W81.cls))
assert len(leanS) == 20 and set(leanS) == W81.cls
# rim words
rimwords = []
for name, t, s in W81.given:
    rimwords.append((name, ''.join(s[r - 1] for r in RIM), ''.join(s[p - 1] for p in range(6, 11)),
                     ''.join(s[u - 1] for u in range(11, 16)), s[15]))
for rw in rimwords:
    log('[81] rim/pentagon/u/z words', rw)

# ======================================================================== the 87-vertex example
sha87 = hashlib.sha256(open(WIT87, 'rb').read()).hexdigest()
log('[87] SHA-256 of witness87.txt:', sha87, '; matches the recorded value:', sha87 == WIT87_SHA)
assert sha87 == WIT87_SHA
W87 = Witness(WIT87, '87')
W87.rotation()
W87.short_cycles()
assert W87.i6c
W87.klass()
log('[87] named-colouring SHA-256 equals the value announced in lock87/README.md:', W87.named_sha == NAMED87_SHA)
W87.order()
W87.table_data()
log('[87] first listed colouring (seed) is t_%d' % W87.pos[W87.given[0][1]])
cuts87 = sorted(c for _, _, c in W87.cutlist)
log('[87] cut lengths:', cuts87)
assert cuts87 == [8, 8, 8, 8, 14]
log('[87] dist(v, z) =', W87.bfs(0)[16])

# ======================================================================== Kempe--Kittell certificates
def kk_replay(W, path):
    removal, target = None, None
    for line in open(path):
        p = line.split()
        if p and p[0] == 'REMOVAL':
            removal = [int(x) for x in p[1:]]
        elif p and p[0] == 'TARGET':
            target = p[1]
    n, adj = W.n, W.adj
    assert sorted(removal) == list(range(n)) and len(target) == n - 1
    label = {x: i for i, x in enumerate(removal)}
    present = set(range(n))
    order = []
    all_min = True
    while present:
        d = {x: len(adj[x] & present) for x in present}
        x = min((x for x in present if d[x] <= 5), key=lambda y: label[y])
        if d[x] != min(d.values()):
            all_min = False
        order.append(x)
        present.remove(x)
    assert order == removal and order[0] == 0
    colour = {}
    impasse = False
    for x in reversed(order[1:]):
        used = {colour[y] for y in adj[x] if y in colour}
        free = [c for c in range(4) if c not in used]
        if not free:
            impasse = True
            break
        colour[x] = free[0]
    reached = ''.join('RGBY'[colour[x]] for x in range(1, n))
    in_class = W.norm({x: colour[x] for x in W.V}) in W.cls
    nv = len({colour[r] for r in RIM})
    log('[%s] Kempe-Kittell min-degree certificate: lowest-label order reproduced, v first: True | every pick of '
        'minimum degree: %s | impasse before v: %s | equals TARGET: %s | in the class: %s | colours on N(v): %d'
        % (W.tag, all_min, impasse, reached == target, in_class, nv))
    assert all_min and not impasse and reached == target and in_class and nv == 4
    return removal, target


KK87 = os.path.join(REPL, 'avenues', 'kempe_kittell', 'certificate87_mindeg.txt')
kk81 = kk_replay(W81, KK)
kk87 = kk_replay(W87, KK87)

# cross-check: the class of G_87 equals the Lean list S of lean/Witness87.lean (up to colour names)
LEAN87 = os.path.join(ROOT, 'lean', 'Witness87.lean')


def lean_list(path, W):
    txt = open(path, encoding='utf-8').read()
    i0 = txt.index('def S : List (List Nat) := [')
    i1 = txt.index(']]', i0)
    body = txt[txt.index('[', i0 + 26) + 1:i1 + 1]
    out = []
    for chunk in body.split(']'):
        nums = [int(x) for x in chunk.replace('[', ' ').replace(',', ' ').split()]
        if nums:
            if len(nums) == W.n:
                nums = nums[1:]
            assert len(nums) == W.n - 1
            out.append(W.norm(dict(zip(W.V, nums))))
    return out


leanS87 = lean_list(LEAN87, W87)
log('[87] Lean list S of Witness87.lean: %d members; equal to the computed class: %s'
    % (len(leanS87), set(leanS87) == W87.cls))
assert len(leanS87) == 20 and set(leanS87) == W87.cls

# ======================================================================== LaTeX
T = []
T.append('% GENERATED by replication/paper/tools/p3_tables.py from')
T.append('% notes/quick_dec15/r3_witness_m64.txt (= anc/witness81.txt) and paper/tools/witness87.txt (paper-repository layout)')
T.append('% -- do not edit by hand.')


def role(x):
    if x == 0:
        return 'v'
    if 1 <= x <= 5:
        return 'r_{%d}' % (x - 1)
    return None


def rotation_table(W, roles):
    T.append('{\\small')
    T.append('\\begin{longtable}{>{\\raggedleft}p{2.4em}@{\\ \\ }c@{\\quad}p{0.78\\textwidth}}')
    T.append('\\toprule $x$ & $\\deg$ & neighbours in cyclic order\\\\ \\midrule \\endhead')
    for x in range(W.n):
        c = W.rot[x]
        k = c.index(min(c))
        c = c[k:] + c[:k]
        lab = str(x) + (' ($%s$)' % roles[x] if x in roles else '')
        T.append('%s & %d & %s\\\\' % (lab, W.deg[x], ', '.join(str(y) for y in c)))
    T.append('\\bottomrule')
    T.append('\\end{longtable}}')
    T.append('')


def colourings_table(W, names=None):
    T.append('{\\footnotesize')
    T.append('\\begin{longtable}{l%s@{\\quad}l}' % ('l' if names else ''))
    T.append('\\toprule $k$ & %scolours of vertices $1,2,\\dots,%d$ in $t_k$\\\\ \\midrule \\endhead'
             % ('name & ' if names else '', W.n - 1))
    for k, t in enumerate(W.t):
        s = ''.join(LETTERS[c] for c in t)
        blocks = ' '.join(s[i:i + 10] for i in range(0, len(s), 10))
        nm = ''
        if names:
            a = names[k]
            nm = '$%s_{%s}%s$ & ' % (a[0], a[-1], '^*' if '*' in a else '')
        T.append('%d & %s\\texttt{%s}\\\\' % (k, nm, blocks))
    T.append('\\bottomrule')
    T.append('\\end{longtable}}')
    T.append('')


def switch_table(W):
    T.append('\\begin{center}\\small')
    T.append('\\begin{tabular}{r@{\\quad}cccccc@{\\quad}cc}')
    T.append('\\toprule $k$ & %s & chains & rim-missing chain (cut)\\\\ \\midrule'
             % ' & '.join('$%s$' % PNAME[p] for p in PAIRS))
    for k, row in enumerate(W.rows):
        cells = []
        for p in PAIRS:
            nc, rk, tgt, small = row[p]
            cell = '--' if nc == 1 else '$t_{%d}$\\,{\\scriptsize(%d)}' % (tgt, len(small))
            if rk:
                cell += '$^{\\circ}$'
            cells.append(cell)
        miss = row.get('miss')
        ms = '--' if not miss else '$%s$: $\\{%s\\}$ (%d)' % (miss[0][0], ','.join(map(str, miss[0][1])), miss[0][2])
        T.append('%d & %s & %d & %s\\\\' % (k, ' & '.join(cells), row['tot'][0], ms))
    T.append('\\bottomrule')
    T.append('\\end{tabular}')
    T.append('\\end{center}')
    T.append('')


def component_list(W):
    T.append('{\\footnotesize')
    T.append('\\begin{longtable}{r@{\\quad}c@{\\quad}c@{\\quad}p{0.72\\textwidth}}')
    T.append('\\toprule $k$ & pair & target & smaller component (vertex list)\\\\ \\midrule \\endhead')
    for k, row in enumerate(W.rows):
        for p in PAIRS:
            nc, rk, tgt, small = row[p]
            if nc == 2:
                T.append('%d & $%s$ & $t_{%d}$ & %s\\\\' % (k, PNAME[p], tgt, ', '.join(map(str, small))))
    T.append('\\bottomrule')
    T.append('\\end{longtable}}')
    T.append('')


roles81 = {0: 'v', 16: 'z'}
for k in range(5):
    roles81[1 + k] = 'r_{%d}' % k
    roles81[6 + k] = 'p_{%d}' % k
    roles81[11 + k] = 'u_{%d}' % k

T.append('\\subsection{The 81-vertex example (Theorem~\\ref{thm:B})}\\label{app:81}')
T.append('\\paragraph{Adjacency lists.} Vertex $x$, its degree, and its neighbours in the cyclic order of the')
T.append('embedding (one consistent orientation; reverse every list for the mirror image). Vertex~$0$ is~$v$;')
T.append('$1$--$5$ are $r_0,\\dots,r_4$; $6$--$10$ are $p_0,\\dots,p_4$; $11$--$15$ are $u_0,\\dots,u_4$; $16$ is~$z$.')
rotation_table(W81, roles81)
T.append('\\paragraph{The twenty colourings.} The class $\\mathcal S_{81}$, members $t_0,\\dots,t_{19}$ in the order')
T.append('of the $20$-cycle of the switch graph (\\S\\ref{sec:81}); colour names normalised by first occurrence along')
T.append('$1,2,\\dots$ (so $r_0r_1=ab$); character $i$ (in blocks of ten) is the colour of vertex~$i$. The second column')
T.append('gives the names used in the data file and in \\S\\ref{sec:81}. These are the $20$ members of the list')
T.append('\\lean{S} of \\file{lean/Witness81.lean} (checked by the generating script), as a set: Lean lists them in another order.')
colourings_table(W81, W81.names)
T.append('\\paragraph{The switch table.} For each member $t_k$ and each pair of colours: ``--\'\' if the pair')
T.append('subgraph is connected (switching it renames colours); otherwise it has exactly two components, and the entry')
T.append('is the member reached by switching either of them, with the size of the smaller one in parentheses. A')
T.append('circle marks the one pair subgraph that contains a cycle. The last columns give the total number of chains')
T.append('and the chain that misses the ring, with its cut length $|\\delta_K(S)|$.')
switch_table(W81)
T.append('\\paragraph{The smaller components.} For each of the $50$ disconnected (member, pair) entries, the smaller')
T.append('of its two components; the other component is the rest of the pair subgraph.')
component_list(W81)



def kk_table(W, cert, fname):
    removal, target = cert
    T.append('\\paragraph{The Kempe--Kittell certificate.} Removal order (vertex $0=v$ first; give the $i$-th vertex of the')
    T.append('list the label~$i$): each listed vertex is the lowest-labelled vertex of degree at most~$5$ in the graph that')
    T.append('remains, and also has minimum degree there. Re-inserting the vertices in the reverse order, each taking the first')
    T.append('colour in the order $R,G,B,Y$ absent from its present neighbours, never meets four colours before~$v$ and gives')
    T.append('the target colouring of $G_{%d}-v$ below (character $i$ = colour of vertex~$i$), which lies in~$\\mathcal S_{%d}$' % (W.n, W.n))
    T.append('(file \\file{%s}; replayed by \\file{p3_tables.py}).' % fname)
    T.append('{\\footnotesize')
    T.append('\\begin{center}')
    T.append('\\begin{tabular}{l@{\\quad}p{0.8\\textwidth}}')
    T.append('\\toprule order & %s\\\\' % ', '.join(str(x) for x in removal))
    T.append('target & \\texttt{%s}\\\\' % ' '.join(target[i:i + 10] for i in range(0, len(target), 10)))
    T.append('\\bottomrule')
    T.append('\\end{tabular}')
    T.append('\\end{center}}')
    T.append('')


kk_table(W81, kk81, 'anc/certificate81_mindeg.txt')

roles87 = {0: 'v'}
for k in range(5):
    roles87[1 + k] = 'r_{%d}' % k
T.append('\\subsection{The 87-vertex example (Theorem~\\ref{thm:A})}\\label{app:87}')
T.append('\\paragraph{Adjacency lists.} As above; vertex~$0$ is~$v$ and $1$--$5$ are $r_0,\\dots,r_4$ in cyclic order.')
T.append('The data file (SHA-256 \\texttt{%s\\allowbreak %s}) lists only the edges and one colouring;' % (sha87[:32], sha87[32:]))
T.append('the cyclic orders are computed from the links. The twenty colourings below are the list \\lean{S}')
T.append('of \\file{lean/Witness87.lean} (checked by the generating script), as a set: Lean lists them in another order.')
rotation_table(W87, roles87)
T.append('\\paragraph{The twenty colourings.} The class $\\mathcal S_{87}$ of the colouring in the data file, which is')
T.append('$t_{%d}$; members in the order of the $20$-cycle of the switch graph (direction fixed by the generating script),' % W87.pos[W87.given[0][1]])
T.append('colour names normalised as above.')
colourings_table(W87)
T.append('\\paragraph{The switch table.} As for the $81$-vertex example.')
switch_table(W87)

kk_table(W87, kk87, 'anc/certificate87_mindeg.txt')

# The verifier: not printed.  The appendix gives a specification of what anc_p3/pi_verify.py checks, from which a
# reader can re-implement it, together with the file name, its SHA-256 (computed here; must equal the entry in
# anc_p3/SHA256SUMS) and where the file is.
ver_bytes = open(VER, 'rb').read()
ver_sha = hashlib.sha256(ver_bytes).hexdigest()
sums = {}
for ln in open(VER_SUMS):
    q = ln.split()
    if len(q) == 2:
        sums[q[1].lstrip('*')] = q[0]
assert sums.get('pi_verify.py') == ver_sha, 'pi_verify.py does not match SHA256SUMS'
ver_lines = ver_bytes.decode('ascii').splitlines()
log('verifier: anc_p3/pi_verify.py, %d lines, SHA-256 %s (= SHA256SUMS); specification printed, not the listing' % (len(ver_lines), ver_sha))
T.append('\\subsection{A verifier}\\label{app:verifier}')
T.append('The program \\file{pi_verify.py} (standard library, Python~$\\ge3.8$; %d lines) is one of the ancillary' % len(ver_lines))
T.append('files, folder \\file{anc/} of the repository~\\cite{Repo} at \\repocommit; its SHA-256, as in \\file{anc/SHA256SUMS}, is')
T.append('\\texttt{%s}. It is not printed here; it does the following, which is enough to' % '\\allowbreak '.join(ver_sha[i:i + 8] for i in range(0, 64, 8)))
T.append('implement the same checks independently.')
T.append('\\begin{enumerate}')
T.append('\\item \\emph{Input.} A witness file of records, one per line: one line \\texttt{V $n$}; one line \\texttt{E $x$ $y$}')
T.append('per edge; one or more lines \\texttt{C $t$ $\\mathit{name}$ $s$}, each a colouring of $G-v$, where character $i$ of')
T.append('$s$ is the colour of vertex~$i$ ($i=1,\\dots,n-1$) and the field $t$ is not used. Blank lines and lines beginning')
T.append('with \\texttt{\\#} are ignored. The deleted vertex is $v=0$.')
T.append('\\item \\emph{Well-formed input} (otherwise exit code~$2$): exactly one \\texttt{V} line, with $n\\ge4$; no other')
T.append('record types; no loop and no repeated edge; every vertex in $\\{0,\\dots,n-1\\}$ and every such vertex on an edge;')
T.append('at least one colouring; every colouring a string of length $n-1$ over \\texttt{a}, \\texttt{b}, \\texttt{c},')
T.append('\\texttt{d}, so that no stray character can act as a fifth colour.')
T.append('\\item $|E|=3n-6$.')
T.append('\\item The ends of every edge have exactly two common neighbours, and for every vertex $x$ the link $G[N(x)]$ has')
T.append('at least three vertices, each with exactly two neighbours in it, and is connected (one cycle): a closed surface.')
T.append('\\item $G$ is connected, and $n-|E|+F=2$, where $F$ is the number of triangles: the sphere')
T.append('(\\S\\ref{sec:lean}).')
T.append('\\item $\\deg v=5$; the ring is $N(v)$.')
T.append('\\item Every listed colouring is proper on $G-v$; if one is not, exit code~$1$ before the class is computed.')
T.append('\\item \\emph{The class.} Colourings of $G-v$ are taken up to colour names (normalised by first occurrence along')
T.append('$1,\\dots,n-1$). From the first listed colouring, breadth-first search over single Kempe changes: for each of the six')
T.append('pairs of colours and each connected component of the subgraph of $G-v$ induced by those two colours, exchange the')
T.append('two colours on that component and normalise. The class is the set of colourings reached when the search stops')
T.append('with nothing new; if it reaches the size limit (default $200{,}000$, option \\texttt{-{}-limit}) first, print')
T.append('\\texttt{INCONCLUSIVE} and exit with code~$3$.')
T.append('\\item Every member of the class is proper and bad (four colours on $N(v)$); every listed colouring lies in the')
T.append('class; with \\texttt{-{}-expect $N$}, the class has exactly $N$ members.')
T.append('\\item \\texttt{-{}-conn}: for every vertex set $S$ with $1\\le|S|\\le4$, $G-S$ is connected.')
T.append('\\item \\texttt{-{}-i6c}: the local tests of Lemma~\\ref{lem:tests}: $n\\ge7$, every edge in exactly two')
T.append('triangles, no induced $4$-cycle, and for every induced $5$-cycle some vertex off it adjacent to all five.')
T.append('\\item \\texttt{-{}-switchgraph}: the graph on the class joining two members that differ by one Kempe change')
T.append('which is not a renaming must be connected (its size, edges and, if one is found, a Hamiltonian cycle through the')
T.append('first listed colouring and the chords are printed for information).')
T.append('\\item \\texttt{-{}-full4col} \\emph{file}: the file has one line \\texttt{F $s$} (and optionally \\texttt{V $n$} with')
T.append('the same $n$), $s$ a string of length $n$ over \\texttt{a}--\\texttt{d}, and $s$ is a proper colouring of all of~$G$')
T.append('(a positive control: $G$ is $4$-colourable); a malformed file gives exit code~$2$.')
T.append('\\item \\emph{Output.} Every failed check prints \\texttt{FAIL:} and the reason on the error stream; at the end the')
T.append('exit code is $1$ if any check failed. Only if every check passes does it print the final line')
T.append('\\texttt{ALL CHECKS PASSED} and exit with code~$0$.')
T.append('\\end{enumerate}')
T.append('The controls of')
T.append('\\file{anc/pi_verify_controls.py} run it on nine corrupted copies of the data (a colour digit \\texttt{4} or')
T.append('\\texttt{0} in place of a letter, code~$2$; one vertex recoloured so that the colouring is improper, $1$; one')
T.append('edge removed, $1$; one edge repeated, $2$; a colouring one character short, $2$; a class limit of~$5$, $3$; a')
T.append('wrong expected class size, $1$; an improper full colouring, $1$) and on the unchanged data ($0$).')
T.append('The adjacency lists and colourings printed in Appendices~\\ref{app:81} and~\\ref{app:87} suffice to re-implement')
T.append('these checks independently of the ancillary files, as an independent review did.')
open(OUT_TEX, 'w', newline='\n').write('\n'.join(T) + '\n')
open(OUT_LOG, 'w', newline='\n').write('\n'.join(log_lines) + '\n')
log('wrote', OUT_TEX)
