# newangle_dec14: the smallest planar D-only component (size 20) and the rigid-state profile of planar R-cycles

14 Dec 2026, Claude (Opus 5.5 subagent). Tags: [proved] (argued here, unrefereed), [computed: scope], [guess].
Own scripts only (`prof.py`, `gaps.py`, `shift.py`, `errera.py`, run with `python -I`); they only aggregate the existing
per-state feature files `../halfturn/out/neg_{0,1,2}.jsonl` (made by `../halfturn/scan.py` from
`../dropped40/k5/runs/L_neg.txt`: 1,653 all-D R-cycles, complete for c5 <= 50, c4 <= 18, tri <= 15, C42-C60).
No new enumeration of colourings. No commit or push.

## 1. The two seeds are already covered (do not redo)

- Seed (a), "all-rigid D-only components are not planar": PROVED in `../vfree/NOTES.md` §1 Corollary (all-rigid means
  h = 1 everywhere, so every open singleton switch violates the planar law Δh = r, THM-H-PLANARLAW). Rigid C10 and C15
  cannot sit in planar poles. NEG-C6PRIME's 81 graphs are all-rigid size 10, so they say nothing new about the plane.
- Seed (b), "THM-MOD20 for D-only components of mixed planar poles": THM-MOD20 is already stated for every planar pole,
  with R the restricted map on D states (mod20 NOTES, convention list). Also `../vfree` §1: a planar D-only component is
  violation-free, balanced, and 20 | |K| (LEM-20K route).
- Size 20 is classified: `../vf20/NOTES.md` §1 shows a violation-free D-only full component of size 20 has shape (I)
  (two R 10-cycles, linked by 5 κ-pairs) or shape (II) (one R 20-cycle; odd positions rigid, even positions exactly one
  closed cycle, of {tail, head} type, and s_{k+10} = κ_C(s_k)). Shape II is realised OFF the plane by p527
  (`../vfreduce`, cyclically 5-connected, girth 5, mixed, non-planar).

## 2. New (small) step [proved, unrefereed]

**Lemma S20.** A planar pole has no D-only component of size 20 unless it has a planar all-D R 20-cycle of shape II,
i.e. with all ten states at odd positions fully rigid (no closed bicoloured cycle in any pair) and every state at an
even position with exactly one closed cycle, of {T,H} type.

*Proof.* Planar D-only ⇒ violation-free (vfree). Size 20 ⇒ shape I or II (vf20). In shape I both R-cycles have length 10;
they are all-D R-cycles of a planar pole, contradicting THM-MOD20. ∎
(Check before citing: vf20's R and mod20's canonical R must be the same map up to inversion; both are the tail-stub
switch, and mod20 notes that inversion does not change cycle types.)

## 3. How far planar all-D R-cycles are from shape II [computed: all 1,653 cycles of the scope above]

| quantity | planar maximum | shape II needs |
|---|---|---|
| fully rigid states on a 20-cycle | **6** (1 cycle); distribution 0:1380, 1:83, 2:125, 3:26, 4:17, 5:6, 6:1 | 10 |
| longest run of consecutive states that are rigid or have exactly one closed cycle (TH) | **5** (3 cycles) | 20 |
| distance (states differing) to the shape-II profile, best phase | min **8** of 20 | 0 |
| {T,H}-free states ((1,2)-Hamiltonian) on a 20-cycle | **10** (2 cycles: c5_50 #139339 v13 and mirror) | 10 |
| 40- and 60-cycles: rigid states | 0 | – |

- The planar law "h alternates along R" holds on all 1,653 cycles (sanity check of the data).
- pneg cycle 2's "at most 9 of 20 (1,2)-Hamiltonian states" is exceeded (10) on this larger scope. Q0 itself survives.
- **Near misses of the shape-II profile.** 22 cycles have closed cycles of {T,H} type only; 12 of them alternate exactly
  k+1 / k closed {T,H} cycles: k = 1 on 4 cycles (Errera c5_30 #3 v3/v13 and b5_c4_17 #283 v0/v16), k = 3 on 8 cycles
  (c5_50 #250694 v3/v26, b5_full_1 #449 v25/v26). **k = 0 (= shape II) never occurs.** Errera is literally shape II
  with one extra persistent closed {T,H} cycle in every state (consistent with halfturn §1, cross-checked).
- Rigid states do occur two steps apart (77 pairs), so the obstruction is not local at distance 2.

## 4. Assessment

- Target statement (new, open): **Q_rig: no planar all-D R-cycle of length 20 has rigid states at all ten positions of one
  parity.** With Lemma S20 it gives "no planar D-only component of size 20", the smallest case of (a_full) by hand.
  15 Dec: refuted for arbitrary planar triangulations by avenues/quick_dec15/r3_witness_m64.txt (the witness R-cycle has rigid states at all ten odd positions; see avenues/referee_witness81/AUDIT.md); open for internally 6-connected.
  Margin in the data is large (max 6 rigid, max run 5).
- Proof handle [guess]: in a rigid state the {T,H} part is the single open path P_TH, so for a never-swept face Ω,
  [f(Ω) ∉ {0, m}] = side of P_TH (no closed {T,H} cycles). The hole lemma (halfturn §3.1) fixes how f(Ω) turns every five
  steps, and the half-turn corollary forces each shape-II cycle C to enclose Ω. That gives a parity condition on the side
  of P_TH at the ten rigid states; check whether it contradicts the Z/4 quarter-turn rule. Hole-free cycles (18 known)
  need a separate argument.
- Limit: this only reaches size 20. VF classes of size 40+ have lift classes of size 4 and no classification. The
  computation adds nothing to the existence question beyond planar_donly (0 D-only in 156M poles). Value: a hand proof
  of the first case, and a sharp profile statement to test against p527-type constructions.
