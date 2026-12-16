import json,sys,collections
G=collections.Counter(); low=collections.Counter(); runs=collections.Counter(); hpar=collections.Counter(); ex=[]
for f in sys.argv[1:]:
    for line in open(f):
        d=json.loads(line)
        for c in d['cycles']:
            L=c['L']; t=[(s['n_TH'],s['n_TM'],s['n_HM']) for s in c['feats']]
            tot=[sum(x) for x in t]
            # h parity along cycle: h = 1+tot mod 2 should alternate (planar H law)
            alt=all((tot[i]+tot[(i+1)%L])%2==1 for i in range(L)); hpar[alt]+=1
            rig=[i for i in range(L) if tot[i]==0]
            for a in rig:
                for b in rig:
                    if a<b: G[min(b-a,L-b+a)]+=1
            # longest alternating run matching shape II locally: tot sequence 0,1,0,1 with the 1 being a TH cycle
            ok=[ (tot[i]==0) or (t[i]==(1,0,0)) for i in range(L)]
            # longest cyclic run of consecutive ok states
            best=0;cur=0
            for i in range(2*L):
                cur=cur+1 if ok[i%L] else 0; best=max(best,min(cur,L))
            runs[(L,best)]+=1
            if best>=12: ex.append((d['src'],d['v'],L,tot))
print('h alternates on all states (planar H law)?',dict(hpar))
print('cyclic distance between rigid states:',sorted(G.items()))
print('(L, longest run of states with <=1 closed cycle which is TH):',sorted(runs.items()))
for e in ex[:5]: print(e)
