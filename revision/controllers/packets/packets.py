from controller import Supervisor
from concurrent.futures import ThreadPoolExecutor
pool=ThreadPoolExecutor(8)
import ctypes as ct, numpy as np, os,time,csv
from pathlib import Path
s=Supervisor()
dir=Path(__file__).resolve().parent
out=dir.parents[1]/'datos'
nodes=[s.getFromDef(f'G{i}').getField('translation') for i in range(40)]
import json, itertools
def center(x):
    return x-x.mean()
def templates(n):
    j=np.arange(n);x=j-n//2
    w={5:2,10:5,20:5,40:8}[n]
    grid=(j%w)+1j*(j//w) if n!=5 else np.array([-2-1j,2-1j,-2+1j,2+1j,0])
    return np.array([3*center(a)/np.sqrt(np.mean(abs(center(a))**2)) for a in [x-1j*abs(x),np.exp(2j*np.pi*j/n),grid]])


def inputs(seeds,n):
    q=[];mat=[];mask=~np.eye(n,dtype=bool)
    for seed in seeds:
        rq,rd=[np.random.default_rng(g) for g in np.random.SeedSequence([seed,n]).spawn(2)]
        q.append(rq.uniform(-9,9,n)+1j*rq.uniform(-9,9,n))
        u=np.r_[.001,rd.uniform(.001,.499,n*(n-1)//2-1)]
        v=.6+.4*np.r_[u,1-u]
        pair=np.zeros((4,n,n));pair[0][mask]=rd.permutation(v)
        perm=rd.permutation(n)
        pair[1][mask]=v.reshape(n,-1)[perm].ravel()
        blocks=np.sort(v).reshape(n,-1)[perm]
        pair[2][mask]=blocks.ravel()
        pair[3][mask]=np.array([rd.permutation(row) for row in blocks]).ravel()
        assert np.all(np.sort(pair[:,mask])==np.sort(v))
        assert np.array_equal(np.sort(pair[2]),np.sort(pair[3]))
        mat.append(pair)
    return np.array(q),np.array(mat)
n=10;seeds=np.arange(86001,86031)
q,M=inputs(seeds,n);C=templates(n)
np.savez_compressed(out/'packets10.npz',initial=q,base=M,targets=C,seeds=seeds)
idx=np.repeat(np.arange(30),3);sh=np.tile(np.arange(3),30)
I,J=np.where(~np.eye(n,dtype=bool))
def schedule(seed,base,loss,jitter):
    rng=np.random.default_rng([seed,410])
    stamp=np.arange(-160,3001,dtype=np.int32)[:,None]
    lag=np.ceil(110*base[I,J]).astype(np.int32)+jitter*rng.integers(-10,11,(len(stamp),90),dtype=np.int32)
    delivered=rng.random(lag.shape)>=loss
    arrival=stamp+lag
    valid=(arrival>=0)&(arrival<=3000)&delivered
    buf=np.full((3001,90),-1000,dtype=np.int32)
    r,j=np.where(valid)
    np.maximum.at(buf,(arrival[r,j],j),r-160)
    # initialise at k=0 from all packets that arrived before zero
    buf[0]=np.maximum(buf[0],np.where((arrival<0)&delivered,stamp,-1000).max(0))
    t=np.maximum.accumulate(buf,axis=0)
    age=np.arange(3001)[:,None]-t
    assert 0<age.min() and age.max()<149
    stale=(r-160<t[arrival[r,j],j]).mean()
    return age.astype(np.uint8),stale
with open(out/'packet.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('seed shape loss jitter policy time ok area effort stale age'.split())
 for jitter,loss in [(0,0),(1,0),(1,.1)]:
    a,stale=zip(*[schedule(int(x),B,loss,jitter) for x,B in zip(seeds,M[:,0])])
    ages=np.stack(a,axis=1)
    np.savez_compressed(out/f'age{jitter}_{loss}.npz',steps=ages)
    for pol,T,beta in [('mean',14,0),('local',15,.5),('damped',24,0)]:
        hist=np.repeat(q[idx][None,:,:],160,axis=0)
        c=C[sh];tc=np.zeros(90);A=F=0;B=np.arange(90)[:,None]
        for k in range(3001):
            Q=hist[k%160]
            if k%100==0:
                for node,z in zip(nodes,Q[0]):node.setSFVec3f([z.real,z.imag,0])
                if s.step(50000 if k<3000 else 500)<0:raise SystemExit
            corr=(Q*c.conj()).sum(1);R=corr/np.where(abs(corr)>0,abs(corr),1)
            e=(abs(Q-Q.mean(1,keepdims=True)-np.where(abs(R)>0,R,1)[:,None]*c)**2).sum(1)
            if not k:E=e
            v=e/E;tc[v>=.0001]=.5*(k+1);A+=v*(.25 if k in (0,3000) else .5)
            if k==3000:break
            age=ages[k,idx].astype(int);b=(k-age)%160
            z=hist[b,B,J]-hist[b,B,I]
            if pol=='damped':
                z+=(-16*np.expm1(-age/32)/5)*(z-hist[(b-10)%160,B,J]+hist[(b-10)%160,B,I])
            H=age.reshape(-1,n,9)*.5
            g=.003/np.maximum(1,(H.mean(2)+beta*H.std(2))/T)
            G=g if not k else .8*G+.2*g
            r=(z*c[:,J].conj()).reshape(-1,n,9).sum(2)
            u=G*(z.reshape(-1,n,9).sum(2)+n*c*r/np.where(abs(r)>0,abs(r),1))
            F+=.5*(abs(u)**2).mean(1);hist[(k+1)%160]=Q+.5*u
        for j,i in enumerate(idx):
            w.writerow([seeds[i],['wedge','circle','grid'][sh[j]],loss,jitter,pol,min(1500,tc[j]),int(tc[j]<=1440),A[j],F[j],stale[i],ages[:,i].mean()/2])
        f.flush();print(jitter,loss,pol,flush=True)
s.simulationQuit(0)
