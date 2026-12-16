# sphereOk and conn5Ok: what the Boolean checks prove (15 Dec 2026)

The template `sphere.lean.in` is appended by `gen.py` to every witness module (`lean/Witness81.lean`, `Witness87.lean`, `Witness67.lean`). It adds two theorems, each by `decide +kernel`:

- `witnessNN_sphere : sphereOk = true`
- `witnessNN_conn5 : conn5Ok = true`

The earlier theorems (`_closed`, `_triangulation`, and `_i6c` for 87) are unchanged in name and statement. An external reviewer noted that `triangOk` alone does not certify a sphere. It checks three things: 3n − 6 distinct edges, every edge in exactly two triangles, and N(0) = {1,…,5}. Two counterexamples pass those checks but are not spheres (controls below). One is two octahedra glued at two pairs of antipodal vertices. The other is an octahedron disjoint from a 16-vertex torus.

## What sphereOk checks

Let G be the graph given by the edge list.

1. G is simple, with n vertices and E = 3n − 6 edges. The edge list is sorted and strictly increasing, with x < y < n. `adjMasks` equals the neighbourhoods computed from the list.
2. G is connected: growing from vertex 0 reaches all n vertices.
3. For every vertex x, the induced graph G[N(x)] is a single cycle through all of N(x). N(x) is nonempty, every y ∈ N(x) has exactly two neighbours in N(x), and G[N(x)] is connected.
4. G has F = 2n − 4 triangles (3-cliques). This is checked as Σ over edges xy of |N(x) ∩ N(y)| = 3(2n − 4).

## Proposition 1. If sphereOk holds, G is the 1-skeleton of a triangulation of the 2-sphere

In particular G is planar. Its faces in that embedding are exactly its 3-cliques, so G has no separating triangle.

**Proof.** Let K be the 2-dimensional simplicial complex with vertex set V(G), edge set E(G), and with every 3-clique of G as a 2-simplex. It is a simplicial complex because G is simple.

- **Edges.** The 2-simplices of K containing an edge xy are the triangles xyz with z ∈ N(x) ∩ N(y). Their number is the degree of y in G[N(x)], which is 2 by (3). So every edge lies in exactly two triangles.
- **Vertices.** The link of x in K has vertex set N(x), since every edge at x lies in a triangle. Its edges are the yz with xyz a 3-clique, that is, exactly the edges of G[N(x)]. By (3) this link is a single cycle of length |N(x)| ≥ 3.
- **K is a closed surface.** A point in an open triangle has a disc neighbourhood. So does a point on an open edge, because the edge lies in exactly two triangles. A vertex x has as its open star the open cone over its link, which is a circle, so the star is an open disc. Hence |K| is a compact 2-manifold without boundary.
- **Connected.** |K| is connected because its 1-skeleton G is connected, by (2).
- **Euler characteristic.** χ(K) = V − E + F = n − (3n − 6) + (2n − 4) = 2, by (1) and (4).

By the classification of closed surfaces, a connected closed surface is homeomorphic to one of two kinds. The orientable surface of genus g has χ = 2 − 2g. The connected sum of k ≥ 1 projective planes has χ = 2 − k ≤ 1. So χ = 2 forces the sphere, and orientability need not be checked separately. Hence |K| ≅ S², and G, the 1-skeleton of K, is embedded in S² with all faces triangles. ∎

(4) follows from (1) and (3): every edge lies in exactly two triangles, so 3F = 2E = 6n − 12. The kernel checks (4) anyway.

**About "no separating triangles".** We take all 3-cliques as faces. This is legitimate only because condition (3) is verified for every vertex. The fact that the witness has no separating triangle is never used as a hypothesis. It is a consequence of the computed link condition, since a separating triangle xyz would give y three neighbours in G[N(x)].

The check is sound for every graph. It is incomplete: a sphere triangulation that has a separating triangle fails (3) and is rejected. That case does not arise here.

## What conn5Ok checks

conn5Ok checks four things:

- sphereOk holds;
- n ≥ 6;
- `adjLists` agrees with `adjMasks`;
- for every cycle Z of length 3 or 4 in G, the graph G − V(Z) is connected.

Every such cycle is found by a bounded depth-first search from its least vertex (`ext34`). The check also runs over non-induced cycles.

## Proposition 2. If conn5Ok holds, G is 5-connected

That is, n ≥ 6 and G has no vertex cut of size at most 4.

**Proof.** By Proposition 1, G triangulates S², and the link of every vertex is a cycle through all of its neighbours. Suppose S is a vertex cut with |S| ≤ 4, and take S minimal. S ≠ ∅ because G is connected.

**(a) Every s ∈ S has at least two neighbours in S.** Let A and B be two components of G − S. By minimality, s has a neighbour a ∈ A and a neighbour b ∈ B. Otherwise, say s has no neighbour in A. Then A would still be a component of G − (S ∖ {s}), and that graph also contains s ∉ A, so S ∖ {s} would be a smaller cut.

The link of s is a cycle on N(s), and consecutive vertices on it are adjacent in G. Each of the two arcs of this cycle from a to b leaves A at some vertex adjacent to an A-vertex. That vertex is not in A and not in another component of G − S, so it is in S. The two arcs are internally disjoint, so s has two distinct neighbours in S.

**(b) G[S] is one of a few small graphs.** By (a), G[S] has minimum degree at least 2 and at most 4 vertices. So it is a triangle, a 4-cycle, a 4-cycle with one chord, or K4. Each of these is 2-connected. In the plane embedding inherited from G, every face of G[S] is bounded by a cycle Z of G[S] (Diestel, *Graph Theory*, Prop. 4.2.6). By the Jordan curve theorem, that face is one of the two components of S² ∖ Z.

**(c) The vertices of G − S inside one face Ω of G[S] induce a connected subgraph of G.** Ω is a connected open set and a union of open cells of G that are not in G[S]. Removing the finitely many vertices keeps it connected. So the open triangles of G inside Ω are linked through shared open edges inside Ω.

- Every edge inside Ω has an endpoint outside S, because S induces G[S].
- Every triangle inside Ω has a vertex outside S. Otherwise all three of its edges would be in G[S], the triangle would be a whole face of G[S] equal to Ω, and Ω would contain no vertex.
- Two triangles sharing an edge e inside Ω have all their non-S vertices adjacent to (or equal to) an endpoint u ∉ S of e.

So the non-S vertices in Ω form a connected subgraph.

**(d) Conclusion.** Each component of G − S lies in one face of G[S], since its drawing is connected and misses G[S]. By (c), the components A and B lie in different faces Ω_A ≠ Ω_B. Let Z be the cycle bounding Ω_A. Ω_A is one side of Z and Ω_B lies on the other side. An A–B path in G − V(Z) would be a curve in S² ∖ Z, because edges of G meet Z only at vertices of Z. No such curve exists. So Z is a separating 3- or 4-cycle of G, contradicting conn5Ok. ∎

This is the standard fact that minimal separators of a plane triangulation induce cycles, proved here only for |S| ≤ 4, which is all that is needed.

## Kernel controls

The controls were run on temporary files in the scratchpad, not in `lean/`. Each control file contains the same `sphere.lean.in` plus two extra Booleans: `oldTri`, which is `triangOk` without the N(0) clause, and `sphereNoCount`, which is `sphereOk` without the edge and triangle counts.

| graph | n, E (3n−6) | sphereOk | conn5Ok | oldTri | sphereNoCount |
|---|---|---|---|---|---|
| octahedron | 6, 12 (12) | accepted | REJECTED (equator 4-cycle) | accepted | accepted |
| icosahedron | 12, 30 (30) | accepted | accepted | accepted | accepted |
| two octahedra glued at two antipodal pairs (pinched) | 10, 24 (24) | REJECTED | REJECTED | **accepted** | REJECTED |
| octahedron ⊔ 4×4 torus | 22, 60 (60) | REJECTED | REJECTED | **accepted** | REJECTED |
| 7-vertex torus K7 | 7, 21 (15) | REJECTED | REJECTED | REJECTED | REJECTED |
| 4×4 triangulated torus (all links hexagons) | 16, 48 (42) | REJECTED | REJECTED | REJECTED | **accepted** |
| G_87 with edge 24–28 replaced by 24–77 (distance 7) | 87, 255 (255) | REJECTED | REJECTED | REJECTED | REJECTED |
| G_87 with the legal flip 01 → 25 | 87, 255 (255) | accepted | REJECTED (deg-4 vertex) | accepted | accepted |

The controls show three things:

- The old `triangOk` (counts plus two triangles per edge) accepts a pinched sphere pair and a disconnected sphere ⊔ torus, both with 3n − 6 edges. `sphereOk` rejects both.
- The link and connectivity checks alone accept a torus. The count E = 3n − 6, which is χ = 2, is what rejects it.
- Positive controls (octahedron, icosahedron, legal flip) are accepted where they should be.

Reproduce with `python sphere_controls.py OUTDIR`, then run `lean` on each `OUTDIR/C*.lean`. Use a temporary OUTDIR, not `lean/`. The files are byte-identical to the ones run on 15 Dec. In each file, a rejected theorem appears as a `decide` error, either "proved that the proposition … is false" or "(kernel) application type mismatch".

The script also writes `COctaPlusK7.lean`, which is not in the table: an octahedron ⊔ K7, n = 13, E = 33. It is rejected by all four checks, because in K7 every edge lies in 5 triangles.
