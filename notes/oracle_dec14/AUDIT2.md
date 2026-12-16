# AUDIT 2 of the oracle reply "Five cycles around one face" (15 Dec 2026)

Referee: Claude (Opus 5.5 subagent), adversarial. One AI referee, no human. No commit or push. Source: `src/Five-cycles.pdf`
(9 pp., UNTRUSTED; text via `ext2.py` → `pdf2.txt`) and `ORACLE_REPLY_2.md`. The oracle's script was not seen and not run.
All scripts are my own and run with `python -I` (the dumper `dump.py` runs in WSL on top of `../halfturn/hlib.py`, read-only).

| script | checks | output |
|---|---|---|
| `cert.py` | words, admissible pairs/triangles, the 23 rows + symmetry expansion, triangle sums, rim, centre links, rim neighbours | `cert.out` |
| `cert2.py`, `cert3.py` | missing pairs, completeness (B-sequences, quadruple classes), H_1 of the word complex, homology of rim and links | `cert3.out` |
| `words.py`, `words2.py` | pp. 4–9 word tables, patch, p. 6 forests inside the patch, p. 7 membership table, rim degree-4 lemma | `words*.out` |
| `dump.py` (WSL), `analyze.py`, `analyze2.py`, `datatest.py`, `datadbg.py` | the 1,638 planar all-D R 20-cycles of `../dropped40/k5/runs/L_neg.txt` | `dump_*.jsonl` (8 MB, regenerable), `analyze*.out`, `datatest_errera.out` |

## 0. Prior art (read before judging)
- Pairing X_{j+5} = (ab)_{S_j} X_j is vf20 shape II (s_{k+10} = κ_C(s_k)). The ab tree S_j is AUDIT §4.
- **Centre = our hole Ω.** halfturn's "faces" are the vertices of K. The centre word (ab)^5 has the colour cycle a,d,b,c
  over X/Y times: this is the quarter-turn rotor (halfturn §2, Tutte's period-4 centre, tutte45). halfturn's half-turn
  corollary ("every shape-II cycle encloses Ω") assumes that a hole exists. 18 hole-free planar 20-cycles are known.
- **The winding idea is ours.** tutte45/complex §9 ("coordinator's winding conjecture") showed that in the unrestricted
  profile complex W°(20), K(20) is null-homotopic. So no winding cochain exists there. tutte45/centre §0 says every
  labelled-disc argument only restates a π₁ fact.

## 1. Word identities (Task 1)
Notation: X' is X_j with the ac component C0 at r_j switched; rename is c→a, d→b, a→d, b→c; Y_j = rename(X').
- **[w_j = c] = [w_{j−1} = d], the Y_j formula, and "no b at consecutive X times": CORRECT.** They follow from the step
  alone:
  - Y_j = b ⇔ w_j = d;
  - Y_j = c ⇔ w_j = b;
  - on {a, c}, Y_j ∈ {a, d}, with Y_j = d ⇔ w_{j+1} = b.

  Hypothesis needed: every step is the single primal switch of the ac component at the first a. In the 20-state class
  this holds because no rim-missing ac or bd component exists, so the Tait swept side is exactly C0 (the PDF's p. 1
  argument).
- **S_{i+5} = S_i, Γ_{i+5} = Γ_i: CORRECT.** Needs the 20-state structure:
  - the switched state has the same rim and still has a rim-missing component;
  - Y_{j+2} and Y_{j+7} have none.
- **[w_j = d] = [w_{j+5} = d]: CORRECT.** It follows from the pairing, since an ab switch fixes c and d.
- Rim chords are impossible: r_i and r_{i+2} are incompatible (computed).

## 2. Certificate (Task 2): CORRECT, verified independently
- **Admissible data.**
  - Admissible words (the three identities, no cyclic bb): 268. Centres (ab)^5 and (ba)^5 are among them.
  - Admissible triangles (proper at all 20 times, Y by formula): 1,040.
  - The rim words (adcab)^2 shifted are admissible. The Y formula reproduces the rim at Y times.
- **Rows.** The 23 rows were reconstructed. Every row word is admissible, and the dash falls exactly on a centre word.
- **Symmetry expansion.** The PDF pseudocode gives **1,890 directed keys with 0 conflicts**. The reflection
  w ↦ swap_cd(w(−t)) preserves admissibility. Antisymmetry holds by construction and is consistent.
- **Completeness.**
  - The 1,890 keys are exactly the non-centre ordered pairs lying in some admissible triangle. The other 160 compatible
    pairs lie in no admissible triangle, so they can never be edges of K.
  - B-sequence counts are 18 (D = 01012) and 34 (D = 01023), as stated.
  - All D sequences give 6,240 labelled quadruples. They yield exactly the 1,040 admissible triangles and fall into
    23 classes under slot permutation, shift and reflection. The 23 rows hit all 23 classes.
- **Property (1).** All 1,010 centre-free admissible triangles have oriented sum 0.
- **Property (2).** All five rim edges have weight −2.
- **Property (3).** Each centre has exactly 10 neighbour words, U_0..U_4 and V_0..V_4, as on p. 3, plus the other
  centre word.
  - The two centres are compatible but have no common neighbour. Adjacent centres are therefore impossible: every edge of
    K lies in a triangle.
  - Every link transition is ±1 or ±2 on the U/V 10-cycle with weight = −displacement. No antipodal step occurs. So the
    link weight is −10k.
- **Extra finding: the certificate is canonical.**
  - The centre-free word complex has V 205, E 945, F 1,010, and H_1 of rank 3 (mod p = 1000003).
  - rim, L_(ab)^5 and L_(ba)^5 are pairwise homologous and nonzero.
  - So no other triangle-local cochain adds anything beyond Σ k_z = 1.

## 3. Global step and consequences (Task 3): CORRECT
- **The sum.** Σ over centre-free faces = ∂K − Σ_z (positive links), as chains. The stars share no triangle, since
  centres are non-adjacent.
- **Centres are away from the rim.** Rim words are not centres. Rim neighbours are 5-periodic, which I verified: all 8
  compatible words, and the p. 4 table matches exactly. So no centre is on or next to the rim.
- **No centre ⇒ −10 = 0.** So a centre exists and Σ k_z = 1. The sign is tied only to the rotation direction relative to
  the geometric orientation.
- **The consequences follow.** Every V_i is entered only from U_i or U_{i+1}, so a positive winding visits U_0..U_4 in
  order. This gives:
  - the common vertex z;
  - five branches (U_i ∈ S_i only);
  - fourfold overlap;
  - no nesting;
  - distance ≥ 3;
  - avoidance of rim triangles.
- **Length even and ≥ 8.** This uses AUDIT's identity W_p = n − δ_p + T − 2T_p with the b-table valid in every state,
  so the a-part and b-part of S_i have equal Σe, and e(z) ≥ 3.
- **p. 7 (path statement, |k_z| = 1).**
  - The membership table was recomputed and matches.
  - The square projection preserves winding.
  - The separation and cutting arguments were checked by hand and are correct.
  - Data agree: k ∈ {0, 1} always (§5).

## 4. Length-8 reduction and annulus (Task 4)
- **Forced patch: CORRECT.**
  - S_i = {z, u_i}, deg z = deg u_i = 5.
  - U_i and U_{i+2} are incompatible.
  - The p_0 candidates are exactly dcaaa, dcaab, dcaba, dcbaa, dcbab. Only dcbab is compatible at all 20 times, for both
    phases of z.
  - p-words differ from rim words.
  - The patch is proper at all 20 times.
- **Annulus table: CORRECT.**
  - Inner colours: dbabc at X_0, bcdcd at Y_0.
  - Boundary splits: ac {r0, p4} | {r2, r3, p2}; ad {r0, r4, p2} | {r2, p0}.
  - ab vertex sets as stated.
- **Equivalence (p. 6): CORRECT in both directions** (checked by hand; patch components computed for both phases).
  - Inside the patch, the X_j ab piece {z, u_j} is detached.
  - The ac and ad pieces each touch exactly one of the indicated p vertices.
  - The Y_j ab piece touches only p0.
  - **Sufficiency.** ac, ad and Y-ab are given. bc, bd and cd follow from "forest ⇒ complementary components meet the rim"
    plus the Hex-type separation. All other switches are global permutations.
- **≤ 5 extra vertices impossible (pp. 8–9): CORRECT as far as I can check.**
  - All word tables were recomputed and match exactly: the 10 periodic words, the 7 disjoint orbits, the 9 neighbour
    lists, and the 5 third-vertex rows.
  - The counting (marks, no double use, 1+1+2 = 4 < 5) and the forcing (A_0 → A_3, C_0 → C_2, shifts) were checked by
    hand.
  - The final separation by the triangle p0 r1 r2 was checked by hand: p1 and p4 are outside via the X_0 ac tree
    {r0, p4}; q0 is in the inner sector; r1 and r2 are c and d at Y_0.
  - The 0-extra strip (p. 5) is a special case. Only P3 and P4 are compatible with r0, which forces all rim degrees to
    be 4. The lemma "consecutive degree-4 rim vertices are impossible" was recomputed: only two combinations exist, with
    an isolated cd edge at X2/X7 or at Y4/Y9.
- **Bound.** |V(G)| ≥ 23 in the length-8 case. Note that `planar_donly` already has 0 D-only classes for all
  5-connected, min-degree-5 triangulations with n ≤ 27, and for all 4-connected ones with n ≤ 19. So the bound is new
  only outside that census.

## 5. Data (Task 5) [computed: all 1,638 planar all-D R 20-cycles]
- **Normalisation.** A labelling with +3 rim advance per step exists on all 1,638.
- **The hypotheses fail in the data in two ways.**
  - **Single-component steps.** Some step sweeps extra components (impure step) on 1,330 cycles. Example:
    c5_48 #4786 v11 at steps 7–9 swaps ac and bd at once.
  - **d-pairing.** Fails at both parities on 736 cycles.
- **Weak version holds verbatim on 283 cycles.** On these, every vertex word is admissible at one parity (never at
  both). This includes Errera, where face 13 = Ω has word (ba)^5. On all 283:
  - every centre-free triangle sums to 0;
  - exactly one centre has k = 1; 8 cycles have 2–3 extra centres with k = 0;
  - **centres = never-swept vertices exactly.**

  So the winding theorem is really a theorem about planar R 20-cycles with admissible words: "a hole exists".
- **The 20-state component profile never occurs.** None of the 283 has X: exactly one ab component missing the rim, and
  Y: none. The minimum at X is 1–4 rim-missing components, at Y 0–3.
- **Local constraints alone are realisable by planar discs.** Any exclusion must therefore use the component conditions.
- **p527 (non-planar shape II).** Shape II supplies the Tait analogue of the pairing, but there are no faces, so no face
  potential and no vertex words.
  - The first failing step is §1's [Plane] identification: the closed dual cycle = the cut of a primal tree via the
    F_2² potential.
  - The summation over a disk also fails.
  - Not computed: p527 has no embedding data.

## 6. Assessment (Task 6)
- **New versus ours.**
  - The winding cochain is the coordinator's "winding around the missing centre" idea (tutte45 §9). That idea is
    provably dead on the unrestricted W°(20).
  - **New:** on the paired, single-step word complex it is alive. Rank-1 span, rim ~ link ≠ 0, so a hole/centre exists
    in the 20-state case.
  - This turns halfturn's conditional half-turn corollary into an unconditional statement for that case. It adds the
    five-branch, overlap, |k| = 1 and path structure, and the length-8 annulus reduction. All of this is new to the repo.
- **Scope.**
  - The argument works for any cycle lengths in a 20-state class. It also works for any planar R 20-cycle whose words are
    admissible, whatever the class size: the 283 examples above.
  - It does not reach 40-cycles or larger classes. Those need a length-20 word complex with a pairing analogue, and
    tutte45 shows that the unrestricted W°(40) is null-homotopic.
- **Next step.**
  - The homological content is exhausted, and the local constraints are realisable.
  - So the next steps are:
    - (a) finish the length-8 annulus search with ≥ 6 extra vertices (the annulus20 agent);
    - (b) for general lengths, run a component-constrained search outward from the forced centre neighbourhood (z,
      branches, |k| = 1 path alternation), using the 268-word alphabet as a CSP;
    - (c) use the 283 locally admissible planar cycles as a test bed: why do their extra rim-missing components appear?
  - Ultimately this needs a proof that the single-ab-tree / no-component profile is incompatible with the forced centre.

## Verdicts
| claim | verdict | ours / new |
|---|---|---|
| c-rule, Y formula, no consecutive b | CORRECT (needs single-component ac steps only) | elementary; new phrasing |
| pairing S_{i+5} = S_i, d-identity | CORRECT (needs the 20-state structure) | ours (vf20 shape II) + AUDIT §4 |
| 23-row certificate: well defined, antisymmetric, complete, (1)–(3) | CORRECT (independent code) | new (the idea is ours, tutte45 §9; the working restricted complex is new) |
| global sum, Σ k_z = 1, centre exists | CORRECT | new; centre = our hole Ω |
| five branches, fourfold overlap, no nesting, dist ≥ 3, rim triangles | CORRECT | new |
| length even, ≥ 8 | CORRECT (uses AUDIT's identity) | new |
| p. 7 paths through z, \|k_z\| = 1 | CORRECT | new |
| length-8 forced patch, annulus table, equivalence | CORRECT | new |
| ≤ 5 annulus extras impossible, \|V(G)\| ≥ 23 | CORRECT (tables computed, logic by hand) | new; weaker than the planar_donly census inside its scope |

No ERROR found. Main caveat: everything hinges on the 20-state hypotheses. The certificate's local system is realised by
283 real planar discs, so the case is not excluded.
