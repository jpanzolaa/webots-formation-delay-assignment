from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import spearmanr
d=Path(__file__).resolve().parent/'datos'
def read(name):return pd.read_csv(d/(name+'.csv'))
def ci(v):
 a=np.asarray(v);return [a.mean(),*np.quantile(np.random.default_rng(498).choice(a,(10000,len(a))).mean(1),[.025,.975])]
def save(df,name):
 df.to_csv(d/(name+'.csv'))
 print(name);print(df.round(5).to_string())
K=['N','shape','seed','D','layout']
X=read('long');X['ok']=(X.t1<=X.H-60).astype(int)
assert not X.duplicated(K+['H']).any()
print('long',len(X))
R=pd.concat([read('spectral'),read('extended')])
print('spectra',len(R),'fd',R.fd.max(),'res',R.residual.max(),'dense n',R.dense.count(),'err',(R.dense-R.rho).abs().max())
assert len(R)==1920
T=R.merge(X[X.H==6000],on=K,validate='one_to_one')
assert len(T)==1920
T['above']=T.rho>1
save(T.groupby(['D','layout']).agg({'rho':'mean','above':'sum','ok':'sum'}),'spectrum_summary')
print(pd.crosstab(T.above,T.ok))
print('Spearman',spearmanr(T.rho,T.t1).statistic,'within 1e-6',sum(abs(T.rho-1)<1e-6))
T.to_csv(d/'joined.csv',index=False)
M=read('mechanism')
print('mechanism',len(M))
if len(M)==28800:
 assert M.success.min()==1
 Z=M.groupby(['seed','layout','policy']).J.mean().unstack()
 a=[]
 for l in ['random','group','sorted','shuffle']:
    U=Z.xs(l,level='layout')
    a.append([l,U.local.mean(),*ci(U.local-U.perm),*ci(U.local-U.norm)])
 save(pd.DataFrame(a,columns='layout Jlocal perm p025 p975 norm n025 n975'.split()).set_index('layout'),'gain_effect')
if (d/'senders.csv').exists() and (d/'senders.csv').stat().st_size>0:
 B=read('senders');print('senders',len(B))
 if len(B)==4800:
    Y=X[(X.D==50)&(X.H==1500)].pivot(index=K[:3],columns='layout',values='ok')
    print(pd.crosstab(Y.sorted,Y.shuffle))
    a=Y[['shuffle']].join(B.pivot(index=K[:3],columns='perm',values='success'))
    print('any change',a.ne(Y.sorted,axis=0).any(axis=1).sum(),'changed',a.ne(Y.sorted,axis=0).sum().sum(),'success',a.sum().values)
    print('mean shuffle diff pp',ci(100*(a.mean(axis=1)-Y.sorted).groupby('seed').mean()))
if len(X)==57600:
 old=pd.read_csv(d.parents[1]/'revision/datos/static.csv')
 match=old[old.policy=='ref'].merge(X[X.H==1500],on=K,validate='one_to_one')
 print('matches',len(match),(match.success==match.ok).sum(),abs(match.time-match.t1.clip(upper=1500)).max())
 assert len(match)==9600 and (match.success==match.ok).all()
 for k in ['t05','t2','tabs']:X[k+'ok']=X[k]<=X.H-60
 summary=X.groupby(['D','H','layout'])[['ok','t05ok','t2ok','tabsok']].mean()*100
 save(summary,'horizon_summary')
 A=X.groupby(['seed','D','H','layout']).ok.mean().unstack()
 save(pd.DataFrame([list(k)+ci(100*(g.sorted-g.random)) for k,g in A.groupby(['D','H'])],columns=['D','H','diff','low','high']).set_index(['D','H']),'horizon_effect')
 key=K[:-1]
 y=X.pivot(index=K,columns='H',values='ok')
 print('lost after 1500',((y[1500]==1)&(y[6000]==0)).sum())
if (d/'drive.csv').exists():
 F=read('drive')
 print(F.groupby(['plant','N']).ok.sum())
 a=[]
 for n in [5,10]:
    for j in range(n):
        P=read(f'w{n}_agent{j}');P['N']=n;P['agent']=j;a.append(P)
 P=pd.concat(a);print('logs',len(P))
 if len(P)==240:
    keys=['N','seed','policy']
    assert not P.duplicated(keys+['agent']).any()
    assert P.groupby(keys).ok.nunique().max()==1
    W=P.groupby(keys).agg(ok=('ok','first'),area=('area','first'),sat=('sat','mean'),contact=('contact_steps','max'),rmse=('rmse','mean'),init=('init','max')).reset_index()
    W['touch']=W.contact>0
    W=W.merge(F.pivot(index=keys,columns='plant',values='ok'),on=keys,validate='one_to_one')
    assert len(W)==32
    W.to_csv(d/'paired_drive.csv',index=False)
    save(W.groupby(['N','policy'])[['ideal','noisy','unicycle','ok','touch']].sum(),'drive_summary')
    print(pd.crosstab(W.touch,W.ok),W.groupby('N')[['sat','rmse','init']].mean(),W['init'].max())
