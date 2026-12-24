from pathlib import Path
import numpy as np,pandas as pd,ctypes as ct
from itertools import product
d=Path('datos')
def read(name):return pd.read_csv(d/(name+'.csv'))
def test():
    run=ct.CDLL(str(Path('controllers/general/core.dll').resolve())).advance
    run.argtypes=[ct.c_int]*4+[ct.c_void_p]*7;run.restype=None
    C=np.array([1,1j,-1,-1j]);q=np.array([0*C+2,C.conj(),C.conj()+1e-10*C,3+1j*C])
    a=[np.repeat(q[:,None,:],133,1),np.tile(C,(4,1)),np.zeros((4,4,4)),np.zeros((4,4)),np.zeros((4,6)),np.zeros((4,4,4)),np.zeros((4,4))]
    run(4,4,0,1,*[b.ctypes.data for b in a])
    ref=np.sum(abs(q-q.mean(1,keepdims=True))**2,1)+4-2*abs(q@C.conj())
    print('unit tests',a[4][:,:2]);assert np.allclose(a[4][:,0],ref) and np.isfinite(a[4]).all()
test()
B=read('localbound');assert len(B)==30000

B['L']=0.
for n in (5,10,20,40):
    C=np.load(d/f'localbound{n}.npz')['targets']
    for c,x in zip(C,['wedge','circle','grid']):
        B.loc[(B.N==n)&(B['shape']==x),'L']=np.sqrt(2)*(1+4*abs(c).max()/3)
B['bound']=1/(.06*B.L);B['cert']=(B.rel0<.5)&(B.D<B['bound'])
print(B.groupby('cert').agg({'success':['sum','size'],'time':['mean','max'],'bound':['min','max'],'rel0':'max'}))
B.groupby(['N','shape','D','cert']).agg({'success':['sum','size'],'time':['mean','max'],'bound':'min','rel0':'max'}).to_csv(d/'certificate.csv')
T=pd.read_csv('../etapa3/datos/test.csv');T=T[T.layout!='switch'].copy()
for w in (0,1,2,3,5,10):T[str(w)]=T.time+w*T.area.clip(upper=1500)+1500*(1-T.success)
print(R:=T.groupby('policy')[list('01235')+['10']].mean().round(3));R.to_csv(d/'weights.csv')
if not (d/'confirm.csv').exists():quit()
for phase in ['dev','confirm']:
    X=read(phase)
    if len(X)!=3456:quit()
    X=X.groupby(['seed','T','beta']).loss.mean().unstack([1,2])
    ind=np.random.default_rng(345).integers(24,size=(10000,24))
    counts=np.bincount(X.values[ind].mean(1).argmin(1),minlength=12)
    print(phase,pd.DataFrame({'mean':X.mean(),'win':counts/10000}).sort_values('mean').head())
S=read('static')
if len(S)!=57600:quit()
Y=read('reverse')
if len(Y)!=2400:quit()
S=pd.concat([S,Y]);print(S[S.policy=='ref'].groupby(['D','layout'])[['success','between','within']].mean())
def ci(x):
    x=np.asarray(x);return np.round([x.mean(),*np.quantile(np.random.default_rng(76).choice(x,(10000,len(x))).mean(1),[.025,.975])],3)
F=S[S.policy=='ref'].groupby(['seed','layout']).success.mean().unstack()*100
for x,y in [('group','random'),('sorted','random'),('shuffle','sorted'),('reverse','random'),('shuffle','group')]:print(x,y,ci(F[x]-F[y]))
Z=S[S.policy!='ref'].groupby(['seed','layout','policy']).loss.mean().unstack()
A={}
for x in ['mean','mean15','matched','damped']:
    A[x]=(Z.local-Z[x]).unstack()
    for l in A[x]:print(x,l,ci(A[x][l]))
    print('interaction',ci(A[x].group-A[x].random))
S.groupby(['N','shape','D','layout','policy'])[['success','time','area','loss','between','within']].mean().to_csv(d/'strata.csv')
P=read('dynamic')
if len(P)!=6480:quit()
print(P.groupby(['layout','policy'])[['time','success','loss']].mean().round(2))
W=pd.concat([read(x+str(n)).assign(N=n) for x,n in product(['pilot','wheels'],[5,10])])
V=W.merge(read('wheelpair'),on=['N','seed','shape','policy','D'],validate='one_to_one')
assert len(V)==72 and V.init.max()<.01
print(len(V),V.init.max(),V.groupby('policy')[['ok','success','area_x','area_y','end_x','sat0']].agg(['mean','sum']).T)
V.to_csv(d/'paired.csv',index=False)
