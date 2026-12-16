"""Check each witness from its graph and one seed. Run python3 -I verify.py."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'lock81'))
from check import bits, closure, graph, moves, parts, topology, valid


def read(n):
    lines = [s.split() for s in (HERE / f'witness{n}.txt').read_text().splitlines()
             if s and not s.startswith('#')]
    assert lines[0] == ['V', str(n)] and len(lines) == 3*n-4
    edges = set()
    for tag, x, y in lines[1:-1]:
        i, j = int(x), int(y)
        assert tag == 'E' and 0 <= i < j < n and (i, j) not in edges
        edges.add((i, j))
    tag, number, name, w = lines[-1]
    assert (tag, number, name) == ('C', '0', 'X_0')
    assert len(w) == n-1 and set(w) == set('abcd')
    return edges, tuple(sum(1 << i for i, v in enumerate(w, 1) if v == c)
                        for c in 'abcd')


def string(S, n):
    return ''.join(next(c for c, m in zip('abcd', S) if m >> i & 1)
                   for i in range(1, n))


def cut_lengths(a, C):
    cuts = Counter()
    for S in C:
        # Use the named states with rim abacd in some rotation.
        w = string(S, 6)
        if not any(w[i:]+w[:i] == 'abacd' for i in range(5)):
            continue
        for comp in parts(a, S[0] | S[1]):
            if comp & 62:
                continue
            sites = tuple(bits(comp))
            size = sum((a[i] & ~comp).bit_count() for i in sites)
            cuts[sites, size] += 1
    return cuts


def run(n, count):
    edges, seed = read(n)
    a = graph(edges)
    assert set(a) == set(range(n)) and a[0] == 62
    assert all((i, i+1) in edges for i in range(1, 5)) and (1, 5) in edges
    assert not topology(edges)
    C = closure(a, seed, (1 << n)-2)
    assert all(all(m & 62 for m in S) for S in C)
    K = {tuple(sorted(S)) for S in C}
    assert (len(C), len(K)) == (24*count, count)
    repetitions = Counter(next(tuple(bits(m & 62)) for m in S
                               if (m & 62).bit_count() == 2) for S in K)
    assert len(repetitions) == 5 and set(repetitions.values()) == {count//5}
    switches = Counter(sum(1 for _ in moves(a, S)) for S in K)
    digest = sha256(''.join(s+'\n' for s in sorted(string(S,n) for S in C)).encode())
    print('Named', len(C), 'modulo names', len(K), 'component counts', dict(switches))
    print('SHA-256 of named class', digest.hexdigest())
    if n in (87, 94):
        cuts = cut_lengths(a, C)
        print('Interior trees and cut lengths', sorted(cuts.items()))
        assert sorted((size, m) for (_, size), m in cuts.items()) == [(8,2)]*4+[(14,2)]
    if n == 131:
        cuts = cut_lengths(a, C)
        print('Interior trees and cut lengths', sorted(cuts.items()))
        assert sorted((size, m) for (_, size), m in cuts.items()) == [(14,2)]*5
    root = {99:74,131:70}.get(n,73)
    for S in C:
        if string(S, 6) != 'cdaba':
            continue
        R = tuple(m & ~2 for m in S)
        for i, j, want in [(2, 3, (1 << root) | (1 << (root+2))), (0, 3, 288)]:
            # In the all-long example the second component reaches the new disks.
            keep = (1 << 77)-1 if n == 131 and i == 0 else (1 << n)-1
            m = next((g for g in parts(a, R[i] | R[j]) if g & keep == want), None)
            if m is None:
                break
            R = tuple(g ^ m if k in (i, j) else g for k, g in enumerate(R))
        else:
            valid(a, (R[0] | 2, R[1], R[2] | 1, R[3]), (1 << n)-1)
            print('Two-switch repair from', string(S,n))
            break
    else:
        raise AssertionError('Missing two-switch repair')
    return C


if __name__ == '__main__':
    if not __debug__:
        sys.exit('Enable assertions')
    for n, count in [(87,20), (94,20), (99,80), (131,20)]:
        run(n, count)
