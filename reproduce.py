"""Recompute the manuscript tables, figures and selected reported checks."""
import os, hashlib, sys, json, runpy
from pathlib import Path
os.environ['MPLBACKEND']='Agg'
import pandas as pd
import numpy as np
from scipy.stats import spearmanr
os.chdir(Path(__file__).resolve().parent)
if not __debug__: raise RuntimeError("Run without -O")
out=Path('output')
out.mkdir(exist_ok=True)
if '--new-data' not in sys.argv:
    for row in Path('SHA256SUMS').read_text().splitlines():
        expected,name=row.split('  ',1)
        assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==expected,name
def read(stage,name):
    return pd.read_csv(f'{stage}/datos/{name}.csv')
def write(frame,name):
    frame.to_csv(out/(name+'.csv'),index=False)
    print(name, len(frame),'rows')
def r(name):return read('revision2',name)
def old(name):return read('revision',name)
def ci(a):
    v=np.asarray(a)
    return [v.mean(),*np.quantile(np.random.default_rng(498).choice(v,(10000,len(v))).mean(1),[.025,.975])]
def reported(x,y):
    if '--new-data' not in sys.argv:np.testing.assert_allclose(x,y,rtol=0,atol=1e-7)
def score(x):
    return x.time+2*x.area.clip(upper=1500)+1500*(1-x.success)
V=read('etapa3','validation')
G=V.assign(J=score(V)).groupby(['policy','k','beta'],as_index=False).J.mean().sort_values('J').drop_duplicates('policy')
reported(G.J.round(2),[182,221.15,223.14,323.76,365.79])
write(G,'table1')
T=read('etapa3','test')
T['regime']=np.where(T.layout=='switch','switch','static')
write(T.groupby(['regime','policy'],as_index=False)[['time','area','effort','success']].mean(),'table2')
by=T[T.regime=='static'].groupby(['D','policy'],as_index=False)[['time','effort']].mean()
write(by.rename(columns={'D':'value'}).assign(factor='D'),'by_delay')
A=old('static');A=A[A.policy=='ref']
B=pd.concat([A,old('reverse')])
write(B.groupby(['D','layout'],as_index=False)[['success','between','within']].mean(),'table3')
M=r('mechanism')
assert len(M)==28800
Z=M.assign(J=score(M)).groupby(['seed','layout','policy']).J.mean().unstack()
rows=[]
for layout,g in Z.groupby('layout'):
    rows.append([layout,g.local.mean(),*ci(g.local-g.perm),*ci(g.local-g.norm)])
F=pd.DataFrame(rows,columns='layout Jlocal perm p025 p975 norm n025 n975'.split())
reported(F.set_index('layout').sort_index().norm.round(2),[-1.50,-.32,1.41,1.48])
write(F,'table4')
W=pd.concat([old(x+str(n)).assign(N=n) for n in [5,10] for x in ['pilot','wheels']])
W=W.merge(old('wheelpair'),on=['N','seed','shape','D','policy'],validate='one_to_one')
assert len(W)==72
write(W.groupby('policy',as_index=False).agg(ideal=('success','sum'),motors=('ok','sum'),ideal_area=('area_y','mean'),wheel_area=('area_x','mean')),'table5')
X=r('long')
K=['N','shape','seed','D','layout']
assert len(X)==57600 and not X.duplicated(K+['H']).any()
for col in ['t1','t05','t2','tabs']:X['ok' if col=='t1' else col+'ok']=(X[col]<=X.H-60).astype(int)
Y=X.groupby(['D','H','layout'])[['ok','t05ok','t2ok','tabsok']].mean()*100
write(Y.reset_index(),'horizon_summary')
reported([Y.loc[d,h,l].ok for d,h in [(50,1500),(50,6000),(55,6000)] for l in ['random','sorted']],np.array([1071,29,1200,1200,1150,31])/12)
match=A.merge(X[X.H==1500],on=K,validate='one_to_one')
assert len(match)==9600
reported(match.time,match.t1.clip(upper=1500))
S=pd.concat([r('spectral'),r('extended')]).merge(X[X.H==6000],on=K,validate='one_to_one')
assert len(S)==1920 and S.fd.max()<1e-8 and S.residual.max()<1e-7
assert S.dense.count()==8 and (S.dense-S.rho).abs().max()<1e-7
reported([(S.rho>1).sum(),S[S.rho>1].ok.sum(),(S[S.rho<1].ok==0).sum()],[160,0,237])
write(S,'joined')
print('Spearman',spearmanr(S.rho,S.t1).statistic)
P=pd.concat([r(f'w{n}_agent{j}').assign(N=n,agent=j) for n in [5,10] for j in range(n)])
assert len(P)==240 and not P.duplicated(['N','seed','policy','agent']).any()
Q=P.groupby(['N','seed','policy'],as_index=False).agg(ok=('ok','first'),contact=('contact_steps','max'),sat=('sat','mean'),rmse=('rmse','mean'))
reported(Q.groupby('N').ok.sum(),[16,4])
write(Q,'motor_trials')
runpy.run_path('figures.py')
print('PASS. Outputs are in output/. Archived-data verification is distinct from rerunning Webots.')
