# Structure of the 81-vertex witness (quick_dec15/r3_witness_m64.txt)

15 Dec 2026, Claude (Opus 5.5 subagent). No commit or push. All scripts are `python -I <script>` from this folder.
They read only `../quick_dec15/r3_witness_m64.txt` and files made here. They do not overlap `witness81_counts/` (all colourings)
or `lean_witness81/`.

| file | content |
|---|---|
| `w81.py` | loader, planar rotation, Kempe closure (shared helpers) |
| `anatomy.py` → `anatomy.out` | Part 1: automorphisms, degrees, BFS layers, R–P geometry, diamonds, separating 5-/6-cycles |
| `classes.py` → `classes.out`, `states.json`, `switches.tsv` | Part 2: the 20 colourings in R-order, pair forests, all 170 switches (100 nontrivial), R-steps |
| `cert.py` → `certificate.txt`, `cert.out` | Part 3: compact certificate (142 lines) and a checker that reads only the certificate and the edge list |
| `layout.py` → `layout.json`; `draw.py` → `witness_X0.svg`, `witness_Y0.svg`, `figure_witness.tex` | Part 4: figures |
| `simplify.py` → `simplify.out`; `flipcount.py` → `flipcount.out` | Part 5: reduction attempts (none succeeds) |
| `xcycle.py` → `xcycle.out` | the unique cycle at X states = hexagon around z u_j |

Notation: v = 0; r_i = 1+i; p_i = 6+i; u_i = 11+i; z = 16; K = G − v (80 vertices, 232 edges). Colours of a state are
written in canonical names (first occurrence along vertices 1..80, so r_0 r_1 = a b).

## 1. Anatomy [computed, `anatomy.out`]

- **Degrees.** 5^40 6^25 7^8 8^5 9^2 10^1.
  - v and r_0..r_4: 5; 5, 7, 9, 6, 9.
  - p_0..p_4: 7, 8, 7, 10, 7.
  - z and u_0..u_4: all 5.
- **Symmetry: none.** |Aut(G)| = 1, so Aut(G, v) = 1 as well. This was enumerated as map automorphisms, which suffices
  for a 3-connected plane graph (Whitney). In particular nothing realises the order-20 rotation R, or the 5-fold symmetry of
  the rim words, on the graph. R exists only on the colourings.
- **BFS layers.**
  - From z: 1, 5, 5, 14, 24, 20, 10, 2. v is in layer 4.
  - From v: 1, 5, 16, 23, 20, 14, 2. z and all u_i are in layers 3–4: u_1, u_2, u_3 at 3; u_0, u_4, z at 4.
  - dist(v, z) = 4.
- **The "annulus" is pinched.**
  - R and P touch: there are edges r_3p_1, r_3p_2, r_4p_2, and two faces r_3r_4p_2 and r_3p_1p_2 have edges on both
    cycles. So the dual distance between P and R is 1 (rim-edge face to pentagon-edge face), and 0 if faces through a
    vertex count.
  - The region between R and P is these two triangles plus a disc bounded by the 10-cycle
    r_3 r_2 r_1 r_0 r_4 p_2 p_3 p_4 p_0 p_1. That disc contains all 64 interior vertices (136 triangles = 2·64 + 10 − 2).
  - There are still 5 vertex-disjoint R–P paths.
  - Distances of annulus vertices: up to 5 from R and up to 5 from P (histogram in `anatomy.out`).
  - The thickness is very uneven: 0 at r_3/r_4–p_1/p_2, about 5 at r_0/r_1–p_3/p_4.
- **No repeating unit.**
  - The automorphism group is trivial.
  - The degree sequence around the rim (5, 7, 9, 6, 9) and around P (7, 8, 7, 10, 7) is not periodic.
  - There is no strip decomposition into five congruent pieces. Per round 3, the shelling found it as one long irregular
    disc.
- **Birkhoff diamonds (10)** are where AUDIT.md §3 says they are. Five lie in the patch, with axes z u_j. The other five
  form four clusters of degree-5 vertices, each cut off by separating 6-cycles:
  - A = {57, 59, 60, 61, 62}: 5 vertices next to r_2, two overlapping diamonds, cut off by the 6-cycle
    3-58-38-39-56-63;
  - B = {18, 20, 21, 22}: diamond 20-21 | 18 22, next to p_4;
  - C = {35, 37, 40, 42}: diamond 37-40 | 35 42, next to p_3;
  - D = {64, 65, 67, 68}: diamond 65-67 | 64 68;
  - E = {46, 48, 49}: a triangle of degree-5 vertices at r_4/p_2/p_3, with no diamond.
- **Separating cycles.**
  - Length ≤ 4: none.
  - Length 5: the 40 links of degree-5 vertices and P = p_0..p_4 (6 vertices inside). This is the only nontrivial one.
  - Length 6, smaller side ≥ 3: 37 cycles. All of them enclose part of the patch (around P) or part of the clusters
    A–E. Full list in `anatomy.out`.

## 2. The 20 colourings and the switch table [computed, `classes.out`, `switches.tsv`]

- **Order.** t_0..t_19 in R-cycle order. The ten stored colourings are t_0, t_1, t_12, t_13, t_4, t_5, t_16, t_17, t_8, t_9
  (= X_0, Y_0, X_1, Y_1, …, Y_4).
  - X states are t_even, Y states are t_odd.
  - t_{k+10} agrees with t_k outside the patch {z, u_0..u_4}. It differs on the patch in 2 vertices at X ({z, u_j}) and in
    3 vertices at Y.
  - Rim words in canonical names repeat with period 5: abacd, abcad, abcbd, abcdb, abcdc.
- **Kempe graph.** It is the 20-cycle t_0 t_1 … t_19 plus the 5 antipodal chords t_{2j} t_{2j+10}, so 25 edges.
  - Each X state has degree 3 and each Y state degree 2.
  - Every chord is the switch of the two-vertex component {z, u_j}.
- **Pair subgraphs.** For each state, every one of the six pair subgraphs has 1 or 2 components:
  - Y states (t_odd): 4 pairs connected, 2 pairs with 2 components. All six are forests, 8 trees, each tree meets the rim.
  - X states (t_even): 3 pairs connected, 3 pairs with 2 components, 9 components in all. One component, {z, u_j}, misses
    the rim. **Correction to round 3 / cycle 52's wording:**
    - at an X state not all six pair subgraphs are forests;
    - the pair complementary to the pair of {z, u_j} has exactly one cycle: the hexagon of the edge z u_j, coloured with
      the two other colours (starred in `classes.out`);
    - this is the primal side of the closed dual 8-cycle.

    This matches cycle 46's formula: defect = total cycle rank − 1.
- **Switches.** 170 single-component switches in all, 100 nontrivial: 10·4 at Y plus 10·6 at X. Each disconnected pair
  gives one neighbour, whichever of its two components is switched. Connected pairs give a renaming.
  - Table: `switches.tsv`, one line per component: state, pair, size, rim vertices, vertex list, result.
  - Compact form: `certificate.txt`, 50 `K` lines, one per (state, disconnected pair), giving the smaller component.
- **Can R make it smaller?** Not at the vertex level. R is not a graph map (Aut = 1), so the component vertex sets of t_1
  cannot be derived from those of t_0. What R does give is index structure: the neighbours of t_k are t_{k±1} (and
  t_{k+10} at even k), and the pair used by the step t_k → t_{k+1} is periodic with period 5 in canonical names:
  ac, ab, bd, bc, ac. The irreducible data are therefore:
  - 10 annulus colourings (one 10-letter word per vertex: 800 letters);
  - a 6 × 10 patch table;
  - 50 component lists totalling 572 vertex entries, or 25 if each Kempe edge is listed once.
- **R-steps.**
  - Each step t_k → t_{k+1} switches one of two rim-reaching components. The smaller one has
    18, 10, 18, 5, 9, 19, 19, 14, 15, 13, 16, 8, 16, 7, 11, 17, 17, 12, 17, 15 vertices. This is also the minimal Hamming
    distance over renamings.
  - Consecutive switched sets are never nested. They are disjoint at 3 of the 20 steps and overlap in 1–4 vertices at the
    other 17.
  - So the walk does not "peel" a fixed region. Each step flips a different tree of about 10–20 vertices that crosses the
    whole annulus from the rim to P.

## 3. Minimal human proof outline [checked by `cert.py`]

**Theorem 1.** The Kempe class of X_0 in K = G − v is exactly {t_0, …, t_19}, and each t_k has four colours on r_0..r_4.

Two general facts are needed, and neither requires computation:
- (L1) switching the only component of a pair is a renaming;
- (L2) if a pair has exactly two components, switching either of them gives the same colouring up to names, and switching
  the same vertex set again undoes it.

It then suffices to check the following:
1. Each t_k is proper: 232 edges per state.
2. Each t_k has 4 colours on the rim: 5 letters per state.
3. For each t_k and each of the six pairs, the components are exactly as `certificate.txt` says:
   - connected, if the pair is not listed;
   - the listed set and its complement in the pair, if it is listed (2 components).

   One pass over the 232 edges with a union–find per pair settles this, and the pass also checks item 1. As an
   alternative, give spanning trees and use Σ_pairs (c − b_1) = 3·80 − 232 = 8 (cycle 46). Then c ≤ 8 (Y), or ≤ 9 plus one
   exhibited hexagon (X), forces equality.
4. For each of the 25 Kempe edges, switching the listed set in t_k gives t_m up to names: one 80-letter comparison.
5. The 20 canonical strings are distinct.

Then the set {t_k} is closed under every single-chain switch (by 3, 4, L1, L2) and connected (by 4). So it is the class,
and by 5 it has exactly 20 members. Together with 2 this proves Theorem 1.

**Honest count.**
- Items 1 + 3: 20 × 232 = 4,640 edge inspections. This drops to about 2,320 plus local patch checks if one uses that
  t_{k+10} differs from t_k only at 2–3 patch vertices, but the change of components at the patch then has to be argued.
- Item 2: 100 letters.
- Item 4: 25 × 80 = 2,000 letter comparisons. The code checks all 50 directed lines (4,000).
- Item 5: 190 string comparisons, or none if the rim word (period 5) plus the patch word are used as a signature.

That is about 7,000 elementary checks in all. It is tedious but finite by hand, comparable to checking one large reducible
configuration. No part needs search. `cert.py` performs exactly these checks from `certificate.txt` plus the edge list and
counts them: "all checks passed" (`cert.out`).

## 4. Figures

- **Drawing.** `layout.py` computes a weighted Tutte (Floater) embedding of K with the link of v as the fixed outer regular
  pentagon. Any positive weights give a planar straight-line convex drawing.
  - The weights are adapted to spread crowded vertices. Edges from P to P and to the patch are damped, so the patch is not
    squashed against the r_3–r_4 neck.
  - The patch is then re-embedded by plain Tutte inside P.
  - The result is checked: 0 crossings, minimum vertex distance 0.69 at outer radius 10.
- **Files.** `witness_X0.svg`, `witness_Y0.svg`, and `figure_witness.tex` (standalone TikZ, two pages: X_0 and Y_0). The
  figures show:
  - vertex labels (r_i, p_i, u_i, z, numbers);
  - fill = colour;
  - P drawn thick and the patch shaded;
  - the five dual 8-cycles around the edges z u_j in violet. In X_0 the closed one ({z, u_0}) is solid; Y_0 has none
    closed;
  - thick circles for the component switched by the R-step out of the drawn state (18 vertices in X_0, 10 in Y_0).
- **Not compiled.** No TeX installation was available on this machine or in WSL, so the .tex file was not compiled. Its
  syntax is plain TikZ (nodes, draws, one fill). The SVGs were rendered with ImageMagick and inspected.

## 5. Simplification [computed, `simplify.py` → `simplify.out`, `flipcount.py` → `flipcount.out`]

**No smaller witness was found, so no `witness_mNN.txt` was written.** The patch, P, the rim and v are kept fixed. Every move
must keep all 20 restricted colourings proper, since otherwise the 20 states cannot survive. A move is accepted iff G' is a
simple plane triangulation and the Kempe class of t_0 in G' − v has exactly 20 members, all bad. The closure is aborted at
the first good state or at a 21st state.

| move | candidates proper in all 20 states | accepted |
|---|---|---|
| delete one annulus vertex (deg ≤ 9) and retriangulate its link without new vertices | 24 | 0 |
| one diagonal flip in the annulus | 97 | 0 |
| one flip, then a deletion (depth 2) | 0 (no flip survives) | 0 |

Edge contraction and identification of equal-coloured vertices are special cases of the deletion move, or are excluded
because adjacent vertices differ. Round 3 / cycle 52 explains why on the m = 623 witness every polygon fold adds exactly one
defect per state: the eight trees are fixed by the rim, and any local change closes a cycle or splits a tree. Here even
flips fail: the witness is an isolated point under all of these moves.

A first version ran its Kempe closures without a cap. On non-witness graphs the class explodes, so that run was stopped
after about 20 min without output. The capped version finishes in seconds. Total time on Part 5: about 25 min, which is over
the 20-minute budget because of that slow first run.

## 6. Extra check: the X-state cycles [computed, `xcycle.py` → `xcycle.out`]

At t_{2j} (and t_{2j+10}) exactly one pair subgraph has a cycle, of rank 1. That cycle is the 6-ring of the edge z u_{j mod 5}
(for example t_0: cd-hexagon 6-12-13-14-15-10 around {z, u_0}), and it encloses exactly the rim-missing component {z, u_j}.
All Y states are forests. So the five closed dual 8-cycles are the cuts δ{z, u_j}, and the primal hexagons are their
inner duals.
