# patch5c: direct bad-only Kempe-class test on 5-connected G (order 28..31) containing the degree-5 patch
Nothing committed or pushed. No hit anywhere.

Method: `plantri -c5m5 -a N res/mod` (5-connected, min degree 5; complete by construction, no H-collapse needed), filter G for a degree-5 vertex z with all five neighbours of degree 5
(the 11-vertex patch follows from the five neighbours having degree 5), candidates (z,v): v degree 5, dist_G(z,v) >= 3. Test = ann.c's routine verbatim (p5c.c = ann.c with a new main
that builds K = G - v directly): non-empty Kempe-closed set of colourings of G-v whose link uses 4 colours. Plantri labels past 'z' decoded as (unsigned char)c-'a' (order 31 uses up to DEL).
Scripts: run1.sh, runall.sh (8 xargs processes), agg.py (aggregates SUM lines of complete slices only), chk2.py (independent Python checker, G-direct version of annulus20/chk.py), t0.sh/t1.sh.

Validation: 5-connected counts N=12..27 match planar_donly (1,0,1,1,3,4,12,23,71,187,627,1970,6833,23384,82625,292164); HITS=0 for all N<=27.
chk2.py vs p5c (bad/surv1/closed per candidate): identical on all candidates of N=18,20,22 (14+99+968). Positive control T=3 (link needs >=3 colours, always true): HITS = candidates (99 at N=20, 968 at N=22).
Patch graphs: N=12: 1 (icosahedron), 14-16: 0, 18: 1, 20: 9, 22: 95, 24: 1115, 25: 3905, 26: 13803, 27: 48985.

| N | 5-conn graphs | with patch | candidates (z,v) | colourings (all bad) | hits | wall (8 proc) |
|--|--|--|--|--|--|--|
| 27 | 292,164 (complete) | 48,985 | 559,377 | 337,033,590 | 0 | 68 s |
| 28 | 1,045,329 (complete) | 174,912 | 2,074,202 | 1,637,913,580 | 0 | 260 s |
| 29 | 3,750,277 (complete) | 626,909 | 7,717,825 | 7,989,626,946 | 0 | 987 s |
| 30 | 13,532,724 (complete) | 2,257,846 | 28,869,226 | 39,185,453,152 | 0 | 4,890 s |
| 31 | PARTIAL: 886 of 2048 slices, 22,851,803 graphs | 3,923,835 | 53,353,507 | 95,172,403,764 | 0 | stopped at ~5 h, 11,650 s of N=31 |
In every candidate a pass-1 survivor exists (Kempe chains avoiding the link), but the closure step empties it each time.
Not covered: remaining 1162 slices of N=31 (out/n31_<res>.txt exists iff slice complete, res in 0..2047, mod 2048), N>=32.

## N = 31 stopped early (coordinator request, an explicit length-8 example at 81 vertices was found)
Stopped with 1089 of 2048 slices complete (res/mod 2048; completed out/n31_<res>.txt kept, .tmp partials deleted). Partial totals over the complete slices only: 28,357,062 5-connected graphs, 4,822,451 with the patch, 65,563,555 candidates (z,v), 116,853,846,170 colourings (all bad), HITS = 0 (no HIT line). 959 slices not run. N = 31 is therefore NOT complete; the earlier 886-slice row above is superseded by this one.
