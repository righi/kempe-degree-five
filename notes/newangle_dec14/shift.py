import json,glob,collections
C=collections.Counter(); ex=collections.defaultdict(list)
for f in sorted(glob.glob('../halfturn/out/neg_*.jsonl')):
    for line in open(f):
        d=json.loads(line)
        for c in d['cycles']:
            L=c['L']; t=[(s['n_TH'],s['n_TM'],s['n_HM']) for s in c['feats']]
            if any(x[1] or x[2] for x in t): C[(L,'has TM/HM')]+=1; continue
            th=[x[0] for x in t]
            for p in (0,1):
                e=[th[i] for i in range(L) if i%2==p]; o=[th[i] for i in range(L) if i%2!=p]
                if len(set(e))==1 and len(set(o))==1 and e[0]==o[0]+1:
                    C[(L,'TH-only alternating k+1/k, k=%d'%o[0])]+=1; ex[o[0]].append((d['src'],d['v'])); break
            else: C[(L,'TH-only, other')]+=1
for k,v in sorted(C.items()): print(k,v)
for k in ex: print(k, ex[k][:8])
