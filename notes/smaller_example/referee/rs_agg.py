"""rs_agg.py -- referee's own aggregation of the census output files (does not use sm_agg.py).
 (1) pd, 4-connected order N: one SUM line per slice; slices from planar_donly/out and smaller_example/out (c4_N.<i>.out);
     checks every slice index 0..mod-1 present exactly once; sums graphs, poles, states, donly.
 (2) sm_census part files <prefix>_<i>_of_<m>.txt / .pl: every part present; sums the census line; the plantri count of
     each part (".pl": "<k> triangulations written") must equal the census 'input graphs' / 'graphs'.
"""
import os, re, glob, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))      # smaller_example
PD = os.path.join(os.path.dirname(R), "planar_donly", "out")
def pd(N, mod):
    seen = {}; tot = dict(graphs=0, poles=0, states=0, donly=0, skipped=0)
    for d in (PD, os.path.join(R, "out")):
        for f in glob.glob(os.path.join(d, "c4_%d.*.out" % N)):
            i = int(f.rsplit(".", 2)[1]); s = [l for l in open(f) if l.startswith("SUM")]
            if not s: print("  no SUM:", f); continue
            seen.setdefault(i, []).append(f)
            for k in tot: tot[k] += int(re.search(r"\b%s=(\d+)" % k, s[-1]).group(1))
    miss = [i for i in range(mod) if i not in seen]; dup = [i for i in seen if len(seen[i]) > 1]
    print("pd c4 n=%d: slices %d (missing %s, duplicated %s) %s" % (N, len(seen), miss[:5], dup[:5], tot))
def parts(prefix, m):
    tot = [0] * 6; plc = 0; inp = 0; bad = []
    for i in range(m):
        t = os.path.join(R, "out", "%s_%d_of_%d.txt" % (prefix, i, m)); p = t[:-4] + ".pl"
        if not os.path.exists(t): bad.append(i); continue
        txt = open(t).read(); k = int(re.search(r"(\d+) triangulations written", open(p).read()).group(1)); plc += k
        mi = re.search(r"input graphs (\d+)", txt); L = [l for l in txt.splitlines() if l.startswith("graphs ")][-1]
        g = int(re.search(r"graphs (\d+)", L).group(1)); read_ = int(mi.group(1)) if mi else g; inp += read_
        if read_ != k: print("  count mismatch part", i, read_, k)
        if "BAD-ONLY" in txt: print("  BAD-ONLY line in part", i)
        nums = [int(x) for x in re.findall(r"pairs \(G, v\) with deg v = 5: (\d+), bad colourings (\d+), locked (\d+).*all switch neighbours locked (\d+), colourings in bad-only classes (\d+)", L)[0]]
        tot[0] += g
        for j, x in enumerate(nums): tot[j + 1] += x
    print("%s (%d parts, missing %s): plantri count %d, graphs read %d, counted graphs %d, pairs %d, bad %d, locked %d, surv0 %d, bad-only colourings %d"
          % (prefix, m, bad, plc, inp, *tot))
pd(20, 480)
pd(19, 48)
for pre, m in [("c4_18_P", 2), ("c4_19_P", 8), ("c4_20_P", 48), ("c4_21_P", 192), ("m5_29_N", 64)]:
    parts(pre, m)
