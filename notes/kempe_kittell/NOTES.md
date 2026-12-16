# Does the 81-vertex bad Kempe class refute "the Kempe–Kittell algorithm always halts"?

Date: 15 Dec 2026. G = `../quick_dec15/r3_witness_m64.txt` (81 vertices, v = 0 of degree 5, the Kempe class K of colouring X_0 of G − v has 20 members up to colour names, and none of them extends to v). See `../referee_witness81/AUDIT.md` and `../lit_tilley/NOTES.md`.

**Verdict: REFUTES** the conjecture as stated by Wagon (CCCG 2002), and the conjecture is also false under the strict implementation of Gethner et al. (Involve 2009). A run that holds a uniformly random labelling has positive probability (at least 1/81!) of never halting. This refutes the conjecture both as "always halts" and as "halts with probability 1". Certificate: `certificate.txt`. Replay: `python -I replay.py` (about 3 s).

## 1. Statements from the sources (text read; bibliographic facts in lit_tilley/NOTES.md)

**Wagon, CCCG 2002, §2–3**, read from the PDF text.

- *Kempe's method.* With vertices labelled 1..n, "choose the first vertex in G … having degree 5 or less. Remove it. Color the remaining graph by induction", then colour v.
  - If v's neighbours carry ≤ 3 colours, "there is a color left free for v". **Which free colour is used is not specified.**
  - If the neighbours carry 4 colours, use Kempe chain switches. At degree 5 these are the R–B chain, then R–Y, then the two-chain "eliminate green" double switch.
- *Kittell.* "make color-switches on Kempe chains connecting two randomly chosen neighbors, even when those neighbors are consecutive."
- *The Kempe–Kittell Algorithm.* The paper lists these steps:
  1. "label the vertices randomly";
  2. "Get the Kempe order of the vertices, by removing a vertex of degree 5 or less, and repeating until only a single vertex is left";
  3. "Color the single vertex red";
  4. "Add vertices back in the reverse order", with these two sub-steps:
     - (i) "Follow Kempe's method to the letter";
     - (ii) "If Kempe's method fails, use Kittell's random Kempe-chain-switches until the impasse is resolved."
- **"CONJECTURE. The Kempe–Kittell algorithm always halts."** Wagon says it "was stated in [6]", that is, in Hutchinson–Wagon, AMM 105 (1998). I did not see the AMM text, so that attribution is second-hand.
- The conjecture is stated for "a planar graph", with no restriction to triangulations or to any connectivity. No probability qualifier is given. Since the labelling and the switches are random, the natural readings are "every run halts" and the weaker "halts with probability 1".
- There is a separate **QUESTION**: does every planar graph admit a labelling for which plain Kempe works ("relabel and retry")?

**Gethner et al., Involve 2(3) 2009, §2** gives a precise version, read from the PDF text.

- *Gadget relabel.* Repeatedly take "the first occurrence of a vertex of degree five or less" in the given vertex labelling.
- *Gadget greed.* Colour with "the available color of lowest index from C", where the colour order C = (C1..C4) is part of the input.
- *Gadgets 4/51/52.* Kempe switches, with random choice among the viable chains.
- *Gadget Kittell.* A random choice from 8 Kempe–Kittell chains at the impasse vertex, capped at 100 tries. The authors say the cap is needed because "it is unknown if there is always a series of Kempe–Kittell chain switches that will result in successful resolution".

**MathWorld (Kempe–Kittell Coloring Algorithm)** gives a paraphrase: random vertex order, then "Repeatedly remove a vertex of vertex degree at most five in the remaining graph", each restored vertex "gets a color absent from its neighbors", and random Kittell switches are used at a stall. It notes that Wagon did not prove termination.

**Freedom in the algorithm.**

- *Removal order.* With the rule "lowest-labelled vertex of degree ≤ 5", **every admissible removal order is realised by some labelling**: label the vertices by their position in the order. At step k the vertex σ_k has degree ≤ 5 and the smallest label among those still present. So a random labelling realises any fixed admissible order with probability ≥ 1/n!.
- *Colour choice.* Wagon leaves the choice free. Gethner et al. take the lowest index in C. Our certificate satisfies the strict rule with C = (R,G,B,Y), so it is valid under both readings.

## 2. Why an arrival in K never halts (rigorous)

When v is re-inserted last, the current graph is G and the coloured part is G − v. Every operation the algorithm can perform at v is a Kempe-chain switch in G − v, with v uncoloured: Kempe's single and double switches, Gethner's Gadgets 4/51/52, and every Kittell switch. The chain through a neighbour is a component of a two-coloured subgraph of G − v.

K is closed under such switches. Every member of K has 4 colours on N(v), and this property does not depend on colour names. So v never gets a free colour, whatever rule or random source picks the switches, and the loop in step 4(ii) never ends. Gethner's capped variant instead reports failure at v with certainty. The only open point was therefore whether the algorithm can arrive in K.

## 3. Realisability (task 2)

**Reading 1: any free colour may be used.** Arrival is trivial. G − v is planar, so it has a degeneracy order with all degrees ≤ 5. Put v first in the removal order; v has degree 5 in G. When w is re-inserted, its present neighbours never use c(w), so c(w) is free. Every proper colouring of G − v, in particular every member of K, is produced without any switch.

**Reading 2: lowest available colour in C (Gethner).** We need a removal order (v first, each removed vertex of degree ≤ 5 in the current graph) in which each vertex w still has present neighbours of every colour below c(w).

- `search_firstfit.py` peels greedily, highest colour first with random tie-breaks. It found an order at once (`certificate.txt`).
- `count_reachable.py` gives a lower bound: at least 62 of the 480 labelled targets (20 class members × 24 colour orders C) are reachable this way. 17 of the 20 members are reachable for some C.

**Certificate and replay.** `replay.py` is self-contained and does not import the search code. It checks four things:

1. The lowest-label, degree-≤ 5 removal under the labelling label(REMOVAL[i]) = i+1 reproduces REMOVAL, and v is removed first.
2. First-fit re-insertion never sees 4 colours before v, so no Kempe or Kittell step is ever invoked. It reproduces TARGET, a proper colouring of G − v.
3. The Kempe class of TARGET has 20 members, contains X_0, and every member has 4 colours on N(v).
4. As an illustration, it makes 10^5 random Kittell switches at v and checks that v is never freed.

All four checks pass. That run of the Kempe–Kittell algorithm (Wagon's version, and Gethner's without the cap) does not halt.

**Random-run frequency (`experiment.py`).**

- *Random labelling.* In 200 runs the vertex v was first in 5 runs and never landed in K.
- *Labelling forced to put v first.* 3000 runs, none in K (`exp_forced_3000.out`). Kittell switching resolved every intermediate impasse within ≤ 41 switches.

So the non-halting probability is positive but tiny. This is consistent with the experiments of Wagon (Errera, 30·Errera, hoax map) and Gethner et al. (ten benchmark graphs, 500 runs each): random testing would not have found G. G has 40 vertices of degree 5.

## 4. What is and is not refuted

**Refuted:**

- Hutchinson–Wagon/Wagon, "the Kempe–Kittell algorithm always halts", for planar graphs (here a triangulation). This holds under the "every run" reading and under the "with probability 1" reading, whether the colour choice is free or lowest-index, and whatever rule (random, Kittell's, or Morgenstern–Shapiro-style heuristics) chooses the Kempe switches at the impasse. The last point holds because all of these rules are Kempe changes on G − v.
- The folklore "a Kempe impasse can always be resolved by further Kempe(-Kittell) switches", in the sense raised by Gethner et al. and by Xie–Bowling 2026 (as reported by MathWorld). Here the impasse is genuinely reachable by the algorithm and no switch sequence resolves it.
- Tilley's D-resolvability conjecture for arbitrary planar triangulations, and his p. 651 degree-5 assertion. These were already refuted by K (AUDIT.md). The new point is that the bad state is **reachable by Kempe's own procedure**, not just abstractly present.
- Tilley's internally 6-connected hypothesis is not affected. G's connectivity is as recorded in AUDIT.md.

**Not refuted:**

- Wagon's QUESTION ("relabel and retry": some labelling makes Kempe's method work). Random labellings colour G fine.
- "With positive probability it halts" / "some run halts".
- Variants that may also recolour v's neighbourhood by non-Kempe moves, or that restart with a fresh labelling on failure. With restarts, the probability of halting is 1 for G.
- The edge Kempe-locking conjectures of Tilley 2018.

**Caveats:**

- Hutchinson–Wagon 1998 itself was not read, so their exact wording (and any probability qualifier) is unverified. The conjecture as quoted is from Wagon 2002.
- Kittell 1935 was not read.
- Xie–Bowling's wording is second-hand via MathWorld.
