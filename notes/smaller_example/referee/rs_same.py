"""rs_same.py A B : are the edge sets of two V/E witness files identical (same labels)?"""
import sys
def ed(f): return {tuple(sorted(map(int, l.split()[1:3]))) for l in open(f) if l.startswith('E ')}
a, b = ed(sys.argv[1]), ed(sys.argv[2]); print(len(a), len(b), "identical" if a == b else "DIFFERENT")
