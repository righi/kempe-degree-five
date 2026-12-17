"""um_monodromy.py: monodromy of Ueno's boundary covering H_B(C) -> Gamma, compared with his models D_l (Thm 4.7).

Own code (stdlib + sympy).  Usage:
  python -I um_monodromy.py WITNESS.txt                 (e.g. ../../anc/witness67.txt)
  python -I um_monodromy.py --family K [BASE81]         (H_K of Paper III, built by the referee rebuild
                                                         kempe-degree-five/anc/fam_family.py, our own code)
"""
import sys, os
from collections import deque, Counter
from math import gcd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from um_core import Cover, load_witness, wtype, letters, relabel
from sympy.combinatorics import Permutation, PermutationGroup
from sympy.combinatorics.named_groups import SymmetricGroup

PUB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "anc")


def family_graph(k, base):
    sys.path.insert(0, PUB)
    sys.dont_write_bytecode = True
    import fam_family as ff
    badj, bcol = ff.load(base)
    adj, col = ff.build(badj, bcol, k)
    ints = sorted(x for x in adj if isinstance(x, int)); others = sorted((x for x in adj if not isinstance(x, int)), key=repr)
    order = [x for x in ints] + others
    assert order[:6] == [0, 1, 2, 3, 4, 5]
    idx = {x: i for i, x in enumerate(order)}
    A = [set() for _ in order]
    for x in adj:
        for y in adj[x]: A[idx[x]].add(idx[y])
    start = tuple([-1] + [col[x] for x in order[1:]])
    return A, start


if sys.argv[1] == "--family":
    K = int(sys.argv[2]); base = sys.argv[3] if len(sys.argv) > 3 else os.path.join(PUB, "witness81.txt")
    adj, start = family_graph(K, base); name = f"H_{K} (family, N = {len(adj)})"
else:
    adj, start = load_witness(sys.argv[1]); name = sys.argv[1]
cv = Cover(adj, start); C = cv.C; word = cv.word
print("graph", name, " N =", cv.N, " disk interior n =", cv.N - 6)
print("[computed] |C| labelled =", len(C), " mod S4 =", len(C) // 24, " persistent (all full):", cv.full)
if not cv.full: sys.exit("not persistent: H_B(C) -> Gamma is not defined as in Thm 3.2")

# Gamma (boundary words) and lifting
Gam = {}
for c in C:
    w = word(c); nb = sorted({word(c2) for c2, _, _ in cv.HB[c]})
    assert len(nb) == len(cv.HB[c]) == 8
    assert Gam.setdefault(w, nb) == nb
X = sorted(Gam); assert len(X) == 120
fib = {}
for c in C: fib.setdefault(word(c), []).append(c)
deg = len(C) // 120
assert all(len(v) == deg for v in fib.values())
LIFT = {(c, word(c2)): c2 for c in C for c2, _, _ in cv.HB[c]}
w0 = next(w for w in X if wtype(w) == 0)
Q = fib[w0]; Qi = {q: k for k, q in enumerate(Q)}
print(f"[computed] H_B(C): {len(C)} vertices, {sum(len(v) for v in cv.HB.values()) // 2} edges, covering of Gamma (120 vertices, 480 edges) of degree {deg}; base word w0 = {w0}")

def oplabel(w, w2):
    i, r, a, b, d = letters(w); nm = {r: "r", a: "a", b: "b", d: "d"}
    pos = [j for j in range(5) if w[j] != w2[j]]
    pr = "".join(sorted({nm[w[pos[0]]], nm[w2[pos[0]]]}, key="rabd".index))
    return pr + str(tuple((j - i) % 5 for j in pos))

def transport(walk):
    """permutation of fibre indices along a closed walk at w0 (list of words, walk[0] = walk[-1] = w0)"""
    out = []
    for q in Q:
        c = q
        for w2 in walk[1:]: c = LIFT[(c, w2)]
        out.append(Qi[c])
    return out

# components of H_B(C)
seen = set(); comps = []
for c in C:
    if c in seen: continue
    st = [c]; seen.add(c); n_ = 1
    while st:
        u = st.pop()
        for u2, _, _ in cv.HB[u]:
            if u2 not in seen: seen.add(u2); st.append(u2); n_ += 1
    comps.append(n_)
print("[computed] components of H_B(C):", comps)

# monodromy group from fundamental cycles of a BFS tree of Gamma
par = {w0: None}; dq = deque([w0])
while dq:
    w = dq.popleft()
    for u in Gam[w]:
        if u not in par: par[u] = w; dq.append(u)
def path_to(w):
    p = []
    while w is not None: p.append(w); w = par[w]
    return p[::-1]
def fundamental_gens(edge_ok, root_paths=path_to):
    gens = set()
    for w in X:
        for u in Gam[w]:
            if not edge_ok(w, u) or par.get(u) == w or par.get(w) == u: continue
            gens.add(tuple(transport(root_paths(w) + root_paths(u)[::-1])))
    return gens
gens = fundamental_gens(lambda w, u: True)
idp = tuple(range(deg))
# canonical form of the monodromy action (fundamental-cycle images in a fixed edge order, minimised over fibre relabelings):
# two connected covers of Gamma are isomorphic over Gamma iff these agree
import itertools as _it, hashlib as _hl
fund = []
for w in X:
    for u in Gam[w]:
        if par.get(u) == w or par.get(w) == u: continue
        fund.append(tuple(transport(path_to(w) + path_to(u)[::-1])))
if deg <= 6:
    best = None
    for s_ in _it.permutations(range(deg)):
        inv = [0] * deg
        for k_, v_ in enumerate(s_): inv[v_] = k_
        img = tuple(tuple(s_[g_[inv[j]]] for j in range(deg)) for g_ in fund)
        if best is None or img < best: best = img
    print("[computed] isomorphism invariant of H_B(C) over Gamma (sha256 of canonical monodromy):", _hl.sha256(repr(best).encode()).hexdigest()[:16])
G = PermutationGroup([Permutation(list(g)) for g in gens if g != idp] or [Permutation(list(idp))])
order = G.order()
print(f"[computed] monodromy group G on the fibre over w0 (degree {deg}): {len([g for g in gens if g != idp])} non-trivial "
      f"fundamental-cycle generators (of {480 - 119}), order |G| = {order}")
els = list(G.elements) if order <= 5000 else []
if els:
    eo = Counter(e.order() for e in els)
    ct = Counter(tuple(sorted((len(cy) for cy in e.full_cyclic_form), reverse=True)) for e in els)
    print("   element orders:", dict(sorted(eo.items())), " cycle types:", dict(ct))
    if order == 8:
        inv = eo.get(2, 0)
        ident = {5: "D_4 (dihedral of order 8)", 1: ("Z_8" if eo.get(8) else "Q_8"), 3: "Z_4 x Z_2", 7: "Z_2^3"}[inv]
        print("   identification: order 8 with", inv, "involutions =>", ident)
print("   abelian:", G.is_abelian, " cyclic:", G.is_cyclic, " transitive:", G.is_transitive(), " regular (transitive and |G| = degree):",
      G.is_transitive() and order == deg)
Hst = G.stabilizer(0)
print(f"   point stabiliser G_0: order {Hst.order()}, generators {[p.cyclic_form for p in Hst.generators]}; "
      f"normal in G: {Hst.is_normal(G)}; core (kernel of the action) = trivial, since the action on the fibre is faithful")
print("   minimal block systems (sympy):", G.minimal_blocks())
for bs in G.minimal_blocks():
    reps = sorted(set(bs)); ri = {b: k for k, b in enumerate(reps)}
    bg = PermutationGroup([Permutation([ri[bs[g(b)]] for b in reps]) for g in G.generators])
    kern = G.order() // bg.order()
    print(f"   block system with {len(reps)} blocks of size {deg // len(reps)}: action on blocks has order {bg.order()}"
          f" (abelian {bg.is_abelian}), kernel order {kern}")
Z = G.center()
print("   centre: order", Z.order(), [p.cyclic_form for p in Z.generators], "; derived subgroup order", G.derived_subgroup().order())
D = SymmetricGroup(deg).centralizer(G)
Jq = [sum(len(cv.comps(q, x, y)) for (x, y) in __import__("um_core").PAIRS) % 2 for q in Q]
print("   Tutte parity J mod 2 on the fibre points 0..:", Jq, " (Thm 3.6: the fibre of H_B(C) -> Gamma-hat is a parity class)")
print("   deck group of H_B(C) -> Gamma = centraliser of G in Sym(fibre): order", D.order(), [p.cyclic_form for p in D.generators])
if D.order() > 1:
    orbs = sorted({tuple(sorted(o)) for o in D.orbits()}); oi = {x: k for k, o in enumerate(orbs) for x in o}
    m = len(orbs)
    qf = [tuple(oi[g_[o[0]]] for o in orbs) for g_ in fund]
    if m <= 6:
        best = None
        for s_ in _it.permutations(range(m)):
            inv = [0] * m
            for k_, v_ in enumerate(s_): inv[v_] = k_
            img = tuple(tuple(s_[g_[inv[j]]] for j in range(m)) for g_ in qf)
            if best is None or img < best: best = img
        QG = PermutationGroup([Permutation(list(g_)) for g_ in set(qf)])
        print(f"   quotient H_B(C)/deck: {m}-sheeted cover of Gamma, monodromy order {QG.order()}, isomorphism invariant",
              _hl.sha256(repr(best).encode()).hexdigest()[:16])
    for h in [e for e in D.elements if not e.is_Identity]:
        orb2 = sorted({tuple(sorted(o)) for o in PermutationGroup([h]).orbits()})
        oi2 = {x: k for k, o in enumerate(orb2) for x in o}
        QG2 = PermutationGroup([Permutation([oi2[g_[o[0]]] for o in orb2]) for g_ in set(fund)])
        print(f"   quotient by deck element {h.cyclic_form[:2]}...: {len(orb2)}-sheeted, monodromy order {QG2.order()}")

# Ueno's return M = pi^-1 F^5 on Q
def Fmove(c):
    i, r, a, b, d = letters(word(c)); bv = cv.Bv[(i + 2) % 5]
    for S in cv.comps(c, r, d):
        if bv in S: return cv.swap(c, S, r, d)
_, r, a, b, d = letters(w0)
pi = {r: d, d: a, a: b, b: r}; piinv = [0] * 4
for k_, v_ in pi.items(): piinv[v_] = k_
Mp = []
for q in Q:
    c = q
    for _ in range(5): c = Fmove(c)
    Mp.append(Qi[relabel(c, piinv)])
Mperm = Permutation(Mp)
print("[computed] M = pi^-1 F^5 on Q:", Mperm.cyclic_form, " order", Mperm.order(), " M in G:", G.contains(Mperm),
      " <M> normal in G:", PermutationGroup([Mperm]).is_normal(G) if G.contains(Mperm) else "-")

# rotation loop L_w0: five phi-edges then a type-preserving path from pi w0 back to w0 (monodromy of this loop)
def phi(w):
    i, r_, a_, b_, d_ = letters(w); l = list(w); l[(i + 2) % 5] = d_; return tuple(l)
rot = [w0]
for _ in range(5): rot.append(phi(rot[-1]))
pw0 = rot[-1]
tp = {pw0: None}; dq = deque([pw0])
while dq:
    w = dq.popleft()
    for u in Gam[w]:
        if wtype(u) == wtype(w) and u not in tp: tp[u] = w; dq.append(u)
if w0 in tp:
    back = []; w = w0
    while w is not None: back.append(w); w = tp[w]
    loopL = rot + back[::-1][1:]
    Lp = Permutation(transport(loopL))
    print("[computed] monodromy of a rotation loop L_w0 (5 phi-edges + type-preserving return, length", len(loopL) - 1, "):",
          Lp.cyclic_form, " order", Lp.order())
else:
    print("[computed] pi w0 not reachable from w0 by type-preserving edges")

# type-preserving subgraph Gamma_0: in every D_l its loops have trivial monodromy
tpar = {w0: None}; dq = deque([w0])
while dq:
    w = dq.popleft()
    for u in Gam[w]:
        if wtype(u) == wtype(w) and u not in tpar: tpar[u] = w; dq.append(u)
def tpath(w):
    p = []
    while w is not None: p.append(w); w = tpar[w]
    return p[::-1]
g0 = set()
for w in tpar:
    for u in Gam[w]:
        if u in tpar and wtype(u) == wtype(w) and tpar.get(u) != w and tpar.get(w) != u:
            g0.add(tuple(transport(tpath(w) + tpath(u)[::-1])))
G0 = PermutationGroup([Permutation(list(g)) for g in g0 if g != idp] or [Permutation(list(idp))])
print(f"[computed] Gamma_0 (type-preserving edges): component of w0 has {len(tpar)} words; monodromy of its loops: order {G0.order()}",
      [p.cyclic_form for p in G0.generators][:4])

# z-lift of Thm 4.7: type-preserving 0, type i -> i+2 : +1.  Pairs (z mod 20, monodromy) realised by closed walks at w0
def dz(w, u):
    t, t2 = wtype(w), wtype(u)
    return 0 if t == t2 else (1 if t2 == (t + 2) % 5 else -1)
MOD = 20
start = (w0, 0, tuple(Q)); seenS = {start}; dq = deque([start]); prev = {start: None}
if 120 * MOD * order > 3 * 10 ** 6: dq = deque(); print("   (z-walk census skipped: group too large)")
while dq:
    s = dq.popleft(); w, z, tup = s
    for u in Gam[w]:
        s2 = (u, (z + dz(w, u)) % MOD, tuple(LIFT[(c, u)] for c in tup))
        if s2 not in seenS: seenS.add(s2); prev[s2] = s; dq.append(s2)
pairs = {}
for (w, z, tup) in seenS:
    if w == w0: pairs.setdefault(z, set()).add(tuple(Qi[c] for c in tup))
skipped = 120 * MOD * order > 3 * 10 ** 6
zs = sorted(pairs) if not skipped else []
gz = 0
for z in zs: gz = gcd(gz, z)
gz = gcd(gz, MOD)
if not skipped: print(f"[computed] closed walks at w0: z-values mod {MOD} realised = multiples of {gz}; #monodromy elements per z-value:",
      {z: len(pairs[z]) for z in zs[:12]}, "..." if len(zs) > 12 else "")
if zs: print("   => monodromy factors through z (as in every D_l):", all(len(v) == 1 for v in pairs.values()))
elz = {}
for z, S in pairs.items():
    for g in S: elz.setdefault(g, set()).add(z % 10)
if zs: print("   z mod 10 determined by the monodromy element:", all(len(v) == 1 for v in elz.values()))

# Ueno's prescribed squares (4.4), p.21 (rebuilt as in k_homology.py): do they lift closed from every sheet?
OPN = {"U": ("ra", (0, 1, 2)), "V": ("ab", (1, 3)), "W": ("ad", (1, 4)), "Z": ("bd", (3, 4)),
       "R": ("rb", (0,)), "P": ("rb", (2, 3)), "F": ("rd", (2,)), "Q": ("rd", (0, 4))}
def doop(w, nm):
    i, r_, a_, b_, d_ = letters(w); L = {"r": r_, "a": a_, "b": b_, "d": d_}; pr, sup = OPN[nm]
    x, y = L[pr[0]], L[pr[1]]; l = list(w)
    for o in sup: l[(i + o) % 5] = x + y - w[(i + o) % 5]
    return tuple(l)
SQ = set(); sqok = True; nsq = 0
for w in X:
    for n1, n2 in [("R", "P"), ("F", "Q"), ("U", "Z"), ("R", "W"), ("P", "W"), ("F", "V"), ("Q", "V")]:
        w1 = doop(w, n1); w2 = doop(w, n2)
        # the square w -> w1 -> (w1 then the same absolute exchange as n2 at w) -> w2 -> w
        i, r_, a_, b_, d_ = letters(w); L = {"r": r_, "a": a_, "b": b_, "d": d_}
        pr, sup = OPN[n2]; x, y = L[pr[0]], L[pr[1]]; l = list(w1)
        for o in sup: l[(i + o) % 5] = x + y - w1[(i + o) % 5]
        w12 = tuple(l)
        cyc = [w, w1, w12, w2, w]
        if len(set(cyc[:4])) != 4 or not all(cyc[k + 1] in Gam[cyc[k]] for k in range(4)): continue
        SQ.add(frozenset(frozenset((cyc[k], cyc[k + 1])) for k in range(4)))
        for c in fib[w]:
            u = c
            for w_ in cyc[1:]: u = LIFT[(u, w_)]
            if u != c: sqok = False
print(f"[computed] Ueno squares (4.4): {len(SQ)} distinct; every square lifts closed from every member of C: {sqok}"
      "  (so G is a quotient of pi_1(K), as Thm 4.5's proof says for actual colouring spaces)")

# shortest closed walk at w0 whose monodromy is non-trivial but has a fixed sheet (impossible in any regular cover)
if 120 * order <= 10 ** 6:
    st0 = tuple(Q); pv = {(w0, st0): None}; dq = deque([(w0, st0)]); first = {}
    while dq:
        s = dq.popleft(); w, tup = s
        for u in Gam[w]:
            s2 = (u, tuple(LIFT[(c, u)] for c in tup))
            if s2 in pv: continue
            pv[s2] = s; dq.append(s2)
            if u == w0: first[tuple(Qi[c] for c in s2[1])] = s2
    def walk_of(s):
        walk = []
        while s is not None: walk.append(s[0]); s = pv[s]
        return walk[::-1]
    shortest = {g: len(walk_of(s)) - 1 for g, s in first.items()}
    print("[computed] length of the shortest closed walk at w0 realising each monodromy element:",
          {str(Permutation(list(g)).cyclic_form): L for g, L in sorted(shortest.items(), key=lambda t: t[1])})
    fx = [g for g in first if g != idp and any(g[k] == k for k in range(deg))]
    if fx:
        g = min(fx, key=lambda g: shortest[g]); walk = walk_of(first[g]); p = transport(walk)
        print(f"[computed] shortest closed walk at w0 with non-trivial monodromy fixing a sheet: length {len(walk) - 1}, "
              f"permutation {Permutation(p).cyclic_form}, net z = {sum(dz(walk[j], walk[j + 1]) for j in range(len(walk) - 1))}")
        print("   edges (colour pair, offsets from the apex of the current word):", " ".join(oplabel(walk[j], walk[j + 1]) for j in range(len(walk) - 1)))
        print("   words:", " ".join("".join("abcd"[x] for x in w) for w in walk))
        wk = frozenset(frozenset((walk[j], walk[j + 1])) for j in range(len(walk) - 1))
        print("   this walk is one of Ueno's squares (4.4):", wk in SQ)
    print(f"[computed] Galois closure (regular cover with deck group G): {120 * order} vertices expected, {len(pv)} reached")

print("[computed] comparison with Ueno's D_l (Thm 4.7): D_l has degree l (even, >= 4), monodromy Z_l acting regularly,"
      " factors through z mod 5l, trivial on Gamma_0.")
print(f"   ours: degree {deg}, |G| = {order}, abelian {G.is_abelian}, regular {G.is_transitive() and order == deg}, trivial on Gamma_0: {G0.order() == 1}")
