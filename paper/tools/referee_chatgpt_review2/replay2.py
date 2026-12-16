"""Independent replay (pass 18 editor) of the successful orders of Prop. kksuccess on G81 and G87.
usage: python -I replay2.py ANC_DIR"""
import sys

ANC = sys.argv[1]


def load(p):
    n = 0; adj = {}
    for ln in open(p):
        t = ln.split()
        if not t: continue
        if t[0] == 'V': n = int(t[1]); adj = {i: set() for i in range(n)}
        if t[0] == 'E':
            a, b = int(t[1]), int(t[2]); adj[a].add(b); adj[b].add(a)
    return adj


def order(p):
    for ln in open(p):
        t = ln.split()
        if t and t[0] == 'REMOVAL': return [int(x) for x in t[1:]]


def run(adj, ordr, override=None):
    lab = {x: i for i, x in enumerate(ordr)}
    rem = set(adj); ok_low = ok_min = True
    for x in ordr:
        deg = {y: len(adj[y] & rem) for y in rem}
        m = min(deg.values())
        low = min((y for y in rem if deg[y] <= 5), key=lab.get)
        mn = min((y for y in rem if deg[y] == m), key=lab.get)
        ok_low &= (low == x); ok_min &= (mn == x)
        rem.discard(x)
    col = {}
    for x in reversed(ordr):
        used = {col[y] for y in adj[x] if y in col}
        free = [c for c in 'RGBY' if c not in used]
        if not free: return ok_low, ok_min, x, None
        col[x] = (override or {}).get(x, free[0])
        assert col[x] in free
    proper = all(col[a] != col[b] for a in adj for b in adj[a])
    return ok_low, ok_min, None, proper


a81 = load(ANC + '/witness81.txt'); o81 = order(ANC + '/certificate81_mindeg.txt')
assert o81[-2:] == [11, 15]
print('G81 printed  :', run(a81, o81))
print('G81 swapped  :', run(a81, o81[:-2] + [15, 11]))
a87 = load(ANC + '/witness87.txt'); o87 = order(ANC + '/certificate87_mindeg.txt')
assert o87[44:53] == [38, 37, 40, 42, 41, 39, 35, 34, 36] and o87.index(9) == 56 and o87[57] == 85
print('G87 printed  :', run(a87, o87))
print('G87 window   :', run(a87, o87[:44] + [41, 42, 39, 36, 34, 40, 35, 38, 37] + o87[53:]))
print('G87 36 blue  :', run(a87, o87, {36: 'B'}))
