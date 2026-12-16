from collections import Counter
v=0; r=[1,2,3,4,5]; h=[6,7,8,9,10]; a=[11,12,13,14,15]; c=16
E=set(); add=lambda x,y:E.add((min(x,y),max(x,y)))
for i in range(5):
    j=(i+1)%5
    add(v,r[i]);add(r[i],r[j]);add(h[i],h[j]);add(a[i],a[j]);add(c,a[i])
    add(r[i],h[i]);add(r[j],h[i]);add(h[i],a[i]);add(h[j],a[i])
n=17; adj=[set() for _ in range(n)]
for x,y in E: adj[x].add(y); adj[y].add(x)
V=list(range(1,n)); ring=r
cols=[]; col={}
def rec(k):
    if k==len(V): cols.append(dict(col)); return
    x=V[k]
    for q in range(4):
        if all(col.get(y)!=q for y in adj[x] if y): col[x]=q; rec(k+1); del col[x]
rec(0)
def canon(cl):
    m={}; return tuple(m.setdefault(cl[x],len(m)) for x in V)
def td(t): return {x:t[x-1] for x in V}
allc={canon(x) for x in cols}; print("colourings up to names",len(allc))
def comps(cl,pr):
    seen=set(); res=[]
    for s in V:
        if s in seen or cl[s] not in pr: continue
        comp={s}; st=[s]; seen.add(s)
        while st:
            x=st.pop()
            for y in adj[x]:
                if y and y not in seen and cl[y] in pr: seen.add(y); comp.add(y); st.append(y)
        res.append(frozenset(comp))
    return res
def sw(cl,cp,pr):
    d=dict(cl)
    for x in cp: d[x]=pr[1] if cl[x]==pr[0] else pr[0]
    return d
def typeII(t): return len({t[x-1] for x in ring})==4
def apex(cl):
    rc=[cl[x] for x in ring]; return [k for k in range(5) if rc[k-1]==rc[(k+1)%5]][0]
bad=[t for t in allc if typeII(t)]; print("type II",len(bad))
def lams(t,o):
    cl=td(t); ai=apex(cl); i=(o*ai)%5; F=lambda m: ring[(o*m)%5]
    pr=tuple(sorted((cl[F(i+1)],cl[F(i+2)]))); ch=comps(cl,pr)
    g=[x for x in ch if F(i+1) in x][0]; hh=[x for x in ch if F(i+4) in x][0]
    if g==hh: return None
    oth=[x for x in ch if x not in (g,hh)]; out=set()
    for m in range(1<<len(oth)):
        d=sw(cl,g,pr)
        for k,x in enumerate(oth):
            if m>>k&1: d=sw(d,x,pr)
        out.add(canon(d))
    return out
for o in (1,-1):
    succ={t:lams(t,o) for t in bad}
    # follow Lambda={g}-only deterministic? collect circuits within bad via DFS of length up to 20 from each
    nbr={t:[u for u in (succ[t] or ()) if u in succ] for t in bad}
    print("orient",o,"g==h count",sum(succ[t] is None for t in bad),"outdeg in typeII",Counter(len(nbr[t]) for t in bad))
    # find all simple cycles length 20 (small graph)
    found=[]
    def dfs(path,st):
        t=path[-1]
        for u in nbr[t]:
            if u==path[0] and len(path)==20: found.append(list(path))
            elif u not in st and len(path)<20 and u>path[0]:
                path.append(u); st.add(u); dfs(path,st); path.pop(); st.discard(u)
    for s in bad: dfs([s],{s})
    print(" cycles length 20:",len(found))
    for cyc in found[:3]:
        Vc={x:[0]*20 for x in V}
        for k,t in enumerate(cyc):
            cl=td(t); ac=cl[ring[apex(cl)]]
            for x in V:
                if cl[x]==ac: Vc[x][k]=1
        q4=[x for x in V if all(Vc[x][k]==Vc[x][(k+4)%20] for k in range(20))]
        print("  Q4 regions",q4,''.join(map(str,Vc[16])))
