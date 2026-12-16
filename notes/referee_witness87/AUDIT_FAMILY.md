# Referee audit: lock87/FAMILY.md (iterated disk replacement, 81+6k vertices) — 15 Dec 2026

Source: ChatGPT, issue comments 7753914134 and 7753810310, `replication/avenues/lock87/{README,FAMILY}.md` and the data files. These were read as text and data only. No script from lock87 was run. All code here is ours: `fam_family.py` (builds G_k from the 81-vertex witness and checks it), `fam_rcycle.py` (canonical rotation R from lock81/TEN.md l.32) and `fam_rsst.py` (finds which of the 633 RSST configurations appear, using rsst633/parse.py on data/b.conf). Logs are in `fam_large.log` and `fam_rsst.log`. Each command was `python -I ...`, one process at a time.

## 1. Construction rebuilt from the text: CORRECT
- We built G_k from `quick_dec15/r3_witness_m64.txt` with u=15, p=10, q=9, v=31, y=17. The script asserts that the link of 17 is (10,18,20,24,31,35,37,9) and that the face 15-10-9 exists. We then applied the described replacement: path q,A,B,C,D,p; uA, uD, vB, vC; centres T, L, R. After the first step it iterates with p:=A, y:=L, and the boundary arc becomes A,B,v.
- **G_1 has the same labelled edge set as witness87.txt** (255 edges) under the stated renumbering. Our lifted seed equals the witness87 seed up to colour names.
- For k = 1,2,3,4,5,6,10,23,40 (n = 87, ..., 321), each G_k passes all of these checks:
  - closed-surface triangulation with Euler characteristic 2 and minimum degree 5;
  - every edge has exactly two common neighbours;
  - no separating 3-cycles or 4-cycles, so G_k is 5-connected (a minimal separator of a triangulation spans a cycle);
  - every separating 5-cycle isolates exactly one vertex (44, 50, 56, 62, 68, 74, 98, 176, 278 of them), so G_k is internally 6-connected;
  - deg(15) = 5+3k.
- Kempe closure at 0 computed from scratch: **exactly 20 states up to names, all proper, all bad**. For every k it equals **the set of lifts of the 20 base states**.
- On the base class, P, Q, V, Y are always distinct, the link of 17 always reads PVQPVPVQ, and U ∈ {V,Y}. So the permanent equalities that FAMILY.md uses do hold.

## 2a. Lifting / k-independence: CORRECT (minor exposition points)
- From step 2 on, the replaced object is always the same: the star of L_{i-1} plus the face u A_{i-1} q, with the 7-site boundary u, A, B, v, 35, 37, q. Its colour pattern is the same in every state (YPQVPVQ or VPQVPVQ). The exterior enters the argument only through the permanent equalities, and the lift reproduces those. So the step is genuinely independent of k.
- The argument that permanently equal sites switch together is valid, because the class is closed under single component switches. The four groups are joined by the edges qA, 35v, 37q and the spokes of L. Every new interior component meets the boundary, so components correspond bijectively. In the VY pair, T moves with u.
- We did not re-derive the 4×6 table by hand. It is superseded by the computation: closure equals lifts for all nine tested k.
- Minor points of exposition:
  - Connectedness of the lifted set needs both directions of the commutation, and the text only states this.
  - The cuts 8,8,8,8,8+6k were checked only through deg u = 5+3k and the arithmetic 5(k+1)+(5+3k)−2(k+1) = 8+6k. We did not extract the ab-trees ourselves.

## 2b. Internal 6-connectivity for all k (compression to ≤23 cells): CORRECT
- Tests 1–3 characterise internal 6-connectivity of a triangulation. In such a triangulation every chordless 4-cycle or 5-cycle is separating, because a disk with no interior vertices needs a chord.
- Edges between cells join only consecutive cells. All other contacts go to the fixed vertices u, v, q, L_k and to the original arc, and only the first and last cells have special contacts. Our construction matches these cell rules.
- A failure involves at most 5 marked cells. In each of the at most 6 gaps, keeping min(length, 3) cells preserves all adjacencies, non-adjacencies and possible common neighbours. A gap of 2 would already suffice: no single unmarked cell can then be adjacent to two marked cells. This gives the bound k ≤ 5+18 = 23.
- The reduction is valid. Our direct checks at k = 10, 23 and 40 agree.

## 2c. No new Kempe moves (closure stays 20): CORRECT
This is proved by the component bijection. Computationally, closure = lifts = 20 for k ≤ 6 and k = 10, 23, 40.

## 3. witness94 and witness99: CORRECT
| file | V/E | triangulation | sep. 3/4-cycles | sep. 5-cycles (all isolate 1 vertex) | class | all bad | R-cycle lengths |
|---|---|---|---|---|---|---|---|
| 81 (control) | 81/237 | yes | 0 | (one nontrivial, known) | 20 | yes | [20] |
| 87 | 87/255 | yes | 0/0 | 44 | 20 | yes | [20] |
| 94 | 94/276 | yes | 0/0 | 47 | 20 | yes | [20] |
| 99 | 99/291 | yes | 0/0 | 51 | **80** | yes | **[40, 40]** |

witness99 is not G_3. G_3 has the same V/E counts (99/291) but a class of 20. The 80-class consists of two canonical R-cycles of length 40, both divisible by 20 as the mod-20 theorem requires.

## 4. Reducible configurations: present (as unavoidability forces)
- The centre z = 16 has degree 5. Its neighbours 11, 12, 13, 14 have degree 5 and 15 = u has degree 5+3k (8 at k=1).
- **The Birkhoff diamond (RSST 0.7322, ring 6) {11,12,13,16} appears in every G_k** and in witness94/99. In the 81-vertex graph it is {11,12,15,16}.
- Other configurations also appear: 2.122, 2.126, 0.453962, and 122.122, which contains vertex 0 itself as {0,1,2,79,80}. There are about 40 RSST configurations per graph.
- So these graphs are far from minimal-counterexample-like. They refute Tilley's internally-6-connected hypothesis, but they say nothing about D-resolvability in configuration-free settings.
