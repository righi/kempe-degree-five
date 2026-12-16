# PI check of ChatGPT's 87-vertex witness (15 Dec 2026)

File checked (parsed as data only; none of ChatGPT's scripts run): `replication/avenues/lock87/witness87.txt` at commit e0ca5e2e.

Commands (own code): `python -I i6c_check.py witness87.txt` and `python -I ../quick_dec15/pi_verify.py witness87.txt --conn`.

Results:
- 87 vertices, 255 = 3V − 6 edges, every edge in exactly two triangles, every link one cycle, Euler characteristic 2, min degree 5, max 10.
- No vertex cut of size ≤ 4 (all subsets checked): 5-connected.
- 170 triangles, 255 four-cycles: none separating. 554 five-cycles (as vertex sets): 44 separating, each isolating exactly one vertex. So G is internally 6-connected. (Minimal separators of a triangulation induce cycles, so checking cycles suffices.)
- Kempe closure of the seed colouring of G − 0: exactly 20 colourings up to colour names, all proper, all with four colours on N(0) = {1,...,5}.
- Control: the same script on the 81-vertex witness finds exactly one non-trivial separating 5-cycle, {6,7,8,9,10} (sides 6 and 70), as known.

Conclusion: Tilley's D-resolvability hypothesis for internally 6-connected planar triangulations (JGAA 2017, p. 659) is false. This does not contradict the four-colour theorem (G is 4-colourable; other classes at 0 extend). Found by ChatGPT (disk replacement in the 81-vertex witness).
