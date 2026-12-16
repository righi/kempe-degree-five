# parse the VF witness (data only) and analyse it. Own code.
import sys, base64, zlib, struct
sys.path.insert(0, '.')
from collections import Counter, deque

def load(path='../vf_counterexample/witness874.b64'):
    raw = zlib.decompress(base64.b64decode(open(path).read().strip()))
    n, m = struct.unpack_from('<HH', raw, 0)
    off = 4
    E = []
    for k in range(m):
        a, b = struct.unpack_from('<HH', raw, off); off += 4; E.append((a, b))
    root = list(raw[off:off + m]); off += m
    acol = list(raw[off:off + m]); off += m
    assert off == len(raw), (off, len(raw))
    return n, E, root, acol

def canon(c):
    m = {}; r = []
    for x in c:
        if x not in m: m[x] = len(m)
        r.append(m[x])
    return tuple(r)

class Pole:
    def __init__(self, n, E):
        self.n, self.E = n, E
        V = n + 5
        self.inc = [[] for _ in range(V)]
        for i, (a, b) in enumerate(E): self.inc[a].append(i); self.inc[b].append(i)
        # stub edges: those incident to n..n+4, ordered by stub vertex
        self.stub = [self.inc[n + k][0] for k in range(5)]
        self.isstub = {e: k for k, e in enumerate(self.stub)}
    def comps(self, c, a, b):
        seen = set(); res = []
        for e0 in range(len(self.E)):
            if c[e0] in (a, b) and e0 not in seen:
                st = [e0]; comp = []; seen.add(e0)
                while st:
                    e = st.pop(); comp.append(e)
                    for x in self.E[e]:
                        for f in self.inc[x]:
                            if f not in seen and c[f] in (a, b): seen.add(f); st.append(f)
                res.append(comp)
        return res
    def word(self, c): return tuple(c[e] for e in self.stub)
    def wtype(self, c):
        w = self.word(c); cnt = Counter(w)
        maj = [x for x in cnt if cnt[x] == 3]
        if len(cnt) != 3 or not maj: return None
        s = [k for k in range(5) if w[k] != maj[0]]; a, b = s
        if (b - a) % 5 == 3: return ('D', a, b, maj[0])
        if (a - b) % 5 == 3: return ('D', b, a, maj[0])
        return ('A', a, b, maj[0])
    def check(self, c):
        for v in range(self.n):
            cols = [c[e] for e in self.inc[v]]
            assert len(self.inc[v]) == 3 and len(set(cols)) == 3, v
    def kclass(self, c0):
        c0 = canon(c0); seen = {c0: 0}; L = [c0]; sw = []
        q = deque([c0])
        while q:
            c = q.popleft(); i = seen[c]
            for a, b in ((0, 1), (0, 2), (1, 2)):
                for comp in self.comps(c, a, b):
                    d = list(c)
                    for e in comp: d[e] = a + b - d[e]
                    d = canon(d)
                    if d not in seen: seen[d] = len(L); L.append(d); q.append(d)
                    sw.append((i, seen[d], (a, b), comp))
        return L, sw

if __name__ == '__main__':
    n, E, root, acol = load()
    print('n', n, 'm', len(E))
    P = Pole(n, E); P.check(root); P.check(acol)
    print('root type', P.wtype(root), 'A col type', P.wtype(acol))
