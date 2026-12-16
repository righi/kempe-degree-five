import json,glob
for f in sorted(glob.glob('../halfturn/out/neg_*.jsonl')):
    for line in open(f):
        d=json.loads(line)
        if 'c5_30' in d['src']:
            for c in d['cycles']: print(d['src'],d['v'],c['L'],[(s['n_TH'],s['n_TM'],s['n_HM']) for s in c['feats']])
