# Referee audit: LONGER.md (unrestricted cut lengths) and FORTY.md

Referee: Claude (Opus 5.5 subagent), adversarial, 15 Dec 2026. Nothing committed or pushed.

Source: `../repair_extensions/annulus/LONGER.md` and `FORTY.md` at commit 9840380d, and issue comment 7747077784.
These are UNTRUSTED (ChatGPT) and were read as text only. No script from `repair_extensions/` was run, including
`longer.py` and `forty.py`. Every script here is my own and runs with `python -I`.

| script | checks | output |
|---|---|---|
| `longer_audit.py` | 268 words, 1,040 triangles, the closed 5-walk table, the mixed-pentagon letter/run/mark facts, the h-recurrence, the R/P/Q run facts, the 5-time shift, the U_i mark justification | `longer_audit.out` |
| `disks20.py` | `disks.py` (predecessor) patched to the 268-word, 20-time alphabet. Adds two things: the S-membership consistency of every ab component at every X time ([w_j ≠ w_{j+5}] constant on each component), and the empty-class wheel (missing-letter word admissible, proper, same partitions) | `disks20_*.out` |

## 1. Definitions (what is claimed)

- **Class.** A 20-state bad-only Kempe class at a degree-5 vertex v of a planar triangulation G, with K = G − v and
  rim R. The AUDIT2 structure applies: X_j/Y_j times, the step automaton a→{a,d}, b→c, c→{a,d}, d→b, the pairing
  X_{j+5} = (ab)_{S_j} X_j, and a positive winding centre z ∈ ∩ S_i with word (ab)^5 and neighbours of type U_0..U_4.
- **Cut.** Γ_i = δ_K(S_i), the dual closed cycle. Its length is |Γ_i| = Σ_{u∈S_i}(deg_K u − 2) + 2 = 2 + 2W_i, where
  W_i is the common weight of the two colour sides of the tree S_i (cut identity, pdf2 p. 4; see AUDIT2 §3).
- **Smallest.** Minimum |V(K)| (equivalently |V(G)|) over **all** 20-state classes, of any cut lengths. A reduction may
  change the lengths.
- **Cap.** G = K + v, the triangulation obtained by re-inserting v on R.
- **Claim A.** A smallest example has every triangle of K facial and every 4-cycle of K bounding two faces, so its
  interior degrees are ≥ 5. Every pentagon enclosing z is the rim, a wheel at z (all U), or of P/Q type, and P/Q yields
  an all-eight class (exact annulus) of no larger order.
- **Claim B.** The cap is 5-connected. If no P/Q pentagon exists, every pentagon other than the rim has at most one
  interior vertex, so the cap is internally 6-connected.
- **Claim C.** For d = deg_K z: if some |Γ_i| = 8 then d = 5 and every |Γ_i| ∈ {8} ∪ [14, ∞). If no |Γ_i| = 8 then some
  |Γ_i| ≥ 14.

## 2. Step checks

- **Disk identity and K_x formula at general perimeter: CORRECT** (predecessor AUDIT §2 and brute force).
  K_d(X_j) = K_c(X_{j+1}) follows from the vertex-set equalities d→b→c, which hold for all 268 words (computed).
- **Regular disks: CORRECT (hand check plus brute force).**
  - "Regular" means no S_i lies wholly in the open interior of D.
  - A local cycle in D is a global cycle. Globally the only cycle is the cd cycle at X_j, which encloses S_j.
  - A local component missing C is a global component missing the rim, so it is some S_j.
  - So all six pairs in a regular disk are forests whose components meet C, at all 20 times. This is the
    predecessor's disk profile, now over 20 times.
  - The gluing bullets are right:
    - a component with m contacts contributes 1 − m to V − E, so cycle ranks persist;
    - S_j survives at a vertex on C or outside D;
    - a new a/b centre lies in the ab component of its C-neighbours, so its S-membership agrees.
  - **Brute force `disks20.py`, 268-word alphabet, 20 times, S-consistency imposed: 0 failures.**
    - Quadrilaterals with 1–2 interior vertices: 54,792 profile disks and 109,584 replacements. Every replacement was
      proper, had the full profile and was S-consistent, and every partition of every pair at every time was identical.
    - The diagonal is fixed at all 20 times.
    - Quadrilaterals with 3 interior vertices (`disks20_k4_8.out`): 84,672 profile disks and 169,344 replacements,
      0 failures.
    - The pentagon (k = 5) and hexagon (k = 6) runs of the 20-time version were too slow in Python and were stopped
      before finishing. They printed no statistics. **Pentagons in the 20-time alphabet are therefore covered only by
      the hand argument**, plus the predecessor's 10-time brute force.
  - Caveat: as in AUDIT §3, small disks do not stress the condition "components meet C".
- **No cycle of length ≤ 4 strictly encloses z: CORRECT.**
  - Both ac marks and both ad marks occur on C at the relevant times.
  - Each word has c/d at most at 4 residues mod 5 (computed, maximum 4).
  - The mark justification (both marks occur among U_0..U_4 at t = 4k+1, 4k+2) was computed.
- **34-candidate table: CORRECT, reproduced independently.**
  - Data: 268 words, 1,040 proper triangles, 965 edges lying in some triangle.
  - 340 closed 5-walks pass the mark test, giving 34 classes under rotation and reversal (orbits of size 10).
  - The 34 classes are exactly:
    - the consecutive R_i;
    - the consecutive P_i;
    - the 32 fillings of slots i = 0..4 by U_i or Q_{i+2}.
  - The R words are distinct from all P, Q and U words and from the centres.
- **Mixed-pentagon elimination: CORRECT.**
  - Facts computed for all 32 fillings at all 10 X times:
    - the letters from slot j are acdcd (j odd, h_j = 1) or bcdcd otherwise;
    - the only ab vertex is slot j, and it lies in S_j iff h_j = 1;
    - ac and ad have two runs each;
    - at odd j the two runs carry opposite marks.
  - From these, χ_ab = 2 − h_j and χ_cd = h_j. At odd j, K_c = K_d = 3 + h_j. At even j, K_c + K_d = 6 + 2h_j, from
    Euler alone; no marks are needed there.
  - With K_c(X_j) = K_d(X_{j−1}) and K_d(X_j) = K_c(X_{j+1}), this gives 2h_j = h_{j−1} + h_{j+1}.
  - Its only binary solutions are 00000 and 11111 (computed).
- **The four remaining types: CORRECT** (facts computed; gluing checked by hand).
  - All U: b is absent on C at odd j, K_b = 3, so the disk reduces to a wheel.
  - R, P and Q are 5-periodic. At all 20 times they have one ab run and two ac runs with opposite marks.
  - The 5-time shift fixes R_i and exchanges P_i and Q_i.
  - The R-disk keeps the class with C as the rim and loses a rim vertex.
  - P/Q: the exterior annulus plus the AUDIT2 §4 patch gives an exact annulus.
    - Inside C are z and its ≥ 5 neighbours, none on C (their words are non-periodic), so the order does not grow.
    - The orientation argument through the RAILS weight was checked only by hand: the exterior is periodic, so it
      contains no centre.
- **Capping argument: CORRECT.**
  - The off-rim double contact r_i x r_{i+2}: the quadrilateral cannot hold z. The pentagon has 4 R corners and the
    table forces the all-R type, which reduces and contradicts minimality.
  - Note: **5-connectivity does not use the P/Q exclusion**, only facial triangles, the 4-cycle reduction and the R
    reduction. It therefore holds for every smallest example. Only internal 6-connectivity needs "no P/Q pentagon".
  - The rim-degree minimum (pdf2 p. 4) is cited without re-check. Alternatively, 5-connectivity gives capped degree ≥ 5.
- **Cut lengths (Claim C): CORRECT.**
  - d = 5, one edge: |Γ_i| = 2d − 2 = 8.
  - Otherwise z's colour side has ≥ 2 vertices. If it had only z, the other side would weigh ≥ 6 > d − 2 when
    d ≤ 7. This gives |Γ_i| ≥ 2d + 4.
  - d ≥ 6: by pigeonhole some S_i holds 2 neighbours of z. Every neighbour of z is a/b at some X time and so lies in
    that S_j.
  - d ≥ 8: W_i ≥ d − 2 ≥ 6 for all i.
  - So a cut of length 8 forces d = 5, and 10 and 12 cannot occur. The dichotomy "all eight, or some cut ≥ 14" is then
    immediate.

## 3. Census consequence (Task 2): YES, with a cleaner route

Let N0 be the least |V(G)| over all 20-state classes (any lengths) and G0 a smallest example.

- **Route 1: direct.** By the note above, G0 itself (the cap) is 5-connected, with min degree 5 and the class at the
  degree-5 vertex v.
  - The class is a Kempe class whose states are all D-type with the R rim, so it contains a D-only Share component.
    This is the predecessor's Share ⊆ Kempe argument, unchanged, because the rim words are the same.
  - So G0 lies in planar_donly corpus 1, which is complete for orders 12..27 with 0 D-only components.
  - Hence N0 ≥ 28.
- **Route 2: the dichotomy as stated.**
  - Either G0 is 5-connected, or it has a P/Q pentagon. The P/Q pentagon gives an exact annulus with
    m ≤ N0 − 17, and AUDIT §5 then gives a 5-connected class of order m_min + 17 ≤ N0.
  - The same bound follows.
- **Bound: every 20-state bad-only Kempe class (any cycle lengths) needs |V(G)| ≥ 28.**
  - This is conditional on the planar_donly computation.
  - It also depends on the 20-time regular-disk reduction, which was checked by hand and by brute force on small disks
    only.
  - Each further complete order N of the c5m5 census raises the bound to N + 1.
  - The bound does **not** say that every class *is* 5-connected; only a smallest one is.
- **What remains.** Excluding 20-state classes at all sizes, and 40-state classes.

## 4. FORTY.md (Task 3)

- **Free involution and quotient 20-cycle: CORRECT, but purely combinatorial.**
  - R^10 on a bin of 4 states is a 4-cycle (one 40-orbit) or a double transposition (two 20-orbits).
  - F = d² in the first case, or a double transposition ≠ d in the second. F commutes with d, transports by R, and is a
    free involution commuting with R.
  - Double transpositions (the Klein group) fix every perfect matching and every 4-cycle on 4 points, so F preserves the
    unlabelled bin graphs.
  - The quotient is one 20-orbit. F ≠ d is exactly what makes it a single cycle.
  - This is a quotient of the **move system**, not a class on any disk. The note itself says so ("no assertion that two
    states identified by F agree on any region").
- **Bin-graph classification and star exclusion: not independently checked.** The triangle-free argument and the triple
  multiset argument were read and look plausible, but were not verified. The "case 2 on a single orbit" exclusion was
  also not checked.
- **Status.**
  - **Not a reduction.** It gives an exact test for when the quotient has the 20-state switch shape, which is a
    necessary condition for a patch collapse.
  - It also gives a **sufficient** condition for a geometric reduction 40 → 20: a quadrilateral with an ac path in
    every state and an interior component in one state. Its hypothesis is not shown to hold in any class.
  - The note concedes that a universal reduction is open.

## 5. Verdicts

| claim | verdict |
|---|---|
| general-perimeter disk test on regular disks (20 times, exceptional components) | CORRECT (hand; brute force on small disks, 0 failures) |
| no ≤ 4-cycle strictly encloses z | CORRECT |
| 34-candidate pentagon table | CORRECT (reproduced: 340 walks / 34 classes) |
| mixed elimination 2h_j = h_{j−1} + h_{j+1} | CORRECT (facts computed, algebra checked) |
| all-U wheel; R self-reduction; P/Q → exact annulus | CORRECT (word facts computed; gluing and orientation by hand) |
| cap 5-connected / internally 6-connected | CORRECT (5-connectivity needs no P/Q exclusion) |
| cut lengths: 8 ⇒ d = 5 ⇒ no 10, 12; otherwise some cut ≥ 14 | CORRECT |
| every 20-state class ⇒ \|V(G)\| ≥ 28 | CORRECT, conditional on planar_donly |
| FORTY involution / quotient 20-cycle | CORRECT, combinatorial only; not a reduction |
| FORTY star exclusion, case-2 exclusion, quadrilateral sufficiency | not checked (read only) |
