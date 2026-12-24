import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
import numpy as np, scipy.sparse as sp
from scipy.sparse.linalg import eigs
import csv,time
from pathlib import Path
d=Path(__file__).resolve().parent/'datos'
def companion(c,L):
 n=len(c);b=2*n;m=int(np.ceil(2*L.max()))
 R=np.stack([-c.imag,c.real],1)
 A=np.zeros((b,(m+1)*b));A[:,:b]=np.eye(b)
 for i,j in zip(*np.nonzero(L)):
    u=2*L[i,j];k=int(u);f=u-k
    B=.015/n*(np.eye(2)+n*np.outer(R[i],R[j])/np.vdot(c,c).real)
    for lag,wt in [(k,1-f),(k+1,f)]:
        if wt:
            for x,v in [(i,-1),(j,1)]:
                off=b*lag+2*x
                A[2*i:2*i+2,off:off+2]+=v*wt*B
 M=sp.vstack([sp.csr_matrix(A),sp.eye(m*b,(m+1)*b)],format='csc')
 U=np.tile(np.column_stack([np.tile(np.eye(2),(n,1)),R.ravel()]),(m+1,1))
 assert np.max(abs(M@U-U))<1e-12
 return M
def verify(c,L,M):
 n=len(c);m=M.shape[0]//(2*n)
 x=np.random.default_rng(44).normal(size=(m,n,2))
 z=x[:,:,0]+1j*x[:,:,1]
 I,J=np.indices(L.shape);k=(L*2).astype(int);f=2*L-k
 def step(h):
    a=c+h*z
    p=(a[k,J]-a[k,I])*(1-f)+(a[k+1,J]-a[k+1,I])*f
    r=p@c.conj()
    return a[0]+.015/n*(p.sum(1)+n*c*r/abs(r))
 approx=(step(1e-5)-step(-1e-5))/2e-5
 return abs(approx-(M@x.ravel())[:2*n].view(complex)).max()
def radius(v):
 assert sum(abs(v-1)<1e-7)==3
 return max(abs(v[abs(v-1)>1e-7]))
def run(c,L,check):
 A=companion(c,L)
 e=verify(c,L,A)
 assert e<1e-8,e
 vals,V=eigs(A,k=2*len(c)+7,sigma=1.001,tol=1e-11,v0=np.random.default_rng(12).normal(size=A.shape[0]))
 rho=radius(vals);res=np.max(np.linalg.norm(A@V-V*vals,axis=0))
 assert res<1e-7
 exact=radius(np.linalg.eigvals(A.toarray())) if check else ''
 if check:assert abs(exact-rho)<1e-7,(rho,exact)
 return rho,e,res,exact
if __name__=='__main__':
 start=time.time()
 with open(d/'spectral.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow('N shape seed D layout rho fd residual dense'.split())
    for n in (5,10):
        X=np.load(d/f'long{n}.npz')
        for j in range(20):
            for D in (48,50,52,55):
                for l,label in enumerate(['random','group','sorted','shuffle']):
                    ans=run(X['targets'][0],D*X['base'][j,l],j==0 and D==50)
                    w.writerow([n,'wedge',X['seeds'][j],D,label,*ans])
            f.flush();print(n,j,time.time()-start,flush=True)
