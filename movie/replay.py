from pathlib import Path
import numpy as np,pandas as pd
d=Path('../revision2/datos')
A=pd.read_csv(d/'long.csv');S=pd.read_csv('../revision/datos/static.csv')
def record(name,q,c,L,o=None):
 r=q@c.conj();target=q.mean(1)[:,None]+(r/abs(r))[:,None]*c
 e=np.linalg.norm(q-target,axis=1);e/=e[0]
 tc=(np.where(e>=.01)[0][-1]+1)*.5
 print(name,tc,e[-1],abs(q.real).max(),abs(q.imag).max())
 np.savez_compressed(name+'.npz',q=q,c=c,L=L,e=e,goal=target,o=o if o is not None else np.ones_like(q))
 return tc,e
def replay(n,shape,j,D,layout,pol='ref'):
 X=np.load(d/f'long{n}.npz');c=X['targets'][shape];L=X['base'][j,layout]*D
 I,J=np.indices(L.shape);u=(2*L).astype(int);f=2*L-u
 mu=L.sum(1)/(n-1);sd=np.sqrt((L**2).sum(1)/(n-1)-mu**2)
 G=.03/n/np.maximum(1,(mu+(.5*sd if pol=='local' else 0))/dict(ref=100,local=15,damped=24)[pol])
 H=-16*np.expm1(-L/16)/5
 last=12000 if pol=='ref' else 3000
 Q=np.empty((last+1,n),complex);Q[0]=X['initial'][j]
 def rel(k):
    b=np.maximum(0,k-u)
    return Q[b,J]-Q[b,I]
 for k in range(last):
    a=rel(k);z=a+f*(rel(k-1)-a)
    if pol=='damped':
        b=rel(k-10);z+=H*(z-(b+f*(rel(k-11)-b)))
    r=z@c.conj()
    Q[k+1]=Q[k]+.5*G*(z.sum(1)+n*c*r/abs(r))
 name=f'{D}_{layout}' if pol=='ref' else pol
 tc,e=record(name,Q,c,L)
 if pol=='ref':
    R=A[(A.N==n)&(A.seed==82001+j)&(A['shape']=='wedge')&(A.D==D)&(A.layout==('sorted' if layout else 'random'))]
    assert len(R)==3
    for row in R.itertuples():
        assert (np.where(e[:2*row.H+1]>=.01)[0][-1]+1)*.5==row.t1 and abs(e[2*row.H]-row.end)<1e-7
 else:
    R=S[(S.N==n)&(S.seed==82001+j)&(S['shape']=='circle')&(S.D==D)&(S.layout=='random')&(S.policy==pol)].iloc[0]
    assert tc==R.time and abs(np.trapezoid(e*e,dx=.5)-R.area)<1e-6
for D in [50,55]:
 for l in [0,2]:replay(10,0,1,D,l)
for pol in ['local','damped']:replay(20,1,0,55,0,pol)
for n in (5,10):
 q,o=np.load(f'datos/poses{n}.npy').transpose(1,0,2)
 c=np.load(d/f'long{n}.npz')['targets'][0]
 tc,e=record('wheel'+str(n),q,c,np.zeros((n,n)),o)
 print('archive',pd.read_csv(d/f'w{n}_agent0.csv').iloc[0][['t','end']].values)
