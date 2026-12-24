from pathlib import Path
import pandas as pd,numpy as np
d=Path('datos')
for name,count in dict(static=57600,reverse=2400,dev=3456,confirm=3456,dynamic=6480,packet=810,localbound=30000,wheelpair=72,paired=72).items():
    a=pd.read_csv(d/f'{name}.csv')
    assert len(a)==count and a.notna().all().all() and np.isfinite(a.select_dtypes('number')).all().all()
    print(name,len(a))
for n in [5,10,20,40]:
    x=np.load(d/f'static{n}.npz');m=x['base'];idx=~np.eye(n,dtype=bool)
    assert (np.sort(m[:,:,idx])==np.sort(m[:,0:1,idx])).all()
    assert np.allclose(m[:,:,idx].mean(2),.8)
    assert np.array_equal(np.sort(m[:,2]),np.sort(m[:,3]))
    assert (np.diff(m[:,2,idx].reshape(100,n,n-1),axis=2)>=0).all()
    assert np.array_equal(m,np.load(d/f'reverse{n}.npz')['base'])
    for a in m[:,2]:
        rows=a[idx].reshape(n,n-1)
        assert np.array_equal(rows[rows[:,0].argsort()].ravel(),np.sort(a[idx]))
    print(n,'OK')
for p in d.glob('age*.npz'):
    a=np.load(p)['steps'].astype(int)
    assert a.shape==(3001,30,90) and (np.diff(a,axis=0)<=1).all()
    print(p,a.min(),a.max())
S=pd.read_csv(d/'static.csv')
Y=pd.read_csv(d/'reverse.csv')
R=pd.concat([S[S.policy=='ref'],Y])
R.groupby(['D','layout'])[['success','within','between']].mean().to_csv(d/'table6.csv')
V=pd.read_csv(d/'paired.csv')
V.groupby(['policy','N']).agg({'success':'sum','ok':'sum','area_x':'mean','area_y':'mean','init':'max'}).to_csv(d/'table7_by_size.csv')
print(V.groupby(['N','policy']).ok.sum())
P=pd.read_csv(d/'packet.csv')
P.groupby(['jitter','loss','policy'])[['time','ok','area','effort','stale','age']].mean().to_csv(d/'packets_summary.csv')
Z=S.groupby(['seed','layout','policy']).loss.mean().unstack()
rows=[]
for x in ['mean','mean15','matched','damped']:
    A=(Z.local-Z[x]).unstack()
    A['interaction']=A.group-A.random
    for key in A:
        t=np.asarray(A[key]);lo,hi=np.quantile(np.random.default_rng(76).choice(t,(10000,len(t))).mean(1),[.025,.975])
        rows.append([x,key,t.mean(),lo,hi])
pd.DataFrame(rows,columns=['comparator','layout','local_minus_other','p025','p975']).to_csv(d/'contrasts.csv',index=False)
