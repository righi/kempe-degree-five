import sys, subprocess, itertools, random, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from order import search
HERE=os.path.dirname(os.path.abspath(__file__))
def rgs_patterns(cycle_len=5):
    out=[]
    for s in itertools.product(range(4),repeat=cycle_len):
        seen=[];ok=True
        for c in s:
            if c not in seen:
                if c!=len(seen): ok=False;break
                seen.append(c)
        if ok: out.append(s)
    return out
def dp_counts(n,adj,v,link,tries=40):
    """link: cyclic list of neighbours of v. returns dict pattern->count (canonical link colouring, link edges must be proper)"""
    verts=[u for u in range(n) if u!=v and u not in link]
    w,order=search(adj,verts,tries)
    res={}
    for s in rgs_patterns(len(link)):
        if any(s[i]==s[(i+1)%len(link)] for i in range(len(link))): continue
        edges=[(a,b) for a in range(n) for b in adj[a] if a<b and a!=v and b!=v]
        txt=f"{n} {len(edges)}\n"+"\n".join(f"{a} {b}" for a,b in edges)+f"\n{len(link)}\n"+"\n".join(f"{u} {c}" for u,c in zip(link,s))+f"\n{len(order)}\n"+" ".join(map(str,order))+"\n"
        r=subprocess.run(["wsl",HERE.replace("\\","/").replace("D:","/mnt/d")+"/dp"],input=txt,capture_output=True,text=True)
        if r.returncode: raise SystemExit(r.stderr)
        res[s]=int(r.stdout.strip())
    return res,w
def classify(res):
    A=sum(c for s,c in res.items() if len(set(s))<=3); D=sum(c for s,c in res.items() if len(set(s))==4)
    return A,D
def brute(n,adj,v,link):
    verts=[u for u in range(n) if u!=v]; col={}
    from collections import Counter
    cnt=Counter()
    def rec(i,used):
        if i==len(verts):
            s=tuple(col[u] for u in link);cnt[s]+=1;return
        u=verts[i]
        for c in range(min(used+1,4)):
            if all(col.get(x)!=c for x in adj[u]):
                col[u]=c;rec(i+1,max(used,c+1));del col[u]
    rec(0,0)
    return dict(cnt)  # colourings normalised globally (first-occurrence), link pattern not nec. canonical
def canon(s):
    m={};return tuple(m.setdefault(c,len(m)) for c in s)
def ring(adj,v):
    nb=list(adj[v])
    if sum(len(adj[u]&set(nb)) for u in nb)!=2*len(nb): return None
    order=[nb[0]];
    while len(order)<len(nb):
        for u in nb:
            if u not in order and u in adj[order[-1]] : order.append(u);break
    return order
def rand_tri(n,seed):
    rnd=random.Random(seed);F=[(0,1,2),(0,2,1)];E=set()
    nv=3
    while nv<n:
        f=F.pop(rnd.randrange(len(F)));a,b,c=f;x=nv;nv+=1;F+= [(a,b,x),(b,c,x),(c,a,x)]
    def edges(F):return {frozenset(e) for f in F for e in ((f[0],f[1]),(f[1],f[2]),(f[2],f[0]))}
    for _ in range(300):
        # flip random edge
        Es=list(edges(F));e=tuple(rnd.choice(Es));fs=[f for f in F if e[0] in f and e[1] in f]
        if len(fs)!=2:continue
        o=[ [x for x in f if x not in e][0] for f in fs]
        if frozenset(o) in edges(F) or o[0]==o[1]:continue
        F=[f for f in F if f not in fs]
        F+=[(e[0],o[0],o[1]),(e[1],o[1],o[0])]
    adj=[set() for _ in range(nv)]
    for a,b in [tuple(e) for e in edges(F)]:adj[a].add(b);adj[b].add(a)
    return nv,adj
def selftest():
    # icosahedron
    ico=[(0,1),(0,2),(0,3),(0,4),(0,5),(1,2),(2,3),(3,4),(4,5),(5,1),(1,6),(2,6),(2,7),(3,7),(3,8),(4,8),(4,9),(5,9),(5,10),(1,10),(6,7),(7,8),(8,9),(9,10),(10,6),(6,11),(7,11),(8,11),(9,11),(10,11)]
    tests=[(12,ico)]
    for sd in range(14):
        nv,adj=rand_tri(random.Random(sd).randint(9,12),sd)
        tests.append((nv,[(a,b) for a in range(nv) for b in adj[a] if a<b]))
    for n,E in tests:
        adj=[set() for _ in range(n)]
        for a,b in E:adj[a].add(b);adj[b].add(a)
        vs=[u for u in range(n) if len(adj[u])==5]
        if not vs: print("n",n,"no deg5");continue
        cands=[(u,ring(adj,u)) for u in vs];cands=[c for c in cands if c[1]]
        if not cands: print(n,"no clean deg5");continue
        v,link=cands[0]
        res,w=dp_counts(n,adj,v,link,5);A,D=classify(res)
        b=brute(n,adj,v,link);bA=sum(c for s,c in b.items() if len(set(s))<=3);bD=sum(c for s,c in b.items() if len(set(s))==4)
        print(n,"DP",A,D,"brute",bA,bD,"OK" if (A,D)==(bA,bD) else "MISMATCH",flush=True)
if __name__=="__main__":
    if sys.argv[1]=="test": selftest()
    if sys.argv[1]=="run":
        from order import load
        n,adj=load(sys.argv[2]);link=[1,2,3,4,5]
        res,w=dp_counts(n,adj,0,link,60)
        A,D=classify(res)
        print("width",w,"A",A,"D",D,"total",A+D,"D<=3A",D<=3*A,"ratio D/A",D/A if A else None,flush=True)
        for s,c in sorted(res.items()): print("PAT",''.join(map(str,s)),len(set(s)),c,flush=True)
