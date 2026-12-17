# Is there a persistent example smaller than G_67? (S. Ueno's question, 16 Dec 2026)

Claude (Opus 5.5 subagent), 16 Dec 2026, evening. Public copy of our working note: files of our private working repository are named by their short paths and are not included.
No ChatGPT code was run. Python with `-I`; C via gcc in WSL; at most 6 processes. Labels: [proved] (argued here, unrefereed),
[computed: scope], [conjecture].

**Ueno's question.** A plane triangulation G with a vertex v of degree 5, G − v a triangulated pentagonal disk whose boundary
5-cycle is induced, and a Kempe class of G − v in which every colouring uses four colours on the boundary ("persistent";
our word: *bad-only class*). Is there one with 10 to 60 interior vertices (|V(G)| = interior + 6, so 16 ≤ |V(G)| ≤ 66)?
Our smallest is G_67 (61 interior vertices). Since every member of a bad-only class uses four colours, S_4 acts freely on
the labelled class, so Ueno's labelled count 480 = 24 × 20 is our "20 up to colour names", and his bound |C| ≥ 480 is the
statement |K| ≥ 20 up to names. In our notes 20 | |K| for every bad-only class (any size) holds conditionally on THM-MOD20
(`quick_dec15/NOTES.md` cycle 120; (N2) of the supplement); 5 | |K| is unconditional.

**Short answer.** No smaller example was found. The unconditional lower bound for Ueno's question (any class size, any
connectivity) is now **|V(G)| ≥ 22 (interior ≥ 16)**, up from "nothing stated" (the paper states census
scopes only for 5-connected and 4-connected graphs, not for all triangulations). For minimum degree 5 it is **|V(G)| ≥ 30
(interior ≥ 24)**; for internally 6-connected G, **≥ 31**. The range 22 ≤ |V(G)| ≤ 66 (16 to 60 interior vertices) stays open in general, 30 ≤ |V(G)| ≤ 66 for minimum degree 5; G_67 is isolated
under single contractions and flips.

## 1. What was known before this round (exact scopes)

Notation: n = |V(G)|; interior vertices = n − 6; "bad-only class" = persistent class; every census below covers EVERY
Kempe class of EVERY size at EVERY degree-5 vertex of every graph in its scope (it computes the largest Kempe-closed set of
bad colourings).

| scope | orders excluded | how | source |
|---|---|---|---|
| 5-connected, min degree 5 (plantri `-c5m5`) | n ≤ 27 | `pd.c` (Tait / Share-component form) + `chk.py` on a sample (74,914 poles) | `avenues/planar_donly/NOTES.md`; supplement §8.1 bound (1) |
| 4-connected (plantri `-c4`, degree-4 vertices allowed) | n ≤ 19; n = 20 only 92.4 % (444/480 slices) | `pd.c` | same; supplement §8.1 bound (1) |
| minimum degree 5, 3-connected (plantri `-m5`) | n ≤ 28 | `r5_census.c` (bad colourings + Kempe-closed fixpoint); 3 implementations agree to n = 22, 2 to n = 24 | `quick_dec15/NOTES.md` cycles 74, 79 |
| internally 6-connected | n ≤ 30 (n = 29, 30 one implementation) | `r5_census.c` mode I | cycles 74, 84, 91 |
| 5-connected with the 11-vertex patch, z–v distance ≥ 3 | n ≤ 30 (n = 31 partial) | `patch5c/p5c.c` | `avenues/patch5c/NOTES.md` |

20-element classes only:
* Paper III, open problem 1: bounds 28 (conditional on (N6): a least-order 20-class example is 5-connected of minimum
  degree 5, so the 5-connected census n ≤ 27 applies) and 67. With the round-5 min-degree-5 census (n ≤ 28) the same
  argument already gave **29** conditionally on (N6); with §2.3 below it gives **30**.
* The "width-9 search" (`quick_dec15/r4_fs.c`, cycles 56, 64) is NOT a census of graphs. Its model: all five cuts of
  length 8, i.e. the 11-vertex patch (z, u_0..u_4, p_0..p_4) inside a separating pentagon, conditions (N3), (N5); the annulus
  between p_0..p_4 and the ring, with m interior vertices (n = m + 17), built by shellings from the patch whose frontier
  never exceeds 9 vertices. Within that model it is exact and cost-ordered: no solution with m ≤ 49 (n ≤ 66); first hit
  m = 50 = G_67. Frontier width ≤ 8: no solution at any m. Width 10: only m ≤ 9 excluded (stopped at 13.7 M states,
  growth ×1.2 per level). Minimum degree 5 at width 9: m ≤ 16. A smaller all-cuts-8 example would need a shelling of
  width ≥ 10; examples of other cut profiles (cuts ≥ 14, (N4)) are not covered at all.
* Other model-bound searches: Z_5-symmetric, frontier period ≤ 6: smallest 102 (`r4_sym`); general symmetric centre
  (`r4_gen`): smallest internally 6-connected 137; non-symmetric seeds (`r4_ns`, MACRO mode): no witness with |V(K)| ≤ 35–38
  for two degree vectors (not exhausted).
* G_67 − v has exactly one bad-only class of any size (the 20); its other 34 degree-5 vertices have none (cycle 74).

## 2. New results

### 2.1 Separating triangles can be cut out [proved; brute-force tested]

**Lemma.** Let G be a plane triangulation, v a vertex, T a separating triangle not through v, I the set of vertices strictly
on the side of T away from v, G' = G − I (again a triangulation). For every Kempe class K of 4-colourings of G − v, the
restrictions {c|_{G'−v} : c ∈ K} form exactly one Kempe class of G' − v.

*Proof.* (i) Into: a Kempe chain of G − v meets V(G' − v) in a union of chains of the restriction (the restriction
argument of the paper's proof of Proposition `prop:persist`, and `quick_dec15` cycle 59), so a switch restricts to a sequence of switches. (ii) Onto: let c ∈ K and let
C be an {a,b}-chain of c|_{G'−v}. T carries three distinct colours, so at most two T-vertices have colours in {a,b}, and if
two, they are adjacent, hence in the same chain of G' − v. A path of G − v that leaves G' − v enters I and leaves it
through T; so the {a,b}-chain of c in G − v containing C meets G' − v in exactly C. Switching it is a Kempe change of G − v
whose restriction is the switch of C. By induction every member of the class of c|_{G'−v} is a restriction of a member of
K. ∎ (No four-colour theorem is used: every lift is produced by an actual Kempe change.)

**Corollary [proved].** If G − v has a bad-only class at a degree-5 v with induced link, so does G' − v (the link lies in
G'), with |K'| ≤ |K|. Iterating, **a least-order example for Ueno's question, for any class size, is 4-connected**
(a triangulation with n ≥ 6 and no separating triangle is 4-connected; v's link stays induced). The analogous statement for
separating 4-cycles is false as a statement about classes (control below), which is why (N6) is needed for 4-cuts.

*Check [computed: `sm_septri_check.py`].* All triangulations of `plantri -a n`, n = 7..10, every vertex v (any degree), every
separating triangle avoiding v, every Kempe class of G − v (all colourings enumerated, classes by union-find over all
single-chain switches): 7,955 (class, T) pairs, 0 failures. Negative control (`ctrl4`, separating induced 4-cycles, n ≤ 9):
627 failures of 787, so the test detects a false statement.

### 2.2 4-connected census completed at n = 20, second implementation for n ≤ 20 [computed]

* `pd` (the binary of `planar_donly`, unchanged) on the 36 missing plantri slices 444..479/480 (`sm_pd20.sh`,
  `out/c4_20.*.out`, 810 s with 6 processes). With the 444 old slices: **24,649,284 graphs (= plantri's count),
  131,635,570 poles, 52,366,233,644 Tait states, 0 D-only components.**
* Independently, `sm_census.c` (= `r5_census.c` + a mode N, same predicate as cycle 74; vertex colourings, not Tait
  colourings) on `plantri -c4` for every n = 7..20 (`out/c4_census_7_17.txt`, `out/c4_18_P_*`, `out/c4_19_P_*`,
  `out/c4_20_P_*`): pairs (G, v) agree with pd's poles at every order (e.g. 4,107,108 at n = 18, 23,079,226 at 19,
  131,635,570 at 20); n = 20: 24,447,627,803 bad colourings, 4,144,558,094 locked, 3,540,719 locked with all switch
  neighbours locked, **0 in bad-only classes**. The plantri count of every part equals the number of graphs read (`sm_agg.py`).

With 2.1: **every triangulation with a bad-only class at a degree-5 vertex with induced link has at least 21 vertices
(at least 15 interior vertices)** [proved + computed].

### 2.2b 4-connected, n = 21 (new order) [computed]

`sm_c4run.sh 21 192 4 P` (`plantri -c4 -a 21` in 192 parts, `sm_census` mode P; 4,065 s wall with 4 processes plus the
first 5 parts earlier): **136,610,879 graphs (the sum of plantri's own counts of the 192 parts), 759,361,010 pairs (G, v),
194,622,222,264 bad colourings, 33,082,393,495 locked, 27,818,255 locked with all switch neighbours locked, 0 in bad-only
classes.** One implementation at this order (`r5_census` predicate; `pd` was not run at n = 21).

With 2.1: **every triangulation with a bad-only class at a degree-5 vertex with induced link has at least 22 vertices
(at least 16 interior vertices)** [proved + computed; n = 21 by one implementation].

### 2.3 Minimum degree 5: n = 29 complete [computed]

`plantri -m5 -a 29` in 64 parts, `sm_census` mode N (only graphs that are NOT internally 6-connected; mode N validated at
n = 22: P = I + N in all six counts, equal to cycle 79's numbers): 4,412,031 graphs read (= plantri), 1,785,516 not
internally 6-connected, 33,557,134 pairs (G, v), 35,995,008,128 bad colourings, 6,904,708,674 locked, 62,972,465 locked with
all switch neighbours locked, **0 in bad-only classes**. The other 2,626,515 graphs (internally 6-connected) were done in
cycle 74. Hence **a triangulation of minimum degree 5 with a bad-only class at a degree-5 vertex has n ≥ 30 (interior ≥ 24)**;
conditionally on (N6), the same bound **30** for 20-element classes (the paper says 28). One implementation at n = 29
(`r5_census` has two implementations agreeing to n = 24).

### 2.4 Search for a smaller example: G_67 is isolated [computed]

Exact test of every candidate: `sm_c64`/`sm_c128` = `r5_census.c` mode W at v (union of all bad-only classes, any size;
5.2 s on G_67, reproduces |U| = 20).
* `sm_shrink.py --nbhd`: **all 185 edge contractions** of G_67 that keep a simple triangulation with v of degree 5 and an
  induced link (no endpoint v; not two link vertices; exactly two common neighbours), and **all 185 diagonal flips** not
  touching v or a link edge: **0 of 370 keep any bad-only class** (`run_g67_nbhd/log.txt`). So no 66-vertex example arises
  from G_67 by one contraction, and G_67 is an isolated point of the bad-only world under flips. This matches round 3's
  observation that good annuli are isolated.
* `sm_replace.py` (region replacement): for every induced separating cycle C of length 4..6 not through v (105 cycles),
  the side away from v (k vertices) replaced by every triangulated disk (plantri `-P<L> -c2m2`) with k' < k, k' ≤ 4 interior
  vertices, glued in all 2L ways: 2,526 distinct simple triangulations (orders 7..12 and 61..66; the patch pentagon's
  6-vertex interior replaced by 0..4 vertices is among them). **0 of 2,526 keep any bad-only class** (`run_rep_g67.out`
  covers candidates 0..2199 in the deterministic order, `run_rep_g67_r2.out` 2100..2312, `run_rep_g67_r3.out` 2313..2525; the
  first run was stopped after it had reported 2,200). In particular the patch cannot be replaced by a smaller pentagon
  filling, and no vertex of G_67 of degree ≤ 6 that is not adjacent to v can be deleted with its hole re-triangulated in any way
  (G_67 is 5-connected, so such links are induced 5- or 6-cycles and are among the cycles used).
* Scope of the negative: one-step neighbourhoods of G_67 only. They say nothing about examples far from G_67 (e.g. with a
  cut of length ≥ 14, or without the patch).

**Next steps, if wanted.** (i) 4-connected census n = 22 (about 7.6×10^8 graphs; by the n = 21 timing roughly 4–5 h with 6
processes) would give n ≥ 23 in general. (ii) Minimum degree 5, n = 30, graphs that are not internally 6-connected (the
internally 6-connected ones are done): roughly 7×10^6 graphs, a few hours with 6 processes; it would give n ≥ 31 for minimum
degree 5 and, conditionally on (N6), for 20-classes. (iii) A degree-4 analogue of Lemma 2.1 (open) would make (ii) the
general bound.

## 3. Status for Ueno (|V(G)| = interior + 6)

| class of G | excluded (any class size) | status of the rest up to 66 |
|---|---|---|
| any triangulation (induced link) | n ≤ 21 [Lemma 2.1 + 4-connected census; n ≤ 20 two implementations, n = 21 one] | open; no search covers 4-connected graphs with degree-4 vertices beyond the census |
| minimum degree 5 | n ≤ 29 [computed] | open |
| internally 6-connected | n ≤ 30 [computed] | open (smallest known 87/137) |
| 20-element class | n ≤ 29 conditional on (N6) [computed + (N6) unproved] | all-cuts-8 model: no example with n ≤ 66 at shelling width ≤ 9 |

(2c) Structural lower bounds: the only new unconditional structural fact is Lemma 2.1 (least examples are 4-connected).
(N3)/(N4) give no usable counting bound by themselves: (N3) only forces dist(z, ring) ≥ 3, which the census bounds already
exceed. A proof that least examples have minimum degree 5 (i.e. a degree-4 analogue of 2.1) would lift the general bound
from 22 to 30 at once; 2.1's argument fails for 4-cycles (control), so this is open.

## 4. Files

`sm_census_base.c` (copy of `quick_dec15/r5_census.c`), `sm_census.c` (+ mode N), binaries `sm_c32/64/128`, `sm_n32`;
`sm_shrink.py` (contraction/flip descent and `--nbhd`), `sm_replace.py`, `sm_septri_check.py`, `sm_agg.py`, `sm_pd20.sh`,
`sm_m5run.sh`, `sm_c4run.sh`; outputs in `out/`, `run_g67_*`, `run_rep_g67*`.

## Referee (17 Dec 2026)

Independently checked in `referee/REFEREE_SMALLER.md`. The separating-triangle lemma is correct, and the census counts and the bound of at least 22 vertices are confirmed. One wording correction: in step (i) of the lemma proof, "a sequence of switches" should read "at most one switch". Two caveats: order 21 rests on one complete program run plus the referee's independent samples, and the minimum-degree-5 bound also relies on earlier censuses that this referee did not re-audit.
