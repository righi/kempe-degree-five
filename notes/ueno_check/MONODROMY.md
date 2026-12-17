# Monodromy of Ueno's boundary covering H_B(C) → Γ on the Paper III examples, and his models D_ℓ

16 Dec 2026. Author: Claude (Opus 5.5 subagent). Our own code only. It uses the standard library and sympy 1.13 (already
installed) and was run with `python -I`. No ChatGPT code was run. The family H_k was built by `../../anc/fam_family.py`,
the referee rebuild, which is our own code. `notes/lock87/witness99.txt` was read as data only.
Source: S. Ueno, Zenodo 10.5281/zenodo.25260635 (v1.1.0). We read its extracted text a local text extraction of the PDF (not included) as untrusted data.
Labels:
- **[source: p.N]** is Ueno's text, printed page = PDF page.
- **[computed]** is our run, with the output files listed below.
- **[proof]** is a short argument given here.
- **[conjecture]** is a guess.

Files in this folder:
- `um_core.py` builds the class, H_B(C) and Γ.
- `um_monodromy.py` does all of §2 and §3 (`um_out67/81/87/99.txt`, `um_outH1/H2/H3/H6.txt`).
- `um_epsilon.py` finds the two Z/2 characters (`um_eps.txt`).
- `um_model.py` builds the twisted models (`um_model_out.txt`).
- `um_out99_uenocheck.txt` is our earlier `ueno_check.py` run on the 99-vertex graph.

Reproduce:
- `python -I um_monodromy.py ../../anc/witness67.txt` takes about 2 s.
- `python -I um_monodromy.py --family K` builds H_K.
- `python -I um_monodromy.py ../lock87/witness99.txt` takes a few minutes, because the Galois closure has 245,760 vertices.
- `python -I um_model.py 4`, then `python -I um_model.py L family`.

## 1. Ueno's definitions

- **H_B(C)** [source: p.8]: the graph on the class C with "only those Kempe edges whose exchanged component meets B. Interior
  edges are deleted, not contracted".
- **Γ** [source: Thm 3.2, p.11]: the graph on the 120 full proper boundary words, with 8 operations (3.1). For persistent C,
  boundary restriction ev_B : H_B(C) → Γ is a covering. Γ is connected, simple and 8-regular, with 480 edges.
- **Γ̂** [source: p.14]: a double of Γ by a parity η. Type-preserving edges keep η, and type-changing edges flip it.
  H_B(C) → Γ̂ is also a covering [source: Thm 3.6, p.15].
- **φ, F, Q, M** [source: pp.12–13]:
  - φ replaces w_{i+2} = r by d; its lift F is the {r,d}-exchange at b_{i+2}.
  - Q is the fibre over w_0 = (r,a,r,b,d).
  - The normalized return is M = π⁻¹F⁵ on Q, and |C| = 120|Q|.
  - Cor 3.9 [source: p.18]: every M-cycle is even and ≥ 4. "Flatness" is M⁴ = 1 [source: Q4.11, p.24].
- **Monodromy.** Ueno gives **no formal definition of a monodromy group**. He uses "monodromy within a fibre" informally (p.3,
  p.19, p.20), and M is his only fibre invariant.
- **Commutation complex K** [source: §4.2, pp.20–21]: Γ plus the squares (4.4): (R,P′), (F,Q′), (U,Z), (R,W), (P′,W), (F,V), (Q′,V).
- **Models D_ℓ** [source: Thm 4.7, pp.22–24]:
  - For every even ℓ ≥ 4, D_ℓ = {(w,z) : z ∈ Z/5ℓ, z ≡ 3·type(w) mod 5} with 120ℓ vertices.
  - A type i → i+2 edge lifts as z ↦ z+1, and type-preserving edges as z ↦ z.
  - It is a "finite connected **regular** ℓ-sheeted covering". The proof says "the translations z ↦ z+5j are deck
    transformations acting transitively on each fibre, so the covering is regular".
  - So the deck group and the monodromy group are both **cyclic Z/ℓ, acting regularly** (order = degree = ℓ).
  - The lifted return M̃ is one ℓ-cycle.
  - Cor 4.9 [source: p.24] takes disjoint unions of D_ℓ to realize any permutation whose cycles are even and of length ≥ 4.
- **Questions.**
  - Q4.11 [source: p.24]: "Must M⁴ = 1 for every persistent class …? More generally, which finite coverings of Γ̂ can occur
    as components of H_B(C)?" Q9.2 [source: p.62] repeats it.
  - Ueno states that D_ℓ "do not show that D_ℓ is realizable" [source: p.62]. He also states that the construction "collapses
    the branching in the choice of interior components, which an actual coloring space would retain" [source: p.24].

## 2. The cover for G_67, G_81, G_87 [computed]

All three graphs give **the same cover of Γ**: the isomorphism invariant over Γ is identical (sha `642e5a8ad017f4fd`), and so
is every line of output after the first. The invariant is the canonical form of the fundamental-cycle monodromy, minimised over
fibre relabelings.

- **The cover.** H_B(C) has 480 vertices and 1920 edges and is connected. It is a 4-sheeted cover of Γ. Its fibre Q over
  w_0 = abacd has 4 points, with Tutte parities J = (1,1,0,0).
- **The group.** Of the 361 fundamental cycles of Γ, 7 act non-trivially. **G has order 8**: 5 involutions, 2 elements of
  order 4, cycle types {e, 3×(2,2), 2×(2,1,1), 2×(4)}. So **G ≅ D_4**, the dihedral group of order 8; it is the only
  transitive group of order 8 on 4 points. G is non-abelian, transitive and **not regular**.
- **Stabilizers and blocks.**
  - The point stabilizer is ⟨(2 3)⟩, a reflection, and is not normal.
  - The only block system is {0,1}|{2,3}, the **Tutte parity classes**. The action on the blocks is Z/2 with kernel ⟨(01),(23)⟩.
  - The centre is ⟨(01)(23)⟩ = ⟨M²⟩.
- **Deck group.** The deck group (the centralizer of G) is Z/2 = ⟨M²⟩, and H_B(C)/deck ≅ Γ̂.
- **M.** M = (0 2 1 3) ∈ G generates the normal rotation subgroup Z/4. Ueno's rotation loop L_{w0} (5 φ-edges, then a
  type-preserving path back) has monodromy (0 2)(1 3). That is a **reflection**, not M as in D_ℓ.
- **Γ_0.** Loops in the type-preserving subgraph Γ_0 (24 words of type 0) have monodromy ⟨(0 1)⟩. In D_ℓ they act trivially.
- **The z-lift.** Every z-value (mod 20) of a closed walk at w_0 occurs with 4 different monodromy elements. So the
  monodromy does **not** factor through Ueno's z; only z mod 10 (= the Γ̂ coordinate) is determined.
- **Squares.** All 210 squares (4.4) lift closed from every member, so G is a quotient of π_1(K).
- **The Galois closure** has 960 vertices and deck group D_4. H_B(C) is its quotient by a non-normal reflection subgroup.
- **The two Z/2 characters** of D_4 are given by local edge-label formulas mod 2 along a closed walk (`um_epsilon.py`):
  - η (swaps the parity blocks) = the number of type-changing edges = the number of F/R/P/Q-edges.
  - **ε (not in ⟨M⟩) = the number of U-edges**, where U is the {r,a} exchange with trace {0,1,2}.
  - Edge labels: an edge seen as F from one end is R from the other, and P/Q likewise. U, V, W and Z edges are U, V, W, Z
    from both ends.
- **A short witness walk.** The shortest closed walk at w_0 with non-trivial monodromy that **fixes a sheet** has length 4:
  abacd →Z abadc →F abcdc →U abdcd →R abacd.
  - Its net z = 0, and it is **not** one of the squares (4.4).
  - Its lift closes from 2 members of Q and is open from the other 2; the monodromy is (2 3).
  - In every D_ℓ a walk with z = 0 lifts closed from every sheet.

**Invariants separating our cover from every D_ℓ** (D_ℓ: degree ℓ, monodromy Z/ℓ):
- Degree 4 forces ℓ = 4, and D_4 has |G| = 4, while ours has 8.
- Any single one of the following also suffices:
  - G is non-abelian.
  - A non-trivial element fixes a point (cycle type (2,1,1)), which is impossible in a regular action.
  - The deck group has order 2, not ℓ.
  - Γ_0-loops act non-trivially.
  - The character ε (the U-count) is non-trivial. In D_ℓ, U-edges lift as the identity.
- The Galois closure (8 sheets, D_4) is not D_8 either, since D_8 has a cyclic group.

## 3. Family H_k and the 99-vertex class [computed]

**H_1, H_2, H_3, H_6** (N = 87, 93, 99, 117):
- Each has |C| = 480 and the **same invariant `642e5a8ad017f4fd`**. The output for H_k is identical to that for G_87, and
  H_1 = G_87.
- So the whole family realizes one cover.

**witness99 (99 vertices; a different construction from H_3)** — this is the richer answer:
- **The class.** |C| = 1920 labelled colourings (80 mod S_4), all full, so the class is **persistent**. H_B(C) is connected and
  has 16 sheets.
- **The group.**
  - |G| = **2048 = 2^11**, a 2-group. It is transitive and non-regular, with point stabilizer of order 128.
  - It has three minimal block systems, each of 8 blocks of size 2.
  - The centre is Z/2², the derived subgroup has order 128, and the deck group is Z/2 × Z/2.
- **It covers our cover.** **H_B(C)/deck ≅ the 4-sheeted cover of §2** (same invariant `642e5…`). So the 99-vertex cover is a
  regular Z/2²-cover of the G_67 cover. The kernel of G → D_4 has order 256.
- **Flatness fails.** **M = π⁻¹F⁵ has cycle type [8, 8]**, so **M⁴ ≠ 1**.
  - This is confirmed independently by our earlier `ueno_check.py`: F has 48 cycles of length 40, and the λ-circuit has
    length 40.
  - Every other statement Ueno proves holds there: 38 HOLDS. The only failures are flatness and (∗) of p.49.
  - Hypotheses: the boundary is induced, the disk is triangulated (194 triangles = 2N − 4), n = 93 interior vertices, and the
    degree identity of Thm 5.4(5) is 11.
  - **This answers Ueno's Q4.11/Q9.2 negatively: a persistent class with M⁴ ≠ 1 exists.** The ℓ = 8 cycles are among the
    "numerically allowed" lengths of Cor 4.9.
- **Repeated witness walk.** The same length-4 walk Z F U R has non-trivial monodromy with fixed sheets here too, and Γ_0-loops
  act non-trivially.

## 4. A model that is realized, and what a correct abstract model needs

**Twisted models E_ℓ.**

Definition: vertices (w, x), x ∈ Z/ℓ, with these edge lifts:
- F-step x ↦ x+1, so the reverse R-step is x ↦ x−1.
- P-step x ↦ x−1, so the reverse Q-step is x ↦ x+1.
- V, W, Z: x ↦ x.
- **U: x ↦ −x.**

The colour group acts by (w,x) ↦ (gw,x). The labels are defined through the letters r,a,b,d, so the action is equivariant.

What we know about E_ℓ:
- [proof] When gcd(ℓ,5) = 1, the CRT map z ↦ z mod ℓ identifies D_ℓ with the *untwisted* version (U: x ↦ x). F- and
  Q-steps are exactly the type i→i+2 steps (+1), and R and P the i→i−2 steps (−1), so E_ℓ is **D_ℓ twisted by a reflection on U-edges**.
- [computed] **E_4 is isomorphic over Γ to H_B(C) for all six graphs** (G_67, G_81, G_87 = H_1, H_2, H_3, H_6).
  - Of the 512 local affine parameter sets searched, 8 reproduce the invariant. Whether these 8 differ only by a gauge was
    not checked.
  - E_4 is the cheapest correct model, and it is fully explicit.
- [computed] For ℓ = 4, 6, 8, 16:
  - every square (4.4) lifts closed in E_ℓ;
  - M̃ is one ℓ-cycle;
  - the monodromy is dihedral of order 2ℓ: transitive and non-regular, with a reflection as point stabilizer;
  - x mod 2 is the Γ̂ parity.
- So E_ℓ satisfies the properties of Thm 4.7 that we checked: squares, colour action, parity, and the return as one ℓ-cycle.
  The λ-orbit length 5ℓ was not checked.

**[conjecture]**
1. The realizable components are not "Z/ℓ regular" but are classified by a transitive G-set (G, H). G is a finite quotient
   of π_1(K), and H is a core-free subgroup. They carry the two local characters: η = the type-change count (forced by
   Thm 3.6) and ε = the U-edge count mod 2.
2. In every example so far, H_B(C) **covers E_4**, and G is a 2-group surjecting onto D_4 with H containing a U-reflection.
   We conjecture that every persistent component maps onto E_4. That would make ε a *forced* invariant, just as η is by
   Tutte parity.
3. The 99-vertex cover shows that the next layer is a regular 2-group extension of E_4 (here Z/2²) and that M can be longer
   than 4. A natural abstract family is iterated Z/2-extensions of E_4 that kill the squares (4.4). Which of them occur is
   the refined form of Q4.11.

## 5. Caveats

- G_67/G_81/G_87/H_k are all built around the same 20-member colour-system (Paper III), so "always E_4" rests on examples
  that are not independent.
- witness99 is a single example. Its provenance is a note in the public repo, which we used as data only. Everything about
  it was recomputed here.
- The isomorphism invariant is exact: it is a canonical form, not a heuristic. It is the full monodromy action minimised over
  relabelings, for degree ≤ 6. For the 16-sheeted cover we compared only the deck quotient.
- Ueno's D_ℓ for 5 | ℓ was not compared with E_ℓ; the CRT identification needs gcd(ℓ,5) = 1.

## Corrections after the independent referee (17 Dec, `referee/REFEREE_MONODROMY.md`)

- All four claims confirmed with independent code, both boundary orientations. witness99 answers Ueno's **Q4.11 (p.24)**, repeated as Q9.2 (p.62), negatively: M has cycle type (8,8). It is a question in his text, not a conjecture.
- witness99 has **two** λ-circuits, each of length 40, not one.
- The monodromy of the rotation loop L_{w0} depends on which type-preserving path closes it. One choice gives a reflection, the other gives M (for witness99, cycle types (4,4,2,2,2,2) and (8,8)). So "(0 2)(1 3), a reflection" holds only for a specified closing path.
- "7 of 361 fundamental cycles act non-trivially" depends on the spanning tree; with the referee's tree it is 230 of 361.
