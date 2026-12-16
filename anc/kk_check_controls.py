"""Negative and positive controls for kk_check.py.
Usage: python -I kk_check_controls.py [witness87.txt [certificate87_mindeg.txt]]
Writes corrupted copies of the certificate to a temporary directory (deleted afterwards; nothing is shipped as a
certificate) and runs kk_check.py on each.  The corrupted copies must exit nonzero, the unchanged copy must exit 0.
Prints each exit code; the last line is "CONTROLS OK" iff every control behaves so (exit 0), else exit 1."""
import os, sys, subprocess, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
W = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "witness87.txt")
C = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "certificate87_mindeg.txt")
KK = os.path.join(HERE, "kk_check.py")
lines = open(C, encoding="ascii").read().splitlines()
ri = next(i for i, l in enumerate(lines) if l.startswith("REMOVAL "))
ti = next(i for i, l in enumerate(lines) if l.startswith("TARGET "))
R = lines[ri].split()[1:]; T = lines[ti].split()[1]

def with_(ri_line=None, ti_line=None):
    L = list(lines)
    if ri_line is not None: L[ri_line_idx] = ri_line
    if ti_line is not None: L[ti] = ti_line
    return L
ri_line_idx = ri

def order(R2): return "REMOVAL " + " ".join(R2)
sw = list(R); sw[3], sw[10] = sw[10], sw[3]            # two entries swapped
other = {"R": "G", "G": "B", "B": "Y", "Y": "R"}
CASES = [
    ("positive control (unchanged certificate)", lines, True),
    ("two entries of the removal order swapped", with_(ri_line=order(sw)), False),
    ("one TARGET colour changed", with_(ti_line="TARGET " + T[:20] + other[T[20]] + T[21:]), False),
    ("truncated removal order", with_(ri_line=order(R[:-5])), False),
]
ok = True
with tempfile.TemporaryDirectory() as d:
    for k, (name, L, want_zero) in enumerate(CASES):
        path = os.path.join(d, "cert%d.txt" % k)
        open(path, "w", encoding="ascii", newline="\n").write("\n".join(L) + "\n")
        r = subprocess.run([sys.executable, "-I", KK, W, path], capture_output=True, text=True)
        good = (r.returncode == 0) if want_zero else (r.returncode != 0)
        ok = ok and good
        err = (r.stderr.strip().splitlines() or [""])[0]
        print("%-45s exit %d  %s  %s" % (name, r.returncode, "ok" if good else "WRONG", err[:80]))
print("CONTROLS OK" if ok else "CONTROLS FAILED")
sys.exit(0 if ok else 1)
