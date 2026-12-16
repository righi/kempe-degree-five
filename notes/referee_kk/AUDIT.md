# Referee audit: does G81 refute "the Kempe–Kittell algorithm always halts"?

Referee: Claude subagent (Opus 5.5), 15 Dec 2026. I wrote my own code from the sources before reading
`../kempe_kittell/replay.py`. Nothing outside this folder was edited.

**Verdict: CONFIRMED, and strengthened.**

- The claim holds for Wagon's CCCG 2002 algorithm and conjecture, under every reading of the removal rule I could find:
  - "first (lowest-labelled) vertex of degree ≤ 5";
  - "any vertex of degree ≤ 5";
  - "a vertex of minimum degree", a reading that the original certificate does **not** satisfy (see §2);
  - free choice of colour, or lowest-index colour.
- It also holds under the "halts with probability 1" reading.
- It answers negatively the question Gethner et al. 2009 leave open (p. 259). Their own algorithm is capped and does not run forever.
- The Hutchinson–Wagon 1998 text itself was **not seen** (see §1.4).

Files:

- `kk_check.py` re-checks a certificate from the sources' description. It records `kk_check.out`, run on the original certificate, and `kk_check_mindeg.out`, run on mine.
- `mindeg_search.py` searches under the minimum-degree reading. Its output is in `mindeg_search.out`.
- `certificate_mindeg.txt` holds a new order that obeys both rules at once.

Run with `python -I <script> ../quick_dec15/r3_witness_m64.txt <certificate>`. Each run takes about 1 s.

## 1. Sources (read directly)

### 1.1 Wagon, "A machine resolution of a four-color hoax"

Proc. 14th CCCG (2002), pp. 174–185. The pages were confirmed from cccg.ca/proceedings/2002/index.bib. I read the text in two places: the proceedings file `stan.ps` on cccg.ca, and a KIT course copy, `wagon00_four_color_hoax.pdf`. The two agree on every passage quoted here.

- §2, Kempe's method:
  - "Choose the first vertex in G — call it v — having degree 5 or less … Remove it. Color the remaining graph by induction on the vertex set."
  - "If the neighbors of v have only 3 colors appearing among them, then there is a color left free for v." **Which free colour is used is not specified.**
  - At degree 5 the method tries an R–B switch, then R–Y, then the double switch that eliminates green. Every one of these is a Kempe-chain switch.
- §3, Kittell: "make color-switches on Kempe chains connecting two randomly chosen neighbors, even when those neighbors are consecutive". This is again only Kempe-chain switches.
- The Kempe–Kittell Algorithm:
  1. "label the vertices randomly";
  2. "Get the Kempe order of the vertices, by removing a vertex of degree 5 or less, and repeating until only a single vertex is left";
  3. "Color the single vertex red";
  4. "Add vertices back in the reverse order …":
     - (i) "Follow Kempe's method to the letter, switching colors on chains defined by nonconsecutive vertices";
     - (ii) "If Kempe's method fails, use Kittell's random Kempe-chain-switches until the impasse is resolved."
- "The following conjecture was stated in [6]. **CONJECTURE. The Kempe–Kittell algorithm always halts.**" Reference [6] is Hutchinson–Wagon, AMM 105 (1998) 170–174.
  - The conjecture is stated for any planar graph, with no restriction.
  - It has no probability qualifier.
  - It has no restart, no uncolouring and no backtracking. The only move at an impasse is a Kempe switch.
- The separate QUESTION ("relabel and retry") concerns plain Kempe, not Kempe–Kittell.

### 1.2 Gethner, Kallichanda, Mentis et al., Involve 2 (2009) 249–265, §2

Read from the msp.org PDF.

- *Gadget relabel:* "the first occurrence of a vertex of degree five or less" in the given order, repeated on the remaining graph.
- *Gadget greed:* "the available color of lowest index from C".
- *Gadgets 4/51/52:* Kempe switches; Gadget 52 is the double switch. In the Kittell version the viable chain is chosen at random.
- *Gadget Kittell:* invoked "only when Gadget 52 … fails". It makes random choices among 8 listed Kempe-chain switches on N(v_i), for at most 100 attempts.
- On p. 259: "The fixed limit … is required because it is unknown if there is always a series of Kempe–Kittell chain switches that will result in successful resolution of the impasse."
- Gethner et al. state no conjecture. Their capped algorithm always halts, possibly with an error message.

### 1.3 MathWorld, "Kempe–Kittell Coloring Algorithm"

It is a paraphrase: remove vertices of degree ≤ 5, restore each with a free colour, and make random Kempe interchanges at a stall. It says "Wagon (2002) did not prove termination."

### 1.4 Hutchinson–Wagon 1998: NOT SEEN

- No public copy was found; JSTOR and MAA are paywalled.
- The Wolfram Library Archive abstract of the paper (library.wolfram.com/infocenter/Articles/53) quotes only Kempe's 1879 rule: "always numbering a district which has less than six boundaries, not including those boundaries which have a district already numbered on the other side". That is: any vertex of degree ≤ 5 in the remaining graph.
- The 1998 wording of the conjecture, and any probability qualifier in it, are therefore known only through Wagon 2002.

## 2. Re-verification (own code: `kk_check.py`)

On the claimed certificate (`../kempe_kittell/certificate.txt`):

- G is a planar triangulation (networkx), n = 81, m = 237, minimum degree 5, deg v = 5.
- Lowest-label degree-≤ 5 removal under label = position reproduces REMOVAL, and v is removed first. **However, only 22 of the 81 picks have minimum degree.** At step 2 the certificate removes vertex 49 (degree 5) while a degree-4 vertex is present. So the certificate fails a "minimum degree" (smallest-last) reading.
- Greedy re-insertion with the colour order (R, G, B, Y) never meets 4 colours. So no Kempe or Kittell step is ever invoked before v. The result equals TARGET and is proper.
- The Kempe class of the reached colouring:
  - There are **480 labelled colourings (= 20 up to names)**. The closure was computed over every two-colour component, with no normalisation.
  - X_0 is in the class.
  - **All 480 have 4 colours on N(v).**
  - In each of them the repeated colour is on non-adjacent neighbours. So Wagon's or Gethner's case is the Gadget 52 configuration, consistent with Gadget 51 always succeeding.
- Every move available at v is a single Kempe-chain switch on G − v. This covers Kempe's single switches and double switch, Gadgets 4/51/52, Wagon's Kittell switches and Gethner's 8 chains. The set is closed under these switches, so v is never freed.

**Minimum-degree reading** (`mindeg_search.py`, found after 2145 random tries, about 1 s):

- `certificate_mindeg.txt` is an order with v first in which **every pick has minimum degree in the current graph**. Under label = position it is also the lowest-label degree-≤ 5 order.
- Greedy re-insertion gives a colouring in the same 480-set, with no impasse on the way. `kk_check.py` confirms this independently (`kk_check_mindeg.out`).
- So a single labelling defeats the lowest-label rule and the min-degree rule (ties broken by label) at once.
- Under the free-colour-choice reading the min-degree point is easier still: any order works.

**Comparison with replay.py.**

- replay.py checks the same four things. It works up to colour names, while I worked on labelled colourings, and it adds an illustrative random-Kittell run.
- Its results agree with mine.
- It does not test the min-degree reading, and it does not check planarity. Planarity is covered by referee_witness81 and Lean.
- The NOTES.md summaries of the sources match what I read.
- The claim "every admissible order is realised by a labelling" is correct for the lowest-label rule.

## 3. Verdict

**Refuted:**

- Wagon's CONJECTURE (CCCG 2002), "The Kempe–Kittell algorithm always halts", in both readings:
  - **(a) every run halts.** A run exists that loops forever in step 4(ii).
  - **(b) halts with probability 1.** The certificate labelling has probability ≥ 1/81!. The coloring of G − v involves no random choice: there are no impasses before v, and the colour choice is lowest-index (or one admissible free choice). After that, every continuation loops.
- This holds whatever rule picks the Kempe/Kittell switches, and whichever degree rule is read into step 2.
- Gethner et al.'s open question (p. 259) is answered negatively for an impasse their own algorithm reaches: with the certificate labelling and C = (R, G, B, Y), their Algorithm Kempe–Kittell reaches it. Their capped algorithm halts at v with its error message, with certainty, for every switch sequence.

**Survives:**

- Any variant that, on failure, restarts with a fresh labelling, uncolours vertices or uses non-Kempe recolouring.
- "Some run halts" / "halts with positive probability".
- Wagon's QUESTION on plain Kempe ("relabel and retry").
- Whatever exact form the 1998 Monthly statement has, if it differs from Wagon's 2002 quotation. That statement has not been verified.

**Suggested wording for a paper:**

> Wagon [CCCG 2002, §3] states, attributing it to Hutchinson and Wagon [AMM 105 (1998)], the conjecture that the Kempe–Kittell algorithm — random labelling, removal of a vertex of degree at most 5, re-insertion with Kempe's chain switches and, at an impasse, random Kittell (Kempe-chain) switches until the impasse is resolved — always halts. Our 81-vertex triangulation G refutes this, both in the sense that every run halts and in the sense of halting with probability 1. There is a labelling (probability at least 1/81!) under which the algorithm colours G − v without any impasse and reaches v with a colouring whose Kempe class consists of 20 colourings (up to colour names), each using four colours on N(v); since every move the algorithm can make at v is a Kempe change in G − v, it never terminates. The same labelling satisfies both the "first vertex of degree ≤ 5" and the "minimum degree" removal rules and the lowest-index colour rule of Gethner et al. [Involve 2 (2009)], and so answers negatively their question (p. 259) whether Kempe–Kittell switches can always resolve an impasse reached by the algorithm.

(The paper runs pp. 174–185, and the conjecture is at the end of §3. Cite it by section, or check the page number in the printed proceedings.)
