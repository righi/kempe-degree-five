# vfree: violation-free Kempe components, global identities, size-10 components

13 Dec 2026, Claude (Opus 5.5 subagent). Tags: [proved] (written here, unrefereed), [computed: scope], [guess].
Code: `pl.py`, `kc.py` (copies from `../pentcover`), `v1.py`, `v2.py`, `v3.py`, `vf.py`, `b1.py`, `c1.py`, `c2.py`. Outputs `*.out`.
Snark lists read from `../edgeT/data` with `python -I` from this folder. No commit or push.

Words used here: a *component* is a full Kempe component of the pole. Every single switch is allowed, closed or open, and Share components are the same thing. A *violation* is a switch with Δh ≠ r, where r = [tail changes], as in `pl.py`.

## 0. Correction to the brief (Task A premise)
- The registry's "escape ... planar cyclic-3 order 54" entries (OBS-NEG-ESCAPE, NEG-ESC-2PORT) are about **energy-one escape**, i.e. one-defect repair. They are not D-only Kempe components. No planar D-only full Kempe component exists anywhere in the repo:
  - `../fake/NOTES.md` cycle 1: 0 in 4,180 planar facial poles;
  - `NOTE.md` / CONJ-AFULL: 0 among 46,967 core plus 4,758 c4/tri full classes.
15 Dec: OUTDATED. A planar D-only component exists: the 81-vertex bad-only 20-state class, avenues/quick_dec15/r3_witness_m64.txt (audit: avenues/referee_witness81/AUDIT.md). It is balanced and violation-free, as the planar law requires.
- So the object "planar D-only component" that we wanted to compare against has never been observed. If it exists, it is a counterexample to rung (a_full) of `PROOF_SKELETON.md`.

## 1. Task A: what a violation-free component is

**Lemma F (D-only means forced) [proved].** For a D state with tail i, the forced pattern is exactly the condition "no open switch produces an A state". Proof:
- Switching the {M,P} path from i to j gives singletons at {j, i+3}. This pair is D only for j = i+1.
- Likewise, the {N,P} path from i+3 must end at i+2.
- The remaining paths are then forced. The {M,N} path and the second paths always stay D.

Hence every state of a D-only component (in ANY pole, planar or not, mixed or all-D) has the forced pattern.

**Corollary [proved, with the planar law of `../hrigid`].** Every D-only component of a planar pole is violation-free. With LEM-20K and THM-P this gives two more facts about such a component:
- its size is divisible by 20;
- it is balanced: it lifts to the Z/10 cover of the tail pentagram, and h equals the lift parity plus a constant.

In particular:
- no all-rigid component is planar-realisable (all-rigid means h ≡ 1, so every open singleton switch violates);
- rigid C10s and C15s cannot sit in planar poles.

**Structure of a violation-free component [proved].** Such a component K is balanced (from C ⇒ H at component level). There is a lift ℓ: K → Z/10 with ℓ ≡ tail mod 5 and r = Δℓ, and h = ℓ mod 2 + c. R^5 changes the sheet, so in each tail layer exactly half of the states have h = 0. With the fibre parity this gives 20 | |K|.
- Within one tail layer, h is NOT constant. "Tail-graded" must mean graded by the lift ℓ.
- K is "planar-like" in exactly the sense of the planar law: h is a role-change potential.

**Test outside the plane [computed].** Are there violation-free D-only components in non-planar colourable (mixed) poles?
- The 85 fake poles of `../fake` (88 D-only components, sizes 10 and 20; `v1.out`): every component has violations.
  - 57 are all-rigid C10s, with 40 violations: every open singleton switch.
  - The 31 size-20 components have 80 violations each.
- 2-switches of c4_22 (1,500 trials) and c5_28 (3 × 1,500 trials), at a random pentagon (`vf.py`, `vf_*.out`):
  - 1,032 D-only components, sizes 5 to 90, including 16 of size 40 and 4 of size 60;
  - **0 violation-free.**
- Together with the census (componentwise H on 3.8M components of all-D poles, `../pcomp`), no violation-free component is known in ANY pole.

**Conjecture VF [guess; evidence above].** No cubic five-pole has a violation-free full Kempe component consisting of D states.
- Planar case: by the Corollary, VF ⇔ (a_full) for D-containing classes, i.e. no D-only full component. This implies 4CT.
- All-D case: VF = componentwise H, which implies H, which implies 4CT.
- Non-planar mixed poles: tested above, 0 counterexamples.

15 Dec: OUTDATED. A planar D-only component exists: the 81-vertex bad-only 20-state class, avenues/quick_dec15/r3_witness_m64.txt (audit: avenues/referee_witness81/AUDIT.md). It is balanced and violation-free, as the planar law requires.

**Answer to the decisive question [assessment].** The data show no property that separates a planar D-only component from an all-D-pole component, because planar D-only components do not occur. What separates the planar case is the planar law: it makes any planar D-only component violation-free. In every pole computed, violation-free components simply do not exist.
- So a proof of H that goes through "a single component has a violation" must hold in planar poles too. There it is the statement that D-only components do not exist, a (strengthened) 4CT.
- Therefore componentwise H cannot have a proof that is purely local to the component and uses nothing from the plane. Any such proof would also prove (a_full).
- The global all-D hypothesis is the only thing distinguishing H from VF. No evidence was found that it is needed: VF holds everywhere tested.
- I found no single-component invariant that forces an A state elsewhere. A per-component counting invariant cannot do it either: the fakes show that D-only components with A states elsewhere have the same counting profile.

## 2. Task B: global identities [computed, negative]
- `b1.py`: per tail layer, S_t = Σ(−1)^h and the weighted sum Σ(−1)^h 2^{−#closed}. If every component were violation-free, then S_t = 0 for every t (half of each layer has h = 0).
- **At pole #742 of c5_34 (Z = (14,15,24,25,16)) S_t = 0 for all five layers (n_t = 8).** So per-layer signed counts cannot certify H there.
- The weighted sums are −7/8 or 1, nonzero. But nothing forces them to vanish for violation-free components (h is constant only on fibres), so they give no contradiction.
- c5_28 sample: S_t takes many values, including 0 at most layers. Dead as a certificate, in line with "pure counts" being blocked.
- Closure identities (Lemma A1 on each T_j, Hamiltonian counts) hold in every class. They are automatically satisfied by layer-constant data, so they cannot see violations (§3). Nothing new survives.

## 3. Task C: size-10 components

Setting: |K| = 10. R is a bijection between tail layers, so each layer has 2 states.

**Lemma C1 [proved].**
1. Each state has at most one closed bicoloured cycle. Two closed cycles C1 ≠ C2 would give three distinct states s, s^{C1}, s^{C2} with the same stub word. The stub word fixes the colour renaming, so they are distinct.
2. The layer partner of a non-rigid s is s^C, which has the same cycle C.
3. Consequently h = 1 on rigid layers (5 open paths) and h = 0 on non-rigid layers (one extra cycle). So h is layer-constant.
4. Closed and majority switches never violate. (The majority switch of a state with no closed {M,N} cycle is the identity on partitions.)
5. A singleton switch across pentagram edge {t, t+2} has r = 1, so it violates iff h_t = h_{t+2}.
6. Hence V_K = the monochromatic edges of the 2-colouring h of the pentagram 5-cycle. Their number is odd, so K always has a violation (componentwise H for size 10, independent of LEM-20K).
7. |R(K)| = 1 iff exactly one layer differs from the other four. |R(K)| = 3 iff the pentagram colouring has 4 colour changes. Otherwise R(K) = ∅.

**Lemma C2 (transport) [proved].**
- If a closed {X,Y}-cycle C of s is vertex-disjoint from an open path q, then C is a closed {X,Y}-cycle of s^q. (A shared vertex forces a shared edge.)
- Open paths of the same pair are always disjoint from C. So a 't' cycle (in the complement of the tail class) at layer x is an 'h' cycle at layer x+2, and conversely. In a size-10 component, layer x is of type t ⇔ layer x+2 is of type h.

**Exclusion needed for |R(K)| ≤ 1.** Write P for a layer whose cycle is a closed {tail, head} cycle. Two configurations must not occur:
- (F1) P-layers at two pentagon-adjacent tails x, x+1;
- (F2) a t-layer at x, a P-layer at x+1 and an h-layer at x+2.

**[computed]**
- In every size-10 component, all closed cycles that occur have the SAME edge set: 167 + 53 components, c5_30 (60 graphs) and c5_32 (25 graphs), `c2.py`.
- The non-rigid layers form a transport path of that one cycle (`c1.py`). Layer patterns up to rotation (`v3.py`, c5_30 and c5_34): `----P` (122), `--P-P` (10), `--t-h` (60), `-Pt-h` (27), `-hP-t` (35), and rigid-only (57, the fakes).
- The P-cycle moves to the layer of an open path it misses: missing q1 ⇒ P at +3; missing p(2,3) ⇒ P at +2; missing p(1,4) ⇒ t at +2; missing q2 ⇒ h at +3.
- F1 and F2 never occur. This agrees with pcomp's report that size 10 gives |R(K)| ∈ {0,1}.

**Status:** reduction proved; the exclusion of F1 and F2 is open. It would follow from:

**Conjecture C3 [guess; computed as above].** In a size-10 component the unique cycle C is never destroyed and re-created along a path through rigid layers. Equivalently, the set of layers carrying C is pentagram-connected under the single transports of Lemma C2.

## 4. |R(K)| ≠ 2 (coordinator's question)

**Pentcover B2 applied per component [proved; the argument uses only V ≠ ∅].**
- R(K) ∈ {∅, one position, a pentagram-adjacent pair {t−1, t+1}, a complement of one pentagram edge}.
- So B2 does NOT exclude |R(K)| = 2.
- |R(K)| = 2 happens exactly when all violations of K are: closed or majority switches at tail t (at least one of them), together with singleton switches across {t, t+2} and {t, t+3}.

**Square identity [proved].** Let C be a closed cycle of pair {X,Y} at s, and let q be an open path of the same pair. Then

viol(C at s) + viol(C at s^q) + viol(q at s) + viol(q at s^C) = 0 (mod 2).

Reason: h is a function, and the two q-switches have the same r.

- For a 't' or 'h' cycle at tail t, this ties a closed violation at layer t to the closed switch at layer t+2 or t+3, which is non-violating when |R(K)| = 2. The parity is then carried by two singleton switches across a pentagram edge at t, which are allowed to violate.
- So the square alone does not give a contradiction. A 'P' cycle at layer t only squares with the majority switch, inside layer t.
- |R(K)| = 2 is still open here. The next tool is the fibre count (pentcover (b)) applied to the fibre of the cycle at layer t.

## 5. Most promising next step
Decide Conjecture VF off the plane with a targeted search: larger non-planar colourable poles, e.g. toroidal graphs and 2-switches at orders 32–36, looking for D-only components of size 20k with h = lift parity.
- A violation-free D-only component of a mixed non-planar pole would identify exactly what all-D must add. It would be the first object of that kind.
- Its absence would make VF (uniform over all poles) the target. Then the planar case is (a_full), so any proof must use a property that fails for planar D-only components. By the Corollary, such components would be balanced and of size 20k. A good concrete check: does every balanced D-only component of size 20k in non-planar poles have a violation by a counting reason?
