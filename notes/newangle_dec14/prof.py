import json,sys,collections
files=sys.argv[1:]
H=collections.Counter(); R=collections.Counter(); best=collections.Counter(); prof=collections.Counter()
maxham=0; ex=None; rows=0; rig_any=0; ncyc=0
for f in files:
    for line in open(f):
        d=json.loads(line)
        for c in d['cycles']:
            ncyc+=1; L=c['L']; F=c['feats']
            t=[(s['n_TH'],s['n_TM'],s['n_HM']) for s in F]
            ham=sum(1 for x in t if x[0]==0); rig=sum(1 for x in t if x==(0,0,0))
            H[(L,ham)]+=1; R[(L,rig)]+=1
            if rig: rig_any+=1
            for x in t: prof[x]+=1
            # shape-II distance: alternate rigid / exactly one TH cycle
            dd=min(sum(1 for i,x in enumerate(t) if x!=((0,0,0) if (i+p)%2 else (1,0,0))) for p in (0,1))
            best[(L,dd)]+=1
            if ham>maxham or (ham==maxham and ex is None): maxham=ham; ex=(d['g6'],d['v'],d['src'],L,t)
print('cycles',ncyc,'cycles with a rigid state',rig_any)
print('(L,#TH-free states):',sorted(H.items()))
print('(L,#rigid states):',sorted(R.items()))
print('(L,shape-II distance):',sorted(best.items()))
print('state profiles (nTH,nTM,nHM) top:',prof.most_common(12))
print('max TH-free example',ex)
