# witness81_counts (15 Dec 2026, Claude subagent, unrefereed)

Frontier DP (dp.c, 128-bit counts, frontier width 10, runs in seconds) over G - v - link for the 81-vertex witness
(quick_dec15/r3_witness_m64.txt). The five link vertices are precoloured; each canonical (first-occurrence) proper
link colouring of the 5-cycle (10 of them) is one DP run. Colourings counted up to colour permutation (free action,
since the link fixes >= 3 colours). Files: order.py (greedy ordering), dp.c, drive.py (`test`, `run <graph>`), run.out.

Validation (`python -I drive.py test`): icosahedron (A,D)=(10,10), and three random triangulations (n = 10-12):
DP = brute force in A and D (3 graphs with clean link), including a case with D = 0.

Result: total 4,094,849,300; A = 2,074,695,020; D = 2,020,154,280; D/A = 0.9737; D <= 3A holds (large slack).
By link pattern (canonical string: count): A: 01012 423768058, 01021 275002050, 01201 251708042, 01202 589144074, 01212 535072796.
D (repeated pair at positions): {0,2} 01023 447128026, {0,3} 01203 423834018, {1,3} 01213 369762740, {1,4} 01231 220996732, {2,4} 01232 558432764.
The 20 bad-only colourings are about 1e-8 of all D colourings.

Task 2: mu / (d) / (e') / (e) are NOT computable from this DP. mu is an LP over Tait states (M,N,P): needs per-state
singleton-matching incidence, the compatibility-edge sets E_P with W_P = 2^c (c = number of even closed bicoloured
cycles of the state), and the balance matrix B on singleton matchings. That needs cycle connectivity per state
(not just boundary colours) and the LP. Not computed; status of (d) at this pole undecided here. Pole-level DL9 holds.
