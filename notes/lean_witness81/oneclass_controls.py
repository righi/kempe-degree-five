"""Scratch copies for the `_oneclass` theorem: #print axioms copy and kernel negative controls.
Usage: python -I oneclass_controls.py lean/WitnessNN.lean anc_p3/witnessNN_full4col.txt OUTDIR
Writes into OUTDIR (use a temporary directory, never lean/):
  AX_WitnessNN.lean   the module unchanged plus `#print axioms` for every theorem (must compile; axioms printed)
  P0_WitnessNN.lean   positive control: only `_oneclass` kept (other theorems replaced by a dummy def); must compile
  N1_..  tour with entries 5 and 6 swapped (still a permutation, but the steps no longer match): must be REJECTED
  N2_..  steps[7] uses a different colour pair (same vertex): must be REJECTED
  N3_..  member S[tour[3]] (and its key) replaced by a recoloured non-member, the full 4-colouring of G
         restricted to G - v (keys stay distinct, so dataOk still holds): must be REJECTED
  N4_..  the last step deleted (19 steps): must be REJECTED
In N1-N4 only `_oneclass` is kept, so a rejection is a rejection of that theorem.
"""
import os, re, sys

src, full, out = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(out, exist_ok=True)
T = open(src, encoding='utf-8').read()
mod = re.search(r'^namespace (\w+)', T, re.M).group(1)
thms = re.findall(r'^theorem (\w+) :', T, re.M)
n = int(re.search(r'^def n : Nat := (\d+)', T, re.M).group(1))

def put(name, text):
    open(os.path.join(out, '%s_%s.lean' % (name, mod)), 'w', encoding='utf-8', newline='\n').write(text)

put('AX', T + '\n' + ''.join('#print axioms %s.%s\n' % (mod, t) for t in thms))
k = [0]
def strip(text):
    def rep(m):
        if m.group(1).endswith('_oneclass'): return m.group(0)
        k[0] += 1; return 'def dummyThm%d : Nat := 0' % k[0]
    return re.sub(r'^theorem (\w+) : .*:= by decide \+kernel$', rep, text, flags=re.M)
P = strip(T)
put('P0', P)

tour = list(map(int, re.search(r'^def tour : List Nat := \[(.*)\]$', P, re.M).group(1).split(', ')))
t2 = list(tour); t2[5], t2[6] = t2[6], t2[5]
put('N1', P.replace('def tour : List Nat := [%s]' % ', '.join(map(str, tour)), 'def tour : List Nat := [%s]' % ', '.join(map(str, t2))))

m = re.search(r'^def steps : List \(Nat × Nat × Nat\) := \[(.*)\]$', P, re.M)
st = [tuple(map(int, x)) for x in re.findall(r'\((\d+), (\d+), (\d+)\)', m.group(1))]
a, b, x = st[7]
b2 = next(c for c in range(4) if c not in (a, b) and c > a) if a < 3 else b
st2 = list(st); st2[7] = (min(a, b2), max(a, b2), x)
fmt = lambda L: 'def steps : List (Nat × Nat × Nat) := [' + ', '.join('(%d, %d, %d)' % t for t in L) + ']'
assert st2[7] != st[7]
put('N2', P.replace(m.group(0), fmt(st2)))
put('N4', P.replace(m.group(0), fmt(st[:-1])))

# N3: replace S[j] and Skeys[j], j = tour[3], by a proper colouring of G - v outside the class
fs = next(l.split()[1] for l in open(full) if l.startswith('F '))
c = [0] + ['abcd'.index(ch) for ch in fs[1:]]
mp = {}; cc = [0]
for i in range(1, n):
    if c[i] not in mp: mp[c[i]] = len(mp)
    cc.append(mp[c[i]])
key = sorted(sum(1 << i for i in range(1, n) if cc[i] == kk) for kk in range(4))
lines = P.split('\n')
j = tour[3]
def member_line(defname):
    i0 = next(i for i, l in enumerate(lines) if l.startswith('def %s : List (List Nat) := [' % defname))
    return i0 + 1 + j
iS, iK = member_line('S'), member_line('Skeys')
lst = lambda v: '[' + ','.join(map(str, v)) + ']'
for i, v in ((iS, cc), (iK, key)):
    end = ']' if lines[i].rstrip().endswith(']]') else ''
    lines[i] = '  ' + lst(v) + (',' if lines[i].rstrip().endswith(',') else end)
assert len({c[x] for x in range(1, 6)}) < 4, 'the full colouring is bad on N(v)?'
put('N3', '\n'.join(lines))
print('wrote AX, P0, N1-N4 for', mod, 'in', out, '| theorems:', ', '.join(thms))
