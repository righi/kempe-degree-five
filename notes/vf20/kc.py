# closed cubic graph tools: colourings mod S3, Kempe classes, h, marks. Own code.
import networkx as nx, sys
def ge(G,u,v):
    """G - uv with u,v suppressed; returns (n, edges list, mark indices) or None if multigraph."""
    M=nx.MultiGraph(G); M.remove_edge(u,v); marks=[]
    for x in (u,v):
        a,b=list(M.neighbors(x)); M.remove_node(x); M.add_edge(a,b); marks.append((a,b))
    if any(a==b for a,b in M.edges()) or any(M.number_of_edges(a,b)>1 for a,b in M.edges()): return None
    nodes=sorted(M.nodes()); idx={x:i for i,x in enumerate(nodes)}
    E=[tuple(sorted((idx[a],idx[b]))) for a,b in M.edges()]
    E=sorted(set(E))
    mk=[E.index(tuple(sorted((idx[a],idx[b])))) for a,b in marks]
    return len(nodes),E,mk
def colourings(n,E):
    inc=[[] for _ in range(n)]
    for i,(a,b) in enumerate(E): inc[a].append(i); inc[b].append(i)
    # order edges by BFS
    order=[];seen=set()
    from collections import deque
    dq=deque([0]);vs={0}
    while dq:
        x=dq.popleft()
        for e in inc[x]:
            if e not in seen: seen.add(e);order.append(e)
            a,b=E[e];y=b if a==x else a
            if y not in vs: vs.add(y);dq.append(y)
    c=[-1]*len(E); out=[]
    for k,e in enumerate(inc[0]): c[e]=k
    rest=[e for e in order if c[e]<0]
    def rec(i):
        if i==len(rest): out.append(tuple(c)); return
        e=rest[i]; a,b=E[e]
        used={c[f] for f in inc[a]+inc[b] if c[f]>=0}
        for col in range(3):
            if col not in used:
                c[e]=col; rec(i+1); c[e]=-1
    rec(0); return out,inc
def canon(c):
    m={};r=[]
    for x in c:
        if x not in m: m[x]=len(m)
        r.append(m[x])
    return tuple(r)
def comps(n,E,inc,c,a,b):
    """components (as edge sets) of colours a,b"""
    seen=set();res=[]
    for e0 in range(len(E)):
        if c[e0] in (a,b) and e0 not in seen:
            st=[e0];comp=[];seen.add(e0)
            while st:
                e=st.pop();comp.append(e)
                for x in E[e]:
                    for f in inc[x]:
                        if f not in seen and c[f] in (a,b): seen.add(f);st.append(f)
            res.append(comp)
    return res
PAIRS=((0,1),(0,2),(1,2))
def hval(n,E,inc,c):
    return sum(len(comps(n,E,inc,c,a,b)) for a,b in PAIRS)%2
def analyse(n,E,mk=None):
    cols,inc=colourings(n,E)
    S=sorted(set(canon(c) for c in cols)); ix={c:i for i,c in enumerate(S)}
    par=list(range(len(S)))
    def f(x):
        while par[x]!=x: par[x]=par[par[x]];x=par[x]
        return x
    H=[];viol=0;sw=[]
    for i,c in enumerate(S):
        H.append(hval(n,E,inc,c))
    for i,c in enumerate(S):
        for a,b in PAIRS:
            for comp in comps(n,E,inc,c,a,b):
                d=list(c)
                for e in comp: d[e]=a+b-d[e]
                j=ix[canon(d)]; sw.append((i,j,tuple(comp),(a,b)))
                par[f(i)]=f(j)
    cls={}
    for i in range(len(S)): cls.setdefault(f(i),[]).append(i)
    return S,H,list(cls.values()),sw,inc
