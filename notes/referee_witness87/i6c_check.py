import sys
n=None;E=set()
for line in open(sys.argv[1]):
    p=line.split()
    if not p or p[0].startswith('#'): continue
    if p[0]=='V': n=int(p[1])
    elif p[0]=='E': a,b=int(p[1]),int(p[2]); E.add((min(a,b),max(a,b)))
adj=[set() for _ in range(n)]
for a,b in E: adj[a].add(b); adj[b].add(a)
def comps(S):
    S=set(S); seen=set(); out=[]
    for s in range(n):
        if s in S or s in seen: continue
        c=[s]; seen.add(s); i=0
        while i<len(c):
            x=c[i]; i+=1
            for y in adj[x]:
                if y not in S and y not in seen: seen.add(y); c.append(y)
        out.append(len(c))
    return sorted(out)
# cycles of length 3,4,5 (as vertex sets)
cyc={3:set(),4:set(),5:set()}
def ext(path):
    k=len(path)
    if k>=3 and path[0] in adj[path[-1]]: cyc[k].add(frozenset(path))
    if k==5: return
    for y in adj[path[-1]]:
        if y>path[0] and y not in path: ext(path+[y])
for s in range(n): ext([s])
for k in (3,4,5):
    sep=[(sorted(c),comps(c)) for c in cyc[k] if len(comps(c))>1]
    print("cycles of length",k,":",len(cyc[k]),"vertex sets; separating:",len(sep))
    if k<5 and sep: print("  SEPARATING SHORT CYCLE",sep[:3])
    if k==5:
        bad=[s for s in sep if s[1][0]!=1 or len(s[1])!=2]
        print("  separating 5-cycles isolating exactly one vertex:",len(sep)-len(bad),"; others:",len(bad),bad[:5])
