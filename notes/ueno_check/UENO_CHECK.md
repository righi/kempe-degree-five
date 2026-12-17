# Ueno's pentagonal Kempe dynamics, tested on G_67, G_81, G_87

16 December 2026. Prepared with Claude (Anthropic) for the Paper III project. All code here is our own and uses only the Python standard library; it was run with `python -I`.
Source: S. Ueno, "Boundary Coverings, Fiber Relations, and a Gap Conjecture in Pentagonal Kempe Dynamics", Zenodo
10.5281/zenodo.25260635, v1.1.0. Only the manuscript PDF (72 pp.) was read; it is not redistributed here, and no code from the
record was run.
Page numbers below are the printed page numbers, which are the same as the PDF page numbers.

Files: `ueno_check.py` (all the graph checks), `out67.txt`, `out81.txt`, `out87.txt` (its output), `k_homology.py` and
`k_homology.out` (Ueno's complex K rebuilt).
Reproduce, from this folder: `python -I ueno_check.py ../../anc/witness67.txt --cap` (also 81 with `--cap`, and 87). Each run takes
about 1–2 s.

## 0. Correspondence (exact)

Ueno's setting is a *triangulated pentagonal disk*: a disk triangulation whose boundary is an induced 5-cycle B (Def. 2.1, p.7).
A colouring is *full* if it uses all four colours on B. A Kempe class is *persistent* if every member is full (Def. 2.2, p.8).
His colourings are **labelled**, so a class contains the global colour permutations. His *cone-capped sphere* T is the disk
plus a cone vertex joined to B (Thm 5.4, p.27).

For G = G_NN, vertex v = 0 of degree 5, the correspondence is:
- disk = G − v; B = N(v) = r_0..r_4 (vertices 1..5);
- cone vertex = v, so **T = G**.

B is induced: a chord r_i r_{i+2} would form a separating triangle v r_i r_{i+2}, and G is 5-connected. Every triangle
of G is a face (130/158/170 triangles = 2N−4), so G − v is a triangulated pentagonal disk.

Ueno's persistent class C is the labelled closure of Paper III's class. Paper III's 20 colourings are counted up to colour
names, and S_4 acts freely on full colourings, so |C| = 24·20 = **480**. Ueno's C/S_4 is Paper III's 20-member class, and his
Lemma 3.8 (p.16) identifies it with Tutte's colour-system Π(Z).

The disk has **n = N − 6 interior vertices: 61 (G_67), 75 (G_81), 81 (G_87)**.

## 1. What applies to a persistent class (summary of his statements)

- **Lemma 3.1 (p.10), Thm 3.2 (p.11), proved.**
  - At a trapped colouring with word (r,a,r,b,d), the boundary traces of the bichromatic components are exactly table (3.1).
  - There are 8 boundary-meeting exchanges.
  - Boundary restriction H_B(C) → Γ is a covering. Γ is "connected, simple, and 8-regular, with 120 vertices and 480 edges".
  - Every component of H_B(C) has order divisible by 120.
- **Thm 3.3 (p.12), proved.**
  - The rotation F (exchange the {r,d} component at b_{i+2}) is a permutation of C, and every φ-orbit has length 20.
  - M = π⁻¹F⁵ on the fibre Q satisfies |C| = 120|Q| and F²⁰|Q = M⁴.
  - Each M-cycle of length ℓ gives 6·gcd(4,ℓ) F-cycles of length 5·lcm(4,ℓ), and sgn(F|C) = 1.
- **Thm 3.6 (pp.14–15), proved (triangulated).** Tutte's count J changes parity exactly on the type-changing exchanges.
  H_B(C) → Γ̂ (240 states) is a covering, components have order divisible by 240, and M swaps the parity halves of Q.
- **Cor 3.9 (p.18), via Tutte Thms IV–V.** Every M-cycle is even and of length ≥ 4, so |C| ≥ 480 and 240 | |C|. Under
  M⁴ = 1, 480 | |C|.
- **Thm 4.1 (p.19), proved for every colouring.** σ_G(c) = (−1)^{n+m−3} s_m(c|B), the Penrose-type sign.
- **Thm 4.5 / Comp. 4.6 / Thm 4.7 (pp.21–23).**
  - The 20-step rotation loop has infinite order in H_1(K).
  - H_1(K) ≅ Z^181 and H_2(K) ≅ Z^30 (a computation).
  - The abstract regular covers D_ℓ show that the known relations do not force M⁴ = 1.
- **Questions 4.10 and 4.11 (p.24), also 9.1 and 9.2 (p.62).** Does a persistent class exist? Must M⁴ = 1 hold (flatness)?
  Which coverings occur?
- **Thm 5.4 (pp.27–28), conditional on minimality.** A smallest example has:
  - (1) every 3-cycle a face;
  - (2) all degrees ≥ 4;
  - (3) T without a separating triangle, hence 4-connected;
  - (4) G not 3-colourable and not 4-critical;
  - (5) Σ(5−deg b_i) + Σ(6−deg u) = 11;
  - (6) |C| ≥ 480 and 240 | |C|.

  Remark 5.5 (p.29) says internal 6-connectivity is not forced. Question 5.8 (p.30) asks whether capping a separating
  4- or 5-cycle plug preserves the existence of a persistent class.
- **Thm 6.2 FK-C (p.31), Cor 6.5 (p.34), Lemma 6.9 (p.38), Prop 6.10 (p.40), Prop 6.11 (p.41), Thm 6.13 (p.43),
  Cor 6.14 (p.44), Thm 6.16 (p.45), proved for every class.** These cover:
  - the fibre relation q_i = α+β_i, t_j = α+β_{j+1}+β_{j+2};
  - independence of the signature counts;
  - the identities 12N_b = 2F_0+F_2, 6N_s = N_full, Y_A = (F_2+2F_4)/6, and so on;
  - the side bijection and the fixed-point-free involution σ_i.

  "The class C is persistent if and only if t_j = 0 for all j, in which case … q_i = α/2" (p.36).
- **Conj. 7.1 (gap, p.48).** "either C is persistent, or N_full/|C| ≤ 3/4". Related statements:
  - GAP (Prop 7.3, p.48);
  - CHARGE (Conj. 7.4, p.50), capAdj₂ (Conj. 7.6, p.51), quantitative sector purity (Conj. 6.12, p.42) and
    Q9.3 (p.63), all stated for **non-persistent** classes only;
  - the inequality (∗) q_i ≤ t_{i+1}+t_{i+3}+t_{i+4} (p.49). Ueno does not conjecture it, and notes that it "would also
    prove that no persistent class exists".
- **Computation 8.1 (p.59).** There is no persistent class for 1 ≤ n ≤ 9 interior vertices (1,691,049 types at n = 9), so
  a smallest example has n ≥ 10, as a computational conclusion.

## 2. Results (identical for all three graphs unless stated)

| Statement | Result |
|---|---|
| Persistence | **holds**: 480 labelled, 20 mod S_4, all full |
| Lemma 3.1, table (3.1) at every member | **holds** (480/480) |
| Thm 3.2: 8 boundary exchanges, 8 distinct words; Γ 8-regular, 480 edges, connected; covering | **holds**. H_B(C) is **connected**, of order 480 |
| Thm 3.3: F a permutation with inverse R; φ-orbits of length 20; \|C\| = 120\|Q\| | **holds**, \|Q\| = 4 |
| Thm 3.3: M, F²⁰\|Q = M⁴, F-cycle formula, sgn | **holds**. M is **one 4-cycle**; F has 24 cycles of length 20 (= 6·gcd(4,4) of length 5·lcm(4,4)); sgn = +1 |
| Thm 3.6: J parity flips iff the type changes; interior exchanges preserve it; M swaps parity | **holds** (G_67: 4080 directed exchanges, 240 interior; Q has 2+2 parities) |
| Cor 3.9: M-cycles even and ≥ 4; \|C\| ≥ 480; 240 \| \|C\| | **holds, with equality**: ℓ = 4, \|C\| = 480 |
| Tutte Thm 3.7 via Lemma 3.8: λ-circuit length 5ℓ, divisible by 10, ≠ 10 | **holds**: one λ-circuit of length 20 (as in `notes/tutte45/p3_tutte_check.py`) |
| **Flatness M⁴ = 1 (open)** | **holds** on all three |
| Thm 4.1, sign factorisation | **holds** on all of C (240 of each sign), and on a 3000-step random Kempe walk from the full 4-colouring of G (1429 non-full colourings). E_int = 3n+2 |
| Thm 4.5: the lift of the 20-loop need not close | In C it **closes** (F²⁰ = id) |
| Comp. 4.6 (K rebuilt independently) | **reproduced**: 210 squares; rank d₁ = 119, rank d₂ = 180; b₁ = 181, b₂ = 30; ranks equal mod 2, 3, 5, 7, 11 and 10⁶+3, so no p-torsion for those p. A full Smith normal form was not done |
| Thm 6.2 FK-C | **holds**: q = (4,4,4,4,4), t = 0, **α = 8, β_i = −4, γ = 0**, defect D = −8 |
| Cor 6.5: signature counts independent of the pattern and of k | **holds**. Y-sums: single-diagonal N_s = 80, double-B(diag −) N_b = 80, Y_A = P_a = P_b = 0 |
| Prop 6.10 identities; Lemma 6.9 (sealed ⇔ joint type BB) | **hold**: F_0 = 480, F_2 = F_4 = 0 |
| Thm 6.13 / 6.16: side bijection; σ_i = P′F = RQ′, a fixed-point-free involution | **hold**: \|A_i\| = \|B_i\| = 96 |
| Cor 6.14, Prop 6.11 | hold trivially (F_2 = 0, Y_A = 0). Prop 6.19 does not apply (the class is not mixed) |
| Thm 5.4 (1)–(3), Lemma 5.3 | **hold**: no separating triangle; minimum interior degree 5; boundary degrees in the disk (4,5,8,5,9) for G_67; T = G is 5-connected (stronger than 4) |
| Thm 5.4 (4) | **holds**: G − v has 41 odd-degree interior vertices (G_67), so it is not 3-colourable. Two vertex-disjoint odd wheels (at vertices 6 and 14 in G_67) show it is not 4-critical |
| Thm 5.4 (5), degree identity = 11 | **holds** |
| Thm 5.4 (6) | **holds** (480) |
| Conj. 7.1 gap | consistent: the persistent alternative, full fraction 1 |
| (∗) of §7.1 | **FAILS**: q_i = 4 > 0 = t_{i+1}+t_{i+3}+t_{i+4} |
| Conj. 6.12, 7.4, 7.6; Q9.3 | not applicable (hypothesis "non-persistent"). Their unrestricted forms fail, as Ueno himself notes |

**None of Ueno's proved statements fails on our examples**, conditional or not. Every hypothesis of Section 3 is met: the
boundary is induced, the disk is triangulated and the class is persistent. So the conditional theorems are now non-vacuous,
and they are confirmed on three instances. The only failure is (∗). Ueno flags it as stronger than the gap conjecture and as
implying non-existence (p.49), and does not conjecture it. Our example refutes it.

## 3. What our examples say about his open questions

- **Q4.10 / Q9.1 (existence):** answered yes. G_67 − v, G_81 − v and G_87 − v are triangulated pentagonal disks with
  persistent classes. This is the paper in this repository (doi:10.5281/zenodo.25299597, version 2; all versions 10.5281/zenodo.25268018), with Lean certificates. Equivalently, "γ = 0 in (7.3)
  occurs for a single class" (Q9.1, p.62): α = 8, γ = 0.
- **Q4.11 / Q9.2 (flatness):** M⁴ = 1 holds in all three. M is a single 4-cycle, the minimum Cor 3.9 allows, and
  |C| = 480 is the minimum Thm 5.4(6) allows. So 480 | |C| holds, as Cor 3.9 predicts under flatness.
  Comparison with Tutte:
  - Ueno's M⁴ = 1 is equivalent to "every λ-circuit (R-orbit mod S_4) has length exactly 20".
  - Tutte's Q⁴V(R) = V(R) (`notes/tutte45`) is a different statement. It concerns period-4 V-vectors of single
    regions along the length-20 λ-circuit; in G_81 only region 16 (z) has this property.
  - Both are consistent with the single 20-circuit, but neither implies the other.
- **"Which coverings occur" (Q4.11):** H_B(C) is a connected 4-sheeted cover of Γ and a 2-sheeted cover of Γ̂.
  - Its **monodromy group has order 8** (dihedral, transitive on the 4-point fibre), so the cover is *not regular*.
  - Hence it is **not** isomorphic to any of Ueno's abstract models D_ℓ (Thm 4.7), which are regular with cyclic deck group.
  - Correspondingly, the integer "z" lift of Thm 4.7 exists only modulo 10, not modulo 20. Cycle values generate 10Z, and
    z mod 10 just encodes (type, parity), i.e. the Γ̂ factor.
- **Gap conjecture:** our class is the persistent alternative, so it is consistent with Conj. 7.1. We have no data on the
  other classes of G − v (66–86 vertices, not enumerable). Prop 7.7 (α ≤ 0 ⇒ not persistent) is consistent: α = 8.
- **Remark 5.5:** G_67 and G_81 are not internally 6-connected (separating pentagon 6..10 with 6 vertices inside), while
  G_87 is. So both cases occur among persistent examples. None of them is known to be minimal.
- **Q5.8 (capping a separating 5-cycle plug):** in G_67 and G_81 we replaced the plug {11..16} inside pentagon 6..10 by one
  vertex (`--cap`, n′ = 56 and 70).
  - 240 of the 480 members use 3 colours on 6..10 and restrict to the capped disk. The other 240 do not extend.
  - Those 240 fall into 5 classes mod S_4, and **every one of them reaches a non-full colouring** within 3 explored states.
  - So persistence is not carried over the plug the way Lemma 5.1 carries it over triangle plugs. Whether the capped disk
    has some other persistent class is **not decided**: we did no exhaustive search.

## 4. Consistency with "no persistent class with n ≤ 9" (Computation 8.1)

Consistent. Our disks have **n = 61** (G_67, the smallest known), 75 and 81 interior vertices, far above his bound n ≥ 10.
His heuristic samples at n = 10–86 (p.61) found every sampled trapped colouring at Kempe distance 2 from a non-full one.
That does not conflict with our examples either: the samples are sparse and biased, as he says. The open window is
10 ≤ n ≤ 60: is there a persistent class with fewer interior vertices than G_67 − v? It is open on both sides.
His reduction core at n = 9 is 3,042 types, and the n = 10 run is estimated at about 13M types.

## 5. Caveats

- The boundary orientation was taken from the face orientation; for G_67, b = (1,5,4,3,2). All checked statements are
  invariant under reflection.
- Thm 4.1 was checked with the colour identification a,b,c,d = 0,1,2,3 in F_2².
- The capping result concerns only the classes reached from restricted members.
- Comp. 4.6 was reproduced as Betti numbers and mod-p ranks, not as a full Smith normal form.

## Follow-up (17 Dec 2026)

`MONODROMY.md`: the cover H_B(C) and its monodromy group for G_67, G_81, G_87 and the family H_k (dihedral of order 8, non-regular, the twisted model E_4), and the 99-vertex persistent class in `../lock87/witness99.txt` (80 colourings up to names, M of cycle type (8,8), so M^4 != 1; Question 4.11). Independently checked in `referee/REFEREE_MONODROMY.md`.

`../smaller_example/SMALLER.md`: no persistent example below G_67 found; a separating-triangle lemma and censuses give at least 22 vertices (at least 16 interior) for any persistent class, and at least 30 vertices with minimum degree 5. Refereed in `../smaller_example/referee/`.
