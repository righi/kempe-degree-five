# vf20: violation-free Kempe components of size 20; the VF witness

13 Dec 2026, Claude (Opus 5.5 subagent). Tags: [proved] (written here, unrefereed), [computed: scope], [guess].
Own code only: `st.py`, `tc.py`, `cut3.py`, `sig.py`/`sig2.py`, `wit.py`, `anat.py`, `clos.py`, `wit2.py`, `girth2.py` (pole tools `pl.py`, `kc.py` copied from `../vfree`). Outputs `*.out`. Data read with `python -I` from this folder. No commit or push.

**Status change mid-run: CONJ-VF is REFUTED** (ChatGPT witness, `../vf_counterexample/witness874.b64`, coordinator-verified; re-verified here with my own parser, §4). Sections 1–3 were written before that news. They stay correct and now describe the witness.

## 1. Task A: structure of a size-20 violation-free component [proved]

Let K be a violation-free, D-only, full component with |K| = 20.

**Step 1: the lift.** Define ℓ(s) ∈ Z/10 by CRT: ℓ ≡ tail (mod 5) and ℓ ≡ h + c (mod 2). Then:
- closed and majority switches have Δℓ = 0;
- tailp switches have Δℓ = +7, headp switches Δℓ = +3.

R^5 maps each (layer, h) bin bijectively onto the other bin of the same layer. So every lift class L_ℓ has exactly 2 states.

**Step 2: fibres.** All states of a half-fibre (one singleton matching in one role) lie in one lift class, because they are joined by closed switches. The same holds for a whole majority fibre. So 2^m ≤ 2, i.e. m ≤ 1, for every matching.

**Step 3: closed cycles per state.** Two closed cycles in one state would give three distinct states in one lift class. So every state has at most one closed bicoloured cycle, and h = 1 + #closed. The two lift classes of a layer are therefore:
- a *rigid* pair (no closed cycles, h = 1);
- a *cycle* pair {s, s^C} (h = 0).

**Step 4: the cycle is of P type.** A t- or h-type cycle would be carried by the open path of the same pair (Lemma C2) into a rigid lift class. That is impossible. So C is a {tail, head} cycle (m_P = 1).

**Step 5: R.** All singleton fibres have size 2, so R is a permutation, and its cycles have length divisible by 10.

Exactly two abstract shapes remain:
- (I) two R 10-cycles, cross-linked by 5 κ-pairs;
- (II) one R 20-cycle, with antipodal κ-pairs {s_k, s_{k+10}} at k even.

Both shapes have 35 matchings.

This is the same classification as ChatGPT `chatgpt_vf_counterexamples.md` §2, derived independently here. The witness realises shape (II).

**Necessary local condition [proved].** In both shapes, for every rigid u:
- σ+(u) := R^{-1} κ R u equals σ−(u) := R κ R^{-1} u;
- this common state is rigid;
- it is not u.

At the level of colourings:
- tail(σ+u) = M_u Δ C and head(σ−u) = N_u Δ C^-;
- for σ+ = σ−, the paths satisfy q'' = p Δ C Δ C^- and p'' = q Δ C Δ C^-.

[computed: c5_30 (40 graphs), c4_26 (60), c5_32 (30), all pentagons; `sig*.out`]
- Among rigid states where Ru and R^{-1}u each have exactly one closed cycle, of P type: σ+ ≠ σ− in 165 cases; σ+ = σ− in 48 cases.
- In all 48 cases σ+u has 1–3 closed cycles, never 0.
- I had begun to try to prove "σ+ = σ− ⇒ σ+u not rigid". **The witness refutes it** (in shape II the condition holds everywhere). This is an example of a small-pole pattern that fails at 539 vertices.

**Near-misses in snark poles [computed, `m36.out`].** At order 36, graph 10201, Z = (4,21,20,26,27), there are size-20 components with:
- R = [10,10];
- 4 states of profile (0,0,2), plus t- and h-type cycles;
- h constant on each tail layer (tail-graded);
- 16 violations, all across one pentagram edge.

So on real snark poles the failure is "h layer-constant with an odd twist", not a broken lift.

## 2. Task B: reductions [proved; computed]

**Lemma 3CUT-VF [proved].** Let F be a five-pole with a 3-edge cut whose side H2 contains no stub. Let:
- F′ = F with H2 replaced by one vertex v;
- X = H2 + one vertex w (a closed cubic graph).

Then:
- states(F) = states(F′) × states(X);
- every Kempe component of F is K′ × Q, with K′ a component of F′ and Q a Kempe class of X;
- h_F = h_F′ + h_X + 1.

K′ × Q is violation-free ⇔ K′ is violation-free and Q is h-pure. In that case #viol(K′ × Q) = |Q| · #viol(K′).

*Proof.* The cut colours are distinct (parity lemma). That gives the product, and the component count gives the h formula. Switches come in three types:
- (i) inside H2: these are the switches of Q not through w;
- (ii) inside F′, not through v;
- (iii) through the cut: (C′ through v, C_w through w).

Mod S3, switching C_w equals switching all the other components of that pair. Each of those is a type-(i) switch, so Δh_X(C_w) = 0 whenever the type-(i) switches do not violate. Hence the violations of type (ii)/(iii) are exactly those of K′, lifted. Every switch of K′ lifts, so K′ is full. The converse holds by the same correspondence. The same argument works for a stub-free 2-edge cut (h_F = h_F′ + h_X). ∎

[computed, `cut3.out`]
- Inserted X − w for X ∈ {K33, prism, cube, pentagonal prism, two random impure graphs on 8 and 10 vertices} into 3 poles of c5_20/c5_22.
- State product, component product and #viol = |Q|·#viol(K′) all hold (0 failures).
- On the witness (§4): contracting its two triangles gives a **535-vertex witness** (still 20 states, 110 switches, 0 violations). It has girth 4, one 4-cycle and eight 5-cycles (`wit2.out`, `girth2.py`).

**Corollaries [proved].**
1. A vertex-minimal VF-type example (now: a minimal example of any class of poles with a violation-free D-only component) has no non-trivial stub-free 2- or 3-edge cut. In particular it has no triangle away from the stubs.
2. **"All-D" is invariant under these surgeries.** Since states(F) = states(F′) × states(X), F has an A state ⇔ F′ does (X colourable). So inserting 3-poles at 3-cuts, or Y–Δ, can never remove the A states of a VF example while keeping the class. Any surgery that kills A states and keeps a violation-free class must act across cuts of size ≥ 4.

The minimal-counterexample programme (closed-cycle reduction, square reduction) was not pursued further once VF fell.

## 3. Task C: |R(K)| ≠ 2 — data only [computed; not proved]

Samples: c5_30 (40 graphs), c5_32 (30), c4_26 (60), all pentagons, all D-only components (`tc_*.out`). Notation: CL = set of layers carrying closed/majority violations; SE = set of pentagram edges carrying singleton violations.
- (|CL| ≥ 1, SE = ∅) never occurs. So far, H_open-free implies violation-free.
- |R(K)| = 2 never occurs.
- When CL = {t} and the only kinds there are P/majority: SE is always exactly 2 of the 3 pentagram edges **not** touching t (11 cases).
- When CL = {t} contains t- or h-type violations: SE contains both edges at t, as the square identity forces, plus at least one edge not touching t.

The missing step is a reason why P-type closed violations at one layer force singleton violations away from that layer.

**Proved reduction.** If SE = ∅, then h is constant on every tail half-fibre and head half-fibre, so t- and h-type closed switches never violate. Componentwise "H_open ⇒ H" therefore reduces to: P-type and majority switches cannot violate when no singleton switch does. Not finished.

## 4. The witness (ChatGPT seed 874), anatomy [computed, own parser `wit.py`]

**Size and connectivity**
- 539 internal vertices, 811 edges including stubs.
- Girth 3: two triangles, which are its only non-trivial 3-edge cuts (computed with a random cut-space labelling on the graph with stubs merged into one vertex ∞).
- With ∞ added there are no 2-edge cuts. Internal edge connectivity is 2.
- Every edge is switched by some move of the class: the class is global, with no frozen region.

**The class**
- 20 D states, 110 switches, 0 violations.
- R is one 20-cycle, so shape (II).
- h = 0 states have exactly one closed cycle, of P type, of length 218, 224 or 226 (about 40% of the vertices). h = 1 states have none.
- So it realises §1 exactly: every lemma of Task A holds, and shape II is physically realisable.

**Tree closures T_j (`clos.out`)**
- Each T_j receives 12 lifts, forming exactly two Kempe classes of size 6, both h-pure (h = 1 and h = 0). This is as §1 predicts: {rigid_j, cycle_{j+2}, cycle_{j+3}} and {cycle_j, rigid_{j+2}, rigid_{j+3}}.
- The marks have the same colour only at the lifts of tail-(j+3) states (2 per class). They are **never** on a common bicoloured cycle in these classes. So locking holds inside the class, as it must for D states.

**The A colouring (stub word 20122)**
- It extends only to T_2. There the marks lie on a common {0,1} cycle: this is where global locking fails.
- Its T_2 class has more than 5,000 colourings (capped).
- Its F-component is mixed: at least 3,000 states (capped), 1,522 D and 1,482 A among those explored, and 934 of 1,852 D–D switches violate.
- Its minimum Hamming distance to the 20-class over S3 is 501 of 811 edges. It sits far away.

## 5. What all-D adds: the precise gap [proved reformulation; guess for the next target]

- [proved] Every component-local hypothesis is exhausted: a violation-free D-only full component exists (shape II, 539 or 535 vertices).
- [proved, hrigid §4] If F is all-D and **every** D component is violation-free, then h is Kempe-invariant on all of each T_j, not just on the lifted classes. In the witness the T_j classes of K are invariant; the failure is in other classes, which contain A lifts.
- [proved here] The A states of a pole are invariant under 2/3-cut surgery (§2). They cannot be removed by the insertion moves that build such classes (ChatGPT's triple insertion is a 3-cut-type move only on the prescribed matchings, not on all colourings).

The bridge must therefore be a statement about colourings **outside** K. The strongest candidate consistent with all data is pole-level H / Conjecture T. A violation-free class gives two h-pure 6-classes in every tree closure; T says some T_j of a snark has an h-changing switch somewhere.

**Single most promising next step.** Take the 535-vertex witness and search, in each T_j, for the shortest sequence of switches from a K-lift to a colouring with marks on a common bicoloured cycle. Or measure whether every T_j-class that contains a D lift outside K has an h-changing switch. A uniform "pure 6-class ⇒ an unlocked class exists in some T_j" would be the component-to-global statement that is needed. Test it on the order-36 multi-rigid poles first: they are all-D and have pure closure classes.
