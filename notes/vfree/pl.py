# pentagon pole tools (own code). F = G - Z with 5 stubs; states mod S3; switches with type, tail, violation.
import networkx as nx, sys
sys.path.insert(0,'.')
from kc import canon, ge, analyse
def pentagons(G):
    res=set()
    for c in nx.simple_cycles(G,length_bound=5):
        if len(c)==5:
            # normalise cyclic order: start at min, direction with smaller second
            k=c.index(min(c)); c=c[k:]+c[:k]
            if c[1]>c[4]: c=[c[0]]+c[1:][::-1]
            res.add(tuple(c))
    return sorted(res)
def build_pole(G,Z):
    Zs=set(Z); others=[x for x in G.nodes() if x not in Zs]
    idx={x:i for i,x in enumerate(others)}; n=len(others)
    E=[]
    for k,z in enumerate(Z):   # stubs first: stub k = edge (t_k, w_k), t_k = n+k
        w=[y for y in G[z] if y not in Zs]; assert len(w)==1
        E.append((idx[w[0]],n+k))
    for a,b in G.edges():
        if a not in Zs and b not in Zs: E.append(tuple(sorted((idx[a],idx[b]))))
    N=n+5; inc=[[] for _ in range(N)]
    for i,(a,b) in enumerate(E): inc[a].append(i); inc[b].append(i)
    return N,E,inc
def pole_colourings(N,E,inc):
    order=list(range(len(E))); c=[-1]*len(E); out=set()
    # BFS order from stub 0's inner end
    from collections import deque
    seen=set(); order=[]; dq=deque([E[0][0]]); vs={E[0][0]}
    while dq:
        x=dq.popleft()
        for e in inc[x]:
            if e not in seen: seen.add(e); order.append(e)
            a,b=E[e]; y=b if a==x else a
            if y not in vs: vs.add(y); dq.append(y)
    first=E[0][0]
    for k,e in enumerate(inc[first]): c[e]=k
    rest=[e for e in order if c[e]<0]
    def rec(i):
        if i==len(rest): out.add(canon(c)); return
        e=rest[i]; a,b=E[e]
        used={c[f] for f in inc[a]+inc[b] if c[f]>=0}
        for col in range(3):
            if col not in used: c[e]=col; rec(i+1); c[e]=-1
    rec(0); return sorted(out)
def comps(E,inc,c,a,b):
    seen=set(); res=[]
    for e0 in range(len(E)):
        if c[e0] in (a,b) and e0 not in seen:
            st=[e0]; comp=[]; seen.add(e0)
            while st:
                e=st.pop(); comp.append(e)
                for x in E[e]:
                    for f in inc[x]:
                        if f not in seen and c[f] in (a,b): seen.add(f); st.append(f)
            res.append(comp)
    return res
PAIRS=((0,1),(0,2),(1,2))
def word_type(w):
    from collections import Counter
    cnt=Counter(w)
    if len(cnt)!=3: return None
    maj=[x for x in cnt if cnt[x]==3]
    if not maj: return None
    s=[k for k in range(5) if w[k]!=maj[0]]
    a,b=s
    if (b-a)%5==3: return ('D',a,b,maj[0])   # tail a, head a+3
    if (a-b)%5==3: return ('D',b,a,maj[0])
    return ('A',a,b,maj[0])
def analyse_pole(G,Z):
    N,E,inc=build_pole(G,Z)
    S=pole_colourings(N,E,inc); ix={c:i for i,c in enumerate(S)}
    info=[]
    for c in S:
        w=tuple(c[:5]); t=word_type(w)
        h=sum(len(comps(E,inc,c,a,b)) for a,b in PAIRS)%2
        info.append((t,h))
    sw=[]  # (i,j,kind,viol,lifts)
    for i,c in enumerate(S):
        t,h=info[i]
        if t is None or t[0]!='D': continue
        tail,head,maj=t[1],t[2],t[3]; tc=c[tail]; hc=c[head]
        for a,b in PAIRS:
            pres=3-a-b
            for comp in comps(E,inc,c,a,b):
                stubs=[e for e in comp if e<5]
                d=list(c)
                for e in comp: d[e]=a+b-d[e]
                j=ix[canon(d)]; t2,h2=info[j]
                if not stubs: kind='closed'
                elif pres==maj: kind='maj'
                elif pres==tc: kind='tailp'
                else: kind='headp'
                r=int(t2[1]!=tail)
                viol=int((h^h2)!=r)
                if kind=='tailp': L=(tail,(tail+2)%5)
                elif kind=='headp': L=(tail,(tail+3)%5)
                else: L=(tail,(tail+2)%5,(tail+3)%5)
                sw.append((i,j,kind,viol,L,tuple(sorted(stubs)),(a,b)))
    return S,info,sw,E
def closure_rigid(G,Z):
    """direct: for j in 0..4, T_j = G - (z_{j+1},z_{j+2}); returns list of (ncol, rigid) or None if uncolourable/multigraph"""
    out=[]
    for j in range(5):
        u,v=Z[(j+1)%5],Z[(j+2)%5]
        r=ge(G,u,v)
        if r is None: out.append(None); continue
        n,E,mk=r
        S,H,cl,sw,inc=analyse(n,E)
        if not S: out.append((0,None)); continue
        rig=all(H[i]==H[j2] for i,j2,_,_ in sw)
        out.append((len(S),rig))
    return out
