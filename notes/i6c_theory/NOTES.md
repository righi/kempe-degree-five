# i6c_theory: 20-state bad-only classes in internally 6-connected triangulations

15 Dec 2026, Claude (Opus 5.5 subagent). No commit or push. Tags: [proved] (argued here, unrefereed), [computed: scope], [guess].
Own scripts only, all `python -I`, a few seconds each. Nothing from ChatGPT folders or `oracle_dec14/src` was run.
Read first: AUDIT2 (placement), referee_annulus/AUDIT.md and AUDIT_LONGER.md (cuts, reductions), referee_witness81/AUDIT.md.

| script | what |
|---|---|
| `words.py` | the 268-word alphabet (AUDIT2 rules), the 10 neighbour words of the centre, their compatibility graph |
| `witness_words.py` | rebuilds the 20-class of `quick_dec15/r3_witness_m64.txt` from colouring 0, normalises, extracts words, tests the rules → `witness81_words.json` |
| `ball2.py`, `ball2t.py` | first versions of the 2-ball CSP (ball2.py had an off-by-one in the ring length, fixed; ball2t allows extra centres) |
| `ball2g.py` | 2-ball CSP around z for any link, neighbour degrees and star set T; ring-2 centres forbidden |
| `ball2c.py`, `centre_pos.py` | the same with ring-2 centres allowed; where those centres sit |
| `pcheck.py` | witness p-words against the CSP's unique patch solution |

## 0. Notation
Centre z has word (ab)^5 and winding k_z = 1. The ten neighbour words of z are U_i (membership M = {i}) and V_k (M = {k, k+1, k+2}).
Membership: M(x) = {j < 5 : w_j ≠ w_{j+5}}. x ∈ S_j iff j ∈ M(x).
Star: S_i = {z} ∪ (N(z) ∩ S_i). Cut: |Γ_i| = 2 + Σ_{S_i}(deg − 2) = 2 + 2W_i.

## 1. The rules are applied correctly (test on the witness) [computed]
- The class of colouring 0 has 20 states, 10 X and 10 Y. Each X state has exactly one rim-missing component.
- Normalising X_j by rim pattern abacd from r_j, and by parity of z, gives 80 words. All are in the 268-alphabet, every edge is compatible, and the Y formula gives ten colourings, all in the class.
- z = (ab)^5 and u_i = U_i. S_j = {z, u_j} and all five cuts are 8.
- The 2-ball CSP with T = all and all degrees 5 has exactly ONE solution. It equals the witness's p-words (p_i = apex(u_i, u_{i+1})), which reproduces AUDIT2's "only dcbab".

## 2. Centre link and cut lengths [proved, from AUDIT2 + AUDIT_LONGER]
- **Compatibility among N(z)-words** (computed): U_i ~ U_{i±1}. V_k is adjacent only to U_{k+3} and U_{k+4}. No V–V edge.
- So the link of z is a closed walk of length d = deg z on the 10-cycle C10 = U0 V2 U1 V3 U2 V4 U3 V0 U4 V1, with net turning +1. It has steps ±1 (through a V) and ±2 (U to U).
  - d = 5: exactly U0..U4.
  - d = 6: U0..U4 plus one V.
  - d = 7: two V's, or a back-step (e.g. U0..U4 U0 U1, or U0..U4 U0 V1).
- **Cut lemma.** Let n_i = |N(z) ∩ S_i| and a_i = Σ_{N(z)∩S_i}(deg − 2). In G of min degree 5, every S_i-vertex is off the rim, so its degree is at least 5.
  - S_i is a star iff W_i = d − 2 = a_i. Then |Γ_i| = 2d − 2.
  - Otherwise W_i ≥ max(d + 1, a_i, 3n_i), so |Γ_i| ≥ 2d + 4.
  - Consequences:
    - d = 5: |Γ_i| ∈ {8} ∪ [14, ∞), and |Γ_i| = 8 ⇔ star ⇔ (S_i = {z, u_i} and deg u_i = 5).
    - d = 6 (link U0..U4 V1): trees 1, 2, 3 contain two neighbours, so they are never stars and have |Γ| ≥ 16. Trees 0 and 4 have |Γ| = 10 (star, deg u = 6) or ≥ 16.
    - d ≥ 8: all cuts ≥ 2d + 4 ≥ 20, except that a star is possible when a_i = d − 2, length 2d − 2 ≥ 14.
    - Correction to the brief: "10 and 12 never occur" holds only for d = 5. For d = 6 a cut of 10 is allowed.
- **i6c.** "All five cuts = 8" ⇔ the patch. Then the 2-ball boundary p_0..p_4 is a separating 5-cycle with 6 vertices inside, so the patch is NOT internally 6-connected [proved].
  - "ONE cut of 8 ⇒ patch" is FALSE as stated. For d = 5 with T = {0} and deg u = (5, 6, 6, 6, 6) there are 5 local solutions (§3).
  - What holds: in i6c, some cut is ≥ 14 (d = 5), or d ≥ 6.

## 3. 2-ball CSP around z (d = 5) [computed: u-degrees 5–7; ring-2 words in the 268 alphabet; compat; S-consistency; star/non-star per T]
- **Lemma L5 (computed).** If no second centre word lies at distance 2 from z, the star set is exactly T = {i : deg u_i = 5}, for every degree vector in {5,6,7}^5 with any local solution.
  - The direction "star ⇒ deg 5" is proved (weight identity). The converse "deg u_i = 5 ⇒ S_i = {z, u_i}" is computed, degrees ≤ 7.
- **With ring-2 centres allowed**, 65 (degree, T) cases break L5. In every one of them a ring-2 vertex carries z's own word (a "twin" of z, adjacent to u_i, u_{i+1}).
  - Example: deg (5,5,5,5,6), T = ∅, ring 2 = C V2 C V4 C V0.
  - So L5 needs a "no twin centre" lemma. Gap.
- **|T| = 4 ⇒ deg of the fifth u ≥ 6.** At degree 6 there is exactly 1 local solution, with a ring-2 hexagon (computed, with or without centres).
- **Diamond-free degree vectors** (no three cyclically consecutive deg-5 u's) are all locally feasible with T = deg-5 set. Examples:
  - (5,5,6,5,6), T = {0,1,3}: 1 solution;
  - (5,6,6,6,6), T = {0}: 5 solutions;
  - (6,6,6,6,6), T = ∅: 11 solutions.
- **d = 6 and d = 7 links are locally feasible.**
  - d = 6, all degrees 6: 9 solutions, and only with T = {0,4}, i.e. cut tuple (10, ≥16, ≥16, ≥16, 10).
  - d = 7 at degree 6: two-V link 9 solutions; back-step links 690 and 130.
  - Links at all-degree-5 are infeasible for d = 6 and d = 7.
- **Conclusion.** The 2-ball admits many non-patch centres. A proof that i6c excludes 20-state classes cannot be local at radius 2. It must use the global tree/forest profile.

## 4. Minimal-counterexample context [proved unless tagged]
- (a) **Count.** In a minimal counterexample T, every 4-colouring of T − v (deg v = 5) is bad and uses 4 colours, so S4 acts freely. Every class has size divisible by 20 (THM-MOD20) and is balanced (Cor Dwalk). Hence **P(T − v, 4) ≡ 0 mod 480 at every degree-5 vertex v** (corollary; not found in REGISTRY by grep for "480"). Cheap to test as a filter. Usefulness [guess] low.
- (b) **No Birkhoff diamond in T.** With z of degree 5, three consecutive deg-5 neighbours u_{i-1}, u_i, u_{i+1} form a diamond (axis z u_i). So for d = 5 under L5:
  - the star set T has no three cyclically consecutive indices;
  - |T| ≤ 3, and |T| = 3 forces T = {i, i+1, i+3}.
  - The "all-eight" class is doubly excluded.
- (c) **"Every 20-state class contains a reducible configuration" is NOT derivable from radius-2 data.** Diamond-free 2-balls exist for all of d = 5 (T ∈ {∅, 1, 2, 3 stars}), d = 6 and d = 7.
  - The witness's 10 diamonds come from the patch, which is exactly what i6c already forbids.
  - Status: open. The size-≥ 40 conclusion for minimal counterexamples is therefore not available.

## 5. Size 40 (two R 20-cycles or one R 40-cycle) [assessment]
- **The certificate (AUDIT2 §2) is a statement about ONE R 20-cycle.** It needs:
  - (H1) every R step is the single ac switch at the first a (no rim-missing ac/bd component at those states);
  - (H2) the d-pairing [w_j = d] = [w_{j+5} = d].
  
  Given (H1) and (H2), Σ k_z = 1 for that cycle, whatever the class size (AUDIT2 §6; 283 planar cycles satisfy them).
- **In a 40-class made of two R 20-cycles**, each cycle carries its own centre if (H1) and (H2) hold. Neither is automatic:
  - (H1) fails when an X/Y state has extra rim-missing components;
  - (H2) came from X_{j+5} = (ab)_{S_j} X_j, which is a 20-state fact.
  
  The replacement for the pairing is FORTY's free involution F, which commutes with R (refereed as combinatorial only).
- **For an R 40-cycle**, words have 20 letters. The rim advances +3 per step, so the boundary term doubles. A cochain with link weight −10k would give **Σ k_z = 2** [guess]: two centres or one of winding 2. This needs a restricted 20-letter complex in which the rim is nonzero in H_1; the unrestricted W°(40) is null-homotopic (tutte45).
- **Next computation:** H_1 of the 20-letter complex under (H1) plus a shift-10 pairing derived from F.

## 6. Search specification for the explorer (i6c case)
- **Alphabet.** 268 words w ∈ {a,b,c,d}^{10} over X_0..X_9:
  - [w_j = d] = [w_{j+5} = d];
  - [w_j = c] = [w_{j−1} = d];
  - no bb cyclically.
  
  Y_j(x) = b if w_j = d; c if w_j = b; d if w_{j+1} = b; a otherwise. M(x) = {j < 5 : w_j ≠ w_{j+5}}; differences are only a↔b.
  Folding to the old 46 strings is valid only for vertices with M = ∅.
- **Edge rule:** proper at all 20 times (compat in `words.py`).
- **Rim and centre.**
  - Rim r_i: X_j colour 'abacd'[(i − j) mod 5]. 5-periodic, no rim chords. dist(z, rim) ≥ 3.
  - Centre z = (ab)^5. Its link is a closed walk of winding +1 on C10 (§2).
- **Profile constraints (all 20 times).**
  - Every 2-colour subgraph is a forest and every component meets the rim, with two exceptions at X_j:
    - the ab component S_{j mod 5} = {x : (j mod 5) ∈ M(x), w_j(x) ∈ {a,b}}. It must be a tree, contain z, and MISS the rim;
    - the cd subgraph has exactly one cycle, the boundary walk of S_j, of length |Γ_j| − 2(|S_j| − 1). Its component meets the rim.
  - S-consistency: adjacent vertices that are both a/b at X_j have equal [j ∈ M].
- **Frontier bookkeeping change.** The old search closes S_j at the seed (the patch). Now S_j must be tracked on the frontier as an "exceptional" component that must be sealed (lose all frontier vertices) before the rim is reached. Every other component must keep a frontier vertex. The cd cycle closes when S_j is sealed.
- **i6c constraints.**
  - Min degree 5 in G (rim vertices: K-degree ≥ 4).
  - No separating 3- or 4-cycle.
  - Every separating 5-cycle has one vertex on one side. Reject at the ear that closes a short cycle, or check on replay.
  - Forbid the patch (T = all).
- **Seeds**, smallest first, each a unique or small local 2-ball from §3:
  - (S1) d = 5, deg u = (5,5,5,5,6), T = {0,1,2,3}: unique 2-ball. This is the nearest relative of the patch.
  - (S2) d = 5, deg (5,5,6,5,6), T = {0,1,3}: unique, and diamond-free (relevant for minimal counterexamples).
  - (S3) d = 6, all degrees 6, T = {0,4}: 9 solutions.
  - (S4) d = 5, (5,6,6,6,6), T = {0}.
  
  Optionally forbid twin centres first (L5 then holds).
- **Cost/termination.** As in r4_fs, the cost is the number of new vertices. Frontier length is the width limit. The words are no longer 5-periodic, so the Z5-symmetric variant (string shift t − 2) still applies with the 268 alphabet.

## 7. Status summary
- **Proved:** link classification; cut lemma (any d); "8 ⇔ star at d = 5"; patch ⇔ all-8 ⇒ not i6c; in i6c some cut ≥ 14 or d ≥ 6; P(T − v, 4) ≡ 0 mod 480 in a minimal counterexample.
- **Computed:** the rules hold on the witness; L5 without twin centres; |T| = 4 ⇒ fifth degree ≥ 6; local feasibility of non-patch, diamond-free centres for d = 5, 6, 7.
- **Not true as stated:** "one cut of 8 ⇒ patch"; "10, 12 never occur" (true only for d = 5).
- **Open:** no 20-state class in i6c; "20-state ⇒ reducible configuration"; a size-40 placement theorem.
