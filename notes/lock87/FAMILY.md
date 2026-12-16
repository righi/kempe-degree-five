# Internally six-connected examples with an arbitrarily long central cut

**Referee target — iteration of the disk replacement.** For every $k\ge1$ there is an internally six-connected sphere triangulation on $81+6k$ vertices with a degree-five vertex 0 whose deletion has a full nonextending Kempe class of size 20 up to color names. Its dual cut lengths are

$$
8,\quad 8,\quad 8,\quad 8,\quad 8+6k.
$$

At $k=1$ this is [the 87-vertex certificate](README.md). The proof reduces every $k$ to a base class, two local disk computations and 23 short-cycle tests. Run `python3 -I family.py` here for the finite checks. No search for triangulations enters the proof.

## Initial data

Use the original numbering of [the 81-vertex graph](../quick_dec15/r3_witness_m64.txt). The [base replay](../lock81/README.md) and [family checker](family.py) give 480 named states in the full closure of its supplied $X_0$, all using four colors around 0. Write

$$
u=15,\quad p=10,\quad q=9,\quad v=31,\quad y=17.
$$

At every state let $P,Q,V,Y$ be the respective colors of $p,q,v,y$. They are four distinct colors. The link of $y$ starting at $p$ is

$$
(p,18,20,24,v,35,37,q),\qquad (P,V,Q,P,V,P,V,Q).
$$

The other apex across $pq$ is $u$, with color $U\in\{V,Y\}$. These equalities hold throughout the base class. Replace the star of $y$ together with the face $upq$.

## The replacement

Read the disk boundary as $u,p,\ldots,v,35,37,q$. Keep all boundary edges. Delete $y$ and the diagonal $pq$. Add seven vertices $A,B,C,D,T,L,R$ as follows.

* Put in the path $q,A,B,C,D,p$. Add $uA,uD,vB,vC$.
* Fill the pentagon $u,A,B,C,D$ with center $T$.
* Fill $q,A,B,v,35,37$ with center $L$.
* Fill the remaining polygon with center $R$. Its boundary is $p,\ldots,v,C,D$, using the old boundary arc from $p$ to $v$.

The three additional triangles are $uqA,uDp,vBC$. This is a triangulated disk with the same simple boundary. For the next step take $p:=A$ and $y:=L$. The new boundary is $u,A,B,v,35,37,q$. Its interior again consists of the designated center and the diagonal from $q$ to the new $p$. Thus all subsequent steps use a seven-site boundary. Each step adds six vertices. For the numbering of the 87-vertex file, decrease old labels above 17 by one after deleting 17, then number $A,B,C,D,T,L,R$ from 80 through 86.

## Why every switch lifts

Color $A,B,C,D$ by $P,Q,P,Q$, both centers $L,R$ by $Y$, and $T$ by the member of $\{V,Y\}$ other than $U$. This is proper and restores the required pattern for the next step. The table compares the old and new disk for each pair. Number sites starting at 0 in the displayed boundary word. Concatenated digits belong to one component, slashes separate components. Each entry applies **on both disks**.

| Boundary | $PQ$ | $PV$ | $PY$ | $QV$ | $QY$ | $VY$ |
|---|---|---|---|---|---|---|
| VPVQPVPVQ | 18/34/6 | 012/4567 | 146 | 078/23/5 | 38 | 0/257 |
| YPVQPVPVQ | 18/34/6 | 12/4567 | 0146 | 23/5/78 | 038 | 0/257 |
| VPQVPVQ | 126/4 | 01/345 | 14 | 056/23 | 26 | 0/35 |
| YPQVPVQ | 126/4 | 1/345 | 014 | 23/56 | 026 | 0/35 |

For instance the old $pq$ connection is carried by the alternating path. In the $VY$ column the old center joins all $V$ sites except a possible $u$. The two new centers do the same through $v$, and $T$ attaches only to $u$ in that pair. All blocks can be read by following the listed edges. No pair has an interior component missing the boundary. Thus in the whole graph components of each pair correspond bijectively by their unchanged exterior vertices, counting the boundary as exterior.

The contact table alone would not guarantee the right internal coloring after a switch. Sites permanently equal throughout a full class must lie in the same component for any pair involving their color. Otherwise switching just one component would break their equality. On either old boundary all copies of a given one of $P,Q,V$ other than $u$ must therefore move together. The four groups $P,Q,V,Y$ are pairwise joined by edges in the old disk, namely $pq$, the edges $35v,37q$, and spokes at $y$. Hence for any pair its two groups lie in one global component. This uses the exterior, even when the table has several blocks.

For pairs other than $VY$, if $u$ is in the pair then it joins those groups via $p$ or $q$. Thus a switch meeting the patch acts on it as a global transposition, since every new component meets the boundary. The assignment rule commutes with that transposition. For $VY$ the two centers move with $v$, and $T$ moves with $u$, exactly preserving the opposite choice for $T$ whether or not the two blocks are joined outside. Switches missing the patch need no change.

The lift therefore commutes with every individual component switch in both directions. It is injective since the old color at $y$ is recovered from $L$. The lifted set is connected and closed, hence is one full class. This proves the induction, including the permanent equalities needed for the next step.

## Lengths and repair

At the five $X$ indices of the base class the interior $ab$ trees are the edges from 16 to 11 through 15. The only one meeting the patch is the tree containing $u=15$. For that tree $u$ is the sole boundary contact. Its pair must be $VY$ since $p,q$ are adjacent to $u$. It gains exactly $T$ as a leaf and meets the next patch only at $u$. Earlier leaves remain in place. The degree of $u$ increases by three per step. The tree after $k$ steps has $k+1$ edges, with $k+1$ leaves of degree five in the graph and center of degree $5+3k$. Its cut has size
$$
5(k+1)+(5+3k)-2(k+1)=8+6k.
$$
The four other cuts stay at eight. The [two-edge repair](../lock81/README.md) still works with the original labels. No step alters the neighbors of $0,1,74,76,5,8$ or the colors on those vertices and their neighbors at the lifted starting state.

## Internal six-connectivity for every length

Each step glues a disk as above, preserving a simple triangulated sphere. The minimum degree stays at least five. In a step, $p,q$ each lose two neighbors and gain two, the other old boundary sites lose none in net degree, and each new vertex has at least five neighbors. The following tests suffice.

1. Every edge has exactly two common neighbors, so all triangles are facial.
2. There is no chordless four-cycle.
3. Every chordless five-cycle has a common neighbor. Its spokes then bound faces by test 1, so the cycle cuts off a single vertex.

Indeed in a sphere triangulation a vertex separator contains a separating cycle. For a component of its complement take all faces incident with that component. The edges between selected and unselected faces have both endpoints in the separator. This boundary has even degree at every vertex. Decompose it into simple cycles. A transverse arc from the component to any other has odd intersection number with the boundary, hence with at least one such cycle. A chord in a separating cycle gives a shorter separating cycle by choosing a subdisk on the chord side containing an interior vertex. Thus tests 1 and 2 give 5-connectivity, and test 3 handles separating pentagons.

Here is why the finite bound in the checker suffices. Keep the original vertices except 17, and the final left center, as fixed vertices. Cell $i$ consists of $A_i,B_i,C_i,D_i,T_i,R_i$. Edges between cells join consecutive indices only. Within a cell the edge list is constant. The common attachments are $uA_i,uD_i,uT_i,vB_i,vC_i,vR_i$. At the first cell $D_1$ joins the original $p$ and $R_1$ joins the original arc from $p$ to $v$. For $i>1$, $D_i$ joins $A_{i-1}$ and $R_i$ joins $A_{i-1},B_{i-1}$ in addition to $v,C_i,D_i$. Only the last cell retains $qA_k$ and the two contacts $A_k,B_k$ with the final left center. These rules also hold when the first and last cell coincide.

If a test fails, mark the cells holding the two endpoints and three common neighbors in test 1, or the chordless cycle vertices in tests 2 and 3. At most five cells are marked. In each gap of unmarked cells, including the end gaps, keep its length or three, whichever is smaller. The marked vertices retain all their adjacencies and nonadjacencies, including contacts to fixed vertices. For test 3 no new common neighbor can appear. In a shortened gap the first and last cells have their old contacts to marked cells and fixed vertices. An interior cell has no marked cell next to it and has only the ordinary fixed contacts. Each such candidate therefore has a counterpart in the original gap. The same reasoning covers an empty marked set. Thus failure would already occur with
$$
1\le k\le 5+6\cdot3=23.
$$

The [checker](family.py) tests exactly this range, up to 219 vertices. For the cycle tests it chooses the smallest vertex, its two nonadjacent cycle neighbors, then the possible remaining one or two vertices, excluding every chord. All tests pass. This last calculation is bounded independently of the cut length.
