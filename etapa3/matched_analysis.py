from pathlib import Path
import numpy as np,csv
P=Path(__file__).resolve().parent/'datos'
rows=list(csv.DictReader(open(P/'matched.csv')))
assert len(rows)==7200 and set(int(r['seed']) for r in rows)==set(range(74001,74101))
assert all(float(r['k'])==24 for r in rows)
draw=np.random.default_rng(44).integers(100,size=(20000,100))
with open(P/'matched_summary.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow('layout policy success time area loss delta_damped_minus_policy lo95 hi95'.split())
    for a in ['all','random','cluster']:
        for p in ['damped','mean','cv']:
            items=[r for r in rows if r['policy']==p and (a=='all' or r['layout']==a)]
            items.sort(key=lambda r:(r['seed'],r['N'],r['shape'],r['layout']))
            y=np.array([[float(r[k]) for k in ['success','time','area','loss']] for r in items]).reshape(100,-1,4).mean(1)
            if p=='damped':base=y
            diff=base[:,3]-y[:,3]
            w.writerow([a,p,*y.mean(0),diff.mean(),*np.percentile(diff[draw].mean(1),[2.5,97.5])])
