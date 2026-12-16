"""Referee reconstruction (tasks E-H) of the review's repeating Kempe-Kittell certificate on the family G_k,
with OUR family generator (anc_p3/fam_family.py, base G81 numbering) and OUR conventions (kk_check.py:
labels = positions, lowest-label vertex of degree <= 5; also minimum degree, ties by label; last vertex R;
first available colour in R,G,B,Y = 0,1,2,3).
usage: python -I family_cert.py ANC_DIR KMAX KCLOSE"""
import sys, itertools
anc = sys.argv[1]; KMAX = int(sys.argv[2]); KCLOSE = int(sys.argv[3])
sys.path.insert(0, anc)
import fam_family as F   # our generator (read-only use)

base_adj, base_col = F.load(anc + '/witness81.txt')
bseen, bV, _, _, bnorm = F.kempe_closure(base_adj, base_col)
assert len(bseen) == 20

# base certificate (87 numbering) -> names of fam_family (81 numbering, cells as tuples)
cert = {}
for ln in open(anc + '/certificate87_mindeg.txt'):
    p = ln.split()
    if p and p[0] in ('REMOVAL', 'TARGET'): cert[p[0]] = p[1:]
R87 = [int(x) for x in cert['REMOVAL']]
def to81(x, k):
    if x < 17: return x
    if x <= 79: return x + 1
    nm = 'ABCDTLR'[x - 80]
    return ('L', k) if nm == 'L' else (nm, 1)

def order_for(k):
    base = [to81(x, k) for x in R87]
    i = base.index(('L', k))
    assert base[i-1] == 9 and base[i+1:i+7] == [('A', 1), ('B', 1), ('T', 1), ('C', 1), ('D', 1), 14], base[i-1:i+7]
    blocks = []
    for j in range(k, 1, -1):
        blocks += [(nm, j) for nm in 'ABTCDR']
    return base[:i+1] + blocks + base[i+1:]

def run(adj, order, rule):
    label = {x: i for i, x in enumerate(order)}
    alive = set(adj); deg = {x: len(adj[x]) for x in adj}; out = []; maxdeg = 0
    log = []; blk = []
    while alive:
        if rule == 'first':
            x = min((y for y in alive if deg[y] <= 5), key=label.get)
        else:
            m = min(deg[y] for y in alive)
            x = min((y for y in alive if deg[y] == m), key=label.get)
        log.append((x, deg[x], min(deg[y] for y in alive)))
        if isinstance(x, tuple) and x[0] in 'ABTCDR' and x[1] >= 2: blk.append((deg[x], deg[14] if 14 in alive else None, min(deg[y] for y in alive)))
        out.append(x); alive.discard(x)
        for w in adj[x]:
            if w in alive: deg[w] -= 1
    run.blk = blk
    return out, log

ok_all = True
for k in range(1, KMAX + 1):
    adj, liftcol = F.build(base_adj, base_col, k)
    order = order_for(k)
    assert sorted(order, key=repr) == sorted(adj, key=repr) and len(order) == len(adj) == 81 + 6*k
    o1, log = run(adj, order, 'first')
    blk1 = run.blk
    o2, _ = run(adj, order, 'mindeg')
    mind = all(d == m and d <= 5 for _, d, m in log)
    # greedy
    col = {}; imp = None
    for x in reversed(order):
        if x == 0: break
        used = {col[w] for w in adj[x] if w in col}
        if len(used) == 4: imp = x; break
        col[x] = min({0, 1, 2, 3} - used)
    ring = adj[0]
    four = imp is None and len({col[r] for r in ring}) == 4
    proper = all(col[a] != col[b] for a in col for b in adj[a] if b in col)
    # identification: un-lift (fixed vertices, y=17 gets colour of L_k), must be in S_81, and its k-fold lift
    # (our generator's lift) must equal the greedy colouring exactly (labelled)
    un = {x: col[x] for x in col if isinstance(x, int)}; un[17] = col[('L', k)]
    in81 = bnorm(un) in bseen
    _, lc = F.build(base_adj, un, k)
    lift_eq = lc == col
    # review's claimed colours: u=w=R(0), p=B(2), q=Y(3), L=G(1); cells A,B,C,D,T,R = B,Y,B,Y,G,G
    claim = (col[15], col[31], col[10], col[9], col[('L', k)]) == (0, 0, 2, 3, 1) and all(
        tuple(col[(nm, i)] for nm in 'ABCDTR') == (2, 3, 2, 3, 1, 1) for i in range(1, k + 1))
    # block table: remaining neighbours at removal of each block vertex
    pos = {x: i for i, x in enumerate(order)}
    tab_ok = True
    for i in range(2, k + 1):
        A, B, C, D, T, R = [(nm, i) for nm in 'ABCDTR']; Am, Bm = ('A', i-1), ('B', i-1)
        want = {A: {15, B, T}, B: {31, C, T}, T: {15, C, D}, C: {31, D, R}, D: {15, Am, R}, R: {31, Am, Bm}}
        for x, s in want.items():
            if {w for w in adj[x] if pos[w] > pos[x]} != s: tab_ok = False
    # degree of 14 during the blocks, min degree during the blocks
    o1b = blk1
    d14 = sorted(set(o1b))
    extra = ''
    if k <= KCLOSE:
        seen, V, bad, allprop, norm = F.kempe_closure(adj, col)
        extra = ' | closure of greedy target: %d up to names, all bad %s, = lifts %s' % (
            len(seen), bad, seen == {norm(F.build(base_adj, dict(zip(bV, t)), k)[1]) for t in bseen})
        okc = len(seen) == 20 and bad
    else:
        okc = True
    good = o1 == order and o2 == order and mind and imp is None and four and proper and in81 and lift_eq and claim and tab_ok and okc
    ok_all &= good
    if k <= 8 or k % 10 == 0 or not good:
        print('k=%d N=%d: first-label rule=order %s, min-deg rule=order %s, every pick min degree & <=5 %s, '
              'max removed deg %d, no impasse before v %s, v sees 4 colours %s, un-lift in S81 %s, '
              'greedy = %d-fold lift %s, review colours %s, block table %s, (deg removed, deg 14, min deg) during blocks %s%s'
              % (k, len(adj), o1 == order, o2 == order, mind, max(d for _, d, _ in log), imp is None, four, in81,
                 k, lift_eq, claim, tab_ok, d14, extra))
print('ALL k=1..%d PASS: %s' % (KMAX, ok_all))
# k=1: compare with the printed target of certificate87 (87 numbering)
adj, _ = F.build(base_adj, base_col, 1)
order = order_for(1)
col = {}
for x in reversed(order):
    if x == 0: break
    col[x] = min({0, 1, 2, 3} - {col[w] for w in adj[x] if w in col})
inv = {}
for x87 in range(1, 87): inv[x87] = to81(x87, 1)
s = ''.join('RGBY'[col[inv[x]]] for x in range(1, 87))
print('k=1 greedy target equals TARGET of certificate87_mindeg.txt:', s == cert['TARGET'][0])
