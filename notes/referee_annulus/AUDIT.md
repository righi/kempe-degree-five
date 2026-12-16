# Referee audit: the exact-annulus reductions (PROFILE, SEPARATORS, DISKS, INTERNAL, EXPAND)

Referee: Claude (Opus 5.5 subagent), adversarial, 15 Dec 2026. Nothing committed or pushed.

Source: `../repair_extensions/annulus/{PROFILE,SEPARATORS,DISKS,INTERNAL,EXPAND}.md` and issue comments 7742548638,
7742792342 and 7743464298. These are UNTRUSTED (ChatGPT) and were read as text only. No script from
`repair_extensions/` or `twin_paths/` was run. `twin_paths/annulus/NOTE.md` was read as text, because the sources lean on
it. Every script here is my own, run with `python -I`. Triangulations came from plantri 5.8 in WSL.

| file | checks | output |
|---|---|---|
| `common.py` | the 46-word alphabet; that valid 10-letter sequences are exactly the closed 10-walks of a→{a,d}, b→c, c→{a,d}, d→b | (asserted) |
| `words.py` | rim words, chords, shift-by-5, marks, classification of separating pentagons | `words.out` |
| `disks.py` | brute force over triangulated disks with words: identities, K = 3 tracking, wheel/fan/fold replacement, quadrilateral diagonal | `disks_*.out` |
| `patch.py` | the EXPAND patch table: properness, ac attachments, transitions, bd/cd/ab structure | `patch.out` |

## 1. Profile hypotheses (Task 1): AGREE

- **The table matches ours.** PROFILE §1 has the same table as AUDIT2 §4 and annulus20 item 3:
  - X_j ab: one tree {r0,r1,r2,p1,p2,p3};
  - ac: {r0,p4} | {r2,r3,p2};
  - ad: {r0,r4,p2} | {r2,p0};
  - Y_j ab: {r0,r3,r4,p0}.
- **Rim words.** The rim words from the boundary formulas are the shifts of R0 = adcab and P0 = dcbab (`words.out`).
- **"Disjoint rims" is forced, not an extra hypothesis.** The R and P word sets are disjoint, and a shared vertex has one
  word. Rim chords are impossible because words at distance two are incompatible (computed). Rim-to-rim edges are
  allowed.
- **"No extra components" (strict reading) follows from the 20-state class.**
  - An annular component in pair ab, ac or ad that misses R would, in G − v, be a rim-missing component other than
    {z,u_j}. It could not reach R through the patch, because every P vertex of these pairs already lies in a listed tree.
  - Bichromatic cycles in the annulus are excluded in the same way: either side holds a trapped component.
  - annulus20's `annwords` used the loose reading. That is weaker, so its negatives stand.
- **Derived pairs.** PROFILE §1 derives cd, bd and bc as complementary trees (one, two and two, each meeting both rims in
  one interval) by the retraction argument. That argument is CORRECT. AUDIT2 noted the same derivation.
- **Minimum degree.** PROFILE imposes no minimum degree. That is the right generality: the reductions never need one.

## 2. Reductions (Task 2)

All checks ask the same question: does the reduced object satisfy the FULL profile? That means proper words at all
10 times, a forest in every pair at every time, every component meeting the boundary, and the same boundary partition
per pair and time. If so, the gluing preserves all rim data. The Kempe class then follows from EXPAND (§4).

- **Essential cycle length ≥ 5 (PROFILE §3): CORRECT.**
  - ab|cd needs at least 2 crossings, ac|bd at least 4 and ad|bc at least 4. The two ac (ad) trees are distinct
    components, so they lie in distinct runs.
  - So all triangles and 4-cycles are contractible.
- **Non-facial triangle: CORRECT.**
  - Delete the disk interior. Any two triangle corners of one pair are adjacent, so connections are kept.
  - No component lies inside the disk, because it would miss the rims.
- **Off-rim vertex adjacent to two nonconsecutive rim vertices (PROFILE §3): CORRECT.**
  - This depends on the twin_paths pentagon classification. I re-derived that classification by computer from the stated
    necessary conditions alone: per state the crossings are exactly (2,4,4), and a marked and an unmarked ac vertex are
    present at all 10 times.
  - Over all closed 5-walks in the 46-word compatibility graph there are exactly 30 walks = 3 classes: pure R, P and Q
    (`words.out`).
  - The run/tree bijection and rerouting are right. The vertex replacing r1 inherits r1's tree, because the other run
    holds old rim vertices of the other tree.
  - The count drops.
- **Pure-pentagon removal (SEPARATORS): CORRECT as far as checked.**
  - Shift-by-5 preserves the alphabet, fixes every R_i pointwise and maps P_i ↔ Q_i (`words.out`).
  - The mark-matching sentence was checked by hand only.
  - Only INTERNAL needs this lemma; 5-connectivity does not.
- **Degree-3 deletion / degree-4 fold (CURVATURE "Reductions"): not separately needed.** Both are special cases of the
  separating-triangle lemma and the 4-cycle lemma.
- **Disk identity and K identity (SEPARATORS, DISKS): CORRECT.**
  - χ(U) + χ(U') = 1 + r counts only the edges of D. "Induced graph" must be read that way: an exterior chord of C is
    not in D.
  - K_x = |V(D)| + 2|U_x| − Σ_{U_x} deg_D, with K_x ≥ 3 for |C| ≥ 3, because every pair meets C.
  - A missing colour has K = |V(D)|, so for |C| ≥ 4 the distinguished set S is never empty.
- **Uniqueness of L on a pentagon, and S fixed over all 10 times: CORRECT.**
  - The step d→b and b→c holds as equality of vertex sets in both directions. On a connected ac graph, {a,c}→{a,d} is a
    single bijection.
  - The tracked colour-name sequence is a closed walk of the automaton, so it is a valid word: the automaton
    characterisation was verified exhaustively in `common.py`.
- **Wheel / fan / fold (DISKS): CORRECT.**
  - In each case the pairs containing L are stars and the other pairs are the runs. Exterior duplicates and common
    neighbours are excluded by the cycle argument.
  - In the fold, x and z have identical words, so they are never both on rims. The added edges are proper, because x
    inherits z's neighbours with the same word. Rim chords are therefore impossible.
  - Brute force (§3) found no counterexample.
- **Quadrilateral lemma (SEPARATORS and DISKS routes): CORRECT.**
  - With ΣK = 14, at least two colours have K = 3. If the only K = 3 class with no corner leaves a single-vertex wheel,
    the repeated corner colour also has K = 3. That gives the fold, so interior vertices of degree ≤ 4 are excluded.
  - The SEPARATORS claims also hold in brute force: exactly one diagonal is joined, it is the same one at all 10 times,
    and its words are compatible or identical.
- **Capping ⇒ 5-connected (SEPARATORS): CORRECT.**
  - Triangles and 4-cycles through an apex were handled. The minimal-cut ⇒ separating ≤ 4-cycle step is standard for
    simple sphere triangulations.
- **INTERNAL: CORRECT for the two-apex graph.**
  - One improvement: the claim "s1 would have degree 3 < 4 by CURVATURE" can instead use 5-connectivity (capped degree 4).
    This removes the dependence on RAILS/CURVATURE.
  - The statement for the expanded graph was checked by hand for cycles through z and u. Cycles crossing between the old
    exterior and the patch were checked less carefully.
  - INTERNAL is not needed for the census consequence.

## 3. Brute force on disks (Task 3)

**Method.**
- Disks are G − x, for plantri triangulations G of order 6–10 (`-a`, 3-connected, min degree 3) and x of degree 4, 5
  or 6. That gives every triangulated disk with ≤ 9 vertices and boundary 4, 5 or 6, up to chords outside D.
- I enumerated all word assignments that are proper at all 10 times, with bichromatic-cycle pruning. One symmetry was
  used to cut the work: the time shift by 1, which preserves the alphabet (checked).
- For every assignment with the disk profile I tested:
  - the K identity and the disk identity at all times;
  - K ≥ 3;
  - the unique L on pentagons;
  - persistence of every time-0 K = 3 class as a K = 3 class with the same vertex set at all 10 times;
  - that the class has one word;
  - the wheel/fan/fold replacement for every such class: proper, full disk profile, and an identical boundary partition
    for all 6 pairs × 10 times;
  - the quadrilateral diagonal claims.

**Results: 0 failures in every test.**

Orders 6–8, i.e. disks with ≤ 7 vertices (`disks_6_7.out`, `disks_8.out`). Counts are after the time-shift
reduction.

| disk | profile disks tested | replacements tested |
|---|---|---|
| quadrilaterals | 16,264 (interior 1–3) | 32,528 |
| pentagons | 57,898 (interior 0–2) | 57,898 |
| hexagons | 140,892 (interior 0–1) | 56,728 |

- Every replacement type occurred.
- In the quadrilateral case the fixed diagonal had identical words 4,752 times and compatible words 11,512 times.
- Orders 9–10 were run for pentagons and quadrilaterals only, because hexagons are slow in Python:
  - order 9 pentagons (3 interior): 129,132, in `disks_9k5_*.out`;
  - order 10 pentagons (4 interior): 560,392, in `disks_10k5_*.out`;
  - order 9 quadrilaterals (4 interior): 37,592, in `disks_9k4_*.out`.
  
  All had 0 failures. Every pentagon replacement was strictly smaller, as claimed when interior ≥ 2.
- Caveat: the profile filter never removed an acyclic assignment at these sizes. Small disks give every component a
  boundary vertex automatically, so the "components meet C" condition was not stressed.

## 4. EXPAND (Task 4)

- **Lift to a 20-state bad-only class: CORRECT.**
  - `patch.py` checks all four rows:
    - each is proper;
    - in patch ∪ P with each P run standing for its annular tree, ac has exactly two components, attached at the stated
      marked and unmarked p;
    - bd and cd are connected;
    - the only P-free ab component is {z,u_0} in X, and there is none in Y.
  - Swapping the unmarked ac and renaming (a,b,c,d)→(a,c,d,b) maps X_j^k → Y_j^{1−k} and Y_j^k → X_{j+1}^k, with
    relative indices advancing.
  - This agrees with the reverse direction of AUDIT2 §4's equivalence.
- **Closure in G − v.**
  - The other ac component is equivalent to a global renaming. ad gives the reverse step (ad = preceding ac sets). bc
    equals the preceding bd, which is connected. cd is connected.
  - The ab swap: in X, {z,u_0} toggles k. In Y, ab is connected.
  - So the class is exactly 20 states mod permutations: R fixes the time mod 5, P fixes the parity, and k is the bit.
  - All 20 states use 4 colours on R.
- **Expansion preserves 5-connectivity: CORRECT** (case check by hand, all ≤ 4-vertex cuts).
- **Share ⊆ Kempe, so the census sees the class: CORRECT.**
  - The R differences 11213 and 21311 give singletons at distance 2, which is D type. Census D = singletons at distance 2,
    as in planar_donly.
  - A Share step is a set of simultaneous Kempe swaps.

## 5. What is proved (Task 5)

**The minimality notion.**
- "Smallest" means fewest strictly interior vertices m **over all exact annuli**: simple triangulated annuli with two
  pentagonal rims carrying the PROFILE table. No minimum degree or connectivity is assumed.
- Every reduction outputs another exact annulus with smaller m, possibly with different G and different words. If
  m_min ≤ m existed with an unreduced configuration, it would not be minimal.
- Hence **every** annulus attaining m_min has:
  - no separating triangle;
  - no non-facial 4-cycle;
  - every contractible pentagon empty or a wheel;
  - no off-rim double contact;
  - a two-apex graph (order m+12) that is 5-connected and internally 6-connected.
- Its expansion G (order m+17) is 5-connected and carries a bad-only (D-only Share) 20-state class at v.

**Census consequences.**
- planar_donly is negative for 5-connected graphs with N ≤ 27. So m_min + 17 ≥ 28, that is, **m ≥ 11 for every exact
  annulus**.
- So every length-8 20-state class needs |V(G)| ≥ 28, whatever the connectivity of the original G.
- Each further 5-connected order N excluded gives m ≥ N − 16.

**Conditions.**
- The census itself is computational.
- It is used only at degree-5 vertices of 5-connected min-degree-5 triangulations. That covers G, because v has degree 5.

**Not covered.**
- The 20-state cases of length > 8.
- Larger Kempe classes.

## Verdicts

| claim | verdict |
|---|---|
| PROFILE §1 profile = ours; complementary trees; strict "no extra components" | CORRECT |
| essential length ≥ 5; non-facial triangle deletion | CORRECT |
| no off-rim double contact (uses twin_paths pentagon classification) | CORRECT (classification re-verified by computer) |
| pure-pentagon removal incl. Q-shift | CORRECT for the shift facts (computed); mark matching checked by hand |
| side/disk identity, K identity | CORRECT (+ brute force) |
| DISKS pentagon theorem (unique L, fixed S, wheel/fan/fold) | CORRECT (+ brute force) |
| quadrilateral reduction (both routes) | CORRECT (+ brute force) |
| capped graph 5-connected; internally 6-connected | CORRECT |
| expanded graph: only exception the P rim | CORRECT for the stated cases (hand) |
| EXPAND lift: exactly 20 states, Kempe-closed, all bad, D-only Share | CORRECT (patch table computed) |
| expansion preserves 5-connectivity | CORRECT |
| census ⇒ m ≥ 11 | CORRECT, conditional on the planar_donly computation |
| hexagon record bounds 2/10/92, hexagon shortcut, CONTACTS/PARITY/TRUNKS/TREES/THIRTEEN | not checked |
