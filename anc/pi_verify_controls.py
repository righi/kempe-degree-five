"""Negative and positive controls for pi_verify.py (standard library only).
Usage: python -I pi_verify_controls.py [witness87.txt] [witness87_full4col.txt]
Writes corrupted copies of the witness to a temporary directory (deleted afterwards; nothing is shipped as a
witness) and runs pi_verify.py on each.  Every negative control must exit nonzero with the stated code, the
positive control must exit 0 with last line "ALL CHECKS PASSED".  Exit code 0 iff every control behaves so.
"""
import os, sys, subprocess, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
W = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "witness87.txt")
F = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "witness87_full4col.txt")
PV = os.path.join(HERE, "pi_verify.py")
lines = open(W, encoding="ascii").read().splitlines()
ci = next(i for i, l in enumerate(lines) if l.startswith("C "))
edges = [tuple(map(int, l.split()[1:])) for l in lines if l.startswith("E ")]
p = lines[ci].split(); s = p[3]

def with_colours(t):
    L = list(lines); L[ci] = " ".join(p[:3] + [t]); return L

def improper():
    # recolour vertex x to the colour of a neighbour y (both in G - v), vertex i has string position i-1
    x, y = next((a, b) for a, b in edges if a and b)
    return with_colours(s[:x - 1] + s[y - 1] + s[x:])

full = open(F, encoding="ascii").read().splitlines()
fi = next(i for i, l in enumerate(full) if l.startswith("F "))
fs = full[fi].split()[1]
a0, b0 = edges[0]
full_bad = list(full); full_bad[fi] = "F " + fs[:b0] + fs[a0] + fs[b0 + 1:]

e_rm = next(i for i, l in enumerate(lines) if l.startswith("E "))
CASES = [
    # name, witness lines, extra args, extra file, expected exit code
    ("positive control (unchanged witness, full colouring)", lines, ["--expect", "20", "--switchgraph", "--i6c"], ("full.txt", full), 0),
    ("colour digit '4' outside the alphabet abcd", with_colours("4" + s[1:]), [], None, 2),
    ("colour digit '0' outside the alphabet abcd", with_colours(s[:10] + "0" + s[11:]), [], None, 2),
    ("improper colouring (one vertex recoloured)", improper(), [], None, 1),
    ("one edge removed", lines[:e_rm] + lines[e_rm + 1:], [], None, 1),
    ("one edge repeated", lines + [lines[e_rm]], [], None, 2),
    ("colouring one character short", with_colours(s[:-1]), [], None, 2),
    ("tiny class limit (--limit 5)", lines, ["--limit", "5"], None, 3),
    ("wrong expected class size (--expect 19)", lines, ["--expect", "19"], None, 1),
    ("improper full 4-colouring", lines, [], ("full.txt", full_bad), 1),
]
bad = 0
with tempfile.TemporaryDirectory() as d:
    for k, (name, L, extra, ff, want) in enumerate(CASES):
        wp = os.path.join(d, "w%d.txt" % k)
        open(wp, "w", encoding="ascii", newline="\n").write("\n".join(L) + "\n")
        if ff:
            fp = os.path.join(d, "f%d.txt" % k)
            open(fp, "w", encoding="ascii", newline="\n").write("\n".join(ff[1]) + "\n")
            extra = extra + ["--full4col", fp]
        r = subprocess.run([sys.executable, "-I", PV, wp] + extra, capture_output=True, text=True)
        last = (r.stdout.strip().splitlines() or [""])[-1]
        okc = r.returncode == want and ((last == "ALL CHECKS PASSED") == (want == 0))
        bad += not okc
        msg = (r.stderr.strip().splitlines() or [""])[0]
        print("%-55s exit %d (expected %d) %s  %s" % (name, r.returncode, want, "ok" if okc else "WRONG", msg))
print("controls: %d of %d behaved as expected" % (len(CASES) - bad, len(CASES)))
sys.exit(1 if bad else 0)
