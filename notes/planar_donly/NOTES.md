# Exhaustive search for a D-only Share component in planar facial five-poles (cycle: planar_donly)

Result: **0 D-only components** in every pole searched. No hit. Nothing was committed or pushed.

## Tools and hashes
- plantri 5.8 (March 4, 2026), tarball `plantri58.tar.gz` from https://users.cecs.anu.edu.au/~bdm/plantri/ ; SHA256 `e78a944116fec9f2c9f5e484206276cc2b0043bae803e9815f4b2683614629b8`
- `plantri-guide.txt` SHA256 `3b838ffb37e35ee375c4251c534bbc48a5d77b6a75f7b1fafffa9324c75eb9ce`
- Installed in WSL `~/thirdparty/plantri` (source in `src/plantri58`, built with `make plantri`, gcc 13.3.0). Only built and run; nothing else from the download was used.
- Corpus 1: `plantri -c5m5 -a N res/mod` (5-connected triangulations, min degree 5; duals = cyclically 5-edge-connected planar cubic graphs). Graph counts reproduce the known sequence (1,0,1,1,3,4,12,23,71,187,627,1970,6833,23384,82625,292164 for N=12..27; the N=27 total was confirmed by `plantri -c5m5 -u 27` = 292164).
- Corpus 2: `plantri -c4 -a N` (4-connected triangulations, any min degree >= 4), every degree-5 vertex.
- Checker 1 `pd.c` (C, gcc -O2): reads the plantri ascii, builds the cubic dual by tracing face orbits of half-edges, for every degree-5 vertex v takes the facial pentagon Z (faces around v, in cyclic order), pole = dual minus Z, stub k = edge from z_k to its outside neighbour. Skips (and counts) non-induced cases; none occurred. Enumerates all Tait colourings mod renaming (first vertex fixed to colours 0,1,2) by BFS-order backtracking, classifies each state by its two singleton stubs (type A iff cyclic distance 1, D iff 2), Share components by sorting colour classes (128-bit edge masks) and union-find, reports components with no A state. Own code, not `kg.c` (kg.c enumerates perfect matchings of whole graphs; its Share-graph step was not what is needed, so the enumeration was rewritten).
- Checker 2 `chk.py` (Python 3, run with -I): independent path. Dual built from vertex triples of faces (not half-edge orbits), colourings by edge-by-edge DFS with colour-first-use canonical form, Share components by pairwise class dictionary. Run on a sample of the C output (every graph with local index = 37 mod 100 per slice, all its poles, then every 4th pole with at most 3000 states) and compares (states, components, D-only, largest, A-states).
- Drivers: `run_order.sh`, `run_big.sh`, `driver.sh`, `redo.sh`, `agg.py` (table below). Raw output in `out/`, checker-2 logs in `vout/`.

## Controls
- (a) Petersen minus a pentagon (non-planar), checker 2: 5 states, 1 component, 1 D-only component (5 states, 0 A states), as expected.
- (b) Dodecahedron facial poles (checker 1, order 12 row): 12 poles, 20 states each, 1 component each, 10 A states each, 0 D-only. Matches `avenues/fake/dodec.jsonl`.
- Both checkers agree on every compared pole (below). Not tested: checker 1 directly on a D-only pole (the Petersen control only went through checker 2); checker 1 classifies A/D identically to checker 2 on all compared poles (A-state counts are compared).

## Independent check
74,914 poles compared (27,757,425 states): 0 mismatches. Covers every order 12..27 of corpus 1 and 12..20 of corpus 2 (strided samples at large orders).

## Corpus 1: 5-connected, min degree 5 (all graphs of each order, all facial pentagons) 
Orders 12..27 are COMPLETE (order 13 has no graph). Per-order table (graphs, poles, states, Share components, D-only, largest component in states, slices, wall seconds with 12 processes; blank wall = run in the 12 slice small-order runs or interrupted/redone):

| n | graphs | poles | states | comps | D-only | largest | slices done | wall s |
|--|--|--|--|--|--|--|--|--|
| 12 | 1 | 12 | 240 | 12 | 0 | 20 | 12 | 0 |
| 14 | 1 | 12 | 480 | 12 | 0 | 40 | 12 | 0 |
| 15 | 1 | 12 | 576 | 12 | 0 | 48 | 12 | 0 |
| 16 | 3 | 38 | 2388 | 38 | 0 | 68 | 12 | 0 |
| 17 | 4 | 49 | 3498 | 49 | 0 | 100 | 12 | 0 |
| 18 | 12 | 156 | 15620 | 164 | 0 | 132 | 12 | 1 |
| 19 | 23 | 306 | 41021 | 306 | 0 | 200 | 12 | 0 |
| 20 | 71 | 969 | 174076 | 969 | 0 | 312 | 12 | 0 |
| 21 | 187 | 2629 | 603963 | 2641 | 0 | 407 | 12 | 0 |
| 22 | 627 | 9073 | 2761003 | 9126 | 0 | 547 | 12 | 3 |
| 23 | 1970 | 29396 | 11648561 | 29571 | 0 | 900 | 12 | 15 |
| 24 | 6833 | 104960 | 54383228 | 105546 | 0 | 1317 | 12 | 37 |
| 25 | 23384 | 369756 | 250620358 | 372242 | 0 | 1778 | 240 | 282 |
| 26 | 82625 | 1344030 | 1195060155 | 1353819 | 0 | 2918 | 240 | 1315 |
| 27 | 292164 | 4886539 | 5696113785 | 4922663 | 0 | 3914 | 249 | 3888 |
{'graphs': 407906, 'poles': 6747937, 'states': 7211428952, 'comps': 6797170, 'donly': 0, 'skipped': 0} largest 3914

## Corpus 2: 4-connected (min degree >= 4), every degree-5 vertex
Orders 7..19 complete; order 20 PARTIAL (444 of 480 plantri slices finished = 22,773,692 of 24,649,284 graphs = 92.4%; run stopped at the 4 h limit). Larger orders not attempted (766M graphs at 22).

| n | graphs | poles | states | comps | D-only | largest | slices done | wall s |
|--|--|--|--|--|--|--|--|--|
| 7 | 1 | 2 | 10 | 2 | 0 | 5 | 24 | 0 |
| 8 | 2 | 4 | 28 | 4 | 0 | 7 | 24 | 0 |
| 9 | 4 | 12 | 116 | 12 | 0 | 14 | 24 | 0 |
| 10 | 10 | 33 | 476 | 33 | 0 | 23 | 24 | 0 |
| 11 | 25 | 82 | 1721 | 83 | 0 | 46 | 24 | 0 |
| 12 | 87 | 322 | 9395 | 338 | 0 | 87 | 24 | 0 |
| 13 | 313 | 1199 | 50363 | 1262 | 0 | 174 | 24 | 0 |
| 14 | 1357 | 5506 | 320006 | 5898 | 0 | 343 | 48 | 0 |
| 15 | 6244 | 26654 | 2137826 | 29071 | 0 | 686 | 48 | 0 |
| 16 | 30926 | 138627 | 15314559 | 153764 | 0 | 1367 | 48 | 1 |
| 17 | 158428 | 743702 | 113102568 | 839028 | 0 | 2734 | 48 | 8 |
| 18 | 836749 | 4107108 | 860362293 | 4710609 | 0 | 5463 | 48 | 73 |
| 19 | 4504607 | 23079226 | 6661234401 | 26893747 | 0 | 10926 | 48 | 643 |
| 20 | 22773692 | 121698267 | 48371321373 | 144061765 | 0 | 21847 | 444 | 5709 |
{'graphs': 28312445, 'poles': 149800744, 'states': 56023855135, 'comps': 176695616, 'donly': 0, 'skipped': 0} largest 21847

## Incidents (honest log)
- The first launch of orders 27+ used letters-only decoding of plantri labels and failed (vertex 27 is `{`). Fixed (`c-'a'`) and rerun; orders <= 26 never used the changed code path.
- Three order-27 slices (212, 228, 236) ran very long; the original runs were killed and the three slices were redone split four ways (redo.sh), then merged under the `c5m5_27.*` names. Graph total for order 27 = 292,164 = plantri's own count.
- Corpus 2 order 19 slice 36 initially crashed (BADFACES): a vertex of degree 17 overflowed the rot[16] array. Array enlarged to 24, the slice and the whole of order 20 were run with the fixed binary. Orders <= 18 have max degree 16 and were not affected; all other order-19 slices had completed with SUM lines.
- Process cap: at all times the heavy runs used <= 12 compute processes, except for a few brief (seconds) overshoots from my own test commands, and a period where two duplicate reruns of the same slices overlapped while old runs were still going (about 9 processes in total, then I killed the duplicates).
- Wall time used: about 4 h (17:11 to 21:10 local).

## What this does and does not show
Within the scope (all facial pentagons of the listed corpora) no Share component consists only of type-D states. This is computed evidence, not a proof; it adds to the 4,180 poles of fake/NOTES.md cycle 1 and the 46,967 core classes of CONJ-AFULL. The corpus is cyclically-5-edge-connected duals up to 54 vertices in the cubic graph (order 27 triangulation), plus 4-connected up to 20 (partial). The Petersen control shows the checker 2 would report an all-D component; no planar pole came close to producing one.

## Positive control (C path)
`pd_ctrl.c` is `pd.c` plus a second reader (`pd_ctrl ctrl`, stdin lines `n u v u v ... z0..z4` = cubic graph edge list plus a facial pentagon in cyclic order, required to be an induced 5-cycle). It only fills `dadj`, `nf`, and the pentagon/stub arrays, then calls the unchanged `process()` (pole building, enumeration, Share components, A/D typing, D-only flag). Generators and scripts in `ctrl/` (`gen.py`, `tri2ctrl.py`, `run.sh`); run in WSL gcc -O2, 1 process.
- Petersen minus each of its 12 induced pentagons: 5 states, 1 component, 1 D-only, 0 A states, flagged (HIT) every time.
- Blanusa snark (dot product of two Petersen graphs, 18 vertices), all 10 induced pentagons: 10 states, 1 component, 1 D-only, 0 A. Flower snark J5 (20 vertices), its 1 induced pentagon (the a-cycle): 10 states, 2 components, 2 D-only. Petersen with one vertex blown up to a triangle (12 vertices), 6 pentagons: 5 states, 1 comp, 1 D-only. All 29 poles flagged; results identical to checker 2 (`chk.py analyse`) on the same poles.
- Dodecahedron via the new reader: 20 states, 1 component, 10 A states, 0 D-only (matches the plantri path).
- New reader vs plantri reader (graph converted by `tri2ctrl.py`, per-pole states/comps/D-only/largest/A compared): 0 differences on all poles of c5m5 orders 12, 16, 18, 20 (12+38+156+969 poles) and c4 orders 10, 12 (33+322 poles).
So the C code path does report D-only components when they exist; the 0 on planar poles is not a blind spot of the counting logic (the plantri-side face-tracing code is separately cross-checked by the identical results above).
