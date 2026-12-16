# Kittell (1935) check for Paper III: are G_81 and G_87 "maps on which all operations of the impasse group are possible"?

15 Dec 2026, System A instance (pass-5 worker). Scripts in this folder, standard library (+ sympy for group orders,
networkx only in the Errera control): `kit_ops.py` (library), `kit_check.py` (our graphs), `kit_errera.py` (control),
`kit_lock.py` (Tilley's Kempe-locking, extra task); outputs `kit_check.out`, `kit_errera.out`, `kit_lock.out`.
Commands (from this folder): `python -I kit_check.py ../../paper/anc_p3/witness81.txt ../../paper/anc_p3/witness87.txt`,
`python -I kit_errera.py`, `python -I kit_lock.py ../../paper/anc_p3/witness81.txt ../../paper/anc_p3/witness87.txt 5`.

**Verdict: CONFIRMED, under every reading of "impasse" we could find (H1, H2, H3 below), including the reading
(H3) that reproduces all of Kittell's statements about Errera's map.** G_81 and G_87 are maps on which all
operations of Kittell's impasse group are possible, in Kittell's sense; Kittell's closing sentence (p. 413) is answered.

## (a) The text

Source: I. Kittell, A group of operations on a partially colored map, Bull. AMS 41 (1935) 407–413,
doi:10.1090/S0002-9904-1935-06104-X. **Text seen**: I read all seven page images (pp. 407–413) of the AMS scan myself.
The images were extracted earlier in this session by the audit agent into the session scratchpad (not in the repo);
a fresh download from ams.org was refused (bot check / HTTP 403), so I could not re-fetch it independently. The images
are of the AMS scan (running heads "COLORED MAPS" / "IRVING KITTELL", p. 413 continues into Getchell's paper).

Definitions (pp. 407–408), quoted:
- Setting (p. 407): a map coloured except for one five-sided region; "only one of the colors (say B) will be repeated
  in the five regions touching the region not colored, and ... this ring of regions can be assigned the colors DBABC in
  order"; "there will be two intersecting Kempe chains running from A to C and A to D, respectively. We shall say that
  any map, whether minimum uncolorable or not, which is partially colored in the above manner is colored *impasse*."
  Fig. 1 caption text: "The diagram does not attempt to show where or how many times the circuits cross one another.
  It merely means that they do cross."
- "We here call the D region the one ... on the right of A, and the C region the one on the left of A." "The region A
  is called the *vertex* of the ring." AC circuit = *left-hand circuit*, AD circuit = *right-hand circuit*. "the BD
  chain which includes the B region in the ring between A and C the *left-hand chain* and the BC chain which includes
  the other B the *right-hand chain*" (pp. 407–408). "the CD chain which includes the C and D regions of the ring the
  *end tangent chain*; the BC chain touching the ring in the adjacent B and C regions the *left-hand tangent chain*;
  and the BD chain touching the ring in the adjacent B and D regions the *right-hand tangent chain*. Finally, ... the AB
  chain which includes the vertex, the *osculating chain*" (p. 408).
- Operations (p. 408): α, β, γ, δ, ε, ζ, η, θ = "transposing the colors of" respectively the left-hand chain, right-hand
  chain, left-hand circuit, right-hand circuit, end tangent chain, left-hand tangent chain, right-hand tangent chain,
  osculating chain; ι leaves the colouring unchanged ("nine operations"; "These nine operations are the generators of a
  group, which we will call the *impasse* group").
- Concretely, with ring r_0..r_4 of v and vertex position k (orientation convention o = ±1): A = r_k, B_L = r_{k+o},
  C = r_{k+2o}, D = r_{k-2o}, B_R = r_{k-o}. α: {B,D}-chain of B_L; β: {B,C}-chain of B_R; γ: {A,C}-chain of A;
  δ: {A,D}-chain of A; ε: {C,D}-chain of C (contains D, adjacent); ζ: {B,C}-chain of B_L (contains C); η: {B,D}-chain of
  B_R (contains D); θ: {A,B}-chain of A. Each is a single Kempe change. Roles are re-read after each operation
  ("the first operation may move the vertex of the ring. Then any second operation is referred to this vertex", pp.
  408–409; "α will move the vertex 144°").
- "Possible" (p. 408): "unless each of these operations or any combination of these operations leaves the map in a form
  analogous to the first form above (that is, with two intersecting circuits running from the region between the two
  of the same color) it will be possible to color the map. Hence we may say that all of these operations are possible
  on a minimum uncolorable map. But it does not follow that any map on which all of these operations are possible is
  necessarily uncolorable." So an operation is *possible* on an impasse colouring iff its result is again impasse;
  "all operations of the impasse group are possible" = every word in the generators, applied to the starting colouring,
  gives an impasse colouring. Kittell uses "not impasse, since the circuits do not intersect" (ε, Fig. 8, p. 411) and
  "fails to be impasse since the circuits are both broken" (θζ, Fig. 9).
- Strategy (pp. 411–412): "If we can find some operation of the impasse group or some set of operations such that no
  map will remain impasse under these operations, then the four-color problem will be solved." Last sentence (p. 413):
  "We have failed to find a map on which all of the operations of the impasse group are possible."
- Other statements: relations ι² = γ² = δ² = ε² = θ² = ι, αβ = βα = ι, ηζ = ζη = ι (p. 409); "The operation α has a
  period of at least twenty, since it can give twenty different arrangements of the colors of the five regions"; ζ, η
  "have periods of fifteen" (p. 409); "at least one hundred twenty" members (all 120 permutations of the ring colours
  are effected by the impasse group of an uncolorable map, p. 409); Errera's map: α repeated twenty times returns to
  the start, every step impasse (pp. 409–410); "the operations α, β, γ, δ, ζ, η, are possible in any combinations or
  raised to any power ... these give rise to only three essentially different colorings ... and ... ε is possible when θ
  is impossible and only then" (p. 411); Figs. 10–12 (pp. 411–412): maps on which various subsets are possible.

**Ambiguity: the meaning of "intersecting".** Both circuits contain A, so "intersect" must mean more than sharing A.
We tested three readings of *impasse* (four colours on the ring, and):
- **H1**: the AC chain of A contains C and the AD chain of A contains D (both circuits exist; Kittell's "broken" =
  not H1).
- **H2**: H1 and the two chains share a vertex other than A.
- **H3**: H1 for c, α(c) and β(c) (Kempe's sequential double switch fails both ways). This is exactly the definition
  of Xie–Bowling 2026, p. 116 ("we will instead define impasse to mean that c, α(c), and β(c) each have both a
  left-hand and right-hand circuit", as a stand-in for "the left-hand circuit and right-hand circuit cross").
H3 is the reading that matters: it is the only one under which the Errera control below reproduces Kittell.

## (b) Computation

### Our graphs (`kit_check.py`, `kit_check.out`; both graphs give identical numbers)
- The labelled Kempe class of the listed colouring has 480 members (20 up to names), all bad, closed under every
  single Kempe change of G − v. G has 0 separating triangles (158 = 2·81−4 and 170 = 2·87−4 triangles).
- For both orientation conventions and each reading H1, H2, H3: every member is an impasse, and each of the eight
  operations maps every member to a member that is again an impasse. Hence (induction on word length) every word in
  α…θ is possible: **all operations of the impasse group are possible**, in Kittell's sense, for every starting member.
  (This is also immediate from closure: every operation is a Kempe change, and a member of a Kempe-closed bad class
  satisfies H1, else γ or δ frees a colour; it satisfies H3 because α(c), β(c) are members; H2 holds because if the
  circuits shared only A, α would separate C from B_R's BC chain and one more change would free a colour.)
- Each operation is a permutation of the 480 labelled colourings (and descends to the 20 classes). Orders (labelled /
  classes): α, β: 20 / 20 (α is 24 disjoint 20-cycles; one 20-cycle on the classes); γ, δ, ε: 2 / 1 (identity up to
  names); ζ, η: 60 / 20; θ: 2 / 2 (5 transpositions on the classes). Kittell's relations γ² = δ² = ε² = θ² = αβ = βα =
  ηζ = ζη = ι all hold on the labelled class.
- **Impasse group** (generated by the eight operations): order **960** on the 480 labelled colourings (transitive,
  point stabiliser of order 2, centre of order 10, non-abelian); order **40** on the 20 classes (transitive, not
  dihedral). The six operations α, β, γ, δ, ζ, η generate a regular group of order 480.
- **α has order 20**; the α-orbit of the listed colouring has 20 members with 20 different ring colourings (Kittell's
  "period of at least twenty", attained exactly).
- **120 ring patterns**: the 480 labelled colourings realise all 120 four-colour colourings of the 5-ring, each exactly
  4 times; as the group is transitive, every one of Kittell's 120 ring permutations is effected by an element of the
  impasse group from any starting member.
- **R vs α.** The move R of §shape (DEF-R: switch the two-coloured dual path of the tail and majority classes from
  the tail stub; implemented in `kit_ops.Near.R` with the project's tail/head rule, switching the side of the head
  end) equals, as a permutation of the 480 labelled colourings, Kittell's **β** in our left = +1 convention, i.e.
  **Kittell's α in the mirrored convention** (left/right being "arbitrary", p. 407). Switching the other side of the
  path gives the same map up to colour names. So R = α up to the choice of orientation, exactly.

### Control: Errera's map (`kit_errera.py`, `kit_errera.out`)
Graph: dual of Kittell's Fig. 2 (centre, 5 pentagons, 5 hexagons, 5 ring pentagons, outside) = Hutchinson–Wagon's
dodecahedron with an inserted hexagon belt; 17 vertices, 45 edges, degrees 5¹²6⁵, planar, 5-connected,
|Aut| = 20; v = outside pentagon. G − v has 2,400 labelled colourings (100 up to names), 60 bad; all colourings form a
single Kempe class (so no bad-only class, consistent with Tilley 2018 MI).
- **H3: reproduced in full.** Exactly 20 impasse colourings up to names (480 labelled; = Xie–Bowling Cor. 4.3's 480).
  They form one set closed under α, β, γ, δ, ζ, η with every result impasse ("possible in any combinations"); α has
  period 20 with every step impasse (Errera; α²⁰ ≡ ι); the 20 fall into **3** essentially different colourings (up to
  names and the 10 symmetries fixing v), as Kittell says; at **every** member exactly one of ε, θ is possible ("ε is
  possible when θ is impossible and only then"); θ is possible on two of the three essentially different colourings
  and ε on one — this matches Kittell's own list (θ ≡ ζ², θζ impossible, θζ² ≡ ι, εζ ≡ ζ, εζ³ ≡ ζ³, ε and εζ²
  impossible). Kittell's phrase "the former being possible on two of the three" fits θ, not ε, under this count; a
  slip or a different count of "essentially different" in the original — noted, immaterial.
- H1, H2: 30 impasse colourings up to names; the six-operation closure again gives one 480-set with α-period 20 and
  3 essentially different colourings, but ε stays H1/H2-impasse everywhere, contradicting Kittell's Fig. 8 ("not
  impasse, since the circuits do not intersect"). So H1/H2 are too weak as readings of "intersecting"; H3 is right.
- Our graphs pass H1, H2 and H3, so the conclusion does not depend on this.

## (c) Conclusion
- **G_81 and G_87 answer Kittell's closing sentence** (p. 413): on each, every operation of the impasse group is
  possible, from every member of the 20-class, under every reading tested (H1–H3), in both orientation conventions.
  No reading of Kittell found under which it fails: "possible" is defined by the result being impasse, and every
  reading of impasse we can extract from the text (both circuits present; sharing a further vertex; Kempe's double
  switch failing = Xie–Bowling's definition) holds on the whole class. The only conceivable loophole would be a
  topological "crossing" condition stronger than H3; Kittell gives none, and H3 already reproduces his Errera claims.
- Kittell (p. 408) says explicitly such a map "is [not] necessarily uncolorable"; ours are 4-colourable, as he
  allowed. His proposed route (pp. 411–412) was to find an operation or set of operations under which "no map will
  remain impasse"; our maps show that **no** element or set of elements of the impasse group does this, so that route
  to the four-colour theorem is closed (without minimality).
- Extra, from the coordinator's Xie–Bowling notes: under their impasse definition (= H3) repeated α never resolves the
  impasse on our class (α has order 20, all steps impasse); their closing suggestion (p. 128) that Errera maps with
  holes are the only such situations is refuted: a hole is the interior of a cyclic 3-edge cut of the cubic map, i.e.
  a separating triangle of the triangulation, and G_81, G_87 have none and are not the 17-vertex Errera graph; also
  their Thm 6.6 (every such impasse resolved by ε or εα) cannot hold on a class closed under all Kempe changes.

## Tilley's Kempe-locking (extra task (i); `kit_lock.py`, `kit_lock.out`)
- (i) Not locked: for every edge of G_81 (237) and G_87 (255), some colouring of G − xy with c(x) = c(y) has a chain
  through x missing y (found among 5 random colourings, directly or by a Kempe walk inside the class; ~15 min run).
- (ii) Some-class weakening holds at the five edges v r_i: the colourings of G − v r_i restricting into the 20-class
  force c(v) = c(r_i) and are Kempe-closed (proof in the paper); computed 12 up to names, two classes of 6, for every
  i in both graphs. So Tilley's Conjecture 1 (Mathematics 6 (2018) 309) fails if "every colouring" is weakened to
  "some Kempe class", on the internally 6-connected G_87; Conjectures 1 and 2 as stated are not addressed.
- Note: the script's first summary line lists edges with no *immediately* separating random colouring; those edges
  were all settled by the Kempe walk (no 'None'-only rows). 9 random-start classes hit the 2,000 cap (inconclusive).
