# Referee audit of i6c_theory/NOTES.md

Referee: Claude (Opus 5.5 subagent), adversarial, 15 Dec 2026. No commit or push. NOTES.md and TWIN.md were not edited.
Every script below is the referee's own (prefix `ref_`), runs with `python -I`, and imports none of the author's scripts.

| script | checks | output |
|---|---|---|
| `ref_core.py` | 268-word alphabet, the 10 centre neighbours, their compatibility graph, distances on C10; cut = 2 + Σ(deg−2) on the witness | stdout |
| `ref_wit.py` | witness words from `quick_dec15/r3_witness_m64.txt` (index map below); admissibility, Y formula, compat, S-consistency | `ref_wit_words.json` |
| `ref_ball.py` | own 2-ball CSP (DFS, explicit solutions) plus a STRICT filter; seeds S1–S4, d = 6, 7; L5 sweep | `ref_ball.out` |
| `ref_d6.py` | d = 6 link U0..U4 V1, all degree vectors in {5,6,7}^6, stars only at trees 0, 4 | `ref_d6.out` |
| `ref_dbg.py` | why the d = 6 / d = 7 two-V solutions fail STRICT | stdout |

STRICT filter (not in the author's CSP): inside the 2-ball, at each of the 20 times and each of the 6 colour pairs,
(i) the 2-coloured subgraph has cycle rank 0, except rank ≤ 1 for cd at X_j when S_j is a star (its boundary 6-cycle);
(ii) no 2-coloured component consists of z/u vertices only (such a component has all its neighbours in the ball, so it
is a whole component of K that misses the rim), except S_j = {z, u_j} for ab at X_j when S_j is a star.
Both are necessary conditions from the 20-state profile (NOTES §6 / AUDIT2 §5: at Y no rim-missing component; at X only
S_j). The author's CSP imposes neither.

## 1. Link of z — CORRECT

- Computed: 268 words; z = (ab)^5 has exactly 10 neighbour words besides (ba)^5 (which shares no neighbour with z).
  Compatibility among them: U_i ~ U_{i±1}, V_k ~ U_{k+3}, U_{k+4} only, no V–V and no U_i ~ U_{i±2}. All 15 compatible
  pairs are at distance 1 or 2 on C10 = U0 V2 U1 V3 U2 V4 U3 V0 U4 V1.
- With steps ±1/±2 and net displacement +10 (link weight −10k, k = 1): d = 5 forces five +2 steps = U0..U4; d = 6 forces
  four +2 and two +1 steps = one V inserted. d = 7: three +2 and four +1 (two V's), or five +2 plus a cancelling pair
  (back-step). The note's list is right (it says "e.g.").
- Witness: with the index map below, z = 16 has word (ab)^5 and link U0..U4.
- Witness index map (needed to reproduce): the file's X_j is alphabet time A(j) = j (j even), j + 5 (j odd); alphabet
  time A(j)+5 is (ab)_{S_j} of it. With this all 80 words are admissible, the Y formula matches all five file Y
  colourings, all edges compatible and S-consistent; p-words are the dcbab family; vertex 16 is the only centre word.
  (Reading file X_j as alphabet X_j gives z = aaaaabbbbb, which is not admissible; `words.py` in the author's folder does
  that, `witness_words.py` normalises. Harmless, but the naive reading fails.)

## 2. Cut lemma — CORRECT, with one stated hypothesis

- Definition matches AUDIT_LONGER §1: |Γ_i| = |δ_K(S_i)| = 2 + Σ_{S_i}(deg − 2) = 2 + 2W_i (S_i is a tree, K is a
  triangulated disc, S_i off the rim). On the witness all five cuts were counted edge by edge: 8 = 2 + Σ(deg − 2).
- Proof check. Star (S_i ⊆ {z} ∪ N(z)): z's colour side is {z}, so W_i = d − 2 and |Γ_i| = 2d − 2. Otherwise the tree
  has a vertex at tree-distance 2 from z; it is on z's side, not adjacent to z (same colour), and has degree ≥ 5, so
  W_i ≥ (d − 2) + 3 = d + 1 and |Γ_i| ≥ 2d + 4. W_i ≥ a_i ≥ 3n_i is also right (redundant).
- **Hypothesis used: every vertex of S_i has degree ≥ 5 in G.** NOTES states it ("G of min degree 5"); it holds in a
  smallest example (AUDIT_LONGER Claim A) and in i6c with min degree 5, but not for an arbitrary planar triangulation.
- d = 5: N(z) ∩ S_i = {u_i} (U_i has membership {i}), so cut 8 ⇔ star ⇔ S_i = {z, u_i} with deg u_i = 5 (weight
  identity forces deg 5). d = 6 statements (trees 1–3 hold U_i and V1, never stars, ≥ 16; trees 0, 4: 10 or ≥ 16)
  correct. Additional remark: at d = 7 the back-step link U0..U4 U0 U1 has single-neighbour trees 2, 3, 4, so a
  cut of 12 is also arithmetically possible there; NOTES only mentions 10 at d = 6.
- "All five cuts 8 ⇔ patch ⇒ separating 5-cycle p0..p4 with z, u0..u4 inside (rim outside since dist(z, rim) ≥ 3)":
  CORRECT (this is AUDIT2 §4 plus the definition of i6c).

## 3. The two "corrections" — the earlier refereed statements are NOT contradicted

- AUDIT_LONGER Claim C reads: "if some |Γ_i| = 8 then d = 5 and every |Γ_i| ∈ {8} ∪ [14, ∞)". Its line "10 and 12 cannot
  occur" sits under that hypothesis (some cut 8). It is a statement about any 20-state class with interior degrees ≥ 5,
  not only smallest ones, and it is TRUE. NOTES' "holds only for d = 5" agrees with it; it corrects only a looser
  paraphrase in the agent's brief.
- "One cut of 8 ⇒ patch" appears in no refereed file (grep of replication/). It came from the brief. NOTES calls it
  "FALSE as stated", but what is shown is only that **radius-2 data do not imply it**: the 5 objects are local 2-balls,
  not 20-state classes. No global counterexample exists. Correct status: OPEN (not derivable locally).
- Exhibited and checked (STRICT passes, so they are not killed by any cycle or closed component inside the ball):
  d = 5, deg u = (5,6,6,6,6), T = {0}, my CSP finds exactly 5 solutions, all 5 pass STRICT. One of them, ring 2 in
  order (apex u4u0, apex u0u1, private u1, apex u1u2, private u2, apex u2u3, private u3, apex u3u4, private u4):
  cbabdcbabd, dcbabdcbab, bdcbabdcba, abaabaabab, bdcbabdcba, abdcbabdcb, babdcbabdc, ababaabaab, babdcbabdc.
  S_0 = {z, u0} (cut 8); S_1..S_4 leave the ball through ring-2 vertices with nonempty membership (cuts ≥ 14).
- Hypotheses: these 2-balls satisfy min degree 5 locally and contain no separating ≤ 4-cycle inside the ball; nothing
  about a smallest example (5-connected cap, Claim A) excludes them at radius 2. So: the earlier refereed statements are
  true; "one cut 8 ⇒ patch" is undecided, and the note should say "not provable at radius 2", not "false".

## 4. P(T − v, 4) ≡ 0 mod 480 — CORRECT (conditional on THM-MOD20 as stated), likely new but low value

- Every 4-colouring of T − v is bad (T is not 4-colourable), so it uses 4 colours. In fact S4 acts freely on the
  colourings of any graph that contains a triangle (≥ 3 colours used, so a fixing permutation fixes 3 points, hence
  all 4). So P = 24 · N, N = number of colourings up to names, and 24 | P(G, 4) is classical for every graph with a
  triangle.
- N ≡ 0 mod 20: R is a Kempe switch, hence preserves the Kempe class; REGISTRY DEF-R says R is a permutation on planar
  and all-D poles; THM-MOD20 says every all-D R-cycle has length ≡ 0 mod 20. So every class (all D in a minimal
  counterexample) is a union of R-cycles and has size ≡ 0 mod 20. Caveat: this uses "R is a permutation on planar
  poles" (DEF-R; AVENUE_MAP §sign2 shows R is NOT a permutation on all non-planar poles), and that R-cycle lengths are
  counted on states up to colour names (as in the witness: class of 20 = one R 20-cycle). NOTES cites only THM-MOD20;
  the bijectivity of R should be cited too. "Balanced" (Cor Dwalk) is not needed.
- 24 · 20 = 480: right.
- Literature: a short search found no congruence of P(G, 4) mod 5 or mod 20 for near-triangulations or minimal
  counterexamples. Tutte's golden identity concerns λ = φ + 2, not 4, and gives nothing here. The mod 24 part is
  classical; the mod 20 part is THM-MOD20 restated. Note that the statement is about a hypothetical object, so it can
  only serve as a filter, as NOTES says.

## 5. Radius-2 computations — counts reproduced; two feasibility claims fail the full profile (ERROR)

Encoding (author's `ball2g.py` read, then re-implemented independently in `ref_ball.py`): ring 2 = for each u_k, the
apex shared with u_{k−1}, then deg u_k − 5 private vertices; ring 2 is a closed cycle; S-consistency on every edge;
star i ⇒ weight identity and no a/b ring-2 neighbour of S_i at X_i; non-star i ⇒ some ring-2 neighbour of N(z)∩S_i is
a/b at X_i. This is the right relaxation, but it omits the 2-colour profile inside the ball (STRICT above). Witness:
the patch CSP has exactly one solution, equal to the witness p-words (dcbab family). Counts reproduced exactly:

| case | NOTES | my CSP | survive STRICT |
|---|---|---|---|
| patch, T = all | 1 | 1 | 1 |
| S1 (5,5,5,5,6), T = {0,1,2,3} (with or without centres) | 1 | 1 | 1 |
| S2 (5,5,6,5,6), T = {0,1,3} | 1 | 1 | 1 |
| S4 (5,6,6,6,6), T = {0} | 5 | 5 | 5 |
| (6,6,6,6,6), T = ∅ | 11 | 11 | 11 |
| **d = 6, link U0..U4 V1, all deg 6, T = {0,4}** | 9 | 9 | **0** |
| d = 6, all deg 6, T = ∅, {0}, {4}; d = 6/7 all deg 5 | 0 | 0 | 0 |
| **d = 7 two-V link, all deg 6** | 9 | 9 | **0** |
| d = 7 back-step U0..U4 U0 U1, deg 6 | 690 | 690 | 131 |
| d = 7 back-step U0..U4 U0 V1, deg 6 | 130 | 130 | 45 |
| **twin example (5,5,5,5,6), T = ∅, centres allowed** | (feasible) | 5 | **0** |

- **L5 (no ring-2 centres): CORRECT as computed.** All 51 feasible (degree vector ∈ {5,6,7}^5 up to rotation, T) pairs
  have T = {i : deg u_i = 5}, and every one survives STRICT. |T| = 4 ⇒ fifth degree ≥ 6, with 1 solution at 6: CORRECT.
- **Twin centres:** the 65 L5-breaking cases are reproduced exactly; **25 of them die under STRICT, 40 survive**, all with
  T = ∅ and a ring-2 centre word. The note's own example (5,5,5,5,6), T = ∅ is one of those that die (4 have a
  2-coloured cycle, 1 a closed component). The "no twin centre" gap remains real, but is smaller than stated.
- **d = 6 all-degree-6 (9 solutions, cut tuple (10, ≥16, ≥16, ≥16, 10)): ERROR.** All 9 have u4 as an isolated ac vertex
  at Y_4 (a rim-missing Kempe component at a Y time), or an ab component {u1, u2, u3} at Y_8 (`ref_dbg.py`).
  Likewise all 9 two-V d = 7 solutions have an isolated u0 in ac at Y_0. So these seeds (S3 in §6) are infeasible.
  d = 6 is nevertheless locally feasible for other degree vectors: partial sweep (`ref_d6.out`, stopped by a
  20-minute timeout at (6,7,7,7,6,5), 138 feasible (degrees, T) rows): 112 rows survive STRICT, all with T = {0} or
  {0,4}, e.g. (6,5,7,7,7,5), T = {0}: 264 of 264. No row with T = ∅ or {4} survived in that range.
- So the §3/§4(c) conclusions "d = 5, 6, 7 are locally feasible; diamond-free 2-balls exist" stand (d = 5 diamond-free
  vectors pass STRICT; d = 6 via other degree vectors; d = 7 via back-step links), but the d = 6 example given and the
  d = 7 two-V example are wrong, and seed S3 should be replaced.
- STRICT is still only necessary (cycles and components that leave the ball are not seen), so every "feasible" here
  means "not excluded at radius 2".

## Verdicts

| item | verdict |
|---|---|
| 1. link of z on C10, d = 5 ⇒ U0..U4, d = 6 adds one V | CORRECT (computed) |
| 2. cut lemma 2d − 2 / ≥ 2d + 4; d = 5: 8 or ≥ 14, 8 ⇔ star with deg 5; all-8 ⇔ patch ⇒ not i6c | CORRECT (needs min degree 5 on S_i, stated); checked on the witness |
| 3. "corrections" | AUDIT_LONGER is not contradicted (its "no 10, 12" is under "some cut 8"). "One cut 8 ⇒ patch" is not in any refereed file; it is not shown FALSE, only not derivable at radius 2 (GAP in wording). One of the 5 local solutions exhibited and checked |
| 4. P(T − v, 4) ≡ 0 mod 480 | CORRECT, given THM-MOD20 and that R is a permutation on planar poles (DEF-R; should be cited). The factor 24 is classical; the factor 20 is THM-MOD20. No prior congruence found |
| 5. radius-2 computations | counts reproduced; L5 CORRECT; d = 6 all-6 and d = 7 two-V feasibility ERROR (fail the profile inside the ball); twin gap 40 of 65 cases, not 65 |
