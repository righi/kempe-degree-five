# Referee report on `SMALLER.md` (smaller persistent examples)

Independent referee (Claude, Opus 5.5), 17 Dec 2026. Repo at `20cf98c` (= origin/main; `git fetch` showed nothing new; the
rebase itself was refused because of other agents' unstaged files, which I left alone). No `sm_*` script was used as evidence.
The audited binary `sm_n32` / `sm_c128` was run only to compare it with my own code on the same inputs. Python `-I`; C with WSL gcc;
at most 4 processes. Generator: plantri 5.8 (third-party, `~/thirdparty/plantri`).

My files (this folder): `rs_lemma.py` (Lemma 2.1 brute force + 4-cycle control), `rs_kempe.c` (my own Kempe-class code, written
from scratch: mode A = all colourings + union-find over all switches; mode B = bad-only classes of large graphs),
`rs_sample.sh`, `rs_agg.py` (my own aggregation of the census files), `rs_plant.py` (positives planted from G_67),
`rs_moves.py` (my own generation of G_67 neighbours), `rs_labelled.py`, `rs_same.py`; outputs `rs_*.out`, `moves/`.

## 1. Separating-triangle lemma (2.1): **correct** [proof checked; tested]

Proof, line by line.
* Setting. T avoids v, so v lies strictly on one side and I (the other side) is well defined; it makes no difference whether
  that side is the inner or the outer face of T (sphere). N(v) is disjoint from I (its vertices are adjacent to v), so
  N(v) ⊆ V(G'), deg_{G'} v = deg_G v and the link stays induced (G' is an induced subgraph). G' is a triangulation with T as
  a face. All checked by machine (below).
* (ii) Onto. The only vertices of G' − v with a neighbour in I are the three vertices of T. T carries three different colours,
  so at most two T-vertices are coloured from {a,b}, and two such are adjacent, hence in one {a,b}-chain of G' − v. So the
  {a,b}-chain of G − v that contains C meets G' − v exactly in C (any excursion into I leaves and re-enters through T-vertices
  of the same chain). Switching it restricts to switching C. Induction along a switch sequence then lifts the whole class of
  c|G'−v. Correct.
* (i) Into. By the same argument every chain of G − v meets G' − v in one chain or not at all, so a switch restricts to one
  switch or to the identity (the text says "a sequence of switches"; true, but it is at most one). Correct.
* Corollary. Every member of the restricted class is a restriction of a bad colouring, and restriction keeps the colours on
  N(v), so the class is bad-only, with |K'| ≤ |K|. Iterating gives a least example without separating triangles; for n ≥ 6
  that is 4-connected (n = 5 always has one). Correct. Kempe chains through the deleted side are handled; restriction is onto
  a whole class; v of degree 5 with N(v) unchanged.
* Tests (`rs_lemma.py`, LABELLED colourings, all six colour pairs, BFS classes, every v of every degree, every separating
  triangle avoiding v), plantri `-a`, n = 6..10: **7,961 (class, T, v) tests (1,259 for n ≤ 9, 6,702 for n = 10), 0 failures; G' always a triangulation with
  N(v) unchanged.** Control with separating induced 4-cycles, n = 6..9: **633 failures of 793**, so the test can fail.
  The small cases contain no bad-only class, so I also tested the persistent case on G_67 (`rs_plant.py`, mode B):
  G_67 plus a vertex stacked in a face far from v: bad-only colourings 20 (forecast 20); G_67 with an octahedron put into
  the face {r_0, r_1, p_4} (vertices 1, 2, 10) (two link vertices on T): **80 = 20 × 4 extensions, one class**, as the lemma forecasts.

## 2. Census claims: **confirmed**; the logic giving n ≥ 22 is correct

* Counts (plantri `-u`, run by me): 4-connected n = 19, 20, 21: 4,504,607; 24,649,284; 136,610,879. Minimum degree 5,
  n = 26..29: 91,441; 329,824; 1,204,737; **4,412,031**. The 4-connected numbers agree with OEIS A007021 as I remember it
  (… 836,749; 4,504,607; 24,649,284; 136,610,879); for the min-degree-5 row I trust plantri, not my memory.
* My aggregation of the output files (`rs_agg.py`): pd n = 20: all 480 slices exactly once (444 old ones in `planar_donly/out`,
  the 36 re-runs here; the old partial files 444..455 have no SUM line and are not counted): 24,649,284 graphs, 131,635,570 poles,
  52,366,233,644 states, 0 D-only. sm_census: n = 18, 19, 20, 21 all parts present; plantri count = graphs read in every part;
  pairs 4,107,108 / 23,079,226 / 131,635,570 / 759,361,010; 0 bad-only. m5 n = 29 mode N: 64 parts, 4,412,031 read,
  1,785,516 counted, 0 bad-only. 1,785,516 + 2,626,515 (cycle 74, `-c5` filtered) = 4,412,031, which also shows that no
  min-degree-5 graph fell between the two runs.
* Independent recomputation (`rs_kempe` mode A, a different algorithm: all colourings, union-find over all switches,
  lockedness by performing every switch): **every 4-connected triangulation n = 7..17 complete** (158,428 graphs at n = 17):
  pairs, bad, locked, "all switch neighbours locked" equal to the census to the last digit at every order; 0 bad-only.
  Random samples: n = 18 (8,333 graphs), 19 (9,106), 20 (7,343), **21 (6,750 graphs, 37,372 pairs)**: all four totals equal
  to `sm_n32` on the same files; 0 bad-only. The pd "states/comps" at n = 14 (320,006 / 5,898) equal my colourings/classes.
* Positive controls: the audited `sm_c128` in its census mode P on G_67 (plantri ASCII made by me): 35 pairs, bad-only only at
  v, 20 colourings. My mode B on G_67: one bad-only class of size 20 (29,342,458 bad, 7,162,666 locked). The labelled class
  of colouring 0 has 480 = 24 × 20 members and is closed under S_4 (`rs_labelled.py`), consistent with Ueno's 480.
* Logic. A least example is 4-connected (Lemma 2.1); in a 4-connected graph every link is induced; n = 6 is the octahedron
  (no degree-5 vertex); n = 7..19 two programs (and my own complete run to 17); n = 20 two programs; n = 21 one program plus
  my sample. So |V(G)| ≥ 22, interior ≥ 16. **Correct.** The min-degree-5 bound n ≥ 30 is a direct census (no reduction
  needed); it rests on cycle 74 for n ≤ 28, which I did not re-audit.

## 3. G_67 isolation: **confirmed on a sample**

`rs_moves.py` (my own move generator) finds the same candidate counts: **185 contractions, 185 flips**. My mode B on 8
contractions (2 with a link endpoint), 6 flips, and the 6 smallest fillings of the patch pentagon (5 fans, 1 wheel): **0 bad-only
classes in all 20.** The region-replacement count 2,526 I did not regenerate.

## Verdicts
| claim | verdict |
|---|---|
| Lemma 2.1 and "least example is 4-connected" | correct (proof checked; 0/7,961 failures; control fails; planted 20 / 80 confirmed) |
| n = 20 4-connected complete, two programs | confirmed (files, counts, my samples) |
| n = 21 4-connected, one program | confirmed (counts; 6,750-graph sample agrees exactly) |
| min degree 5, n = 29 complete | confirmed (counts and partition); n ≤ 28 not re-audited |
| any example has n ≥ 22 (interior ≥ 16) | correct |
| G_67 isolated under one move | confirmed on 20 sampled moves |
Minor: in 2.1(i) "a sequence of switches" can read "at most one switch".
