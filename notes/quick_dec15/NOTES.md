# quick_dec15: short test cycles on the degree-5 Tilley target (20-state class, length-8 annulus)

15 Dec 2026, Claude (Fable 5.2 subagent). No commit or push. Tags: [proved] (argued here, unrefereed),
[computed: scope], [guess]. All scripts are my own and run with `python -I`; `qlib.py` imports
`../case20/model.py` and `../case20/realtest.py` (words, loader). `annw_dump.c` is a copy of
`../annulus20/annwords.c` with one added `printf` (WSL gcc -O2). Nothing from ChatGPT folders or
`oracle_dec14/src` was run. At most 4 compute processes (usually 3).

Setting (from AUDIT2 §4, annulus20): length-8 case. Annulus A between the inner pentagon p_0..p_4 and the rim
r_0..r_4, five-periodic words, X_j outer abacd / inner dbabc, Y_j outer acdab / inner bcdcd (indices relative to j).
Exact X_j: ab = one tree {r0 r1 r2 | p1 p2 p3}; ac = two trees {r0 | p4}, {r2 r3 | p2}; ad = two trees {r0 r4 | p2},
{r2 | p0}; nothing else. Rigid Y_j: ab = one tree {r0 r3 r4 | p0}. Target: no annulus has all ten.

## Cycle 1. Geometric winding of the radial trees (direction 1)

- **Idea.** In the annulus every required tree joins the two rims, so it has a winding number. Fix a 1-cocycle θ
  generating H^1(A) (a dual cut from p_0p_1 to the rim) and lift everything to the universal cover: outer vertices
  r̃_k, inner p̃_l, k, l ∈ Z. A tree containing r_k and p_l then joins r̃_k to a definite p̃_{l+5n}. "Offset" =
  inner lifted index − outer lifted index. Offsets of different pair graphs in one state are comparable
  (differences are intrinsic; only a common constant depends on the cut).
- **Test.** `c1_wind.py` on the six real near misses (≥ 6 perfect X states) and two more; output `c1_wind.out`.
- **Result [computed].**
  - ac and ad trees always have the same offsets: ac {r0|p4} −1, {r2r3|p2} −1..0; ad {r0r4|p2} −3..−2,
    {r2|p0} −2 (X states; at Y states ac and ad exchange roles). So the ac slope is −0.5, the ad slope −2.5
    rim steps, in every state of every cycle, exact or not. (c2: ac − ad lift is 5 on all 691 X states and all
    675 Y states where both trees exist.)
  - The ab tree has **two** possible offsets: centre +1 ("type C") or −4 ("type D"), one full turn apart.
    Intrinsic meaning: in type C the ab path r2 → p2 is homotopic to the ac path r2 → p2 (tree {r2 r3 | p2});
    in type D the ab path r0 → p2 is homotopic to the ad path r0 → p2 (tree {r0 r4 | p2}). Exactly one holds,
    because the loop r0 →(ad) p2 →(ac) r2 → r1 → r0 winds once.
  - In every near miss both types occur: Δ*: X0 Y0 X1 = D, X3 Y3 X4 = C; c5_40:449: X0 Y0 X1 = D, X2 Y2 X3 = C;
    c5_50_2:194210: X1 Y1 X2 = D, X3 Y3 X4 = C. The bad states sit exactly where the type changes; at the bad
    states the ab or the cd graph has an essential cycle (a cycle around the annulus).
- **Verdict.** Survives as a description: the "balanced nested extra components" of case20 are the visible part of
  a change of winding class of the ab tree by one full turn. This is a geometric (non-homological) invariant;
  no Euler count sees it. Not a proof.

## Cycle 2. Type statistics on all real length-8 cycles (direction 2)

- **Idea.** If "exact ⇒ type is constant along the cycle" and "constant type is impossible", the case is closed.
  Test the first half: do two consecutive exact states always have the same type?
- **Test.** `c2_types.py`: all 193 distinct admissible cycles; 185 have the annulus structure. For each state:
  exact or not, type C / D / e (essential ab cycle) / . (no rim-to-rim ab component). Output `c2_types.out`.
- **Result [computed: 185 cycles, 1,850 states].**
  - Exact X: 41 C, 26 D. Exact Y: 17 C, 11 D. Both types occur in both kinds of state.
  - Transitions between consecutive exact states: C→C 25, D→D 14, **D→C 2**, C→D 0. The two D→C cases are
    Y_j (D) → X_{j+1} (C) with all three of X_j, Y_j, X_{j+1} exact (c5_48_1:38531 v18, c5_48_1:82547 v19).
  - So continuity is false. A one-way law "C never goes to D between exact states" is not refuted (0 of 41).
- **Verdict.** "Type is constant along exact runs" is dead (2 counterexamples). The one-way version survives
  this test but with only 41 transitions; see cycles 4–5 for a larger test.

## Cycle 3. Types on the exhaustive small-annulus tuples of annulus20 (loose reading)

- **Idea.** annulus20 has, for m ≤ 7, all identity tuples whose five X_j satisfy the boundary-partition
  conditions. If these had all five X_j exact, their type sequences would test "constant type is impossible".
- **Test.** `annw_dump.c` dumps every Y-proper identity tuple; `c3_tuples.py` recomputes components and types.
  Counts reproduce annulus20 (m = 2..5: 4 / 83 / 368 / 2,205 Y-proper tuples).
- **Result [computed: m ≤ 5, 2,660 tuples].** None of these tuples has even one strictly exact X_j. The loose
  reading admits them only because the ab component has an essential cycle (cyclomatic number 1–3) or there are
  extra components. So the loose-reading survivors say nothing about exact states.
- **Verdict.** Dead as a test bed. Replaced by cycle 4 (no component condition at all, strict counting).

## Cycle 4. The exact-X / rigid-Y frontier on ALL small annuli (direction 2)

- **Idea.** Measure the trade-off directly: over every Y-proper identity tuple (five X_j joined by
  [w_j = c] = [w_{j−1} = d], no component condition), count strictly exact X classes and rigid Y classes.
- **Test.** `annw_dump 1` (dropforest) on `plantri -m4 -a n`, n = 12..19, i.e. all annuli with m ≤ 7 interior
  vertices (H of minimum degree ≥ 4, all 10 labellings); `c4_frontier.py`. Tuple counts: m = 0..7: 12, 0, 4, 99,
  384, 2,635, 29,896, 250,809. Outputs `c4_m0_5.out`, `c4_m6.out`, `c4_m7.out`.
- **Result [computed: exhaustive m ≤ 7, 283,839 tuples].** Joint maximum (exact X classes, rigid Y classes of 5):
  - m ≤ 4: (2,2) once (m = 3). m = 5: **(4,2)** 4 tuples (this is the real near miss c5_40:449 and its mirror).
    m = 6: (2,2). m = 7: **(4,2)** 10 tuples; also (0,3) 3 and (1,3) 4.
  - Never 5 exact X, never more than 3 rigid Y, never more than 6 of 10 in total.
  - The (4,2) patterns are always: XYX exact of type D, XYX exact of type C, separated by one bad state on one side
    and three on the other (e.g. `C.e.DDD.CC`).
- **Verdict.** Survives: the frontier (4,2) of the real data (Δ*, m = 10) is already reached at m = 5 and does not
  move for m ≤ 7. Rigid Y is here "ab one tree" only.

## Cycle 5. Type transitions and exact runs in the tuples

- **Test.** `c5_trans.py` on the same 283,839 tuples.
- **Result [computed].** Between consecutive states with a defined type: CC, DD and (9 times, never both exact)
  D→C; **never C→D**. Between consecutive exact states the type never changes (X→Y: DD 244, CC 30; Y→X: CC 246,
  DD 37). Maximal exact runs: length 1, 2 or 3; every run of length 3 is **X Y X** (CCC 23, DDD 29).
  **No run Y X Y, no run of length 4.**
- **Verdict.** New sharp statement, tested further below: an exact X never has both neighbours rigid.

## Cycle 6. L1 as a one-colouring statement, Y rigid = "ab one tree" only — REFUTED

- **Idea.** Y_{j−1} and Y_j are determined by X_j alone (switch the ad tree at r_{j+2}, resp. the ac tree at r_j). So
  "exact X_j with both neighbours rigid" is a statement about ONE colouring of the annulus (outer abacd, inner dbabc),
  no word identities needed.
- **Test.** `l1.c`: all colourings of all annuli m ≤ 5 with that boundary (one labelling class, see cycle 13).
- **Result [computed].** With "Y rigid" read as "Y ab graph is one tree" only: 20 colourings (m = 2: 1, m = 4: 2,
  m = 5: 17) are exact with both f4 and f5. **Refuted** in this weak form.

## Cycle 7. L1′: exact X_j, exact Y_{j−1}, exact Y_j, with the full exactness of Y — no counterexample for m ≤ 7 (exhaustive), REFUTED at m = 10 (cycle 15)

- **Statement L1′.** Let X be a 4-colouring of a triangulated annulus with outer colours a b a c d (r_0..r_4) and
  inner colours d b a b c (p_0..p_4) such that ab is one tree, ac is two trees {r0,p4}, {r2,r3,p2} and ad is two
  trees {r0,r4,p2}, {r2,p0}. Let Y⁺ = X with a↔c switched on the ac tree of r0, and Y⁻ = X with a↔d switched on
  the ad tree of r2. Then not both of the following hold:
  - (F) in Y⁺: cd is one tree and bc is two trees {r0,r1,p3}, {r3,p1};
  - (B) in Y⁻: cd is one tree and bd is two trees {r1,r2,p1}, {r4,p3}.
  (F) says Y_j is exact, (B) says Y_{j−1} is exact; the bc / bd conditions are the ad condition of X_{j+1} and
  the ac condition of X_{j−1}. F and B are mirror images (r_k ↔ r_{2−k}, p_k ↔ p_{4−k}, c ↔ d).
  In a 20-state class of the length-8 type every state is exact in this sense, so **L1′ excludes the length-8 case.**
- **Test.** `l2.c`: for every exact X, iterate the annulus R-step forward and backward while the states stay exact
  (no periodicity imposed); histogram of (backward, forward) run lengths. `agg2.py`.
- **Result [computed: one labelling class per (H, c, v), m ≤ 8; see cycle 13 for all labellings].**

  | m | graphs | colourings | exact X | F (Y_j exact) | B (Y_{j−1} exact) | F and B | longest run |
  |--|--|--|--|--|--|--|--|
  | 5 | 357,504 | 921,129 | 310 | 117 | 75 | 0 | 3 |
  | 6 | 1,992,985 | 9,225,403 | 1,667 | 498 | 452 | 0 | 2 |
  | 7 | 11,284,042 | 90,732,926 | 9,179 | 2,760 | 2,262 | 0 | 3 |
  | 8 | 64,719,885 | 883,559,231 | 49,316 | 14,344 | 11,363 | 0 | 3 |

  If F and B were independent, about 3,300 colourings with both would be expected at m = 8. Every run of length 3
  is X Y X. Also all 3-connected H (degree-3 vertices allowed), m ≤ 4: 2,588 exact X, F 2,238, B 195, both 0.
- **Verdict (as written at the time).** Survives. This is a statement about one colouring and two Kempe switches; it is local in time.
- **Correction (cycles 13 and 15).** (i) `l1.c`, `l2.c`, `l3.c` fix p_k = rot[c][k], one of the five rotations of the inner
  pentagon, so the table above is a sample of about one fifth of the labelled annuli, not an exhaustive count
  (cycle 13 repeats it with all labellings: still 0 for m ≤ 7). (ii) **L1′ is false**: first counterexamples at
  m = 10 (cycle 15). The cycles 8–10 below describe the range m ≤ 7 only.

## Cycle 8. Independent re-implementation and shape features

- **Test.** `c8_shape.py`: Python re-implementation of exactness and of the R-step, compared with `l3.c`'s
  (backward, forward) on 2,145 exact X (all with m ≤ 6, and the runs ≥ 3 at m = 7): **2,145 agree, 0 differ.**
  Then features of the 11,248 exact X (m ≤ 7): winding type, trunk attachments of the trees.
- **Result [computed].** F is type D in 3,386 of 3,414 cases, B is type C in 2,795 of 2,820. Neither the type nor
  any trunk attachment separates F from B exactly (28 F of type C, 25 B of type D).
- **Verdict.** Type is the main variable but not the exact criterion.

## Cycle 9. How the other neighbour fails

- **Test.** `c9_fail.py` → `c9_fail.out`: for class F, the component structure of Y_{j−1}; for class B, of Y_j.
- **Result [computed: 6,234 exact X in F ∪ B, m ≤ 7].** Dominant failure (1,932 of 3,414 for F; 1,797 of 2,820 for
  B): the other neighbour has ab = two trees {p0} | {r0 r3 r4} (so cd has a cycle around the annulus) and one of
  its ac / ad trees is cut into an inner and an outer part. In 191 + 59 (F) and 54 + 39 (B) cases the other
  neighbour has a perfect ab tree and fails only in the partition of the ac / ad trees.
- **Verdict.** Descriptive. It explains cycle 6: the ab-only reading misses the ac / ad partition.

## Cycle 10. Mining path predicates for a separator

- **Test.** `c10_pred.py` → `c10_pred.out`: 250 predicates "the path from u to w in tree T passes through tree T′"
  on the 6,234 exact X in F ∪ B (m ≤ 7).
- **Result [computed].** Exact implications (no exception):
  - F ⇒ the cd path from r4 to p4 passes through a d of the ad tree {r2|p0} and through a c of the ac tree
    {r2,r3|p2} (3,414 of 3,414). B: 10.9 % and 17.1 %.
  - B ⇒ the cd path from r3 to p0 passes through a c of the ac tree {r0|p4} and through a d of the ad tree
    {r0,r4|p2} (2,820 of 2,820). F: 6.1 % and 17.1 %.
  - These two are mirror images. They are not mutually exclusive as stated, so they do not yet prove L1′.
- **Verdict.** Two necessary conditions for F (and their mirrors for B) survive; the exclusive pair is not found.

## Cycle 11. The K-level analogue without the pentagon data — REFUTED

- **Idea.** Is "rigid, exactly one closed {T,H} cycle, rigid" impossible for three consecutive states of any planar
  R-cycle? That would cover every cycle length at once.
- **Test.** `c11_klevel.py` on the 1,653 planar all-D R-cycles of `../halfturn/out/neg_*.jsonl`.
- **Result [computed].** 42 such triples exist (closed cycle of length 8, 10, 12 or 16), of 2,376 one-cycle
  states. **Refuted.** L1′ therefore depends on the inner boundary data (colours d b a b c and the partitions
  of the ac / ad trees at the pentagon); a proof must use them.

## Cycle 12. Validation of the annulus dynamics on real cycles

- **Test.** `c12_validate.py`: the 185 real length-8 cycles. Compare annulus-exactness (as in `l2.c`) with the
  K-level profile of case20 (perfect X, rigid Y), and the annulus step with the real R-step.
- **Result [computed].** Exact X ⇔ perfect X: 67 / 67 and 858 / 858. Exact Y ⇔ rigid Y: 28 / 28 and 897 / 897.
  Step: 67 / 67 and 20 / 20 equal. Maximal exact runs in real data: X 26, XY 7, YX 8, XYX 13. No YXY.
- **Verdict.** The dynamics and the exactness notion of `l2.c` are the right ones. L1′ holds on real data.

## Cycle 13. Coverage correction: all labellings of the inner pentagon

- **Error found.** `l1.c`, `l2.c`, `l3.c` take p_k = rot[c][k]: one rotation and one direction of the inner pentagon
  per (H, c, v), while the rim runs over 5 rotations × 2 directions. So cycles 6–10 saw about one fifth of the
  labelled annuli (this is also why F ≠ B there, although F and B are mirror images). The tuple searches (cycles
  3–5, annulus20) are not affected: they impose all five X_j.
- **Test.** `l4.c` = `l3.c` with p_k = rot[c][(ps + pdir·k) mod 5], ps = 0..4, pdir = ±1 (100 labellings).
  `run_l4_a.sh`, `plantri -m4 -a n`, n = 12..19. The 100 labellings contain both relative orientations of the
  pentagon and the rim; only dir·pdir = −1 is the real one (cycle 25). Exact X exist in both (m = 5: 2,244 real,
  444 not; m = 7: 69,044 and 10,764), so the counts below are upper bounds for the real orientation.
- **Result [computed: exhaustive, every annulus with m ≤ 7 and H of minimum degree ≥ 4, all labellings].**

  | m | graphs H | colourings with the X boundary | exact X | F | B | F and B | longest exact run |
  |--|--|--|--|--|--|--|--|
  | 0 | 130 | 372 | 8 | 4 | 4 | 0 | 2 |
  | 1 | 525 | 720 | 0 | 0 | 0 | 0 | – |
  | 2 | 2,472 | 8,348 | 44 | 18 | 18 | 0 | 2 |
  | 3 | 12,400 | 87,552 | 76 | 24 | 24 | 0 | 2 |
  | 4 | 65,619 | 899,764 | 664 | 215 | 215 | 0 | 2 |
  | 5 | 357,504 | 9,148,340 | 2,688 | 786 | 786 | 0 | 3 |
  | 6 | 1,992,985 | 91,459,992 | 14,568 | 4,177 | 4,177 | 0 | 2 |
  | 7 | 11,284,042 | 898,623,172 | 79,808 | 21,330 | 21,330 | 0 | 3 |

  F = B in every row, as the mirror symmetry requires (sanity check of the labelling loops). 97,856 exact X in
  total, none with both neighbours exact. Runs of length 3 are X Y X.
- **Verdict.** L1′ holds for every annulus with m ≤ 7. (m = 8 for minimum degree 4 was only sampled, cycle 7.)

## Cycle 14. L1′ on real colourings up to m = 10

- **Test.** `c14_real.py` → `c14_real.out`: all 1,638 planar all-D R 20-cycles of `../oracle_dec14/dump_*.jsonl`
  (data only), every interior vertex z of degree 5 with five neighbours of degree 5 (682 patches), all 100 labellings,
  all 20 colourings; colours renamed so that the boundary is abacd | dbabc; then exactness, F and B with the Python
  code of cycle 8.
- **Result [computed].** 196 distinct exact X (m = 5: 10, 6: 2, 7: 10, 8: 14, 9: 34, 10: 126); F 63, B 63, **both 0**.
  Runs (b, f): (0,0) 70, (0,1) 37, (1,0) 37, (0,2) 26, (2,0) 26: nothing longer than X Y X.
- **Verdict.** No counterexample in real data, including 126 exact X at m = 10. (But see cycle 15: the real data
  are too few to see the counterexamples that exist at m = 10.)

## Cycle 15. Minimum degree 5, m = 8..15: L1′ is FALSE from m = 10 on; exact runs grow to 7 states

- **Idea.** `plantri -m5` (H of minimum degree 5) is small enough to go much further in m. It is the sub-class in
  which every p_k has degree ≥ 6 in G; the real class (minimum degree 5 in G) lies between `-m5` and `-m4`.
- **Test.** `run_l4_m5.sh`, `run_l4_m5b.sh`, `run_l4_m5c.sh`: `plantri -m5 -a n | l4 1 0`, n = 20..27, pdir = +1 only
  (50 labellings; the other 50 are the mirror images with F and B exchanged, so "F and B" and the longest run are
  complete). `c15_checkruns.py`: every RUN line (run ≥ 4) re-checked with the independent Python code.
- **Result [computed: exhaustive for H of minimum degree 5, m = 8..15].**

  | m | graphs H | colourings | exact X | F and B | longest run | runs of 4 | runs of 5 |
  |--|--|--|--|--|--|--|--|
  | 8 | 73 | 44,544 | 157 | 0 | 2 | 0 | 0 |
  | 9 | 192 | 173,506 | 218 | 0 | 3 | 0 | 0 |
  | 10 | 651 | 870,012 | 1,387 | **2** | **4** | 2 | 0 |
  | 11 | 2,070 | 3,934,158 | 3,831 | 28 | 4 | 25 | 0 |
  | 12 | 7,290 | 20,241,886 | 14,502 | 17 | **5** | 8 | 3 |
  | 13 | 25,381 | 100,913,510 | 54,525 | 135 | 5 | 87 | 18 |
  | 14 | 91,441 | 522,337,330 | 206,060 | 303 | 5 | 178 | 27 |
  | 15 | 329,824 | 2,690,568,848 | 781,462 | 906 | **7** | 579 | 34 (and one run of 7) |

  ("runs of 4" = X Y X Y or Y X Y X, "runs of 5" = X Y X Y X; counted once per run, pdir = +1 only.)
  Python re-check: 54 of 54 RUN lines of m = 10, 11 and 106 of 106 lines of the runs ≥ 5 of m = 15 agree with the C code.
  Runs Y X Y (b = f = 1) also exist from m = 11 on (3, 6, 30, 98, 291 for m = 11..15).
- **Smallest counterexample to L1′ (m = 10, H has 22 vertices, plantri ascii):**
  `bcdefg,aghic,abijkd,acklmne,adnof,aeopg,afphb,bgpqi,bhqjc,ciqrsk,cjsld,dkstm,dltuvn,dmvoe,envpf,fovurqhg,hprji,jqputs,jrtlk,lsrum,mtrpv,mupon`
  with c = e (vertex 4), v = u (vertex 20), dir = −1, s = 2, ps = 1, pdir = +1, colouring `dbabcabacdbaacdcbcbd`
  (p_0..p_4, r_0..r_4, then the interior vertices in increasing label order). Here Y_{−1}, X_0, Y_0, X_1 are all exact.
- **The run of 7 (m = 15, H has 27 vertices, the only one in this class):**
  `bcdef,afghic,abijkd,ackle,adlmnf,aenogb,bfoph,bgpqri,bhrsjc,cistk,cjtld,dktume,eluvwn,emwof,fnwxpg,goxyqh,hpyz{r,hq{si,ir{tj,js{zulk,ltzvm,muzyxw,mvxon,owvyp,pxvzq,qyvut{,qztsr`
  c = r (vertex 17), v = a (vertex 0), dir = −1, s = 2, ps = 4, pdir = +1, colouring `dbabcabacddacbcabcdabdadc`:
  X_0 Y_0 X_1 Y_1 X_2 Y_2 X_3 all exact (types C C D D D D D). Annulus degrees in H: eleven 5, thirteen 6, one 7.
- **Verdict.** **L1′ is refuted** (it holds only for m ≤ 9 in this class). The longest exact run is not bounded:
  3 up to m = 9, 4 at m = 10–11, 5 at m = 12–14, **7 at m = 15** (7 of the 20 states a closed class would need).
  No bounded-window statement of the L1′ kind with a window ≤ 7 can be true. Runs of odd length ≥ 5 begin and
  end with X so far.
  Caveat: both checks (C and Python) are my own code and share the definitions validated in cycle 12.

## Cycle 16. Z/5-symmetric layered annuli

- **Idea.** A 20-state class with five-periodic words might want a five-fold symmetric annulus; such annuli can be
  generated far beyond the plantri range.
- **Test.** `gen_sym.py`: rings p, 5a_1, …, 5a_s, r joined by periodic bands; all words; minimum degree 4;
  `l2s.c` (= `l2.c` with an unsigned-char reader). k = Σ a_i orbits, m = 5k.
- **Result [computed; ring sizes 5, 10 or 15; one rotation of p, which is enough by the symmetry].**
  k = 2 (21 graphs): 0 exact X. k = 3 (68): 0. k = 4 (258 graphs, m = 20, 996,810 colourings): 48 exact X, all in
  runs of 2. With `l2s64.c` (64-bit masks): k = 5 (1,081 graphs, m = 25, 12,814,053 colourings): 0 exact X;
  k = 6 (4,386 graphs, m = 30, 314,638,056 colourings): 44 exact X, all in runs of 2.
- **Verdict.** Dead: symmetric layered annuli are far worse than generic ones (a rotating-wave solution
  X_{j+1} = rotation of X_j would be a 20-state class; none exists in this family up to m = 30).

## Cycle 17. Anatomy of the runs of length 5

- **Test.** `c17_longruns.py` on the runs X Y X Y X of m = 12, 13 (21 runs): winding types along the run, and the
  way the states before and after the run fail.
- **Result [computed].** Type sequences: DDDDD 5, CCCCC 4, DDCCC 6, DDDCC 5, DDDDC 1. So the type does change inside
  exact runs once m ≥ 10. Both ends fail in a Y state, typically by the ab graph splitting as {p0} | {r0 r3 r4}
  (the cd graph has an essential cycle) together with a broken ac or ad partition.

## Cycle 18. Is the type monotone (D → C only) along exact runs? — REFUTED

- **Idea.** Cycles 2 and 5 saw D→C but never C→D between consecutive exact states. A one-way law would forbid a
  closed exact cycle with a type change, and constant type might then be excluded by winding.
- **Test.** `c18_mono.py`: all 143 runs of length ≥ 4 for m = 10..13 (minimum degree 5).
- **Result [computed].** Transitions between consecutive exact states: CC 210, DD 202, D→C 30, **C→D 8**
  (e.g. runs X Y X Y of types CCDD and CCCD).
- **Verdict.** Refuted. The type is not monotone; it is just one more local feature.

## Cycle 19. The exact-X / rigid-Y frontier for minimum degree 5, m = 8..13

- **Test.** `run_free_m5.sh` (`plantri -m5 -a n | annw_dump 1`, n = 20..25) and `c4_frontier.py` → `c19_m5_8_11.out`,
  `c19_m5_12.out`, `c19_m5_13.out`. Y-proper identity tuples: m = 8..13: 138, 400, 2,325, 15,490, 78,377, 415,353.
- **Result [computed: exhaustive for H of minimum degree 5, m ≤ 13; 512,083 tuples].** Maximal
  (exact X classes, rigid Y classes): m = 8: (2,1); m = 9: (2,1), (1,2); m = 10: (4,2) 2, (0,4) 1; m = 11: (4,2) 1,
  (3,3) 1, (0,4) 2; m = 12: (4,2) 3, (3,3) 4; m = 13: (4,2) 63, (3,3) 11, (0,4) 2.
  **Never 5 exact X, never 5 rigid Y, never more than 6 of 10**, exactly as for m ≤ 7 (cycle 4).
  But the shape changes: from m = 12 on the six good states can be consecutive, e.g. `CCCCCDd.e.` (m = 13):
  X0 Y0 X1 Y1 X2 Y2 good, then four bad states in a row (the two-block shape of Δ* is not forced).
- **Verdict.** "At most 6 of 10" survives 9 size steps (m = 5..13) without moving. It is the only number in this
  folder that did not grow with m. Unexplained.

## Cycle 21. Which single condition carries the obstruction?

- **Idea.** Exact X_j is three conditions (ab one tree; ac two trees; ad two trees), rigid Y_j is one (ab one tree).
  If one family alone already fails around every tuple, the target becomes a statement about one pair graph.
- **Test.** `c21_single.py` on the free tuples (m ≤ 7 all annuli; m = 8..13 minimum degree 5): per tuple, the number of
  j with each condition, each subset of conditions, and the joint count (#X_j with ab a tree, #Y_j with ab a tree).
  Outputs `c21_a.out` … `c21_d.out`.
- **Result [computed].**
  - **The ac and ad conditions never obstruct.** "ac and ad both right at all five X_j" happens in 12 of 12 tuples at
    m = 0, 6 at m = 4, 16 at m = 5, 124 at m = 9, 132 at m = 10.
  - **The ab conditions carry everything.** #X_j with ab one tree is at most 4 of 5 (first at m = 5); #Y_j with ab
    one tree is at most 4 of 5 (first at m = 10). **Never 5 in either family** in all 795,922 tuples (every annulus
    with m ≤ 7; minimum degree 5 for m = 8..13).
  - But the ab-only total is NOT bounded by 6: (4,3) twice and **(4,4) once at m = 12** (8 of 10 states have ab a
    single tree); at m = 13 the maximum is 7 ((4,3) 23 times, (3,4) 3 times).
  - Tuples with four rigid Y have all X bad or nearly so, e.g. `...D.C.D.C` (m = 10): Y_1..Y_4 rigid with types
    D C D C. Types of consecutive rigid Y need not alternate (`c.dDdDeCcC`, m = 13), so there is no parity argument.
- **Verdict.** Survives as a reduction: the statement to prove is about the ab | cd partition only — "the ab graph
  cannot be a single tree in all five X_j" (or: in all five Y_j). In an exact state the curve separating the ab
  vertices from the cd vertices is two radial arcs; the R-step toggles the side of every vertex of one radial
  ac tree. The bound 6 of cycle 19 needs the ac / ad conditions; the ab-only count already reaches 8.

## Cycle 22. Free runs of ab-tree states (no closure, no ac / ad condition)

- **Test.** `l5.c` (= `l4u.c`, i.e. `l4.c` with an unsigned-char reader, plus a mode argument; mode 1: a state is
  good if its boundary word is right and its ab graph is one tree), `run_l5_a.sh`.
- **Result [computed: all annuli m ≤ 5; minimum degree 5 for m = 8..11; pdir = +1].** Longest run of consecutive good
  states: 3 (m = 0), 4 (m = 2..5), 5 (m = 8, 9), 6 (m = 10), 5 (m = 11). No closed run.
- **Verdict.** Even with the ab condition alone the runs are short and grow slowly with m. So the shortness of
  runs is not produced by the closing-up condition; it is local, but size-dependent.

## Cycle 23. A monotone potential along exact double steps? — none found

- **Idea.** A rotation-invariant function of the colouring that always increases along X_j → Y_j → X_{j+1}
  (all exact) would exclude a closed exact cycle for every m at once.
- **Test.** `c23_potential.py`: 164 exact double steps from the runs of length ≥ 4 (m = 10..13). Features: colour
  counts, degree sums per colour, edge counts and component counts of the six pair graphs, and a few sums.
- **Result [computed].** No feature is one-signed. The size of the ab tree is unchanged in 138 of 164 steps
  (the two switched ac trees have as many a as c), up 12, down 14. n_c goes down 89 / up 30, n_d up 93 / down 32:
  a drift, not a law.
- **Verdict.** Dead for these simple features.

## Cycle 20. Mutation search for longer exact runs beyond the exhaustive range

- **Idea.** Decide whether the growth of cycle 15 continues: start from the graphs with runs ≥ 5 (m = 14, 15) and mutate.
- **Test.** `c20b_climb.py` (first version `c20_climb.py` was flawed: it filled the population with relabelled copies of
  one graph; log `c20_climb_a.log` is kept only as a record). Mutations: 1–3 edge flips keeping minimum degree 5, and
  with probability 0.2 the insertion of a degree-5 vertex; isomorph rejection by canonical form (`canon.py`);
  population stratified by the number of vertices (n ≤ 34, i.e. m ≤ 22); fitness from `l5` in mode 0
  (full exactness, all labellings with pdir = +1). 12 minutes, 3 processes, log `c20b_climb_b.log`.
- **Result [computed: 25,200 mutated graphs evaluated].** Longest run among the new graphs: 5 for m = 16 and 17,
  4 for m = 14, 15 and 18..22. Nothing beats the seed (7 at m = 15); no mutant of the run-7 graph keeps even a run of 5.
- **Verdict.** Inconclusive. Long runs are isolated points for flips, so this search is a weak instrument;
  it neither confirms nor refutes further growth. The exhaustive step m = 16 (1,204,737 graphs, about 80 minutes
  on 3 processes with `run_l4_m5b.sh 28 768 3`) is the reliable next data point.

## Cycle 24. Is "not all five X_j have ab a tree" local or global?

- **Test.** `l5` in mode 2 (X_j good = right boundary word and ab one tree; Y_j only needs the right boundary word),
  `run_l5_b.sh`, `run_l5_c.sh`: free sequences, no closing-up imposed.
- **Result [computed: all annuli m ≤ 5; minimum degree 5 for m = 8..13; pdir = +1; one implementation].**
  Four consecutive good X_j exist already at m = 5. **Five consecutive good X_j (X_0..X_4) exist from m = 11 on**:
  2, 3, 11 sequences for m = 11, 12, 13. None continues to a sixth X: the longest run is exactly 10 states
  everywhere (it ends at Y_4 or X_5, by a wrong boundary word or because ab is not a tree), so none closes up.
- **Verdict.** The statement of cycle 21 is global: its local version ("no five consecutive X_j with ab a tree")
  is false from m = 11, while the closed version still has no counterexample (cycle 21, m ≤ 13).

## Cycle 25. Check: which relative orientation of pentagon and rim is the real one?

- **Test.** `c25_orient.py`: in the 185 real length-8 cycles, the orientation signs of p_0 → p_1 and r_0 → r_1 in the
  oriented triangles of the annulus. `c21b_dir.py`: the dir field of the tuples.
- **Result [computed].** In 185 of 185 real cycles the two signs differ, i.e. p and r run in the same rotational
  direction; in `l4.c` terms this is dir·pdir = −1. All Y-proper identity tuples are of this kind (m = 5: 2,635 of
  2,635; m = 10: 2,325 of 2,325; m = 12: 78,377 of 78,377), and so are all 1,730 RUN lines (runs ≥ 4) of
  m = 10, 12, 14, 15, including the smallest L1′ counterexample and the run of 7.
- **Verdict.** The tuple results (cycles 4, 5, 19, 21) and all runs ≥ 4 are in the real orientation. The tables of
  cycles 13 and 15 (exact X, F, B, "F and B") also count the other orientation; their zeros are unaffected.

## Summary and assessment (end of session)

25 cycles (24 tests and one orientation check). Scope words: "all annuli" = every triangulated annulus with H of
minimum degree ≥ 4 (`plantri -m4`);
"min-5" = H of minimum degree 5 (`plantri -m5`), a sub-class (every p_k has degree ≥ 6 in G).

**Refuted here.**
- Winding type constant along exact runs (cycle 2); type monotone D → C (cycle 18, 8 counterexamples).
- Weak L1 (cycle 6, 20 counterexamples); K-level L1 without pentagon data (cycle 11, 42 triples).
- **L1′** ("an exact X_j never has both Y_{j−1} and Y_j exact"): true for all annuli with m ≤ 7 (97,856 exact X) and
  for min-5 up to m = 9, **false from m = 10** (2, 28, 17, 135, 303, 906 exact X with both neighbours exact for
  m = 10..15, min-5).
- Any bound on the length of exact runs by a constant ≤ 6: runs of 4 at m = 10, 5 at m = 12, **7 at m = 15**.
- A monotone potential among colour counts / pair-graph counts (cycle 23); Z/5-symmetric layered annuli as a
  source of long runs (cycle 16, up to m = 30).
- "At most 6 of 10" for the ab-tree conditions alone (8 of 10 at m = 12, cycle 21); the local version of
  "not all five X_j have ab a tree" (cycle 24).

**Survived (with counts).**
- No closed exact cycle: 0 in every search (all annuli m ≤ 7 with all labellings; min-5 m ≤ 15: 2.69·10^9
  colourings at m = 15 alone).
- Identity tuples (all annuli m ≤ 7: 283,839; min-5 m = 8..13: 512,083): never 5 exact X, never 5 rigid Y,
  **never more than 6 good states of 10** (strict X, rigid Y); the maximum (4,2) is reached at m = 5 and has not
  moved up to m = 13.
- The ac / ad conditions never obstruct (all five X_j can have them at once, e.g. 132 tuples at m = 10); in the
  795,922 tuples the number of X_j with ab one tree is ≤ 4 and the number of Y_j with ab one tree is ≤ 4.
- Two winding types C / D of the ab tree, one full turn apart (cycle 1): a correct description, not an invariant.
- Validation of the annulus dynamics on real cycles: 67 / 67, 28 / 28, steps 67 / 67 and 20 / 20 (cycle 12).

**What this means.**
1. There is no local-in-time obstruction with a window of 7 states or less. A proof of the length-8 case must use the
   closing-up X_{j+5} = X_j (or bound the size). The sharpest closing-up statements on the table are: in an identity
   tuple the ab graph is not a single tree in all five X_j; likewise not in all five Y_j. Each one alone excludes
   the 20-state class, each is a statement about the ab | cd partition only (two induced trees, i.e. a
   Hamiltonian separating curve made of two radial arcs), and each is tight by one (4 of 5 occur).
2. **Warning.** Run lengths grow with the size of the annulus (3, 4, 4, 5, 5, 5, 7 states for m = 9..15, min-5).
   The absence of 20-state classes in all data so far (real cycles up to about 50 vertices, exhaustive m ≤ 15) is
   therefore weaker evidence than it looked: the data cannot yet distinguish "impossible" from "needs a large
   annulus". The run-7 annulus has degrees (in H) eleven 5, thirteen 6, one 7.

**Caveats.** All counts come from my own C code; `l4.c` was cross-checked against an independent Python
re-implementation on 2,145 + 54 + 106 colourings and its definitions against the K-level profile on 185 real
cycles, but `l5.c` modes 1 and 2 (cycles 22, 24) and `c21_single.py` have one implementation each. The min-5 class
is a sub-class of the real one; for minimum degree 4 the range m = 8, 9 is only sampled (one fifth, m = 8).
Nothing here is refereed.

**Next steps, in order.** (1) Exhaustive min-5 at m = 16, 17 for the run-length law, and the identity tuples at
m = 14, 15 (`run_free_m5.sh 26 27`, then `c4_frontier.py`, `c21_single.py`) to see whether (4,2) / "≤ 4 of 5" move.
(2) Take the 16 free sequences X_0..X_4 of cycle 24 and the (4,4) tuple of m = 12 and look at how the return fails:
this is where a Jordan / winding argument for the two radial arcs has to bite. (3) A K-level check of the m = 10
counterexample and of the run of 7 with an independent implementation (build G = annulus + patch + v and run the
real R-step), before anyone relies on them.

# Round 2

15 Dec 2026 (afternoon), Claude (Fable 5.2 subagent). Same rules: no commit or push, `python -I`, C via WSL gcc, at most 4 compute
processes. New files are prefixed `r2_`; outputs over 1 MB and all bulk outputs are in `data/` (not committed). Nothing from ChatGPT
folders or `oracle_dec14/src` was run. Cycle numbers continue from round 1.

**Headline of round 2.** Both halves of round 1's reduction are false: closed identity tuples with the ab graph a single tree
at ALL five X_j exist from m = 15 on (cycle 32: 4 tuples; 36 at m = 16; 128 at m = 17), and with ab a single tree at ALL five Y_j
from m = 17 on (cycles 38, 44: 7 tuples). Round 1's own numbers are confirmed for the sizes it covered (cycles 26–29, 36).
With the ac and ad conditions the picture is different: no closed tuple has more than four strictly exact X_j (exhaustive, min-5,
m ≤ 17), and at the level of the real target (perfect X, rigid Y) the best closed tuple has 5 good states of 10 for m = 12–14 and
exactly 7 of 10, in exactly one tuple, for each of m = 15, 16, 17. No closed exact cycle up to m = 17. No quantity with a fixed sign
per step was found: every candidate (winding class, the e bits of the coordinator's hint, trunk ends) was refuted, the last one at
m = 14 after holding on 2,930 cases (cycle 42). The summary is at the end of the file.

## Cycle 26. K-level check of the exact runs (independent second implementation)

- **Idea.** Round 1 judged states by annulus conditions (boundary words, ab / ac / ad partitions). Re-check at the K level:
  K = G − v = annulus + patch (z, u_0..u_4), real R-step in its Tait form (two singleton stubs p < q, tail = p if (q − p) mod 5 = 3
  else q; switch the {tail colour, majority colour} dual path from the tail stub; `halfturn/hlib.py` docstring), and a state is
  judged only by its profile: the bichromatic components (six pairs) missing the rim. Perfect X = exactly one, an ab pair {z, u_i};
  rigid Y = none. No annulus condition, no word table, no renaming.
- **Test.** `r2_k.py` (imports nothing from round 1) on RUN lines of `l4`: all 79 lines of m = 10, 11, 12 and the 106 lines with a run
  ≥ 5 at m = 15. R⁻¹R = id is asserted at every good step; purity of every step (swept side = one Kempe component) is recorded.
- **Result [computed].**
  - The m = 10 counterexample to L1′ is confirmed: Y_{−1}, X_0, Y_0, X_1 have profiles 0, 1, 0, 1 (and X_{−1} is K-perfect too).
  - The run of 7 at m = 15 is confirmed: K-level run exactly 7 from each of its four X states (4 of 4 lines).
  - All 185 lines: the K-level run is never shorter than the annulus run; it is equal in 164 and longer by one state in 21
    (m = 10: 2, m = 12: 3, m = 15: 15). All steps inside good runs are pure. 0 lines with X_0 not K-perfect.
- **Why the two notions differ at the ends [proved, easy].** Annulus-exact X_j also fixes which pentagon vertex lies in which ac / ad
  tree, i.e. it demands that the *next* and the *previous* state have the right pentagon word. The K-level profile of one state does
  not see this. In a closed 20-state class the two notions coincide; for free runs "annulus-exact" is slightly stronger.
- **Verdict.** Round 1's two key examples stand at the K level. Run lengths of round 1 are lower bounds for K-level run lengths.

## Cycle 27. K-level run statistics, exhaustive

- **Test.** `r2_l4k.c` = `l5.c` with the patch added as six vertices and both exactness tests replaced by the K-level profile
  (plus the rim word; the pentagon word is not tested). `r2_run_l4k.sh`. pdir = +1, all ps.
- **Result [computed: all annuli m ≤ 6; minimum degree 5 for m = 8..13].**

  | class | m | K-perfect X | longest K run | X with both neighbours K-rigid |
  |--|--|--|--|--|
  | all annuli | 0, 2, 3, 4, 5, 6 | 8, 236, 1,707, 11,170, 71,002, 454,423 | 2, 2, 2, 2, 3, 3 | 0 |
  | min-5 | 8 | 2,537 | 3 | 0 |
  | min-5 | 9 | 8,114 | 3 | 0 |
  | min-5 | 10 | 34,461 | 5 | 41 |
  | min-5 | 11 | 113,436 | 4 | 57 |
  | min-5 | 12 | 460,621 | 6 | 127 |
  | min-5 | 13 | 1,920,459 | 6 | 777 |

  (m = 7 for all annuli was started and stopped to free a process; not done.)
- **Verdict.** Also at the K level L1′ holds for m ≤ 9 (min-5) and m ≤ 6 (all annuli) and fails from m = 10. K-perfect X states are
  about 25 times more frequent than annulus-exact ones (34,461 against 1,387 at m = 10), and K runs are a little longer
  (5 at m = 10, 6 at m = 12, 13), so the growth of run length with m is, if anything, faster than round 1 reported.
  One implementation (C), validated on RUN lines by cycle 26 only in the direction "annulus run ≤ K run".

## Cycle 29. Second implementation of the identity tuples, at the colouring / Kempe level

- **Idea.** Round 1's tuple statistics (cycles 4, 19, 21) rest on `annw_dump.c` (word join) and on `c3_tuples.py`. Re-derive the tuples
  without words: a tuple is a closed sequence of ten generalised steps X_0 → Y_0 → … → Y_4 → X_0, each step = switch a ↔ c on a
  union of ac components, rename, land on the right boundary word.
- **Test.** `r2_tup.c` (fresh; DFS over the unions), `r2_run_tup.sh`; `r2_bb.py`, `r2_cmp.py` (round-1 primitives restricted to the
  matching tuples), `r2_chk13.py` (third evaluation of the dumped tuples with its own union-find; also checks the Y formula).
- **Result [computed].**
  - Closed sequences: m = 0, 2, 3, 4, 5, 6, 7 (all annuli): 12, 4, 86, 284, 2,006, 19,935, 156,471; min-5 m = 8..13: 137, 398, 2,233,
    14,630, 73,281, 385,364. These are **exactly** the tuples of `annw_dump` that contain no vertex with b at two consecutive X times
    (99 − 13, 384 − 100, 2,635 − 629, 29,896 − 9,961, 250,809 − 94,338, 138 − 1, 400 − 2, 2,325 − 92, 15,490 − 860, 78,377 − 5,096,
    415,353 − 29,989). All found tuples have dir = −1 (run with both directions for m ≤ 5 and m = 8..10).
  - So round 1's tuple counts contain "bb tuples" (13 % at m = 3, 38 % at m = 7, 7 % at m = 13) which are not sequences of Kempe
    steps: a vertex that is b at X_j is c at Y_j and then a or d at X_{j+1}. They satisfy the oracle's list as implemented in
    annulus20 (that list does not include "no b at consecutive X times"). Harmless for round 1's conclusions (a superset was searched).
  - Joint histograms (#X_j ab one tree, #Y_j ab one tree) and (#X_j strict, #Y_j ab one tree): `r2_tup` and round-1 primitives agree
    cell by cell on the bb-free tuples for m = 6 and m = 8..12 (12 of 12 lines identical).
  - **Error found in round 1:** `c4_frontier.py` counts a rigid Y_j only if its winding type is defined (it tests `isupper()` on a
    character that is '.' when the ad tree needed for the type is missing). Its "rigid Y" columns in cycles 4 and 19 are undercounts:
    correct values of the cell (0 strict X, 4 rigid Y) are 2, 3, 4, 4 for m = 10..13 (round 1: 1, 2, –, 2), and (3,3) at m = 13 is
    20 (round 1: 11). The conclusions "never 5, never more than 6 of 10" for m ≤ 13 are unaffected (checked with the corrected
    tables). `c21_single.py` (ab-only counts) has no such error: its joint table equals mine.
- **Verdict.** The tuple statistics of round 1 are confirmed for m ≤ 13 by an independent method, with two corrections (bb tuples;
  undercount of rigid Y in the strict table).

## Cycle 30–31. Winding class along the five X states of closed tuples

- **Idea (direction 2).** For an X_j whose ab graph is one tree let N_j be the winding class of that tree against a fixed radial cut
  (lift of the tree path r_{j+1} → p_{j+2}, in units of full turns; differences inside one annulus are intrinsic). In a closed tuple
  with five trees ΣΔN = 0. Is ΔN one-signed, or is "N constant" impossible?
- **Test.** `r2_types.py`, `r2_types2.py` on the bb-free tuples, all annuli m = 5, 6 and min-5 m = 8..12.
  Bad states are classified: e = an ab component joins the rims and has an essential cycle; x = no ab component joins the rims;
  A/B = a rim-to-rim ab component with a defined class exists but ab is not one tree.
- **Result [computed].**
  - N takes two values only (round 1's types C, D = N, N − 1). The mirror symmetry exchanges them.
  - Tuples with four tree states (59 for m = 5, 6, 8..12): the four N values are never equal; the patterns after the bad state are
    0011 (36), 1100 (21), 0001 (1), 0111 (1): exactly one change inside the four good states, the other across the bad state
    (which is of kind e in 47 tuples, x in 5, A/B in 7). Both directions of change occur between good states, so ΔN is not
    one-signed.
  - With three good states, constant N occurs (`000ee` twice, `00e0e` once at m = 12): an e state does not force a change.
  - For the Y states the classes can alternate (`.0101`, m = 10, 11): no monotonicity there either.
- **Verdict.** No winding quantity with a fixed sign per step exists at this level; the only regularity ("four good X states always
  contain exactly one change") turned out to be a small-size effect: see cycle 32, where N changes twice inside five good states.

## Cycle 32. Identity tuples at m = 14 and m = 15: FIVE ab trees at the X states exist

- **Test.** `r2_run_tup.sh m5 0 1 0 7 u 26 27` (`r2_tup`, dir = −1, unions, no pruning). 80 s and 427 s on one process.
- **Result [computed: exhaustive for H of minimum degree 5].**

  | m | graphs H | closed tuples | max #X_j ab tree | max #Y_j ab tree | max (strict X + ab-tree Y) | cells of note |
  |--|--|--|--|--|--|--|
  | 14 | 91,441 | 2,228,912 | 4 | 4 | 6 | ab-only (4,4) 1, (4,3) 37; strict (4,2) 466, (3,3) 41, (2,4) 2 |
  | 15 | 329,824 | 12,283,004 | **5** | 4 | **7** | ab-only **(5,0) 1, (5,1) 3**, (4,4) 2; strict **(4,3) 1, (3,4) 1**, (4,2) 1,629 |

  The four tuples with ab one tree at all five X_j (lines `HIT` in `data/tup_u_m5_27.txt`, copied to `r2_hits_m15.txt`):
  H has 27 vertices (G = H + 5 has 32), degree sequences 5^16 6^8 7^2 8, 5^13 6^13 7, 5^16 6^7 7^4, 5^15 6^9 7^3.
  N patterns around the cycle: 00011 (2 tuples) and 00111 (2 tuples): two changes, one up and one down, all between good states.
  In two of the four tuples every D_j (the vertices that are d at X_j) has 6 elements and every ab tree 13 vertices.
- **Three checks of the four hits.** (i) `r2_chk13.py`: own parser and union-find, properness of all ten states, Y formula.
  (ii) `r2_run_hitchk.sh`: round 1's word-level pipeline (`annw_dump` on the four graphs, then `c21_single.py`) gives the same
  cells (5,0) 1 and (5,1) 3. (iii) `r2_hit.py`: at the K level (annulus + patch, patch colours of X_j) the ab graph of K is one tree
  plus {z, u_j} and the cd graph of K is connected with exactly one cycle, at all five X_j of all four tuples.
- **What the hits are not.** They are not exact: ac / ad / bc / bd components missing the rim remain (only one of the four has two
  K-perfect X states, X_0 and X_1), and at most one Y_j has ab a tree.
- **Verdict.** **"The ab graph is never a single tree in all five X_j" is refuted** (first counterexamples at m = 15, min-5). It held
  for 10 size steps (4 of 5 from m = 5 on) and then failed. The same must now be expected of the two remaining finite-evidence
  statements: "never five ab trees at the Y_j" (4 of 5 since m = 10) and "no closed exact cycle". A fixed-sign quantity per X-step
  (direction 2 of the brief) cannot exist, because closed sequences of five tree steps exist.

## Cycle 33. Identity tuples at m = 16 (exhaustive, min-5)

- **Test.** `r2_run_tup16.sh 64 2` (`r2_tup`, 64 plantri slices, 20 minutes on 2 processes), `r2_agg.py`. The 357 dumped tuples were
  re-evaluated with `r2_chk13.py` (357 of 357 agree); the 33 graphs with five X trees were also put through round 1's `annw_dump` +
  `c21_single.py` (same cells) and through the K-level check `r2_hit.py` (36 of 36: ab(K) = tree + {z, u_j}, cd(K) unicyclic, at all X_j).
- **Result [computed: 1,204,737 graphs, 66,262,019 closed tuples].**
  - ab-only: five X trees in **36** tuples ((5,0) 12, (5,1) 21, (5,2) 3); at most four Y trees (308 tuples; (4,4) 6, (3,4) 30).
  - strict X × ab-tree Y: maximum total still 7 ((4,3) 1, (3,4) 5); (4,2) 4,847; no tuple with five strict X.
  - The (4,3) tuple is `..ETETETE.`: seven consecutive good states X Y X Y X Y X inside a closed tuple (E = strictly exact X, T = Y with
    ab one tree; `r2_pat.py`). The six (4,4) tuples are all `.TTTT.TTTT` (one bad X, one bad Y, five states apart).
  - Winding classes of the five X trees (`r2_types2.py`): 00011 in 21 tuples, 00111 in 15; at m = 15: 2 and 2. Never constant.
- **Counts by size (min-5, bb-free tuples), for the trend:**

  | m | 10 | 11 | 12 | 13 | 14 | 15 | 16 |
  |--|--|--|--|--|--|--|--|
  | tuples with 4 X trees | 4 | 11 | 38 | 239 | 1,134 | 5,083 | 21,255 |
  | tuples with 5 X trees | 0 | 0 | 0 | 0 | 0 | 4 | 36 |
  | tuples with 4 Y trees | 2 | 3 | 4 | 8 | 33 | 87 | 308 |
  | max (strict X + tree Y) | 6 | 6 | 6 | 6 | 6 | 7 | 7 |

## Cycle 34. Forest pruning for the exact-run counter

- **Idea.** In an annulus-exact X every one of the six pair graphs is a forest and every component meets the boundary [proved:
  ab one tree ⇒ cd one tree by duality on the sphere obtained by coning both rims (the cone triangles c p_4 p_0 and v r_3 r_4 are
  filled); ac two rim-to-rim trees ⇒ bd has χ = 2 and no cycle, because a bd cycle would be essential (cutting the ac trees) or would
  enclose an interior ac component; an interior-only component of any pair would be enclosed by a cycle of the complementary pair].
  So partial colourings with a bichromatic cycle can be dropped.
- **Test.** `r2_fast.c` = `l5.c` + this pruning; `r2_run_fast.sh`. Compared with `l4` for m = 10..13.
- **Result [computed].** Identical exact-X counts and identical (b, f) histograms: 1,387 / 3,831 / 14,502 / 54,525 exact X.
  But the running time is dominated by the number of labellings, not of colourings (m = 12: 32 s for 38 million labellings), so the
  gain is small. Not used further; the m = 16 run table is being completed with `l4` itself (cycle 28).
- **Verdict.** A second derivation of the exact-X counts of round 1 (m = 10..13); no speed-up worth having.

## Cycle 35–37. Pruned searches for "all five X_j" and "all five Y_j"

- **Tools.** `r2_tupf.c` = `r2_tup.c` + start state X_0 or Y_0 + forest pruning of the start state (ab and cd acyclic; or all six
  pairs) + the option "every X_j strictly exact". `r2_tupf2.c` adds all five rotations of the pentagon labelling (needed for free,
  non-closed sequences). `r2_tupf3.c` adds a greedy vertex order and closed-component pruning.
- **Validation [computed].** Without pruning, started at X_0 or at Y_0: the closed counts and both joint histograms of `r2_tup` for
  m = 10, 11, 12 are reproduced exactly (2,233 / 14,630 / 73,281). Pruned "five X trees": 0 at m = 14, **4 at m = 15** ((5,0) 1,
  (5,1) 3), as in the unpruned run. Pruned "five Y trees": 0 at m = 14, 15. `r2_tupf3` gives the same depth histograms as `r2_tupf`
  at m = 13 in all three modes.
- **Speed.** The pruning removes almost all leaves (m = 13, exact-X mode: 631,771 leaves instead of 10 million colourings) but not the
  time: the search tree has about 26 nodes per labelling whatever is pruned, and there are 14.9 million labellings at m = 13
  (392 million nodes). Cost per size step ≈ ×5.5. `r2_tupf3` is not faster. So m = 17 costs about 3 CPU-hours per mode.
- **"All five X_j strictly exact" (drops only the Y conditions of the target):** 0 closed tuples for m ≤ 16 (row 5 of the strict
  table is empty in the unpruned runs). Pruned runs m = 12, 13, 14 (ps = 0 only, so about one fifth of the free sequences are seen):
  free depth at most 8 states, i.e. X_0..X_3 strictly exact with arbitrary Y in between: 1, 23, 154 sequences.

## Cycle 36. Second implementation of round 1's free five-X sequences (`l5` mode 2)

- **Test.** `r2_run_free.sh` (`r2_tupf2`, pure steps, X_j ab one tree, Y_j boundary word only, all ps, both r directions).
- **Result [computed: min-5, m = 8..13].** Starts X_0 with five consecutive tree X states: 0, 0, 0, **2, 4, 26** for m = 8..13, and with
  Y_4 also boundary-right: 1, 1, 6. `l5` mode 2 (RUN lines with f ≥ 8, resp. f ≥ 9): 2, 4, 26 and 1, 1, 6. Identical.
  Longest for m = 8, 9, 10: four X states, as in round 1. All of them have dir = −1.
- **Verdict.** Round 1's single-implementation counts of cycle 24 are confirmed. (Round 1 quoted "2, 3, 11 sequences"; these are the
  same objects counted once per sequence instead of once per start.)

## Cycle 38. Y_j: FIVE ab trees at the Y states exist at m = 17

- **Test.** `r2_run_tupf_sl.sh 2 1 1 y5 29 128 2`: `r2_tupf`, start at Y_0, every Y_j must have ab one tree, unions allowed,
  `plantri -m5 -a 29` in 128 slices on 2 processes.
- **Result [computed: 62 of the 128 slices, 2,141,637 of the 4,412,031 graphs; the run was then stopped to free processes].**
  **Six closed tuples have ab one tree at all five Y_j**: (#X trees, #Y trees) = (0,5) once and (1,5) five times; patterns
  `.T.T.T.T.T` (1), `.T.T.T.TTT` (3), `.T.T.T.TET` (2). The graphs H have 29 vertices (G has 34), degrees 5^16 6^9 7^4 (two tuples),
  5^15 6^11 7^3, 5^16 6^10 7^2 8 (two tuples), 5^17 6^8 7^3 8. Lines in `r2_hits_y5_m17.txt` (X_0 first). None is close to the real target:
  only 1, 2, 2, 2, 2, 3 of the five Y_j are K-rigid.
- **Checks (`r2_hity.py`, `r2_chk13.py`).** All ten states proper with the right boundary words; every step is a switch on a union of
  ac components followed by the rename; the sequence closes; the Y formula of the oracle reproduces the Y states; counts by a separate
  union-find agree. At the K level (annulus + patch, patch colours z = d, u_j = c, u_{j+1..j+4} = a b a b) the ab graph of K and the
  cd graph of K are single trees at all five Y_j. `annw_dump` cannot be used here (its 32-bit words hold m ≤ 16).
- **Verdict.** **"The ab graph is never a single tree in all five Y_j" is refuted as well** (m = 17; it had held with 4 of 5 since
  m = 10). Both halves of round 1's localisation are now false; each needed about 10 and 7 more interior vertices than its
  "tight by one" example. What remains is only the conjunction (five exact X and five rigid Y in one tuple).

## Cycle 39. A last candidate law: "the winding class is never constant on four consecutive tree X states" — REFUTED

- **Idea.** In all closed tuples with four or five X trees seen so far (59 + 40) N changes inside every window of four.
- **Test.** `r2_run_free4.sh`, `r2_freeN.py`: free sequences of four consecutive tree X states (pure steps), min-5, m = 8..13.
- **Result [computed: 528 sequences].** Patterns 0011 (151), 1100 (189), 0110 (70), 1001 (65), 0001 (22), 0111 (10), 1000 (8), … and
  **0000 once** (m = 12). Five-state free sequences (32, m = 11..13): 00011, 00111, 01100, 11001, 00110, 01001, 01101; none constant.
- **Verdict.** Refuted as a law (1 of 528); constant stretches of four are only rare. Together with cycles 30–32: no winding
  quantity with a fixed sign, parity or bounded-constancy property survives.

## Cycle 40. Where the closed tuples stand at the level of the real target (perfect X and rigid Y, K level)

- **Test.** `r2_prof10.py`, `r2_prof10b.py`: K-level profile (all six pairs, annulus + patch) of all ten states of every dumped
  tuple. The dumps hold every closed tuple with at least 7 ab-tree states, hence every tuple with at least 7 K-good states
  [proved: a rigid Y has ab(K) and cd(K) connected through the rim, and a bichromatic cycle would enclose a component of the
  complementary pair; so both are single trees. Same for a perfect X].
- **Result [computed].** Largest number of K-good states (perfect X + rigid Y) in a closed tuple, min-5: 5 for m = 12, 13, 14;
  **7 for m = 15 and m = 16** (one tuple each: `PRPRP...PR` and `P...PRPRPR`, i.e. the run of seven closed up by three bad states).
  The three bad states are far from good: each has two to four rim-missing components, the largest with 7 to 12 vertices.
  The four m = 17 tuples with five Y ab trees (cycle 38) have only 1, 2, 2, 3 rigid Y and at most 3 K-good states.
- **Verdict.** At the level of the real target the best closed tuple has 7 good states of 10 (m = 15, 16); no near miss.

## Cycle 41. Coordinator's items: the crossing-free exact step, failure modes, the bits e_j

Source read as text only: ChatGPT's note `replication/avenues/repair_extensions/annulus/SIGNED.md` (unrefereed). Its `signed.py`
was not run. All numbers below are from my own code (`r2_e.py`, built on `r2_k.py`).

- **Definition used.** x_i = apex of the annulus face on p_i p_{i+1}. In a closed bb-free tuple its word is R_{i+2} or T_{i+1}
  (e_i = 0) or L_{i+2} or Q_{i+3} (e_i = 1) [computed: asserted on every tuple read, 90,679 tuples]. Equivalent single-state form
  [proved from the step rule, and asserted on 13,880 exact states]: **e_j = 1 iff x_j lies in S_j, the ac component of r_j at X_j**
  (the set switched by X_j → Y_j). In an exact X_j this is the same as: the bd tree path from r_{j+1} reaches p_{j+1} before p_j.
- **Claim (3) of the note: confirmed.** H = the m = 10 graph of `c19_m5_8_11.out` (pattern `C.DDD.e.CC`), c = 16, v = 10, s = 1 carries
  exactly one closed tuple; its K-good states are X_0, X_2, Y_2, X_3, X_4, Y_4 (`PnsnPRPnPR`), e = 10000, and the six bd trunks of
  X_2, Y_2, X_3 are r_3 p_2 / r_1 i0 i4 p_0, r_4 p_2 / r_1 p_4, r_4 p_3 / r_2 i5 i8 p_1: pairwise disjoint interiors. The four other
  states have ab = tree + unicyclic component, as the note says. The note's lift table (first trunk of X_j ends at p_{j+e_j}, of Y_j at
  p_{j−e_{j−1}}) holds at every K-good state of every tuple read (m = 10..12: 1,734 X and 1,288 Y states; no exception).
- **Crossing-free exact steps are common [computed].** Exact whole steps X_j Y_j X_{j+1} inside closed tuples with all six trunks
  interior-disjoint: 4 of 11 (m = 10), 8 of 23 (m = 11), 28 of 109 (m = 12); in the dumps of m = 13..16: 8 of 29, 5 of 41, 9 of 33,
  32 of 178. So trunk crossings are no obstruction; agreed with the note.
- **Failure modes of "ab is one tree" [computed: all closed tuples, m = 12; 73,281 tuples, 366,405 X states].** Failing X_j: 94.1 %
  have NO rim-to-rim cd component, i.e. ab contains a cycle around the centre (mode s); 2.5 % have both rim-to-rim but an enclosed
  extra component (m); 0.3 % have no rim-to-rim ab (n); 2.8 % are ab trees failing in another pair (t); 0.3 % perfect.
  Failing Y_j: the opposite mode, 96.5 % have NO rim-to-rim ab component (cd cycle around the centre; the ab component of p_j is cut off).
  In the 55 tuples with four X ab trees (m = 8, 10, 11, 12) the one failing X_j: mode s in 43 (ab has 1 to 3 components, one or two
  cycles), m in 7 (a second ab component inside one cd cycle), n in 5.
- **Is the failing position determined by the e-pattern? No.** Of those 55 tuples 37 have e = 00000, so e carries no position at all.
  When exactly one e_i = 1 (14 tuples) the failing state is always X_{i+1}; the same in the m = 16 dump (58 of 58). The m = 11 tuples
  with two ones (4) have them at j+1, j+2. Overall e = 00000 in 84 % of all closed tuples (m = 12: 61,898 of 73,281).
- **Does "at most 4 exact X_j" follow from a count on e? No.** Tuples with four perfect X and e = 00000 exist (m = 10, 11, 12, 16), and
  the 40 tuples with five X ab trees (m = 15, 16) have e = 00000 (30) or two ones (10). With e ≡ 0 every nominal crossing term of the
  note vanishes, and the obstruction (whatever it is) is still there.
- **Two single-state guesses, refuted.** "X_j perfect ⇒ e_{j−1} = 0": holds for m ≤ 15 (about 1,900 perfect X), fails at m = 16
  (3 of 328). "Y_j rigid ⇒ e_j = 0": fails at m = 12 (25 of 936).

## Cycle 42. Candidate from the e bits: "in an exact whole step both first trunks end at p_j" — REFUTED at m = 14

- **Idea (direction 2 / 4).** In the closed tuples, two consecutive perfect X_i, X_{i+1} never had e_i = 1 (371 pairs, m = 8..16
  dumps, and 136 of 136 at m = 12). Single-state form, usable on free runs: **(E1) if X_j, Y_j, X_{j+1} are exact then the bd tree
  path from r_{j+1} in X_j ends at p_j, not at p_{j+1}** (e_j = 0). Its mirror image (r_k ↔ r_{2−k}, p_k ↔ p_{4−k}, c ↔ d, time
  reversed): the apex of p_{j−1} p_j is not in the ad tree of r_{j+3} at X_{j+1}, i.e. the first bd trunk of Y_j also ends at p_j.
  If true, a closed exact cycle would have e ≡ 0 and only the rows "available positions: none" of the SIGNED.md case list survive.
- **Test.** `r2_e1.py` (own annulus-level stepping, boundary words asserted at every state), on every exact X colouring with f ≥ 2
  (`r2_run_ex.sh`, EX lines of `l4`, dir = −1) for m = 10..13, and on the RUN lines (runs ≥ 4) for m = 14, 15, 16.
- **Result [computed].**

  | m | pairs X_0, X_1 (with Y_0) exact | e_0 = 1 | mirror bit = 1 |
  |--|--|--|--|
  | 10, 11, 12 | 63 + 146 + 566 = 775 (all pairs) | 0 | 0 |
  | 13 | 2,155 (all pairs) | 0 | 0 |
  | 14 | 232 (runs ≥ 4 only) | **2** | 2 |
  | 15 | 650 (runs ≥ 4 only) | **5** | 6 |
  | 16 | 1,825 (runs ≥ 4, 522 of 768 slices) | **17** | 13 |

  Not vacuous for m ≤ 13: e = 1 at 17 % of all exact X (2,356 of 13,880 for m = 10..12).
  Smallest counterexample (m = 14, run X_0 Y_0 X_1 Y_1, e_0 = 1, e_1 = 0, so both first trunks of X_0 and X_1 end at p_1):
  `RUN 4 (b=0 f=3) m=14 c=21 v=3 dir=-1 s=0 ps=3 pdir=1 col=dbabcabacdbcdcadcdacadab H: 26 bcdef,afghijkc,abklmd,acmne,adnopf,aepgb,bfpqrh,bgrsi,bhstj,bituk,bjulc,ckuvwm,clwnd,dmwoe,enwxqp,eoqgf,gpoxyr,gqysh,hryti,isyzvuj,jtvlk,lutzw,lvzxonm,owzyq,qxztsr,tyxwv`
- **Also refuted on the way.** "(L) X_j exact and e_j = 1 ⇒ Y_j not rigid": true in the closed tuples of m = 11 (16 of 16), false on all
  exact X: Y_j is K-rigid in 28 / 51 / 245 cases with e_j = 1 (m = 10, 11, 12; `r2_L.py`).
- **Verdict.** REFUTED (holds on all 2,930 pairs for m ≤ 13, fails from m = 14). For the SIGNED.md line: an exact whole step with the
  nominal inversion e_j = 1, e_{j+1} = 0 exists, so that term cannot be excluded locally either.

## Cycle 43. What the best tuples are made of, and where the generic failure sits

- **Test.** `r2_words.py` (words in the R, P, Q, J, T, A, C, L, M notation of the twin_paths note), `r2_fail.py`.
- **Result [computed].** The closed tuples with most K-good states use only the word families P, Q, R, T and at most one J:
  m = 15 (7 good): P 5, Q 3, R 3, T 3, J 1; m = 16 (7 good): P 4, Q 4, R 4, T 3, J 1; m = 12 (5 good): P 3, Q 4, R 4, T 1. No A, C, L, M.
  The shifts are unbalanced (m = 15: P1 P1 P2 P2 P3, Q0 Q0 Q1, R2 R3 R3, T2 T2 T4).
  Generic failure, all closed tuples of m = 11: a failing X_j (mode s, 68,006 states) has its ab cycle hugging the inner pentagon
  (inner cd component = {p_{j+4}, p_j}) in 53 % and hugging the outer rim in 54 %; a failing Y_j (mode n, 69,725 states) has p_j
  isolated in ab (the cd cycle runs through the fan of p_j) in 74 %. So in a typical closed tuple the failure is at a rim.
  In the two 7-good tuples it is not: the cut-off component has 5 to 7 annulus vertices (cycle 40).
  The two 7-good annuli are not one object grown by a vertex: after rotating by two positions their word lists differ by
  P_0 → Q_4 + R_0, but no contraction of an edge of the m = 16 annulus gives the m = 15 annulus (`r2_split.py`: all contractions
  of an interior vertex, all rotations and reflections of the rims; 0 matches). The run of 7 found by the run counter at m = 16
  lives on the same annulus as the 7-good closed tuple (as at m = 15).
  None of the best annuli has a 5-cycle that separates the rims and uses an interior vertex (`r2_sep.py`: the 40 five-X-tree
  tuples, the six five-Y-tree tuples, the two 7-good tuples; they have 1 to 7 separating 6-cycles). So these objects are not stacks
  of thinner annuli glued along pentagons, and a transfer-matrix search over pentagon-to-pentagon pieces would miss them.
- **Verdict.** Descriptive only. The same three-state failure signature (Y: ab of p_j cut off + a small ac component; X: cd of the
  inner pentagon cut off + three single vertices; Y: ab cut off + one ad vertex) occurs in both 7-good tuples (m = 15 and m = 16).

## Cycle 28. Exact runs at m = 16 (exhaustive, min-5)

- **Test.** `plantri -m5 -a 28` in 768 slices: 458 slices with round 1's `l4 1 0` (`r2_run_m16.sh`, `r2_run_m16b.sh`), the other 310
  with `r2_fast 1 0 0 4 -1` (same run definition, forest pruning, dir = −1 only; validated against `l4` for m = 10..13 in cycle 34;
  `r2_run_m16c.sh`, `r2_run_m16d.sh`). `r2_agg16.py`. All 1,204,737 graphs are covered (the slice totals add up to that number).
- **Result [computed: exhaustive for H of minimum degree 5, m = 16].** No closed run of 10. Longest run **7** (one run, on the annulus
  of the 7-good closed tuple of cycle 40). Its first state:
  `RUN 7 (b=0 f=6) m=16 c=4 v=27 dir=-1 s=4 ps=2 pdir=1 col=dbabcabacdcddbcacbcacdabda H: 28 bcdef,afghc,abhijd,acjke,adklf,aelmngb,bfnoph,bgpqrsic,chstj,citkd,djtule,ekuvmf,flvwn,fmwog,gnwxyp,goyqh,hpyzr,hqz{|s,hr|ti,is|ukj,kt|{vl,lu{xwm,mvxon,owv{zy,oxzqp,qyx{r,rzxvu|,r{uts`
  Runs counted once each:

  | m | runs of 4 | runs of 5 | runs of 6 | runs of 7 | longest |
  |--|--|--|--|--|--|
  | 15 (round 1) | 579 | 34 | 0 | 1 | 7 |
  | 16 | 2,076 | 171 | 1 | 1 | 7 |

  Two of the 171 runs of 5 are Y X Y X Y (round 1 had seen odd runs only of the form X … X). All 4,670 RUN lines have dir = −1.
  The exact-X totals of the two programs are not comparable (`l4` also counts the other orientation) and are not quoted.
- **K-level check (`r2_k.py`) of all 518 lines with a run ≥ 5:** the K-level run equals the annulus run in 458 and is longer by one
  state in 60 (30 before, 30 after); never shorter; every step pure.
- **Verdict.** The longest exact run does not grow from m = 15 to m = 16 (7 states), while the number of runs of 5 grows fivefold.

## Cycle 44. Identity tuples at m = 17 (exhaustive, min-5)

- **Test.** `r2_run_tup16.sh 64 2 29`, `r2_run_tup17b.sh`, `r2_run_tup17c.sh` (the same `r2_tup 0 1 0 7` on the 64 slices of
  `plantri -m5 -a 29`, three runners in different slice orders), `r2_agg.py`; all 1,201 dumped tuples re-evaluated by `r2_chk13.py`
  (1,201 of 1,201 agree) and profiled at the K level by `r2_prof10.py`. About 60 minutes on 2 to 4 processes.
- **Result [computed: 4,412,031 graphs (the full plantri count), 362,764,723 closed tuples].**
  - ab-only: five X trees in 128 tuples ((5,0) 19, (5,1) 84, (5,2) 23, (5,3) 2); **five Y trees in 7 tuples** ((0,5) 1, (1,5) 6),
    which contains the 6 found by the pruned search of cycle 38 in its 62 slices; no tuple has five of one kind and more than
    three of the other.
  - strict X × ab-tree Y: **still at most four strictly exact X** ((4,0) 1, (4,1) 34, (4,2) 18,812, (4,3) 1: 18,848 tuples);
    largest total still 7 ((4,3) 1, (3,4) 10).
  - K level: the largest number of K-good states is again **7 of 10, in exactly one tuple** (`PRPRPRP...`: X_0..X_3 perfect,
    Y_0..Y_2 rigid; H has 29 vertices, degrees 5^14 6^13 7^2, c = 17, v = 0, s = 1; line in `data/tup_u_m5_29_hits.txt`).
    Its three bad states Y_3, X_4, Y_4 have the signature of cycle 43 (Y: ab of p_j cut off + an ac component; X: cd of the inner
    pentagon cut off + ab, ac, ad components; Y: ab cut off + an ad component), now with larger pieces (5 to 9 vertices).
- **Verdict.** The guess of the first draft of the summary ("five exact X should appear near m = 17") is NOT borne out: the number of
  tuples with four strictly exact X grew fourfold (4,877 → 18,848) and none has five. At the level of the real target the frontier
  has now stood at exactly 7 of 10, with exactly one tuple per size, for three sizes in a row (m = 15, 16, 17).

## Round 2: summary and assessment

Scope words as in round 1: "min-5" = H of minimum degree 5 (`plantri -m5`), a sub-class of the real class; exhaustive statements below
are exhaustive for that sub-class only. Counts of closed tuples are for tuples without two consecutive b (the others cannot be
realised by union steps; cycle 29). Mirror images are covered by the argument of round 1 (cycle 15) for mirror-invariant counts.

**1. Verification of round 1 (direction 1): confirmed, with one bug found.**
- m = 10 counterexample to L1′: confirmed at the K level by code that shares nothing with round 1 (profiles of Y_{−1}, X_0, Y_0, X_1
  = 0, 1, 0, 1 rim-missing components). Run of 7 at m = 15: confirmed, 4 of 4 lines. Over 185 run lines the K-level run is never
  shorter than the annulus run (equal 164, longer by one 21) (cycle 26).
- "At most 4 of 5" statistics and ab-only counts: reproduced cell by cell by a second implementation at the colouring level for
  m = 6, 8..12, and the closed-tuple counts for m = 0..13 after removing the bb tuples (cycle 29). Free five-X sequences of `l5`
  mode 2: identical counts (cycle 36). Exact-X counts of `l4`: reproduced by `r2_fast` for m = 10..13 (cycle 34).
- Bug: `c4_frontier.py` counts a rigid Y only if its winding type is defined (undercount at m = 13); conclusions for m ≤ 13 stand.

**2. What fell in round 2.**

| statement | status | first failure |
|--|--|--|
| ab never a tree at all five X_j of a closed tuple | false | m = 15 (4 tuples; 36 at m = 16) |
| ab never a tree at all five Y_j of a closed tuple | false | m = 17 (7 tuples) |
| at most 6 of 10 states good (strict X, ab-tree Y) | false | m = 15 (7 of 10) |
| winding class N_j changes inside every four tree X states | false | m = 12 (1 free sequence of 528) |
| X_j perfect ⇒ e_{j−1} = 0;  Y_j rigid ⇒ e_j = 0 | false | m = 16 (3 of 328);  m = 12 (25 of 936) |
| X_j exact, e_j = 1 ⇒ Y_j not rigid | false | m = 10 (28 cases) |
| X_j, Y_j, X_{j+1} exact ⇒ e_j = 0 (first trunks end at p_j) | false | m = 14 (2 of 232), after 2,930 of 2,930 for m = 10..13 |

**3. What still stands (finite evidence only).**
- No closed tuple has five strictly exact X_j: at most 4, exhaustive min-5 for m ≤ 17 (362,764,723 closed tuples at m = 17).
  Tuples with four strictly exact X: 2, 1, 3, 65, 466, 1,636, 4,877, 18,848 for m = 10..17.
- Best closed tuple at the level of the real target (perfect X + rigid Y, K level): 5 of 10 for m = 12..14, 7 of 10 for
  m = 15, 16, 17, each time in exactly one tuple, each time a run of seven consecutive states closed by three bad ones.
- Longest exact run (free, not closed): 4, 4, 5, 5, 5, 7, 7 states for m = 10..16 (exhaustive; cycle 28).
- No closed exact cycle for m ≤ 17.

**4. Assessment.** Direction 2 asked for a quantity with a fixed sign per exact step. None exists at the ab-only level (closed
sequences with five X trees, and with five Y trees, exist), and none of the finer candidates survived: each partial statement was
tight ("one short") over a range of sizes and then failed 3 to 10 size steps later. Two statements behaved differently in the last
exhaustive step and are the only things I would still call candidates: (a) **at most four strictly exact X_j in a closed tuple**
(m ≤ 17; the four-exact count grows fourfold per size, 18,848 at m = 17, and still no fifth, whereas for tree X the fifth appeared
when the four-tree count was about 5,000); (b) **at most 7 K-good states of 10**, attained by exactly one tuple at each of
m = 15, 16, 17, always as one run of seven closed by three bad states with the same failure signature. Both are finite evidence
on the min-5 sub-class only, and (b) has a single implementation.

**5. Most promising lead and next step.** The unique 7-good tuple per size. Three sizes in a row give one object each, with the same
shape (four perfect X and three rigid Y in a row, then Y, X, Y bad with the inner ab / cd part cut off by a cycle around the centre).
Next step: (i) put the three annuli side by side (words, the cut-off components, the separating 6-cycles; `r2_prof10b.py`,
`r2_words.py`, `r2_sep.py` print all of it) and decide whether they are one family; (ii) run m = 18 exhaustively with the same
code (`plantri -m5 -a 30`, about 16 million graphs; roughly 5 times the m = 17 cost, i.e. about a day on 4 idle processes) to see
whether a fourth member appears and whether "four exact X" survives; (iii) only then try to prove (a), which needs the ac and ad
conditions, not ab alone.

**Single-implementation results of round 2 (not cross-checked):** the K-good frontier counts (`r2_prof10.py`; the 7-good tuples
themselves were checked by `r2_chk13.py`), the e-bit statistics (`r2_e.py`, `r2_e1.py`, `r2_L.py`), the failure-mode percentages.

# Round 3

15 Dec 2026 (late afternoon), Claude (Fable 5.2 subagent). Same rules: no commit or push, `python -I`, C via WSL gcc, at most 4 compute
processes. New files are prefixed `r3_`; bulk outputs are in `data/` (not committed). Nothing from ChatGPT folders or `oracle_dec14/src`
was run. Cycle numbers continue from round 2. The headline and the summary of round 3 are at the END of this section.

## Cycle 46. The K-level defect D of a closed tuple; parity classes; correction of round 2's "5 of 10 for m = 12–14"

- **Definition.** For a state of a closed tuple let defect = number of bichromatic components (six pairs) of K = annulus + patch that
  miss the rim, minus the standard pair {z, u_j} at an X state. A state is K-good iff its defect is 0. D = sum over the ten states,
  G = number of K-good states. A solution is a closed tuple with D = 0.
- **Formula [proved].** K is a triangulated disk with a 5-rim, so E = 3V − 8 and Σ_pairs (c − b_1) = 3V − E = 8 (c = components,
  b_1 = cycle rank of a pair graph). Cone the rim with a new vertex w: Alexander duality on the sphere for the partition
  {x, y} | {the other two colours, w} gives b_1(pair) = number of rim-missing components of the complementary pair. Hence
  **defect = Σ_pairs c − 8 (− 1 at an X state) = total cycle rank of the six pair graphs (− 1)**, and D = Σ_states Σ_pairs c − 85.
- **Test.** `r3_tup.c` (= `r2_tup.c` with 64-bit masks, the patch, the defect count by direct flood fill, the bad-state mask
  histogram; MODE 1 / 2 read explicit annuli), `r3_run_tupD.sh`, `r3_run_tupD4.sh`, `r3_maskrun.sh`, `r3_mask.py`. The closed-tuple
  counts reproduce `r2_tup` exactly (all annuli m = 0..7: 12, 4, 86, 284, 2,006, 19,935, 156,471; min-5 m = 8..15: 137, 398, 2,233,
  14,630, 73,281, 385,364, 2,228,912, 12,283,004). The defects are computed a second time in Python by the formula above
  (`r3_ws.py`): identical on every dumped tuple compared (m = 12 and m = 15 dumps).
- **Result [computed: exhaustive, all annuli (H of minimum degree ≥ 4) m ≤ 7; min-5 m = 8..15].**
  - **Parity.** In every closed tuple the ten defects are all odd or all even, never mixed (0 mixed of 15.2 million tuples; also 0
    of 1,688 over ALL triangulations, minimum degree 3, m ≤ 4). About
    half of the tuples are odd (m = 15: 6,034,725 odd, 6,248,279 even); the 12 tuples of m = 0 are `1111111111`. A solution is even.
  - **D ≥ 8 everywhere.** Smallest D: 10 (m = 0, odd class), then in the even class 12 (m = 3), 10 (m = 5, 7), 8 (m = 10, once),
    10 (m = 11, 12), 8 (m = 13, once), 10 (m = 14), **8 (m = 15: 12 tuples)**. For m = 16, 17 the dumps of round 2 contain every tuple
    with G ≥ 7, so D ≤ 6 does not occur there either.
  - **Three bad states in a row.** In every even tuple (7.7 million; m ≤ 7 all annuli, m = 8..15 min-5) the longest cyclic run of
    bad states is ≥ 3; it is the block Y_j X_{j+1} Y_{j+1} except in 45 tuples where it is X Y X.
  - Shapes with G ≥ 6: the block with defects 2, 2, 2 or 2, 4, 2, plus (for G = 6) one more bad Y three or four steps away with
    defect 2: `0222000200` (D = 8), `4200020002` (D = 10); the G = 7 tuples of m = 15, 16, 17 are the block `2 4 2` alone (D = 8).
    So within this range lowering the X defect of the block from 4 to 2 is always paid by a new bad Y (+2): D stays ≥ 8.
  - **Correction of round 2 (cycle 40, summary 3).** The largest number of K-good states in a closed tuple is **6 for m = 10..14**
    (and already 6 at m = 5 and 7 for all annuli), not 5: round 2 read it off dumps that are complete only for G ≥ 7. The values
    7 at m = 15, 16, 17 (one tuple each) stand.
- **Verdict.** D ≥ 8, the parity classes and "three bad states in a row" are the sharpest forms of the trade-off in the exhaustive
  range. They are finite-size statements: see cycle 49.

## Cycle 47. Direction 1: the three 7-of-10 annuli are not one family under local operations; they are isolated points

- **Test.** `r3_g.py` (graph moves on the labelled annulus: edge flips, insertion and removal of a degree-5 vertex; canonical form
  with labelled rims), `r3_nb.py` (exact evaluation of every neighbour by `r3_tup` MODE 2: all closed tuples of the annulus, all five
  relative rotations of the rim), `r3_dd.py` (word-level neighbours of the tuple itself).
- **Result [computed].** Each of the three annuli carries exactly ONE closed tuple (the 7-good one).

  | m | flips: neighbours / with any closed tuple / best (D, G) | insertions | removals |
  |--|--|--|--|
  | 15 | 18 / 3 / (14, 0) | 41 / 1 / (28, 0) | 21 / 1 / (28, 0) |
  | 16 | 16 / 5 / (18, 0) | 40 / 2 / (20, 0) | 14 / 0 |
  | 17 | 26 / 12 / (14, 0) | 46 / 8 / (18, 0) | 8 / 1 / (20, 0) |

  No neighbour has a closed tuple with even one K-good state. At the word level (tuple kept, graph changed) the m = 15 tuple
  admits 3 flips (ΔD = +6, +6, +10), no recolouring of a vertex and no insertion of a vertex at all (no 10-string is compatible
  with any pentagon of the annulus). Word families (round 2): P5 Q3 R3 T3 J1, P4 Q4 R4 T3 J1, P3 Q6 R6 T1 J1.
- **Verdict.** No: the m + 1 annulus is not the m annulus plus a vertex (also not after one flip), and no single local operation
  keeps the tuple. The three objects share only the shape of the failure (block Y X Y with defects 2, 4, 2).

## Cycle 48. Direction 2 as briefed (local search / annealing) is not a usable instrument — measured, not run blind

- **Test.** `r3_ws.py` (word-level search: state = annulus + one 10-string per vertex; 46 valid strings; moves flip / recolour /
  insert / remove with the exact edge rule; incremental D; self-test with full recount and validity after every move),
  `r3_anneal.py`, `r3_dd.py`; graph-level landscape by `r3_nb.py`.
- **Result [computed].** Word level: of 3,000 random move attempts 1–2 % are admissible, and at low-D tuples every admissible move
  raises D by 6 to 20 (annealing from the m = 12 tuples with D = 10: 3,400–7,400 admissible moves, 6–28 accepted, no improvement).
  Graph level: cycle 47 (almost every neighbour has no closed tuple at all). Both landscapes are needles; the validation required by
  the brief (rediscover a 7 from random annuli) cannot succeed with single moves, so no long annealing run was made.
- **Verdict.** Dead as specified. Replaced by an exact method that does not walk between annuli: cycle 49.

## Cycle 49. The frontier search: closed tuples with a prescribed set of good states, for ALL sizes m at once

- **Idea.** Local search fails because good tuples are isolated; exhaustive search by size stops at m = 17. But the conditions are
  transfer-like. K = annulus + patch is a triangulated disk containing the patch disk D_0 (z, u_i, p_i), and 2-balls are extendably
  shellable, so K is built from D_0 by adding triangles on the boundary cycle (the "frontier"): N = a new vertex on a frontier edge,
  E = an ear (the edge f_{i−1} f_{i+1}; f_i becomes interior). A closed tuple is one of 46 10-strings per vertex with a pairwise edge
  rule (cycle 48; the two rules are exactly "ten union steps that close up"). For a set T of states that must be K-good, all that
  the future needs to know about a partial disk is: the cyclic sequence of strings on the frontier, and for every t ∈ T and every
  colour pair the partition of the frontier vertices into components. N never closes a cycle. E is rejected iff the new edge closes
  a bichromatic cycle at some t ∈ T (the standard cd 6-cycle of an X state is built into the start state) or a component of f_i at
  some t ∈ T loses its last frontier vertex (it could never reach the rim). Target: frontier = (r_0, …, r_4). The state space for
  frontier length ≤ LMAX is finite, so the search DECIDES, for every size m at once: "is there an annulus that can be shelled from
  the patch with frontier ≤ LMAX and carries a closed tuple whose states T are all K-good?" No degree condition is imposed (an
  optional one exists: MIND = 5 = minimum degree 5 in G = K + v).
- **Tools.** `r3_dp.py` (Python, 0–1 BFS, exact smallest m), `r3_dp.c` (same moves in C, depth first), `r3_dp2.c` (vertex-completion
  moves: complete the fan of one frontier vertex with new vertices, then its ear; complete for the same disks because a frontier
  vertex inside an innermost chord pocket has no chord; states expanded in order of cost, or depth first with a hash-only visited
  set), `r3_replay.py` (rebuilds graph and tuple from a move list), `r3_dpval.py`.
- **Validation [computed].**
  - `r3_dp.py` = `r3_dp.c` = `r3_dp2.c` on the small cases (single-state masks: smallest m = 3 for X_0 at LMAX 8 and = 9 for Y_0 at
    LMAX 7; all ten states: unreachable for LMAX ≤ 9 in the N / E version, 266,106 states; unreachable for LMAX ≤ 8 in the
    vertex-completion version, 8,221 states).
  - **Against exhaustive enumeration, both directions:** `r3_tup` on ALL triangulations with m ≤ 3 (`plantri -a 12..15`, 2.8 million
    graphs, 220 closed tuples) gives the complete list of bad-state masks; for 235 sets T (all singles, all pairs, the good sets of
    every mask, their subsets and one-state extensions, 150 random sets) the frontier search with MMAX = 3 says "reachable" exactly
    when a tuple with T good exists: **235 of 235 agree (65 reachable, 170 not).**
  - Every positive answer is constructive: the move list is replayed by `r3_replay.py` and the finished graph is checked by code
    that knows nothing of the search (cycle 50).
- **Verdict.** A working exact instrument for "exists at larger m?". Its limit is the frontier length, not m.

## Cycle 50. RESULT: a closed tuple with TEN good states of ten exists (m = 985, frontier ≤ 9, minimum degree 4)

- **Test.** `r3_dp2 gggggggggg LMAX` (all ten states K-good, no degree condition).
- **Result [computed].** LMAX = 7: unreachable (221 states). LMAX = 8: unreachable (8,221 states). **LMAX = 9: the rim is REACHED.**
  The first witness (depth-first run with cost cap 999, found after 8.45 million states) has m = 999 interior vertices;
  move list in `r3_witness_m999_moves.txt`. Greedy reduction (`r3_reduce.py`: delete an interior vertex of degree ≤ 6 and
  retriangulate its link, strings unchanged, keep only if D stays 0) removes the 12 vertices of degree 3 and two more and then
  stops: **m = 985, G = K + v has 1,002 vertices, 3,000 edges, minimum degree 4** (degrees 4^112 5^498 6^208 7^81 8^43 …, two
  pentagon vertices of degree 73 and 88). Stored in `r3_witness_m985.json` (rotation system of G, ids 0 = v, 1–5 = r_k, 6–10 = p_k,
  11–15 = u_k, 16 = z; one 10-letter string per vertex = its colours at X_0, Y_0, …, X_4, Y_4).
  String families used (round 2's notation): P, Q, R, T, J and also L and M (the 7-of-10 tuples used no L, M).
- **Verification of the witness (m = 999 and m = 985), four independent ways.**
  1. `r3_ws.py` (Python, Σ components − 85 on the finished graph): simple triangulation, edge rule on every edge, **D = 0, all ten
     defects 0.**
  2. `r2_k.py` (round 2's K-level code, real R-step in Tait form; shares nothing with round 3): X_0 is K-perfect, the run of good
     states is unbounded in both directions (40 steps each way, the limit; every step pure, R⁻¹R = id asserted), **R^20 = id, the
     20 colourings R^0..R^19 are distinct**; on the annulus the orbit has period 10 and equals the ten stored states.
  3. Own worklist over all Kempe switches (six pairs, every component) in K = G − v, colourings modulo colour permutations
     (`r3_verify.py`, `r3_verify2.py`): **the Kempe class of X_0 has exactly 20 colourings and every one is bad** (the five
     neighbours of v carry all four colours).
  4. The same closure with `canon_t` and `kempe_nbrs` of `annulus20/chk.py` (its source exec'ed without `main()`, as
     `annulus20/chk_ctl.py` does; `r3_chk20.py`, `r3_verify2.py`): **class size 20, bad-only**, the same 20 colourings as in 3.
  `chk.py`'s own main loop (all colourings of K) and `annulus20/ctl` (≤ 40 vertices) cannot be run on a graph of this size; check 4
  uses chk.py's Kempe code on the one class that matters. `r3_verify2.py` also checks from the stored rotation system alone that G is
  a simple triangulation of the sphere (every dart in a triangle, E = 3V − 6, 2V − 4 triangles) and that v has degree 5.
- **What it is and what it is not.** It is a planar triangulation G with a degree-5 vertex v, the patch (z with five neighbours of
  degree 5) far from v, and a Kempe class of 20 colourings of G − v none of which extends to v: a closed length-8 tuple with five
  perfect X and five rigid Y. It is NOT in the class of the exhaustive searches (H of minimum degree 5): it has 112 vertices of
  degree 4, hence separating 4-cycles, and it is very long and thin. Whether a solution with minimum degree 5 exists is cycle 51.

## Cycle 51. Reduction of the witness: minimum degree 5, 5-connected, and H internally 6-connected (m = 724; also m = 623, 636)

- **Idea.** The 112 vertices of degree 4 of the m = 985 witness all have an opposite pair a, c of link vertices with EQUAL strings
  (112 of 112). So: delete the degree-4 vertex x and identify a with c (strings unchanged everywhere), keep the step iff the result is
  a simple triangulation with D = 0. This creates vertices of degree 3 or 4, which are removed in turn (a cascade).
- **Tools.** `r3_reduce2.py` (identification + deletion sweeps), `r3_reduce3.py` (adds the diamond fold: never applies),
  `r3_reduce4.py` (worklist cascade), all with a full recount of D after every step. NOTE: the cyclic orders stored by `r3_ws.py` are
  correct only up to reversal at each vertex (found by `r3_indep.py`, whose first version traced faces and failed on the 7-of-10
  control as well); the reducers were corrected to allow reversed orders, the library's flips and counts never used the orientation.
- **Result [computed].**
  - first witness: m = 999 → 985 → 638 (one vertex of degree 4 left) → **623 with minimum degree 5** (`r3_witness_m623.json`,
    G of 640 vertices). G is 5-connected (no separating triangle, no separating 4-cycle, networkx node connectivity 5); it has two
    separating pentagons with 106 and 107 vertices on the smaller side, so H is not internally 6-connected.
  - second witness (same search, random order of strings, seed 1; `r3_pipe.sh`): m = 999 → 997 → **724, minimum degree 5**
    (`r3_witness_m724.json`, **G of 741 vertices, 2,217 edges**; degrees 5^475 6^124 7^53 8^39 9^20 … 46). `r3_hcheck.py`:
    G has node connectivity 5, no separating triangle, no separating 4-cycle; its separating induced 5-cycles are the 475 links of
    degree-5 vertices and the patch pentagon p_0..p_4. **H = G with the patch contracted to c (736 vertices) has minimum degree 5, no
    separating cycle of length ≤ 4, and every separating 5-cycle isolates one vertex: H is internally 6-connected**, deg c = deg v = 5,
    dist(c, v) ≥ 3. So this witness lies in exactly the class of the exhaustive searches (and of the refereed "smallest solution"
    constraints), only at a size far beyond them.
  - third witness (seed 2): m = 999 → **636, minimum degree 5** (`data/r3_pipe_c999_d0_s2_b.json`; not verified beyond D = 0).
- **Verification of m = 623 and m = 724** (each): `r3_verify2.py` checks 0–3 as in cycle 50 (simple sphere triangulation; `r2_k.py`:
  (40, 40, True), R^20 = id, 20 distinct colourings; own worklist: Kempe class of X_0 in G − v has 20 colourings, all bad; chk.py's
  `canon_t`/`kempe_nbrs`: the same 20). In addition **`r3_indep.py`, which shares no code with anything else** (reads only the
  rotation system and the strings; orientation-free triangulation test, V − E + F = 2, `networkx.check_planarity`; properness of the
  ten colourings; closure of colouring 0 under single Kempe-chain switches from scratch): class size 20, every member has four
  colours around v, all ten stored colourings are in it. **Negative control**: the same two programs on the 7-of-10 tuple of m = 15
  give a class of 3,928 colourings that is NOT bad-only, and R^20 ≠ id.
- **In-search degree condition.** The frontier search with the degree-5 condition built in (MIND = 5) found nothing: LMAX 9, 20 million
  states (cost cap 999), and LMAX 10, 30 minutes — both stopped unfinished, so this says only that the built-in condition makes the
  depth-first search much harder, not that it excludes anything. The route that works is search without it, then reduce.

## Cycle 52. Why the solutions are rigid: every state is a "six forests, eight trees" colouring; polygon folds are impossible

- **Fact [proved, from cycle 46's formula].** defect(state) = Σ_pairs c − 8 (X: − 9) where c counts the components of the two-colour
  subgraphs of K. So in a solution every one of the ten colourings of K (m + 16 vertices) has all six two-colour subgraphs FORESTS
  with only eight trees in total (nine at X, counting {z, u_j}), each tree reaching the rim. Measured on the m = 724 witness, every
  state: ab 1 (+1 at X), cd 1, ac 2, bd 1, ad 2, bc 1. The eight trees are fixed by the boundary words; the interior, however large,
  adds none. This is the two-sided reading of "perfect/rigid": no two-colour cycle anywhere, no enclosed component anywhere.
- **Consequence, tested.** Try to shorten a witness by deleting a vertex x of degree 5 and identifying two link vertices a, c at
  link distance 2 with equal strings (711 clean candidates in the m = 623 witness; `r3_reduce5.py`): **every one of the 535
  degree-5 candidates gives D = 10 exactly**, one new defect per state. Reason: removing x splits the tree of x's colour with the
  colour of b (+1 component, x had two such neighbours), and a, c already lie in one tree of the pair (their colour, third colour),
  so the identification closes a cycle instead of merging two trees. With one or two trees per pair this is the generic case.
  So the reductions that work are exactly those that remove padding (vertices of degree ≤ 4); after that the witness is locally
  rigid, like the 7-of-10 tuples of cycle 47. Shorter solutions have to come from the search, not from surgery.

## Cycle 53. How small can m be? Not settled

- Cost-ordered (exact) frontier search at LMAX 9, no degree condition: 16.8 million states at cost 40 and about 1.2 million new
  states per cost level, 8.6 GB; stopped by me (memory; a second machine job is running). An earlier copy died at 21 GB without
  output. So the exact minimum at width 9 is out of reach of this implementation (about 500 bytes per queued state).
- Depth-first with a cost cap finds witnesses only close to the cap (the walk is long because the search wanders, not because the
  solution must be long): cap 999 → m = 999 three times in three runs (6.4–8.5 million states each). Caps 80 and 150: state space
  under the cap exhausted without a witness (1.8 and 6.0 million states), but that mode keeps each state once at its first cost,
  so it is NOT a proof that m ≤ 150 is impossible at width 9. Caps 250, 400 and width 10 with cap 300: see the summary below for
  what had finished when the round ended.
- Restricted alphabet (new vertices only from families P, Q, R, T, J, the ones used by the 7-of-10 tuples; option FAMILIES of
  `r3_dp2.c`): no witness in 15 million states at width 9 (stopped, inconclusive). All three witnesses use L and M (25–35 and 16–23
  vertices).
- Width: LMAX 7 and 8 are exhausted (221 and 8,221 states, unreachable), so every solution has a shelling frontier of length ≥ 9
  somewhere [computed; the completeness of the vertex-completion moves is argued in cycle 49 and validated only against the
  exhaustive enumeration at m ≤ 3 (235 of 235 test sets agree); the m = 4 validation was stopped unfinished].

## Cycle 54. Shortening a witness by local re-search along its path: m = 999 → about 100, G of 117 vertices, fully verified

- **Idea.** A depth-first witness is long because the search wanders (cycle 53), so its path s_0 → s_1 → … → s_n in the state space
  should have short cuts. From the current state run a small cost-ordered search (radius R new vertices, at most NLIM expansions)
  and look for a LATER state of the path (recognised by the search's canonical state hash, so up to rotation) that is reached more
  cheaply than along the path; take the best saving, continue from the state actually reached, repeat to the rim; iterate until
  nothing changes. `r3_short.c` (one witness), `r3_short2.c` (many witnesses at once: every stored state carries its cost-to-go, the
  descent may splice segments of different witnesses), drivers `r3_shortloop.sh`, `r3_shortall.sh`, `r3_s2run.sh`, `r3_pipe4.sh`
  (depth-first search with a cap and a seed, then shortening). The output is only a move list; it is replayed and verified from
  scratch, so a bug in the shortener cannot produce a false witness.
- **Result [computed].** Seconds per witness. First run: m = 400 → 107 with 12 short cuts and 19,884 expansions (one of them:
  path index 1 → 82, saving 77 vertices). After iteration (R 10, NLIM 3,000, width 9): the six witnesses of caps 999 / 400 end at
  m = 202, 177, 168, 276, **100**, 116; caps 350 (three seeds): 105, 102, 95. The m = 100 witness needs NO reduction: it has minimum
  degree 5 as it stands.
- **The m = 100 witness** (`r3_witness_m100.json`, move list `r3_witness_m100_moves.txt`): **G has 117 vertices, 345 edges, degrees
  5^60 6^33 7^12 8^3 9^8 12^1**; pentagon degrees 9, 9, 7, 12, 7, rim degrees 7, 6, 9, 6, 9. `r3_hcheck.py`: G is 5-connected (node
  connectivity 5, no separating triangle or 4-cycle; separating 5-cycles: the 60 vertex links and the patch pentagon); **H (112
  vertices) is internally 6-connected, minimum degree 5, deg c = deg v = 5, dist_H(c, v) = 3** (a pentagon vertex is adjacent to a rim
  vertex). All five checks pass: `r3_ws.py` D = 0; `r2_k.py` (40, 40, True), R^20 = id, 20 distinct colourings; own worklist:
  class of 20, bad-only; chk.py's Kempe code: the same 20; `r3_indep.py` (no shared code): sphere triangulation, planar by
  networkx, ten proper colourings with four colours around v, Kempe class of colouring 0 = 20 colourings, all with four colours
  around v.

## Cycle 55. Smaller witnesses: m = 69, 67, 64 (G of 81 vertices), all with minimum degree 5 and H internally 6-connected

- **Test.** `r3_pipe4.sh`: depth-first search with cap 300 / 350 and several seeds, then the shortening loop; then larger local
  budgets on the best (`r3_short … 9 16 150000`, and one search of 2.5 million expansions with radius 30 from the start state,
  options NLIM0 / KBIG of `r3_short.c`); `r3_short2` over all 68 move lists at width 10 (no splice found).
- **Result [computed].** Cap 250, seed 1: no witness (13.3 million states, incomplete mode). Cap 300: seeds 1, 2, 3 → m = 69, 106, 81
  after shortening; cap 350: 105, 102, 95, 94. Best chain: cap 300 seed 1: m = 300 → 108 → 93 → 83 → 69 → (radius 16) 67 →
  (radius 30 from the start, one short cut "path index 0 → 24, saves 3") **64**. Each of 69, 67, 64 has minimum degree 5 as found.
- **The m = 64 witness** (`r3_witness_m64.json`; plain text with edge list and the ten colourings: `r3_witness_m64.txt`; move list
  `r3_witness_m64_moves.txt`; m = 67 likewise): **G has 81 vertices, 237 edges, degrees 5^40 6^25 7^8 8^5 9^2 10^1**; pentagon
  degrees 7, 8, 7, 10, 7; rim degrees 5, 7, 9, 6, 9; string families P 16, Q 20, R 14, T 6, J 5, L 2, M 1. G is 5-connected (node
  connectivity 5; no separating triangle or 4-cycle; separating 5-cycles: 40 vertex links and the patch pentagon). **H = annulus + c
  + v has 76 vertices, minimum degree 5, is internally 6-connected, deg c = deg v = 5, dist_H(c, v) = 3.** All checks pass on m = 64
  and on m = 67: D = 0 (`r3_ws.py`); `r2_k.py` (40, 40, True), R^20 = id, 20 distinct colourings; own worklist: Kempe class of X_0 in
  G − v = 20 colourings, bad-only; chk.py's `canon_t` / `kempe_nbrs`: the same 20; `r3_indep.py` (no shared code): triangulation of
  the sphere, planar, ten proper colourings, class of colouring 0 = 20, all with four colours around v.
- **Not done.** (a) The exact minimum of m: 64 is a local optimum of the shortening, not a lower bound; nothing excludes solutions
  in the range m = 15..63 except the exhaustive searches at m ≤ 17 (round 2) and whatever the parallel census job covers.
  (b) `annulus20/chk.py`'s own main loop and `annulus20/ctl` enumerate ALL colourings of K and are limited to 40 vertices; K has 80.
  The class that matters was closed with chk.py's Kempe code instead. (c) No human-readable description of the 81-vertex graph.

## Round 3: summary and assessment

**HEADLINE. A length-8 annulus with a closed tuple of TEN good states of ten EXISTS. Smallest found: m = 64 interior vertices: a planar
triangulation G with 81 vertices, minimum degree 5, 5-connected, with a degree-5 vertex v such that one Kempe class of G − v has
exactly 20 colourings and none of them extends to v (five perfect X, five rigid Y, period 20). The capped graph H (76 vertices) is
internally 6-connected with minimum degree 5, i.e. the witness has every property the refereed constraints require of a smallest
solution (it is not claimed to be smallest). Five checks (cycle 55); two of them, `r3_indep.py` and the Kempe code of
`annulus20/chk.py`, share nothing with the search or with each other. If the coordinator's translation holds, this is a counterexample to the degree-5 case of
Tilley's conjecture; I have not checked that translation, only the combinatorial statement above.**

How it was found, in order (cycles 46–55):
1. Defect D of a closed tuple = number of rim-missing two-colour components in K over the ten states = Σ components − 85; solution
   ⇔ D = 0 (cycle 46). Exhaustive for m ≤ 15 (min-5): D ≥ 8 always, the ten defects have one parity, even tuples have three bad
   states in a row. These looked like laws; they are small-size effects (at m = 64, D = 0).
2. Direction 1: the three 7-of-10 annuli (m = 15, 16, 17) are NOT one family; each carries one closed tuple and has no good
   neighbour under flips / degree-5 insertions / removals (cycle 47).
3. Direction 2 as briefed (annealing) is dead: the landscape is needles (cycle 48). Correction to round 2: best K-good count for
   m = 10..14 is 6, not 5.
4. Replacement for direction 2: the frontier search (cycle 49), a transfer-matrix style search over shellings of K from the patch,
   state = strings on the frontier + component partitions for the ten states. It decides reachability for all m at once at bounded
   frontier length. Width ≤ 8: no solution at any m. Width 9: solutions (cycle 50).
5. First witness m = 999 (depth-first, min degree 3) → reductions → min degree 5 at m = 623 / 724 / 636 (cycle 51) → shortening
   along the path (cycle 54) → m = 100 → new seeds and larger local searches → m = 64 (cycle 55).
6. Structure (cycle 52): in a solution every one of the ten colourings of K has all six two-colour subgraphs forests, eight trees in
   total; this is why local surgery on a solution fails (every polygon fold gives D = 10 exactly) and why the 7-of-10 tuples are
   isolated.

Trade-off law or repair? Repair. The three bad states of the 7-of-10 tuples are not forced by a trade-off; the parity statement
(all ten defects of one parity) survives as a true invariant in all data, the bounds D ≥ 8 and "three bad in a row" do not.

Witness files (outside `data/`): `r3_witness_m64.json` / `.txt` / `_moves.txt`, `r3_witness_m67.*`, `r3_witness_m100.*`,
`r3_witness_m724.json`, `r3_witness_m623.json`, `r3_witness_m638.json`, `r3_witness_m985.json`, `r3_witness_m999_moves.txt`.
To re-check one: `python -I r3_indep.py r3_witness_m64.json` (self-contained, seconds), `python -I r3_verify2.py …` (r2_k, own
worklist, chk.py code), `python -I r3_hcheck.py …` (connectivity of G and H), `python -I r3_replay.py r3_witness_m64_moves.txt`.

Caveats. (i) Positive results are constructive and re-verified from the graph; the hash-collision and completeness caveats of the
frontier search touch only the negative statements (width ≤ 8; "no witness under cap 150 / 250"). (ii) The completeness of the
vertex-completion moves was validated against exhaustive enumeration only at m ≤ 3. (iii) The stored cyclic orders in the JSON are
neighbour cycles up to reversal at each vertex, not a consistent orientation. (iv) m = 64 is not claimed minimal.

Most promising lead: the minimum m and a readable form of the solution. Next step: an exact cost-ordered frontier search with a
compact state (no stored path, 4-bit partition labels, disk-backed buckets) at widths 9–11 with the bound m ≤ 64, to find the true
minimum and all solutions there; independently, an outside check of `r3_witness_m64.txt` by a program that shares nothing with this
folder, and a comparison with the parallel census job (orders 28–31), which bounds the minimum from below.

Addendum to cycle 55 (end of round 3). Further attempts on the m = 64 witness, none improving it: a second radius-30 search from
the start (2 million expansions); a local search of 250,000 expansions from EVERY state of its path (option NEAR of `r3_short.c`,
8.4 million expansions in all); `r3_short2` over 81 move lists at width 10. More seeds: cap 300 seeds 4, 5 → no witness, 88; cap 350
seeds 15, 16 → 155, 104. So m = 64 is a stable local optimum of this method; the spread of the other end points (81 … 276) says
the method depends strongly on the starting witness, so 64 should not be read as close to the minimum. Shape of the m = 64 annulus:
a pentagon vertex is adjacent to a rim vertex (pentagon–rim distance 1), the interior vertices lie at distance ≤ 5 from both
boundaries, 21 of the 46 strings occur. All round-3 processes were stopped at the end.

# Round 4

15 Dec 2026 (evening), Claude (Fable 5.2 subagent). Same rules: no commit or push, `python -I`, C via WSL gcc, at most 4 compute
processes. New files are prefixed `r4_`; bulk outputs are in `data/` (not committed). Nothing from ChatGPT folders or
`oracle_dec14/src` was run (AUDIT2.md and LONGER.md were read as text). Cycle numbers continue from round 3. Tags as before:
[proved] (argued here, unrefereed), [computed: scope], [guess]. The summary of round 4 is at the END of this section.
Mid-round the coordinator changed the priority (referee of the 81-vertex witness: it is 5-connected but NOT internally 6-connected,
the patch pentagon p_0..p_4 separates six vertices): the question "is there a bad-only class in an INTERNALLY 6-CONNECTED
triangulation?" is cycles 61–63 and comes first in the summary.

## Cycle 56. The exact cost-ordered frontier search (`r4_fs.c`) and what it has excluded

- **Tool.** `r4_fs.c` = `r3_dp2.c` with the same moves (`stepN`, `stepE`, `macro` are copied unchanged) and the same canonical hash, but
  compact queue records (strings + three 4-bit partition labels per (state, frontier vertex): 153 bytes at width 9 instead of 1.6 KB),
  no stored path (a table hash → (smallest cost, parent hash); the witness is rebuilt at the end by re-expanding along the parent
  chain and is printed in the old format for `r3_replay.py`), an admissible bound (one new vertex for every rim string not on the
  frontier), and HMODE (degree conditions of the exhaustive enumerations: H = annulus + c + v of minimum degree d).
  Check: on six masks at widths 8 and 9, `r4_fs` and `r3_dp2` report the same smallest m and the same numbers of states and
  expansions (e.g. `gggg......` width 8: m = 12, 237,024 states, both); a witness printed by `r4_fs` replays (`r3_replay.py`).
- **Completeness of the vertex-completion moves [proved; stated in full because round 3 only sketched it].** Let K be a
  triangulated disk whose boundary is the rim, D ⊊ K a subdisk (union of triangles, boundary a simple cycle F = the frontier) that
  contains the patch. A *chord* is an edge of K outside D joining two vertices of F that is not an edge of F. (i) Rim vertices
  r_i, r_{i+2} have incompatible strings, so the rim has no chord in K. (ii) If F has a chord, take one whose pocket (the region
  outside D bounded by the chord and an arc of F, not containing the rest of D) is minimal; the arc has an inner vertex a; a has no
  chord, and a is an interior vertex of K (its star is D-side plus pocket-side). (iii) If F has no chord and D ≠ K then some frontier
  vertex a is not on the rim (otherwise F would be the rim by (i)). In both cases every neighbour of a outside D other than its two
  frontier neighbours is a vertex not in D, so "complete the fan of a with new vertices, then cut the ear at a" is a legal move and
  gives a larger subdisk with simple boundary. By induction every K is reached. Hence for given LMAX the search decides exactly:
  "is there a solution that has such a shelling with every frontier (after a completed move) of length ≤ LMAX", and, being
  cost-ordered, returns the smallest m among those. It does NOT bound m over all widths: an annulus with m interior vertices can need
  a frontier up to about m + 5. A hit may be a non-simple complex in principle (an ear could duplicate an interior edge); every hit
  is therefore replayed and checked for simplicity. Negative answers are safe on that side (non-simple complexes only add states).
- **Runs [computed], all ten states good.**

  | width (LMAX) | degree condition | result | states |
  |--|--|--|--|
  | 9 | none | see the summary (the run was still going when this was written; the final line is in `data/r4_fs_L9_M63_d0.*`) | |
  | 10 | none | no solution with m ≤ 9; stopped by me at 13.7 million states (growth ×1.2 per level; hopeless to m = 63) | 13.7 M |
  | 9 | minimum degree 5 in G | no solution with m ≤ 16; stopped by me at 25 million states | 25 M |

## Cycle 57. Validation of the frontier search against exhaustive enumeration at m = 5..13 (not only m ≤ 3)

- **Test.** `r4_val.py`, `r4_valall.sh`. Round 3's exhaustive runs (`r3_tup` on `plantri -m5`, all triangulations of minimum degree 5)
  give for every m the complete list of bad-state masks of closed tuples; I added the missing small orders (n = 12, 14..19, i.e.
  m = 0, 2..7: `data/r3_mask_m5_*.txt`; closed tuples exist at m = 0, 5, 6, 7). For a set T of states the smallest m with a closed
  tuple whose states T are all K-good is read off these lists and compared with the smallest m returned by
  `r4_fs MASK 9 M 5 LOGTAB 1` (width 9, H-degree mode). Unlimited width is not usable here: at LMAX 14 the start state alone has
  3.2 million children (fans of up to 9 new vertices), so the comparison also tests whether width 9 suffices at these sizes.
- **Trap found and fixed.** The first run reported 2 disagreements of 40 at M = 11, both "search finds m = 11, exhaustive has none".
  The object found is real (replayed: simple triangulation, H internally 6-connected, 23 vertices, defects 4 2 0 0 2 0 0 0 0 2).
  Cause: plantri lists one triangulation of each mirror pair and `r3_tup` uses one orientation, so the exhaustive mask lists are
  complete only up to the reflection t → −t (X_j ↔ X_−j, Y_j ↔ Y_−j−1); the found mask is the mirror image of `x..yxy....`, which is
  in the list. `r4_val.py` now closes the expected masks under the reflection as well as the five rotations.
- **Result [computed].** See the summary for the final counts (runs: min-5 M = 11 and M = 13 at width 9; min-4 M = 7).

## Cycle 58. Direction 2: a Z_5-SYMMETRIC length-8 witness (m = 85, G of 102 vertices) and its sector table

- **Idea.** The boundary strings satisfy string(r_k+1)[t] = string(r_k)[t − 2], likewise p, u, z. So look for solutions invariant
  under the rotation σ of order 5 about z with string(σx)[t] = string(x)[t − 2]. Then state t is K-good iff state t − 2 is, so only
  X_0 and Y_0 have to be followed, and the frontier is a cycle of length 5ℓ whose strings repeat with period ℓ up to the shift.
  A move is a whole orbit (five new vertices, or five ears). Complete for symmetric K [proved]: a σ-invariant subdisk D ⊊ K has a
  shelling triangle (new vertex on a frontier edge, or ear); its orbit can be added at once; for ℓ = 1 an ear orbit would need the
  five chords a_k a_k+2 outside D, impossible in the plane, and for ℓ ≥ 2 the five ears are disjoint triangles.
- **Tool.** `r4_sym.c` (cost = number of new orbits; cost-ordered, parent table, witness as a move list on the full frontier in
  the old format), `r4_symrun.sh`.
- **Result [computed].**

  | largest period ℓ (frontier 5ℓ) | result | states |
  |--|--|--|
  | 2, 3, 4 | no symmetric solution of any size | 5; 64; 15,318 |
  | 5 | **solution, smallest m = 85** (17 interior orbits) | 1,969,775 (12 s) |
  | 6, m ≤ 80 | none | 40,011,218 |

  So the smallest Z_5-symmetric solution with period ≤ 6 (frontier ≤ 30) has m = 85.
- **The witness** (`r4_witness_sym_m85.txt` plain format, `.json`, `_moves.txt`): G has 102 vertices, 300 edges, degrees
  5^52 6^25 7^10 8^15, minimum degree 5; all five pentagon vertices have degree 8, all five rim vertices degree 6.
  `pi_verify.py`: closed-surface triangulation, Kempe class of colouring 0 of G − v has size 20, all with four colours on the link of
  v, all ten stored colourings in it. `r3_indep.py`: the same (sphere, planar by networkx, class 20, bad-only). `r3_replay.py`:
  D = 0. `r4_i6c.py`: 5-connected, the only separating 5-cycle that does not isolate a single vertex is the patch pentagon
  (6 | 91), as in the 81-vertex witness.
- **Sector table** (`r4_desc.py`, which also VERIFIES that σ is an automorphism of K and shifts every string by one index j).
  Vertex = orbit[sector k], k mod 5; the string of orbit[k] is the listed string shifted by k indices j; neighbours are listed
  for the sector-0 vertex (add k for sector k). 21 orbits: z, u, p, 17 interior, r. Rings by distance from z: 1, 5, 5, 15, 25, 30, 15, 5.

  ```
  orbit string at X_0 Y_0 .. X_4 Y_4 | deg in G | dist to z / rim | neighbours of the sector-0 vertex
  z   adadadadad | 5 | 0 / 7 | u[0] u[1] u[2] u[3] u[4]
  u   bcdbcadbca | 5 | 1 / 6 | p[0] z u[1] p[4] u[4]
  p   dbcdbcadbc | 8 | 2 / 5 | 1[0] 4[0] u[0] p[1] u[1] 1[4] 2[4] p[4]
  2   caaadbcadb | 7 | 3 / 4 | 1[0] 3[0] 7[0] 9[0] 4[1] 6[1] p[1]
  1   adbcaadbca | 5 | 3 / 5 | 2[0] 3[0] 4[0] p[0] p[1]
  4   bcaadbcaad | 6 | 3 / 5 | 1[0] 3[0] 5[0] 6[0] p[0] 2[4]
  7   bcdbcadbcd | 8 | 4 / 3 | 2[0] 3[0] 5[0] 8[0] 9[0] 10[4] 12[4] 13[4]
  9   dbcdbcadbc | 8 | 4 / 3 | 10[0] 11[0] 2[0] 7[0] 6[1] 8[1] 13[4] 14[4]
  3   dbcdbcadbc | 5 | 4 / 4 | 1[0] 2[0] 4[0] 5[0] 7[0]
  5   cdbcadbcdb | 5 | 4 / 4 | 3[0] 4[0] 6[0] 7[0] 8[0]
  6   dbcdbcadbc | 5 | 4 / 4 | 4[0] 5[0] 8[0] 2[4] 9[4]
  11  cdbcdbcadb | 6 | 5 / 2 | 10[0] 12[0] 16[0] 9[0] 14[4] 17[4]
  12  aaaaaaadbc | 6 | 5 / 2 | 10[0] 11[0] 13[0] 15[0] 16[0] 7[1]
  14  caaadbcadb | 5 | 5 / 2 | 13[0] 15[0] 17[0] 11[1] 9[1]
  10  bcdbcdbcad | 5 | 5 / 3 | 11[0] 12[0] 9[0] 7[1] 8[1]
  13  dbcdbcdbca | 5 | 5 / 3 | 12[0] 14[0] 15[0] 7[1] 9[1]
  8   aaaadbcaaa | 5 | 5 / 4 | 5[0] 6[0] 7[0] 10[4] 9[4]
  16  dbcdbcdbca | 7 | 6 / 1 | 11[0] 12[0] 15[0] 17[0] r[0] r[1] 17[4]
  17  adbcaaadbc | 6 | 6 / 1 | 14[0] 15[0] 16[0] 11[1] 16[1] r[1]
  15  bcdbcdbcad | 5 | 6 / 2 | 12[0] 13[0] 14[0] 16[0] 17[0]
  r   aadbcaadbc | 6 | 7 / 0 | 16[0] r[1] 16[4] 17[4] r[4]
  ```
  (z and u strings are the folded 10-letter forms of round 3; in the true 20 colourings z runs a d b c.) This is the readable
  form: 21 lines; a hand check has to (i) check the edge rule on the 60 edge orbits and (ii) follow the eight trees of X_0 and of
  Y_0 through the 101 vertices; the other eight states are rotations.
- **Infinite family: not established.** I did not look for a repeating unit (a cycle in the state graph of the frontier search
  that can be inserted any number of times); the non-symmetric witnesses of round 3 (m = 64, 67, 100, 623, 724, 999) come from
  depth-first paths that visit every state once and contain no repeated state by construction. [guess] the symmetric state graph
  at period 5 (2 million states) has such cycles; finding one is a small job (search from a state on the m = 85 path back to
  itself) and would give an explicit family m = 85 + 5k·c.

## Cycle 59. Direction 3: sizes, and two trivial facts about several pentagons [proved]; the per-vertex search was not finished

- **Counts [computed, transfer matrix `r4_count.py`].** For the 81-vertex witness, G − v has 4,094,849,300 colourings up to colour
  names: 2,074,695,020 good (extend to v) and 2,020,154,280 bad (ratio bad/good 0.974). So the Kempe classes of G − v cannot be
  listed by storing all colourings (about 100 GB), and (a) "all classes and their sizes" was NOT computed. What is known: the
  class of 20; every other class was not examined.
- **Tool for (b), not finished.** `r4_bo.c` finds all bad-only classes at a degree-5 vertex w without storing colourings: every
  member of a bad-only class is "locked" (word a b a c d on the link of w, the bc-component of the b vertex contains the c vertex and
  its bd-component the d vertex; all other switches keep four colours on the link), so it enumerates locked colourings only
  (depth-first from the link, cutting a branch when one of the two chains is sealed) and closes each under Kempe switches until a
  good or unlocked colouring appears. On the 81-vertex witness at w = v the first of the five word positions had not finished after
  about two minutes; the run was stopped when the priority changed. So (b) "do the other 39 degree-5 vertices of the same G have
  bad-only classes" is OPEN.
- **(c) Two pentagons at once: yes, trivially, if separating triangles are allowed [proved].** Let A, B be triangulations, glued
  along a facial triangle t (3-sum Γ). If a path in Γ − w between two vertices of A leaves A it leaves and re-enters through t, whose
  vertices are pairwise adjacent; so every two-colour component of a colouring of Γ − w meets A − w in ONE two-colour component or
  not at all. Hence restriction to A − w maps Kempe classes of Γ − w into Kempe classes of A − w. Take A = B = a witness, t a face
  away from v in each: a colouring of Γ − v_A that restricts to the bad-only class on A − v_A exists (B is 4-colourable, permute
  its colours to agree on t), and its whole class is bad at v_A; the same for v_B. So Γ has bad-only classes at two degree-5
  vertices. The same lemma is used in cycle 60.
- **"All degree-5 vertices": trivially yes without a degree condition [proved].** Putting a vertex of degree 3 into a face
  (a, b, c) changes no Kempe class (its colour is forced; in each of its three pair graphs it is a leaf). Doing this in one face at
  every degree-5 vertex other than v (a face not containing v) raises all those degrees: the result is a triangulation whose ONLY
  degree-5 vertex is v, and G − v still has the bad-only class of 20. So the question is meaningful only with minimum degree 5
  (then at least 12 vertices of degree 5) and, for the four-colour theorem, internal 6-connectivity. That version is OPEN; a
  two-hole frontier search (two closed tuples on one graph, e.g. two ADJACENT degree-5 vertices sharing one centre, final frontier
  the 6-cycle around the edge) is possible in principle (each vertex carries a pair of words) but was not attempted.

## Cycle 60. Direction 4: bad-only classes of 40 and 80 by gluing a small triangulation into a face (separating triangle)

- **Idea.** By the lemma of cycle 59, gluing a triangulation T into a face t of a witness gives classes that project into the
  class of 20; the fibre is a set of colourings of T with t fixed. T with P(T, 4)/24 = k colourings up to names: k = 4 the
  octahedron, k = 3 the snub disphenoid (8 vertices, degrees 4^4 5^4), k = 2 a 9-vertex triangulation (4^3 5^6) (`r4_gadget.py`,
  plantri n ≤ 9).
- **Result [computed: `r4_glue.py`, `r4_glueall.py`, class closed by `pi_verify.py`; 81-vertex witness, face z u_0 u_1].**
  octahedron: one class of **80**, bad-only (`data/r4_g4.txt`, 84 vertices). Snub disphenoid: a class of **40**, bad-only
  (`r4_class40_gadget3.txt`, 86 vertices; with another face of the gadget only 20). k = 2 gadget: 20 (two classes of 20). No
  class of 60 appeared with these three gadgets. All of these have a separating triangle and are products "20 × fibre"; they are
  NOT new R-cycle types. A 5-connected class larger than 20 was not found and not searched for (the frontier method follows
  exactly the 20-state profile).

## Cycle 61. NEW PRIORITY: 20-state classes with a GENERAL centre (no patch assumed): the search `r4_gen.c`

- **Setting (from `oracle_dec14/AUDIT2.md` §§1–3 and `repair_extensions/annulus/LONGER.md`, read as text).** A 20-state class on
  K = G − v: 20 colourings X_0, Y_0, …, X_9, Y_9. Every vertex has a 20-letter word, closed under the step rule a → d | a,
  c → a | d, b → c, d → b, with [w_j = d] = [w_j+5 = d] at the X times. I generate these: **268 words**, as in AUDIT2 §2, and the
  centre word (ab)^5 (rotor a d b c) has exactly **10 neighbour words** (U_0..U_4, V_0..V_4), as in AUDIT2 §2 property (3).
  Edge rule: proper at all 20 times, and two adjacent a/c vertices take the same branch. Profile: at every Y time all six pair
  graphs are forests whose components all meet the rim; at X_j the same except that exactly one ab component S_j misses the rim and
  cd has exactly one cycle. S_j is the set of vertices whose word differs at X_j and X_j+5 ("flipping" at j): two adjacent ab
  vertices flip together because both colourings are proper, so the flipping set is a union of ab components that miss the rim.
  The all-length-8 case is S_j = {z, u_j} (the patch). Internal 6-connectivity needs something else: some S_j larger, or deg z > 5.
- **Symmetric form.** Rotation σ of order 5 about a vertex with word(σx)[t] = word(x)[t + 8] (20 times; this is round 4's
  "t − 2" for 10-periodic strings). The fixed vertex has a word of period 4; with the d-rule only the two centre words qualify, so
  the fixed vertex IS the centre z. The 20 times fall into four orbits; X_0, Y_0, X_1, Y_1 are followed.
- **Tool.** `r4_gen.c`: start = z with a σ-invariant link (all sequences of neighbour words of period ℓ0: 5 links for deg z = 5
  (one up to rotation), 10 for deg z = 10, 45 for 15, 105 for 20); orbit moves as in `r4_sym.c`; at an X time ONE closure of a cd
  cycle and ONE death of an ab component whose last frontier vertex flips at that time are allowed, nothing else; optional
  minimum degree 5 (MIND); NOPATCH: accept only if a vertex outside the star of z flips or deg z > 5, and prune a state in which
  S_0 has died as {z, u_0} (exact: any later flipping vertex would be a second dead ab component); NOPENT (cycle 62).
  `r4_greplay.py` rebuilds G and the TWENTY colourings from the printed words and writes the plain format; `r4_i6c.py` (own code,
  no shared code) tests internal 6-connectivity: minimum degree 5, no separating 3- or 4-cycle, every separating 5-cycle isolates a
  single vertex (it reproduces the referee's finding on the 81-vertex witness: exactly one offending pentagon, the patch, 6 | 70).
- **Validation [computed].** (i) Without NOPATCH and without a degree condition, period ≤ 5: the smallest solution has
  |V(G)| = 102 (8.1 million states), exactly the size of the Z_5-symmetric length-8 witness of cycle 58 found by the special-purpose
  `r4_sym.c` (patch built in, 10-letter strings, two followed states). Two programs with different alphabets, start states and
  profile rules agree. (ii) Periods ≤ 3 and ≤ 4: no solution at all (275 and 59,722 states). (iii) Every hit below was closed
  from scratch by `pi_verify.py`: class of exactly 20, all bad, all 20 listed colourings in it.

## Cycle 62. Results of the general search: two non-patch classes, both reducible to the patch; the internally 6-connected case

- **Hit 1, no degree condition, NOPATCH** (`data/r4_gen_l5_p1.txt`, `data/r4_gen_l5_p1_w.txt`): |V(G)| = 107, deg z = 10, but
  five link vertices of z have degree 3: the patch with a degree-3 vertex in each face z u_i u_i+1 (cycle 59's stacking). Class
  of 20 confirmed by `pi_verify.py`. Trivial.
- **Hit 2, minimum degree 5, NOPATCH, deg z = 10** (`r4_witness_z10_132.txt`, moves `r4_witness_z10_132_moves.txt`;
  36.8 million states): **G has 132 vertices, 390 edges, degrees 5^66 6^30 7^20 8^15 10^1, minimum degree 5, deg z = 10; the five
  trees S_j have 16 vertices each and all five cuts have length |Γ_j| = 68** (`r4_core.py`); z and five vertices of degree 7 lie in
  all five trees. `pi_verify.py`: closed-surface triangulation, **Kempe class of exactly 20, every member with four colours on the
  link of v, all 20 listed colourings in it.** `r4_i6c.py`: no separating 3- or 4-cycle (5-connected), but **two separating
  pentagons**, both σ-invariant: one with five U-type words (31 vertices inside) and one with the five p-words (36 inside).
  So this is the Z_5-symmetric length-8 witness in which the single vertex z has been replaced by a 31-vertex disk inside the
  pentagon u_0..u_4: LONGER.md's "all U" pentagon, which that note says can be replaced by a wheel. It is the first 20-state class
  that is NOT all-length-8 (cuts of length 68), it is 5-connected with minimum degree 5, and it is NOT internally 6-connected.
- **NOPENT.** In a σ-symmetric K an edge x–σx gives a σ-invariant 5-cycle around z, i.e. a separating pentagon unless it is the rim
  or the link of z. Such an edge arises only when an ear orbit takes the frontier from period 2 to period 1. NOPENT forbids
  that except onto the rim. (It does not exclude separating pentagons made of several orbits; those are tested afterwards by
  `r4_i6c.py`.)
- **Result for the internally 6-connected question: see the summary** (runs deg z = 5 and deg z = 10, minimum degree 5, NOPATCH,
  NOPENT, period ≤ 5; they were still running when this was written).

## Cycle 63. RESULT: a bad-only class of 20 in an INTERNALLY 6-CONNECTED triangulation (137 vertices; a second one with 152)

- **Test.** `r4_gen 5 999 29 1 0 DEGZ 5 1`: Z_5-symmetric, frontier period ≤ 5 (frontier ≤ 25), NOPATCH, minimum degree 5, NOPENT,
  cost-ordered (first hit = fewest vertices under these conditions), deg z = 5 and deg z = 10 as two runs.
- **Result [computed].**
  - **deg z = 5: first hit |V(K)| = 136, G = K + v with 137 vertices** (53.8 million states, 44.5 million expansions; nothing with
    |V(K)| ≤ 131). Files: `r4_witness_i6c_137.txt` (plain format: edges and the 20 colourings X_0, Y_0, …, X_9, Y_9; vertex 0 = v,
    1..5 = rim, 6 = z), `r4_witness_i6c_137_moves.txt` (start link and orbit moves with explicit 20-letter words).
    G: 137 vertices, 405 edges, degrees **5^42 6^65 7^30**, deg z = 5, deg u_i = 6, rim degrees 7. The five trees S_j have 18
    vertices each, all five cuts have length |Γ_j| = 72 (not 8), 51 vertices have a non-periodic word. Six vertices carry a centre
    word and lie in all five trees: z (degree 5) and one orbit of five "twin centres" of degree 6 at distance 2 from z
    (winding 0; i6c_theory/NOTES.md §3 mentions them).
  - **deg z = 10: first hit |V(K)| = 151, G with 152 vertices** (56.0 million states; nothing with |V(K)| ≤ 146):
    `r4_witness_i6c_152.txt`, `r4_witness_i6c_152_moves.txt`; degrees 5^56 6^60 7^30 8^5 10^1, |S_j| = 23, |Γ_j| = 102.
- **Verification of both, three programs that share no code with the search and none with each other.**
  1. `pi_verify.py` (the PI's): closed-surface triangulation, Euler characteristic 2, deg v = 5, the 20 listed colourings are proper
     and distinct up to names, **Kempe class of colouring 0 of G − v has exactly 20 members, every member has four colours on the
     link of v (none extends), all 20 listed colourings are in it.**
  2. `r4_i6c.py`: minimum degree 5; no separating 3-cycle, no separating 4-cycle; among all 5-cycles the separating ones are exactly
     the links of the degree-5 vertices (42 of 852 for the 137-vertex graph; 56 of 956 for the other), each isolating ONE vertex:
     **internally 6-connected: True.** Control: the same program finds the patch pentagon (6 | 70) in the 81-vertex witness, as the
     referee did, (6 | 91) in the symmetric 102-vertex one, (6 | 56) in the 67-vertex one, and two pentagons in hit 2 of cycle 62.
  3. `r4_indep20.py`: own Kempe closure by union-find: class of 20, all with four colours on the link of v, 20 of 20 listed
     colourings inside; networkx 3.6.1: planar, E = 3V − 6, minimum degree 5, **node connectivity 5**; 5-cycles enumerated by
     `networkx.simple_cycles(length_bound=5)`: the separating ones all isolate a single vertex, none other: **internally
     6-connected: True.**
  Why testing cycles suffices [standard]: in a plane triangulation a minimal vertex cut induces a cycle; G has no cut of size ≤ 4,
  so a 5-cut is minimal and is the vertex set of a 5-cycle.
- **What it is.** A planar triangulation G that is internally 6-connected (5-connected, and every separating 5-cycle is the link
  of a degree-5 vertex), with a degree-5 vertex v such that one Kempe class of G − v consists of exactly 20 colourings none of
  which extends to v. It is not of the all-length-8 type (no patch: deg u_i = 6, all cuts 72). So the internally-6-connected form
  of the statement "no bad-only Kempe class at a degree-5 vertex" is also FALSE, if the coordinator's translation of Tilley's
  conjecture is right (I checked the combinatorial statement only). G is 4-colourable; this says nothing against the four-colour
  theorem, only against proving it by Kempe moves at one fixed degree-5 vertex.
- **Sector table of the 137-vertex witness** (`r4_gdesc.py`, which VERIFIES that σ is an automorphism of K and that
  word(σx)[t] = word(x)[t + 8]): z + 27 orbits; the only orbits adjacent to their own rotation image are u (link of z) and r (rim).
  Full table in `data/r4_gdesc_137.txt` and reproduced here (X-word = colours at X_0..X_9; M = the indices j of the trees S_j
  containing the vertex; Y colours follow from the rule Y_j = b if w_j = d, c if w_j = b, d if w_j+1 = b, a otherwise):

  ```
  orbit | X-word of the sector-0 vertex (X_0..X_9) | M | degree in G | distance to z / to the rim | neighbours of the sector-0 vertex as orbit[sector]
    z   ababababab | 01234 | 5 | 0 / 10 | u[0] u[1] u[2] u[3] u[4]
    u   bdcdcadcdc | 0     | 6 | 1 / 9 | 1[0] z u[1] 1[4] 2[4] u[4]
    1   dcbabdcaba | 234   | 6 | 2 / 8 | 2[0] 3[0] 4[0] u[0] u[1] 2[4]
    2   ababababab | 01234 | 6 | 2 / 8 | 1[0] 3[0] 6[0] 1[1] 4[1] u[1]
    3   bdcdcadcdc | 0     | 5 | 3 / 7 | 1[0] 2[0] 4[0] 5[0] 6[0]
    4   cadcdcbdcd | 1     | 6 | 3 / 7 | 1[0] 3[0] 5[0] 2[4] 6[4] 8[4]
    6   cadcdcbdcd | 1     | 6 | 3 / 7 | 2[0] 3[0] 5[0] 7[0] 8[0] 4[1]
    5   dcbabdcbab | -     | 7 | 4 / 6 | 3[0] 4[0] 6[0] 7[0] 10[4] 11[4] 8[4]
    7   bdcbabdcba | -     | 5 | 4 / 6 | 5[0] 6[0] 8[0] 9[0] 11[4]
    8   abaabaabab | 12    | 6 | 4 / 6 | 10[0] 6[0] 7[0] 9[0] 4[1] 5[1]
    10  dcbdcdcadc | 2     | 6 | 5 / 5 | 11[0] 12[0] 8[0] 9[0] 5[1] 14[4]
    11  caaadcabad | 2     | 6 | 5 / 5 | 10[0] 12[0] 13[0] 5[1] 7[1] 9[1]
    9   cadcdcbdcd | 1     | 6 | 5 / 5 | 10[0] 7[0] 8[0] 11[4] 13[4] 14[4]
    12  abdcbabdcb | -     | 6 | 6 / 4 | 10[0] 11[0] 13[0] 15[0] 14[4] 17[4]
    13  bdcbabdcba | -     | 5 | 6 / 4 | 11[0] 12[0] 14[0] 15[0] 9[1]
    14  abdcbabdcb | -     | 7 | 6 / 4 | 13[0] 15[0] 16[0] 17[0] 10[1] 12[1] 9[1]
    15  cabadcabad | -     | 7 | 7 / 3 | 12[0] 13[0] 14[0] 16[0] 20[0] 17[4] 19[4]
    16  dcabadcaba | -     | 5 | 7 / 3 | 14[0] 15[0] 17[0] 18[0] 20[0]
    17  cdcadcdcad | -     | 6 | 7 / 3 | 14[0] 16[0] 18[0] 19[0] 12[1] 15[1]
    19  babdcbabdc | -     | 7 | 8 / 2 | 17[0] 18[0] 21[0] 22[0] 23[0] 15[1] 20[1]
    20  bdcdcbdcdc | -     | 7 | 8 / 2 | 15[0] 16[0] 18[0] 21[0] 19[4] 23[4] 24[4]
    18  abdcbabdcb | -     | 5 | 8 / 3 | 16[0] 17[0] 19[0] 20[0] 21[0]
    22  cbdcdcbdcd | -     | 6 | 9 / 1 | 19[0] 21[0] 23[0] r[0] 24[4] 26[4]
    23  adcabadcab | -     | 6 | 9 / 1 | 19[0] 22[0] 24[0] 26[0] r[0] 20[1]
    21  dcabadcaba | -     | 5 | 9 / 2 | 18[0] 19[0] 20[0] 22[0] 24[4]
    24  baababaaba | -     | 5 | 9 / 2 | 23[0] 26[0] 20[1] 21[1] 22[1]
    r   dcabadcaba | -     | 7 | 10 / 0 | 22[0] 23[0] 26[0] r[1] 26[4] r[4]
    26  cbdcdcbdcd | -     | 5 | 10 / 1 | 23[0] 24[0] r[0] 22[1] r[1]
  ring sizes by distance from z: [(0, 1), (1, 5), (2, 10), (3, 15), (4, 15), (5, 15), (6, 15), (7, 15), (8, 15), (9, 20), (10, 10)]
  ```
- **Not done / caveats.** (i) Not claimed smallest: 137 is the smallest for Z_5 symmetry + deg z = 5 + frontier period ≤ 5; the run
  for deg z = 10 gives 152; non-symmetric examples (the seeds S1–S3 of i6c_theory §6 are non-symmetric) were not searched: the
  symmetric search succeeded before a non-symmetric general search was written. (ii) Twin centres are present; an example
  without them was not looked for. (iii) No referee has seen it; the three checks above are mine except `pi_verify.py`.
  (iv) Whether G − w has bad-only classes at other degree-5 vertices w was not computed.

## Cycle 64. Direction 1, final: the exact minimum at width 9 is m = 50 (G of 67 vertices)

- **Result [computed: `r4_fs gggggggggg 9 63 0 28`, exact, cost-ordered, 71,636,178 states, 62,847,999 expansions, about 55 minutes].**
  No solution with m ≤ 49 has a shelling of width ≤ 9; **the first hit has m = 50.** `r4_witness_m50_moves.txt`, `.json`,
  `r4_witness_m50.txt` (plain): **G has 67 vertices, 195 edges, degrees 5^35 6^18 7^8 8^4 9^1 10^1, minimum degree 5 as found**
  (no degree condition was imposed), pentagon degrees 7 7 7 7 8, rim degrees 5 10 6 9 6.
  Checks: `r3_replay.py` simple, Euler, edge rule, D = 0; `pi_verify.py`: closed-surface triangulation, class of 20, all bad, ten
  listed colourings inside; `r3_indep.py`: the same, planar; `r4_i6c.py`: 5-connected, only the patch pentagon (6 | 56) offends.
- **Exhaustiveness.** Exact for width ≤ 9 only (cycle 56). Below m = 50 a solution would need a wider shelling. What is known
  for all widths is unchanged: m ≥ 14 (census) and m ≥ 18 for minimum degree 5 (round 2, one implementation). Width 10 was
  excluded only up to m ≤ 9 and minimum degree 5 at width 9 up to m ≤ 16 before those runs were stopped. So: **smallest witness
  found m = 50 (67 vertices); true minimum in 18..50 for minimum degree 5; not exhaustive below 50.**

## Cycle 65. Direction 2: repeating units, an infinite family of Z_5-symmetric length-8 witnesses [computed]

- **Test.** `r4_symloop.c`: replay the m = 85 witness orbit by orbit (36 orbit moves) and, from every state s on the path, run the
  cost-ordered symmetric search until s itself (the same canonical state) comes back with at least one new orbit.
- **Result.** 31 of the 35 intermediate states have a loop with at most 6 new orbits; 29 of them a loop of **2 new orbits = 10
  vertices** (e.g. at path state 1, frontier of length 10: `N9,6 N7,37 N5,28 N3,40 N1,31 E13 E10 E7 E4 E1 N9,21 N7,7 N5,39 N3,30
  N1,1 E13 E10 E7 E4 E1`). Inserting a loop k times gives a symmetric solution with m = 85 + 10k for every k ≥ 0 (same start and
  end state, so the rest of the witness goes through unchanged): an infinite family, in the sense of the state graph.
  Checked members: k = 1 (m = 95, G of 112 vertices) and k = 3 (m = 115, 132 vertices), `data/r4_loop_k1.*`, `data/r4_loop_k3.*`:
  `r3_replay.py` D = 0 and `pi_verify.py` class of 20, all bad, for both. (Here the loop happened to return the frontier
  unrotated; in general the canonical state is equal only up to a rotation of the frontier, see cycle 66.)

## Cycle 66. An infinite family of internally 6-connected witnesses: 137 + 30k vertices [computed, k ≤ 3 checked]

- **Test.** `r4_genloop.c` (same step functions as `r4_gen.c`, minimum degree 5, no invariant pentagon): from every state on the
  path of the 137-vertex witness, cost-ordered search for a return to the same canonical state with at least one new orbit.
- **Result.** No loop with ≤ 5 new orbits at any of the 51 path states; **one loop of 6 new orbits (30 vertices) at path state 5**
  (frontier of length 20), `data/r4_genloop_137.txt`. The loop returns the frontier ROTATED by 16 positions, so the moves cannot
  be copied by position: `r4_splice.py` records moves by anchor vertices and replays them through the word-preserving
  correspondence. (A first splice by positions failed the edge rule in `r4_greplay.py`, as it should.)
- **Members checked:** k = 1 (167 vertices), k = 2 (197), k = 3 (227): `data/r4_i6c_loop_k{1,2,3}.txt`. For each:
  `r4_i6c.py` internally 6-connected True; `pi_verify.py` (k = 1, 2) and `r4_indep20.py` (k = 3, which also gives planar, node
  connectivity 5 and the second internal-6-connectivity test): Kempe class of exactly 20, all bad, 20 of 20 listed colourings inside.
  Trees: |S_j| = 18 + 16k.
- **Status.** The class property for every k follows from the state graph (same state, same continuation). Internal
  6-connectivity for every k is NOT proved: it was checked for k ≤ 3 only (the frontier rule excludes only pentagons that are
  frontier cycles of this shelling).

## Cycle 67. More symmetric runs: other centre degrees, period 6, and a TWIN-FREE internally 6-connected witness (142 vertices)

- **Other centre degrees** (period ≤ 5, minimum degree 5, NOPATCH, NOPENT): deg z = 15: state space exhausted up to |V(K)| ≤ 131,
  no hit (15,332,412 states); deg z = 20: exhausted, no hit (90 states; a link of 20 leaves no room at period ≤ 5);
  deg z = 10: first hit 151 (cycle 63). Period ≤ 6 at deg z = 5: stopped at |V(K)| ≤ 56 (10.5 million states, doubling per
  level): not informative.
  So, for Z_5 symmetry and frontier period ≤ 5: **the smallest internally 6-connected witness has 137 vertices (deg z = 5).**
- **NOTWIN** (new option of `r4_gen.c`, argument 9: no vertex other than z may carry a centre word (ab)^5 or (ba)^5):
  period ≤ 4: exhausted, no hit (69,517 states). Period ≤ 5, deg z = 5: nothing with |V(K)| ≤ 136, **first hit |V(K)| = 141,
  G with 142 vertices** (36.8 million states). Files `r4_witness_i6c_notwin_142.txt`, `r4_witness_i6c_notwin_142_moves.txt`,
  sector table `data/r4_gdesc_142.txt` (z + 28 orbits; σ automorphism and word shift verified).
  G: degrees 5^67 6^35 7^25 8^15; deg z = 5, **all five neighbours of z have degree 7**; z is the only vertex in all five trees;
  |S_j| = 7, all five cuts |Γ_j| = 28; 26 vertices with a non-periodic word.
  Checks: `pi_verify.py` class of 20, all bad, 20 of 20 inside; `r4_i6c.py` internally 6-connected True (67 separating 5-cycles,
  all links of degree-5 vertices); `r4_indep20.py` own closure 20 / all bad, planar, node connectivity 5, internally
  6-connected True.
- **Consequences for i6c_theory/TWIN.md.**
  - The 137-vertex witness HAS twins: an orbit of five vertices at distance 2 from z with the word (ab)^5, each adjacent to one
    u only. So the "no-twin lemma" is false when no cut has length 8 (case T = ∅ of TWIN.md §6). [computed]
  - The 142-vertex witness is case (U) with T = ∅: unique centre, neighbour degrees (7,7,7,7,7), no cut of length 8
    (all 28). Both centre vectors, (6,6,6,6,6) and (7,7,7,7,7), are among the 25 that TWIN.md Theorem 2 leaves for a minimal
    counterexample.

## Cycle 68. Which RSST configurations do the witnesses contain? (`r4_rsst.py`)

- **Test.** For each of the 633 configurations of `rsst633/data/b.conf` (ours): all appearances in G in the RSST sense (the
  interior graph embedded as in the configuration, induced, every interior vertex with its prescribed degree), found by
  propagating rotation systems from one root vertex in both orientations. Not validated against an independent implementation;
  two sanity checks: the 81-vertex witness contains the Birkhoff diamond 10 times (expected: its patch), and the 137-vertex
  witness contains no configuration inside the 1-ball of z, in agreement with `twin_rsst.py` for (6,6,6,6,6).
- **Result [computed].**

  | witness | configurations appearing (of 633) | ring ≤ 8 (7 configurations) |
  |---|---|---|
  | 81 vertices (round 3) | 38 | Birkhoff diamond ×10, 2.122 ×10, 0.453962 ×5, 122.122, 2.126 ×2 |
  | 137 (internally 6-connected, twins) | 20 | 2.122 ×5 (distance 9 from z), 122.122 ×5, 2.126 ×5; NO Birkhoff diamond |
  | 142 (internally 6-connected, twin-free) | 23 | **only 122.122 ×5** (a degree-7 vertex with four consecutive degree-5 neighbours, at distance 5 from z); no Birkhoff diamond, no 2.122 |
  | 152 (deg z = 10) | not counted | 2.122, 122.122, 2.126, 3.442802 |
  | 167 (137 + one loop) | not counted | Birkhoff diamond ×5, 2.122, 122.122, 2.126 |

  Near the centre: the 137-vertex witness has ring-10 and ring-11 configurations containing z (2.22086, 2.1325166, 2.79077966);
  the 142-vertex one has 126.8163 (ring 11) containing z and 122.126 (ring 9) at distance 1.
- **Reading.** Every internally 6-connected triangulation contains one of the 633, so "none at all" is impossible; the
  question is how small the smallest contained configuration can be made. Here: an internally 6-connected witness whose only
  configuration of ring ≤ 8 is 122.122, far from the centre. Local reducibility at the centre is not what such a class needs.

## Cycle 69. Non-symmetric search with prescribed neighbour degrees of the centre (`r4_ns.c`): the seeds of TWIN.md at width 9

- **Why.** Coordinator's priority after the internally-6-connected question was settled (ChatGPT's 87-vertex example, cuts
  8,8,8,8,14; our 137 / 142 found independently in the same hours): centres with NO reducible configuration in the 1-ball,
  i.e. the 25 neighbour-degree vectors of TWIN.md Theorem 2, above all (5,5,7,5,7) and those with ≤ 2 non-consecutive 5s.
  These vectors are not Z_5-invariant (except the constant ones), so `r4_gen` cannot do them.
- **Tool.** `r4_ns.c` = the step functions of `r4_gen.c` without symmetry: all 20 times tracked (120 partitions per state),
  single moves N (cost 1) and E, cost = |V(K)|, cost-ordered, degrees tracked to 9, minimum degree 5, **prescribed degrees of
  u_0..u_4**, the frontier never shorter than 5 and a pentagon only as the rim, NOTWIN optional. Width = largest frontier length
  allowed (LMAX). Driver `r4_nsrun.sh`, batches `r4_nsall.sh`, `r4_nsall2.sh` (time limit per vector).
- **Controls.**
  1. REPLAY (false rejections): the move lists of the 137-, 152- and 167-vertex witnesses pass move by move through the
     non-symmetric step functions (frontier up to 25, 20 times tracked): all accepted, final frontier = rim, 10 of 10 ab deaths
     and 10 of 10 cd cycles used. The 132-vertex witness of cycle 62 is REJECTED at its first invariant pentagon, as intended.
  2. Mirror pairs give identical state counts (55677 / 55776: 13,503,359 both; 55667 / 55766: identical level by level), as they
     must if the word system is mirror-symmetric.
  3. Search control (false negatives): the patch case 5,5,5,5,5 with pentagons allowed (`r4_nspent.sh`) is the length-8 problem
     of `r4_fs`; expected first hit at width 9: |V(K)| = 66 (m = 50). Result: see cycle 71.
- **Results at width ≤ 9 with a unique centre (NOTWIN 1)** [computed, one implementation]. "exhausted" = the whole state space
  was explored and the rim was never reached: no witness of ANY size with a shelling of width ≤ 9.

  | degrees of u_0..u_4 | result | states |
  |---|---|---|
  | **5,5,7,5,7** (the only RSST-free vector with three 5s) | **exhausted, none** | 1,172,888 |
  | **5,6,7,5,7** (two non-consecutive 5s) | **exhausted, none** | 1,633,263 |
  | **5,7,5,7,7** (two non-consecutive 5s) | **exhausted, none** | 1,257,459 |
  | 5,5,6,7,6 | exhausted, none | 1,329,608 |
  | 5,5,6,7,7 and mirror 5,5,7,7,6 | exhausted, none | 13,503,359 each |
  | 5,6,6,6,7 | exhausted, none | 1,173,207 |
  | 5,6,6,7,6 | exhausted, none | 1,168,754 |
  | 5,6,7,7,7 | exhausted, none | 669,533 |
  | 5,7,7,7,7 | exhausted, none | 669,049 |
  | 5,5,6,6,7 and mirror | stopped: none with |V(K)| ≤ 51 | 33.6 million |
  | 5,6,7,6,7 | time limit: none with |V(K)| ≤ 59 | 30.2 million |
  | 5,7,6,7,7 | time limit: none with |V(K)| ≤ 56 | 32.5 million |
  | 5,5,7,6,7 | stopped: none with |V(K)| ≤ 36 | 7.9 million |
  | 5,5,7,7,7; 5,6,6,7,7; 5,6,7,7,6; 5,7,6,6,7; the eight vectors without a 5 | not run | |

  By TWIN.md Corollary A1 a centre with a degree-5 neighbour whose cut is 8 has no twin, so NOTWIN loses nothing in case (U).
  Case (T) (twins, all cuts ≥ 14) with twins allowed: 5,5,7,5,7 and 5,5,6,6,7 stopped at |V(K)| ≤ 23 (6 million states,
  growing 1.5× per level): not informative.
- **Caveat on "width 9".** The second neighbourhood of z has Σ(deg u_i − 4) vertices if it is a cycle: 9 for (5,5,7,5,7),
  13 for (5,7,7,7,7), 15 for (7,7,7,7,7). The 67- and 81-vertex patch witnesses have shellings of width ≤ 9, but the symmetric
  142-vertex witness with (7,7,7,7,7) was found with frontier 25 and may have no narrow shelling. So the width-9 negatives are
  strong evidence only for vectors with several 5s; width 10 for (5,5,7,5,7): see cycle 71.

## Cycle 70. Control of `r4_ns` as a search, and what its "width 9" means: the negatives of cycle 69 are WEAK

- **Control attempted:** the patch case (degrees 5,5,5,5,5, frontier pentagons allowed, `r4_nspent.sh`) is the length-8 problem,
  where `r4_fs` gives the exact answer |V(K)| = 66 (m = 50) at its width 9.
  - Full alphabet, width 9: stopped at |V(K)| ≤ 34 (37.6 million states, 1.35× per level). Inconclusive.
  - New vertices restricted to the 22 periodic words of the 67-vertex witness (option argument 11; the witness itself must then
    be found): **width 9: exhausted up to |V(K)| ≤ 70, NO hit** (10,251,923 states; the same count for each of the five time
    shifts of the word list).
  - Explanation [checked in the source]: `r4_fs` bounds the frontier "after a completed move" (a new vertex followed by an ear,
    `r4_fs.c` lines 7 and 99), so its frontier reaches 10 in between; `r4_ns` bounds it at every step. The 67-vertex witness has
    no shelling of strict width 9 within its own words.
  - Restricted, strict width 10 and 11: stopped at |V(K)| ≤ 24 and ≤ 15 (10.5 and 5.2 million states, tripling / doubling per
    level). With the `r4_fs` convention (new option RELAX, argument 12) at width 9: stopped at |V(K)| ≤ 25 (2.4 million states,
    doubling). All inconclusive: plain single moves, without the macro moves and the lower bound of `r4_fs`, do not get to 66.
- **Consequences.**
  1. `r4_ns` has NO completed positive search control. What supports it: the replay controls, the mirror-pair agreement, and the
     step functions shared with `r4_gen`, whose hits were all confirmed by `pi_verify.py`.
  2. Strict width 9 is below the width at which even the known patch witnesses exist. So the "exhausted, none" rows of
     cycle 69 are (subject to 1.) true statements about strict width 9, but they are NOT evidence that these seeds have no
     witness. The question for (5,5,7,5,7) and the other seeds with a degree-5 neighbour is OPEN.
  3. What would settle it at a meaningful width: port the macro moves (complete one frontier vertex at a time) and the
     missing-rim lower bound of `r4_fs.c` to the 268-word alphabet of `r4_ns.c`, validate on the patch case (must give 66 at
     width 9), then run the seeds at `r4_fs`-width 9 and 10.

## Cycle 71. `r4_ns` with the macro moves of `r4_fs`: the search control PASSES; seeds at the comparable width

- **Change.** `r4_ns.c` got (i) MACRO mode (argument 12 = 2): complete the fan of one frontier vertex with new vertices, then
  the ear, frontier bounded after the completed move, exactly as `r4_fs.c`; (ii) the tracked degree of a free vertex is capped at
  the minimum degree (only "≥ 5" matters; without the cap the state count explodes); (iii) argument 13 = minimum degree
  (0 = none); (iv) argument 11 = file of words allowed for new vertices (control only; `data/none.txt` = no restriction).
- **Search control [computed].** Patch case 5,5,5,5,5, pentagons allowed, no degree condition, new vertices restricted to the 22
  periodic words of the 67-vertex witness, width 9 in the `r4_fs` convention (`r4_nspent2.sh mac9b 9 70 28 5 5 5 5 5 1 12
  data/r4_allow_m50.txt 2 0`): cost-ordered, **nothing with |V(K)| ≤ 65, first hit |V(K)| = 66** (6,637,435 states), which is
  the exact minimum of `r4_fs` (m = 50). The hit (`data/r4_ns_pentctl_mac9b.txt`, replayed to `data/r4_ns_ctl66.txt`) has the
  degree sequence and rim degrees of `r4_witness_m50.txt` and passes `pi_verify.py` (class of 20, all bad, 20 of 20 inside).
  Limits of this control: restricted alphabet; non-periodic words occur only at z and its link.
- **Seeds in MACRO mode, width 9 (`r4_fs` convention), minimum degree 5, unique centre** (`r4_nsall3.sh`, files
  `data/r4_nsm_w9_nt1_*`): see the summary for the last completed level of each run. First attempt (interrupted from outside):
  5,5,7,5,7 none with |V(K)| ≤ 31 (9.0 million states); 5,6,7,5,7 none with |V(K)| ≤ 30 (8.4 million states).

## Cycle 72. Two blocked vertices in one graph? 20-state classes at the other degree-5 vertices (`r4_two.py`)

- **Test.** For a degree-5 vertex w of a witness G: a 20-state bad-only class at w is a closed tuple, i.e. an assignment of the
  268 words to the vertices of G − w with the five rim words on the link of w (two orientations) and the edge rule on every
  edge. `r4_two.py` enumerates all solutions of this binary CSP (arc consistency + backtracking, node limit per case) and tests
  each by a real Kempe closure. Control: at w = v it returns 2 closed tuples per orientation, each a bad-only class of exactly
  20, for the 67-, 81- and 87-vertex graphs (the 87-vertex one is ChatGPT's `lock87/witness87.txt`, read as data: our word
  theory reproduces its class).
- **Result [computed].**

  | graph | degree-5 vertices | 20-state class | none (search complete) | undecided |
  |---|---|---|---|---|
  | 67 vertices (`r4_witness_m50.txt`) | 35 | v only | all other 34 | 0 |
  | 81 vertices (`r3_witness_m64.txt`) | 40 | v | 23 | 16 at 30,000 nodes: 1, 16 (= z), 21, 26, 32, 37, 40, 46, 48, 49, 50, 52, 60, 65, 67, 70 |
  | 87 vertices (`lock87/witness87.txt`) | 44 | v | 27 | 16 at 30,000 nodes: 1, 16, 20, 31, 36, 39, 45, 47, 48, 49, 51, 59, 64, 66, 69, 84 |
  | 137 vertices, one vertex per orbit | 9 of 42 | | 0 | all 9 at 30,000 nodes |

  So: **in the 67-vertex witness v is the ONLY degree-5 vertex with a 20-state bad-only class** (complete, subject to the word
  theory of AUDIT2: a class of exactly 20 is a closed tuple). For 81 and 87 the answer is "none found, 16 vertices undecided";
  for 137 nothing is decided. Classes of 40 or more at other vertices are not covered by this test at all.
- **What is known otherwise** (cycle 59): with a separating triangle the answer is trivially yes (3-sum of two witnesses;
  restriction maps Kempe classes of the sum into Kempe classes of each part). For internally 6-connected graphs: OPEN.
- **Why the CSP stalls:** the edge rule alone leaves many locally consistent partial assignments; what kills them in the
  frontier search is the forest / rim bookkeeping. The right tool is `r4_ns` run on a FIXED graph (moves forced by G, only the
  words free), which is a small change; not done.

# Round 4: summary and assessment

## A. The witness files (all in `replication/avenues/quick_dec15/`, plain format of `r3_witness_m64.txt`)

Every file lists G (vertex 0 = v of degree 5) and colourings of G − v. "Class" = Kempe class of G − v containing them, computed
by `pi_verify.py` (the PI's checker): in every case it consists only of colourings using four colours on the link of v.
"i6c" = internally 6-connected, by `r4_i6c.py` (all 3-, 4-, 5-cycles) and, where marked †, also by `r4_indep20.py`
(networkx: planarity, node connectivity 5, separating 5-cycles, own Kempe closure). RSST = appearances of the 633
configurations by `r4_rsst.py` (cycle 68; one implementation).

| file | order | how found | connectivity | class | centre z: degree, neighbour degrees | cuts |Γ_0..4| | RSST: Birkhoff diamond / ring ≤ 8 / all 633 |
|---|---|---|---|---|---|---|---|
| `r4_witness_m50.txt` | 67 | `r4_fs`, exact minimum at width 9 (cycle 64) | 5-connected, NOT i6c: patch pentagon (6 inside, 56 outside) | 20 | 5; (5,5,5,5,5) = patch | 8,8,8,8,8 | diamond ×6; 2.122 ×10, 0.453962 ×3, 2.126 ×2, 3.442802 ×1; 43 configurations |
| `r4_witness_sym_m85.txt` | 102 | `r4_sym`, Z_5-symmetric, smallest for period ≤ 6 (cycle 58) | 5-connected, NOT i6c: patch pentagon (6 / 91) | 20 | 5; (5,5,5,5,5) = patch | 8,8,8,8,8 | diamond ×5; 2.122 ×10; no ring-8; 12 configurations |
| `r4_witness_z10_132.txt` | 132 | `r4_gen`, deg z = 10, minimum degree 5 (cycle 62) | 5-connected, NOT i6c: two invariant pentagons (31 / 96 and 36 / 91) | 20 | 10; (5,6)^5; five twins of degree 7 | 68 ×5 | diamond ×5; 2.122 ×10, 3.442802 ×5; 13 configurations |
| `r4_witness_i6c_137.txt` † | 137 | `r4_gen`, no invariant pentagon, smallest symmetric (cycle 63) | **i6c** | 20 | 5; (6,6,6,6,6); five twins of degree 6 at distance 2 | 72 ×5 | **no diamond**; 2.122 ×5, 122.122 ×5, 2.126 ×5; 20 configurations |
| `r4_witness_i6c_notwin_142.txt` † | 142 | `r4_gen` NOTWIN (cycle 67) | **i6c** | 20 | 5; (7,7,7,7,7); unique centre | 28 ×5 | **no diamond, no 2.122; only 122.122 ×5**; 23 configurations |
| `r4_witness_i6c_152.txt` † | 152 | `r4_gen`, deg z = 10 (cycle 63) | **i6c** | 20 | 10; (5,6)^5; five twins of degree 8 | 102 ×5 | no diamond; 2.122 ×5, 122.122 ×5, 2.126 ×5, 3.442802 ×5; 23 configurations |
| `r4_class40_gadget3.txt` | 86 | 81-vertex witness + snub disphenoid glued into the face z u_0 u_1 (cycle 60) | 3-connected only: separating triangle (11,12,16), minimum degree 4 | **40** | (z has degree 7 after gluing) | not a 20-state class | not tested (the test needs 5-connectivity) |

Also: `data/r4_i6c_loop_k{1,2,3}.txt` (167, 197, 227 vertices, i6c, class 20: the family 137 + 30k, cycle 66; k = 1 contains the
Birkhoff diamond ×5), `data/r4_g4.txt` (84 vertices, octahedron glued, class of 80, separating triangle),
`data/r4_loop_k{1,3}.txt` (length-8 family 85 + 10k), `data/r4_ns_ctl66.txt` (control, 67 vertices).
Move lists for replay: `*_moves.txt` next to each witness; sector tables `data/r4_gdesc_137.txt`, `data/r4_gdesc_142.txt`.

Re-check commands: `python -I pi_verify.py FILE`; `python -I r4_i6c.py FILE`; `python -I r4_indep20.py FILE`;
`python -I r4_rsst.py FILE [RMAX]`; `python -I r4_core.py FILE` (cuts; general-centre files only).

## B. Results by direction

1. **True minimum of the length-8 case.** Exact at width 9 (`r4_fs` convention): m = 50, G of 67 vertices; no width-9 solution
   with m ≤ 49. Validation of `r4_fs` against exhaustive enumeration (minimum degree 5 class): 40 of 40 test sets agree at
   M = 11 and 40 of 40 at M = 13 (29 reachable, expected minima 5, 11, 13); the minimum-degree-4 series was not finished.
   Not exhaustive below 50: a smaller witness would need a wider shelling. Known for all widths: m ≥ 18 at minimum degree 5.
2. **Readable form / families.** Sector tables (cycles 58, 63, 67). Two infinite families from repeating units:
   85 + 10k (length-8, symmetric; k = 1, 3 verified) and 137 + 30k (internally 6-connected for k ≤ 3, verified).
3. **Internally 6-connected.** Three independent-of-ChatGPT witnesses (137, 142, 152 vertices), none of the all-length-8 type
   and none with any cut of length 8: all five cuts are 72, 28 and 102. They are a different kind from the 87-vertex example
   (cuts 8,8,8,8,14, centre with four consecutive degree-5 neighbours).
4. **Centres without reducible configurations.** The centres (6,6,6,6,6) and (7,7,7,7,7) are among the vectors that survive
   in a minimal counterexample (TWIN.md Theorem 2; both have no two consecutive 5s, so the TRIANGLE theorem does not touch
   them). So a 20-state bad-only class DOES occur in an internally 6-connected triangulation at a centre whose 1-ball
   contains no RSST configuration, with twins (137) and with a unique centre (142). The 142-vertex graph contains no Birkhoff
   diamond and no ring-7 configuration; its only ring-8 configuration is 122.122, at distance 5 from z.
   The no-twin lemma is false when no cut has length 8 (137-vertex witness).
   Seeds with a degree-5 neighbour: strict width 9 exhausted without a hit for ten vectors (cycle 69), but that width is below
   the one where patch witnesses exist (cycle 70), so this is weak; MACRO-mode runs at the comparable width: table below.
5. **Two blocked vertices.** 67-vertex witness: v is the only degree-5 vertex with a 20-state class (complete). 81 and 87:
   none found, 16 vertices undecided each. Separating triangle: trivially yes. Internally 6-connected: open.
6. **Classes larger than 20.** 40 and 80 by gluing a small triangulation into a face (separating triangle); no 60 found;
   nothing for 5-connected graphs.

## C. Caveats

- Negatives of the frontier searches depend on 64-bit state hashes (a collision could hide a state) and are bounded by width.
- `r4_gen` covers Z_5-symmetric graphs with frontier period ≤ 5 only; "smallest" always means within that class.
- `r4_rsst.py`, `r4_two.py`, `r4_ns.c` are single implementations written this round. `r4_ns` has replay controls, the
  mirror-pair agreement and one search control (cycle 71); `r4_rsst` has two sanity checks; `r4_two` has the control at w = v.
- The new witnesses have been checked by `pi_verify.py` and by my own programs, not by a referee.
- "Tilley's conjecture" as used here is the combinatorial statement given by the coordinator; I did not read the paper.

## D. Late results (after the summary was written)

- **Seeds in MACRO mode** (`r4_ns`, width 9 in the `r4_fs` convention = the width at which the 67-vertex patch witness exists and
  at which the search control of cycle 71 passes; minimum degree 5; unique centre; 21 minutes each, six in parallel;
  `data/r4_nsm_w9_nt1_*.err`). None was exhausted; no hit:

  | degrees of u_0..u_4 | no witness with |V(K)| ≤ | states |
  |---|---|---|
  | 5,6,7,5,7 (two non-consecutive 5s) | 38 | 23.1 million |
  | 5,7,5,7,7 (two non-consecutive 5s) | 35 | 22.5 million |
  | 5,6,6,6,7 | 39 | 24.9 million |
  | 5,6,6,7,6 | 38 | 24.2 million |
  | 5,6,7,7,7 | 33 | 24.0 million |
  | 5,7,7,7,7 | 32 | 25.0 million |
  | 5,5,7,5,7 (excluded meanwhile by the TRIANGLE theorem; interrupted run) | 31 | 9.0 million |

  The level sizes grow by a factor 1.15–1.3, so the same runs for some hours would reach about |V(K)| = 50–60. For comparison:
  the smallest patch witness at this width has |V(K)| = 66 and the symmetric non-patch ones 136 and 141. So these bounds
  do not yet say anything about existence; the question for centres with one or two degree-5 neighbours stays OPEN.
- **Two blocked vertices, larger node limit (300,000 per case).** 81-vertex witness: of the 16 undecided vertices four more are
  decided (21, 26, 32, 50: no closed tuple). Final count for 81: v has a class; 27 other degree-5 vertices have no 20-state
  class; 12 undecided (1, 16 = z, 37, 40, 46, 48, 49, 52, 60, 65, 67, 70). A variant that branches first on the position of the
  centre (`R4_CENTRE=1`) was tried on three vertices of the 67-vertex graph and is not faster.
  87-vertex graph at 300,000 nodes: all 16 remain undecided. Final count for 87: v has a class; 27 other degree-5 vertices
  have no 20-state class; 16 undecided (1, 16, 20, 31, 36, 39, 45, 47, 48, 49, 51, 59, 64, 66, 69, 84).
- **State at the end of round 4:** no process of mine is running; nothing committed. Stopped unfinished by me: the
  minimum-degree-4 validation series of `r4_fs`, the twins-allowed seed runs, the period-6 symmetric run. A wasted run to
  record: `data/r4_gen_fA.*` forbade a word that turned out to be a rim word, so it could never finish; `data/r4_gen_fD.*`
  (forbidding one word of the 122.122 configuration) exhausts after 652 states: that word is needed next to the centre.
