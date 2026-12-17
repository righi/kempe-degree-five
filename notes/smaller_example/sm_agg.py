"""sm_agg.py -- aggregate census parts.  usage: python -I sm_agg.py PREFIX MOD   (e.g. out/m5_29_N 64)
Checks: every part complete (.txt present), plantri's own count (.pl) equals the census 'input graphs' (or 'graphs') count.
Prints the totals and any BAD-ONLY line."""
import sys, re, os
pre, mod = sys.argv[1], int(sys.argv[2])
T = dict(inp=0, plantri=0, graphs=0, pairs=0, bad=0, locked=0, surv=0, U=0); missing = []; hits = []
for r in range(mod):
    f = "%s_%d_of_%d.txt" % (pre, r, mod)
    if not os.path.exists(f): missing.append(r); continue
    s = open(f).read()
    hits += [l for l in s.splitlines() if l.startswith("BAD-ONLY")]
    m = re.search(r"graphs (\d+), pairs \(G, v\) with deg v = 5: (\d+), bad colourings (\d+), locked (\d+) .*?locked with all switch neighbours locked (\d+), colourings in bad-only classes (\d+)", s)
    g, p, b, l, sv, u = map(int, m.groups())
    mi = re.search(r"input graphs (\d+)", s); inp = int(mi.group(1)) if mi else g
    pl = int(re.search(r"(\d+) triangulations written", open("%s_%d_of_%d.pl" % (pre, r, mod)).read()).group(1))
    assert pl == inp, (f, pl, inp)
    T["inp"] += inp; T["plantri"] += pl; T["graphs"] += g; T["pairs"] += p; T["bad"] += b; T["locked"] += l; T["surv"] += sv; T["U"] += u
print(pre, "parts complete %d/%d" % (mod - len(missing), mod), "missing", missing[:20])
print(T)
print("BAD-ONLY lines:", len(hits)); [print(h) for h in hits[:5]]
