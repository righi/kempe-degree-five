"""Independent sphere, connectivity and class checks using just the raw witness."""
from collections import Counter, deque
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import sys


def load(path):
    data = Path(path).read_bytes()
    assert sha256(data).hexdigest() == 'a12a69cb844e2a8632776c8d71a822b1e946245f5a68f03bd36d2dd56cffa3a7'
    edges, given = set(), {}
    for line in data.decode().splitlines():
        if not line or line.startswith('#'):
            continue
        tag, *xs = line.split()
        if tag == 'V':
            assert xs == ['81']
        elif tag == 'E':
            i, j = sorted(map(int, xs))
            assert 0 <= i < j <= 80 and (i, j) not in edges
            edges.add((i, j))
        else:
            assert tag == 'C'
            i, label, word = xs
            assert len(word) == 80 and set(word) == set('abcd') and label not in given
            given[label] = tuple(sum(1 << j for j, x in enumerate(word, 1) if x == c)
                                 for c in 'abcd')
    assert len(edges) == 237 and len(given) == 10
    return edges, given


def graph(edges):
    a = {}
    for u, v in edges:
        a[u] = a.get(u, 0) | (1 << v)
        a[v] = a.get(v, 0) | (1 << u)
    return a


def bits(mask):
    while mask:
        t = mask & -mask
        yield t.bit_length()-1
        mask ^= t


def parts(a, mask):
    while mask:
        wave = mask & -mask
        comp = 0
        while wave:
            comp |= wave
            mask ^= wave
            nxt = 0
            for u in bits(wave):
                nxt |= a[u]
            wave = nxt & mask
        yield comp


def paths(a, vertices):
    # One unit of capacity per split vertex and oriented edge.
    net = [0] * (2 * (max(a)+1))
    for u in a:
        net[2*u] = 1 << (2*u+1)
        net[2*u+1] = sum(1 << (2*v) for v in bits(a[u]))
    done = 0
    for u in a:
        for v in bits((vertices & ~a[u]) & ~((1 << (u+1))-1)):
            src, dst = 2*u+1, 2*v
            res = net.copy()
            for _ in range(5):
                seen = 1 << src
                prev = {}
                queue = deque([src])
                while queue and dst not in prev:
                    p = queue.popleft()
                    fresh = res[p] & ~seen
                    seen |= fresh
                    for q in bits(fresh):
                        prev[q] = p
                        queue.append(q)
                assert dst in prev, (u, v)
                q = dst
                while q != src:
                    p = prev[q]
                    res[p] ^= 1 << q
                    res[q] |= 1 << p
                    q = p
            done += 1
    return done


def topology(edges):
    a = graph(edges)
    V = sum(1 << i for i in a)
    assert list(parts(a, V)) == [V]
    # Use every triangle as a face. Each edge has two faces.
    assert all((a[i] & a[j]).bit_count() == 2 for i, j in edges)
    assert all(list(parts(a, nbrs)) == [nbrs] for nbrs in a.values())
    assert len(a)-len(edges)+2*len(edges)//3 == 2
    assert min(map(int.bit_count, a.values())) == 5
    ntests = paths(a, V)
    sizes, cuts = Counter(), []
    for i in a:
        above = V & ~((1 << (i+1))-1)
        for j, m in combinations(bits(a[i] & above), 2):
            inner = above & ~(1 << j) & ~(1 << m)
            for k in bits(a[j] & inner):
                for l in bits(a[k] & a[m] & inner):
                    ring = i, j, k, l, m
                    rest = V ^ sum(1 << u for u in ring)
                    side = sorted(t.bit_count() for t in parts(a, rest))
                    sizes[tuple(side)] += 1
                    if len(side) > 1 and side[-2] > 1:
                        cuts.append(ring)
    print(len(a), 'vertices,', len(edges), 'edges,', ntests, 'flows, 5-cycle deletion sizes', dict(sizes), 'exceptions', cuts)
    return cuts


def valid(a, S, vertices):
    assert len(S) == 4
    seen = 0
    for group in S:
        assert not seen & group
        assert all(not a[i] & group for i in bits(group))
        seen |= group
    assert seen == vertices


def moves(a, S):
    for i, j in combinations(range(4), 2):
        for component in parts(a, S[i] | S[j]):
            t = list(S)
            t[i] ^= component
            t[j] ^= component
            yield (i, j, component), tuple(t)


def closure(a, initial, vertices):
    # Keep all color names during the search. Quotient only at the end.
    states = {initial}
    queue = deque([initial])
    while queue:
        S = queue.popleft()
        valid(a, S, vertices)
        for _, T in moves(a, S):
            if T not in states:
                states.add(T)
                queue.append(T)
    return states


def main(path):
    edges, given = load(path)
    a = graph(edges)
    assert set(a) == set(range(81)) and a[0] == 62
    assert topology(edges) == [(6, 7, 8, 9, 10)]
    cap = {(i, j) for i, j in edges if not ({i,j} & set(range(11,17)))}
    cap |= {(i, 16) for i in range(6, 11)}
    assert topology(cap) == []
    states = closure(a, given['X_0'], (1 << 81)-2)
    assert set(given.values()) <= states
    assert len({tuple(sorted(s)) for s in given.values()}) == 10
    assert all(all(m & a[0] for m in s) for s in states)
    classes = {tuple(sorted(s)) for s in states}
    assert (len(states), len(classes)) == (480, 20)
    print('Named states',len(states),'up to names',len(classes),'all use four rim colors')
    pairs, degrees = Counter(), Counter()
    for S in classes:
        rep, = [m & a[0] for m in S if (m & a[0]).bit_count()==2]
        pairs[tuple(bits(rep))] += 1
        degrees[len({tuple(sorted(T)) for _, T in moves(a, S)} - {S})] += 1
    print('Repeated positions', dict(pairs), 'neighbors in class', dict(degrees))


if __name__ == '__main__':
    if not __debug__:
        sys.exit('Enable assertions')
    main(sys.argv[1])
