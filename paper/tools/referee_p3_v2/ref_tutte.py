import sys
from collections import deque
path=sys.argv[1]
n=None; E=[]; C=[]
for line in open(path):
    p=line.split()
    if not p or p[0].startswith('#'): continue
    if p[0]=='V': n=int(p[1])
    elif p[0]=='E': E.append((int(p[1]),int(p[2])))
    elif p[0]=='C': C.append(p[3])
adj=[set() for _ in range(n)]
for a,b in E: adj[a].add(b); adj[b].add(a)
assert adj[0]=={1,2,3,4,5}
ring=[1,2,3,4,5]
for k in range(5): assert ring[(k+1)%5] in adj[ring[k]]
V=list(range(1,n))
def canon(col):
    m={}; out=[]
    for x in V:
        c=col[x]
        if c not in m: m[c]=len(m)
        out.append(m[c])
    return tuple(out)
def todict(t): return {x:t[x-1] for x in V}
def comps(col,pair):
    S=[x for x in V if col[x] in pair]; seen=set(); res=[]
    for s in S:
        if s in seen: continue
        comp={s}; st=[s]; seen.add(s)
        while st:
            x=st.pop()
            for y in adj[x]:
                if y!=0 and y not in seen and col[y] in pair: seen.add(y); comp.add(y); st.append(y)
        res.append(frozenset(comp))
    return res
def switch(col,comp,pair):
    a,b=pair; c=dict(col)
    for x in comp: c[x]= b if col[x]==a else a
    return c
def proper(col): return all(col[a]!=col[b] for a,b in E if a and b)
z0={x:C[0][x-1] for x in V}; assert proper(z0)
start=canon(z0); cls={start}; dq=deque([start])
pairs=[(a,b) for a in range(4) for b in range(a+1,4)]
while dq:
    t=dq.popleft(); col=todict(t)
    for pr in pairs:
        for cp in comps(col,pr):
            u=canon(switch(col,cp,pr))
            if u not in cls: cls.add(u); dq.append(u)
print("class size",len(cls))
for s in C: assert canon({x:s[x-1] for x in V}) in cls
def ringcols(col): return [col[r] for r in ring]
def apex_idx(col):
    rc=ringcols(col); assert len(set(rc))==4
    js=[k for k in range(5) if rc[(k-1)%5]==rc[(k+1)%5]]; assert len(js)==1; return js[0]
alltypeII=all(len(set(ringcols(todict(t))))==4 for t in cls); print("all type II:",alltypeII)
def F(m,o): return ring[(o*m)%5]  # o=+1: F_m=r_m ; o=-1: F_m=r_{-m}
def lam(t,o,report=False):
    col=todict(t); a=apex_idx(col)
    i=(o*a)%5  # F_i = r_a
    assert F(i,o)==ring[a]
    f1,f2,f4=F(i+1,o),F(i+2,o),F(i+4,o)
    pr=tuple(sorted((col[f1],col[f2])))
    ch=comps(col,pr)
    g=[c for c in ch if f1 in c][0]; h=[c for c in ch if f4 in c][0]
    assert f2 in g
    others=[c for c in ch if c!=g and c!=h]
    res=set()
    for mask in range(1<<len(others)):
        c2=switch(col,g,pr)
        for k,cp in enumerate(others):
            if mask>>k&1: c2=switch(c2,cp,pr)
        res.add(canon(c2))
    # theorem III
    th3=True
    for p2 in pairs:
        if col[f1] not in p2: continue
        for cp in comps(col,p2):
            if f1 in cp and f4 in cp and ring[a] not in cp: th3=False
    return dict(nch=len(ch), geqh=(g==h), res=res, g=len(g), h=len(h), th3=th3, apex=a)
order={}
t0=start
for o in (1,-1):
    seq=[t0]; t=t0; info=[]
    while True:
        L=lam(t,o); info.append(L)
        assert not L['geqh'] and len(L['res'])==1
        u=next(iter(L['res']))
        na=apex_idx(todict(u))
        # apex advance in F-index: from i to i'
        i_old=(o*L['apex'])%5; i_new=(o*na)%5
        assert (i_new-i_old)%5==3, (i_old,i_new)
        assert L['th3']
        t=u
        if t==t0: break
        seq.append(t)
    print("orient",o,"circuit length",len(seq),"covers class",set(seq)==cls,
          "nchains",sorted(set(x['nch'] for x in info)),"|g|,|h| at t0",info[0]['g'],info[0]['h'])
    order[o]=seq
print("reverse orientation = reversed circuit:", order[-1]==[order[1][0]]+order[1][:0:-1])
# also: does the paper step (?) match - print ring words in canonical names
for k in range(5):
    print(k,''.join('abcd'[c] for c in ringcols(todict(order[1][k]))))
# also Theorem III on whole class
seq=order[1]
Vv={x:[0]*20 for x in V}
for k,t in enumerate(seq):
    col=todict(t); a=apex_idx(col); ac=col[ring[a]]
    for x in V:
        if col[x]==ac: Vv[x][k]=1
def per(v):
    for p in (1,2,4,5,10,20):
        if all(v[k]==v[(k+p)%20] for k in range(20)): return p
from collections import Counter
print("periods",sorted(Counter(per(Vv[x]) for x in V).items()))
q4=[x for x in V if all(Vv[x][k]==Vv[x][(k+4)%20] for k in range(20))]
print("Q^4V=V regions:",q4,[''.join(map(str,Vv[x])) for x in q4])
print("never apex class:",[x for x in V if sum(Vv[x])==0])
print("16 nbrs", sorted(adj[16]))
