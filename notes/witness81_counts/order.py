import sys, random
def load(path):
    E=[];
    for l in open(path):
        if l.startswith('E '):
            _,a,b=l.split(); E.append((int(a),int(b)))
    n=1+max(max(e) for e in E); adj=[set() for _ in range(n)]
    for a,b in E: adj[a].add(b); adj[b].add(a)
    return n,adj
def width(adj,order):
    pos={v:i for i,v in enumerate(order)}; w=0
    last={v:max([pos[u] for u in adj[v] if u in pos]+[pos[v]]) for v in order}
    for i in range(len(order)):
        w=max(w,sum(1 for v in order[:i+1] if last[v]>i or v==order[i]))
    return w
def greedy(adj,verts,seed,start=None):
    rnd=random.Random(seed); verts=set(verts); done=[];
    nb=lambda v:[u for u in adj[v] if u in verts]
    rem={v:len(nb(v)) for v in verts}  # unprocessed nbrs
    inF=set(); order=[]
    while len(order)<len(verts):
        cands=[v for v in verts if v not in order_set] if False else None
        break
    return None
def search(adj,verts,tries,seed=0):
    verts=list(verts); vs=set(verts); best=None
    rnd=random.Random(seed)
    for t in range(tries):
        order=[]; placed=set(); front=set()
        rem={v:sum(1 for u in adj[v] if u in vs) for v in verts}
        while len(order)<len(verts):
            def cost(v):
                # frontier size after adding v
                f=set(front); f.add(v)
                for u in adj[v]:
                    if u in vs and u in placed:
                        rem_u=rem[u]-1
                        if rem_u==0: f.discard(u)
                if rem[v]-sum(1 for u in adj[v] if u in placed)==0: f.discard(v)
                return len(f)+rnd.random()*1.5
            cand=[v for v in verts if v not in placed and (not front or any(u in front for u in adj[v]))] or [v for v in verts if v not in placed]
            v=min(cand,key=cost)
            for u in adj[v]:
                if u in placed: rem[u]-=1
            # rem[v]: remaining unplaced nbrs
            rem[v]=sum(1 for u in adj[v] if u in vs and u not in placed)
            placed.add(v); order.append(v); front.add(v)
            front={u for u in front if rem[u]>0}
            # recompute rem for front
        w=width(adj,order)
        if best is None or w<best[0]: best=(w,order)
    return best
if __name__=="__main__":
    n,adj=load(sys.argv[1]); verts=[v for v in range(6,n)]
    w,o=search(adj,verts,int(sys.argv[2])); print(w,o)
