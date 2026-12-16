Ancillary files of Paper III ("A planar triangulation in which Kempe changes cannot always free a vertex of degree five"). Run every command from this folder. Python >= 3.8 (tested 3.12.8 on Windows and 3.12.3 on Linux/WSL); pi_verify.py, pi_verify_controls.py, kk_check.py, kk_check_controls.py and check_hand_certificate.py use the standard library only (kit_errera.py needs networkx, kit_check.py needs sympy); "-I" isolates the interpreter. Checksums: SHA256SUMS.
witness81.txt              G_81: V/E lines (81 vertices, 237 edges), ten colourings X_j, Y_j of G_81 - 0 (C lines). Copy of replication/avenues/quick_dec15/r3_witness_m64.txt (System A).
witness87.txt              G_87: 87 vertices, 255 edges, one colouring of G_87 - 0. Byte copy of replication/avenues/lock87/witness87.txt (System B).
witness67.txt              G_67: 67 vertices, 195 edges, ten colourings of G_67 - 0 (C lines). Byte copy of replication/avenues/quick_dec15/r4_witness_m50.txt; verify: python -I pi_verify.py witness67.txt --conn   (5-connected, one separating pentagon, Kempe class of size 20, all bad).
witnessNN_full4col.txt     Positive control, NN = 81, 87, 67: a proper 4-colouring of the WHOLE graph G_NN (vertex 0 included; line "F s", character i = colour of vertex i), so G_NN is 4-colourable. Found by replication/avenues/lean_witness81/full4col.py (DSATUR backtracking). Check: python -I pi_verify.py witnessNN.txt --full4col witnessNN_full4col.txt
pi_verify.py               Verifier (Verification supplement, Section 3(c); paper, Appendix B.3): python -I pi_verify.py witness81.txt --conn   and   python -I pi_verify.py witness87.txt --conn   (triangulation, Euler, connected, vertex cuts of size <= 4, Kempe class of size 20, all bad). See "Verifier" below.
pi_verify_controls.py      Negative controls for pi_verify.py (corrupted copies in a temporary directory, never shipped as witnesses): python -I pi_verify_controls.py   (about 1 s; exit 0 iff all 10 controls behave as expected).
run_all.sh                 Every check for Theorem 1.1 (G_87) with one command: sh run_all.sh   (see "One command" below).
Witness81.lean             Lean 4 certificate for G_81 (core only, decide +kernel; Lean 4 v4.37.0-rc1): closure, triangulation of the sphere, 5-connectivity, one class: lean Witness81.lean   (about 41 s).
Witness87.lean             Lean 4 certificate for G_87 (closure, triangulation of the sphere, 5-connectivity, short cycles, one class): lean Witness87.lean   (about 124 s).
Witness67.lean             Lean 4 certificate for G_67 (closure, triangulation of the sphere, 5-connectivity, one class; no 5-cycle theorem): lean Witness67.lean   (about 33 s).
fam_family.py              Generator of the family H_k (81+6k vertices; H_1 is the 87-vertex graph G_87) with checks of each H_k: python -I fam_family.py witness81.txt witness87.txt 1 2 3 23 40   (k = 1 is also compared with witness87.txt).
certificate81_mindeg.txt   Kempe-Kittell certificate for G_81 (REMOVAL order, TARGET colouring R,G,B,Y). Copy of replication/avenues/referee_kk/certificate_mindeg.txt.
certificate87_mindeg.txt   Kempe-Kittell certificate for G_87. Copy of replication/avenues/kempe_kittell/certificate87_mindeg.txt.
kk_check.py                Replay of a Kempe-Kittell certificate: python -I kk_check.py witness81.txt certificate81_mindeg.txt   and   python -I kk_check.py witness87.txt certificate87_mindeg.txt   (exit 0 iff every required fact holds; see "Replay (kk_check.py)" below).
kk_check_controls.py       Negative controls for kk_check.py (corrupted certificates in a temporary directory): python -I kk_check_controls.py   (a few seconds; exit 0 iff all 4 controls behave as expected).
certificate81_hand.txt     Hand-checkable closure certificate of Appendix A (t_0..t_19 and the 50 listed switches). Copy of replication/avenues/witness81_structure/certificate.txt.
check_hand_certificate.py  Checker of that certificate, from it and the edge list only (standard library): python -I check_hand_certificate.py witness81.txt certificate81_hand.txt
kit_ops.py                 Library: Kittell's (1935) eight operations alpha..theta, the impasse readings H1-H3, the move R (paper, subsection "Kittell's impasse group"). Copy of replication/avenues/lit_paper3/kit_ops.py.
kit_check.py               Proposition "Kittell's problem" on both graphs; needs kit_ops.py and sympy (group orders): python -I kit_check.py witness81.txt witness87.txt
kit_errera.py              Control on Errera's map (Kittell pp. 409-411); needs kit_ops.py and networkx: python -I kit_errera.py
kit_lock.py                Tilley's Kempe-locking tests (paper, Remark F.4); needs kit_ops.py; minutes: python -I kit_lock.py witness81.txt witness87.txt 5
README.txt                 This file.
SHA256SUMS                 SHA-256 of every other file: sha256sum -c SHA256SUMS

Verifier (pi_verify.py)
  Options: --conn (no vertex cut of size <= 4, brute force; about 1 min for G_87, 41 s for G_81, 16 s for G_67), --i6c (local tests for internal
  6-connectivity: n >= 7, every edge in exactly two triangles, no induced 4-cycle, every induced 5-cycle has a vertex adjacent to all five; passes
  for G_87, fails for G_81 and G_67, which have the separating pentagon 6..10), --switchgraph (graph of colour-changing single Kempe changes on the
  class, up to colour names; must be connected; for all three graphs it is a 20-cycle plus 5 chords 0-10 2-12 4-14 6-16 8-18, members numbered along
  the cycle from the first listed colouring), --full4col FILE, --expect N (class size must be N), --limit N (class-size limit, default 200000).
  Input validation (exit 2, message on stderr): one V line; records V/E/C/# only; edges between distinct vertices in 0..n-1, no repeated edge (the
  adjacency is built from the undirected edge list, hence symmetric); every vertex 0..n-1 on an edge (contiguous numbering); every C line
  "C t name s" with s of length n-1 (exactly the vertices of G - v, v = 0) over the alphabet a,b,c,d only (any other character, digits included, is
  rejected); a full colouring "F s" of length n over a,b,c,d.
  Required checks (exit 1, "FAIL: ..." on stderr): E = 3V-6; closed-surface triangulation; connected; Euler characteristic 2; deg v = 5; every listed
  colouring proper; all class members proper and bad; every listed colouring in the class; and each selected option.
  Class-size limit reached: "INCONCLUSIVE" (stdout and stderr), exit 3.
  Success: exit 0 and the last line "ALL CHECKS PASSED".
  Output lines unchanged from the earlier version: "V .. E .. 3V-6 .. degrees min/max ..", "closed-surface triangulation: True F .. Euler 2",
  "vertex cuts of size <=4: 0", "deg v 5 link [1, 2, 3, 4, 5]", "given colourings ..", "Kempe class size 20 ",
  "all proper: True  all use 4 colours on link of v (none extends): True", "given colourings inside class: ..". New lines: "connected: True",
  the --i6c, --switchgraph and --full4col lines, and "ALL CHECKS PASSED".
  The earlier version exited 0 on a colour digit '4' (a fifth colour), on a removed edge and on a reached class limit.

Replay (kk_check.py)
  Usage: python -I kk_check.py WITNESS CERTIFICATE [--limit N]   (--limit: class-size limit, default 200000).
  Input validation (exit 2, message on stderr): witness records V/E/C/# only, one V line, edges between distinct vertices in 0..n-1, every C line
  "C t name s" with s of length n-1 over a,b,c,d; certificate with a REMOVAL line that is a permutation of 0..n-1 (a truncated or repeated order is
  rejected) and a TARGET line of length n-1 over R,G,B,Y.
  Required checks (exit 1, "FAIL: ..." on stderr): simple connected planar graph with E = 3V-6; deg v = 5 with N(v) the cycle 1-2-3-4-5; the
  lowest-label degree <= 5 rule reproduces the certificate's removal order, and v = 0 is removed first; greedy re-insertion has no impasse
  before v and gives a proper colouring; that colouring equals TARGET; the listed colouring X_0 lies in its Kempe class; every member of the
  class has four colours on N(v). Class-size limit reached: "INCONCLUSIVE" (stdout and stderr), exit 3.
  Success: exit 0 and the last line "ALL CHECKS PASSED", printed after the (unchanged) VERDICT line. The VERDICT line and all other earlier
  output lines are unchanged and are now printed only if no check failed. The earlier version exited 0 on a failed check of the order, TARGET,
  X_0 or the badness of the class, and always printed VERDICT.
  Controls (kk_check_controls.py): on a temporary copy of certificate87_mindeg.txt: unchanged (must exit 0); two entries of the removal order
  swapped (exit 1); one TARGET colour changed (exit 1); order truncated by five entries (exit 2). Prints each exit code and, as last line,
  "CONTROLS OK" (exit 0) iff every control behaves so, else "CONTROLS FAILED" (exit 1).

One command (Theorem 1.1, G_87)
  sh run_all.sh      (needs python3 >= 3.8, sha256sum and lean on PATH (tested with Lean 4 v4.37.0-rc1 and v4.37.0); or set PYTHON=..., LEAN=..., SHA256SUM=...)
  Runs: 0. Python version; 1. sha256sum -c SHA256SUMS; 2. python -I pi_verify.py witness87.txt --conn --i6c --switchgraph --expect 20
  --full4col witness87_full4col.txt; 3. python -I pi_verify_controls.py; 4. python -I kk_check.py witness87.txt certificate87_mindeg.txt; 5. python -I kk_check_controls.py; 6. lean Witness87.lean (must print nothing and exit 0).
  Exit 0 and last line "run_all: ALL CHECKS PASSED" iff every step passed; any failure (or SKIP_LEAN=1, or lean not found) gives exit 1.
  Measured: 159 s in all (WSL, one run: Lean step about 110-124 s; verifier step under a minute in WSL, about 1 min on Windows).

Lean theorems (each "theorem witnessNN_xxx : xxxOk = true := by decide +kernel"; axioms propext, Classical.choice)
  witnessNN_closed          the 20 members are proper colourings of G - 0, pairwise distinct up to colour names, contain the listed colourings,
                            use four colours on N(0) = {1..5}, and every single Kempe change of a member gives a member (up to names).
  witnessNN_triangulation   3n-6 distinct edges, every edge in exactly two triangles, N(0) = {1..5}.
  witnessNN_sphere          simple, connected, every vertex link a single cycle, 2n-4 triangles: G triangulates the 2-sphere.
  witnessNN_conn5           no separating 3- or 4-cycle: G is 5-connected.
  witness87_i6c             (G_87 only) every separating 5-cycle isolates exactly one vertex.
  witnessNN_oneclass        (new) an ordering t_0..t_19 of the 20 members (t_0 = the first listed colouring) and, for each k, an explicit single
                            Kempe change (colour pair a < b, vertex x; the component of x in the a/b subgraph of G - 0, grown from x and checked
                            closed) taking t_k to t_{k+1 mod 20} up to colour names. With _closed: the Kempe class of t_0 is exactly the 20.
  Not kernel-checked: that the Boolean programs express these statements (read by inspection); the correspondence of the Lean data with the
  witness files (rests on replication/avenues/lean_witness81/gen.py); for G_87 the passage from separating 5-cycles to 5-vertex cuts.
