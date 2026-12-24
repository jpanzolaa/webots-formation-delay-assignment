from controller import Supervisor
import numpy as np, csv, math,time
from pathlib import Path
s=Supervisor()
nodes=[s.getFromDef(f'G{i}').getField('translation') for i in range(40)]
out=Path(__file__).resolve().parents[2]/'datos'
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
        pair=np.zeros((2,n,n));pair[0][mask]=rd.permutation(v)
        pair[1][mask]=v.reshape(n,-1)[rd.permutation(n)].ravel()
        mat.append(pair)
    return np.array(q),np.array(mat)
# Matched point-integrator and exact zero-order-hold unicycle, same control samples.
with open(out/'drive.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('N seed policy plant t ok area end sat'.split())
 for n in [5,10]:
    theta=np.arange(n)*2*np.pi/n;C=templates(n)[0]
    seeds=[]
    for seed in range(94001,94101):
        q0,M=inputs([seed],n);p=.2*q0[0]-.055*np.exp(1j*theta)
        if np.min(abs(p[:,None]-p)+np.eye(n))>=.21:seeds.append(seed)
        if len(seeds)==4:break
    q0,M=inputs(seeds,n);idx=np.repeat(np.arange(4),12)
    B=np.arange(48)[:,None,None];I,J=np.indices((n,n))
    policies=['ref','mean','local','damped'];plants=['ideal','noisy','unicycle']
    pid=np.tile(np.repeat(np.arange(4),3),4);plant=np.arange(48)%3
    L=30*M[idx,0];mu=L.sum(2)/(n-1);sd=np.sqrt((L**2).sum(2)/(n-1)-mu*mu)
    gain=.03/n/np.maximum(1,(mu+.5*(pid==2)[:,None]*sd)/np.array([100,14,15,24])[pid,None])
    lag=(2*L).astype(int);r=2*L-lag;H=-16*np.expm1(-L/16)/5*(pid==3)[:,None,None]
    noise=np.zeros((4,3000,n,n),complex)
    for j,seed in enumerate(seeds):
        for me in range(n):
            rng=np.random.default_rng([seed,n,me,17])
            noise[j,:,me]=(rng.normal(size=(3000,n))+1j*rng.normal(size=(3000,n)))*.005
            noise[j,:,me,me]=0
    hist=np.repeat(q0[idx][None,:,:],80,axis=0)
    o=np.tile(np.exp(1j*theta),(48,1))
    tc=np.zeros(48);A=sat=0
    for k in range(3001):
        q=hist[k%80]
        if k%100==0:
            for node,z in zip(nodes,q[0]):node.setSFVec3f([z.real,z.imag,0])
            if s.step(50000 if k<3000 else 500)<0:raise SystemExit
        co=q@C.conj();e=(abs(q-q.mean(1,keepdims=True)-(co/abs(co))[:,None]*C)**2).sum(1)
        if not k:e0=e
        v=e/e0;A+=v*(.25 if k in (0,3000) else .5);tc[v>=1e-4]=.5*(k+1)
        if k==3000:break
        def rel(b):return hist[b%80,B,J]-hist[b%80,B,I]
        b=k-lag;z=(1-r)*rel(b)+r*rel(b-1)
        z+=H*(z-(1-r)*rel(b-10)-r*rel(b-11))
        z+=(plant>0)[:,None,None]*noise[idx,k]
        R=z@C.conj();u=gain*(z.sum(2)+n*C*R/np.where(abs(R)>0,abs(R),1))
        cmd=u*.2*.5/.032/o
        rate=cmd.imag/.055;scale=np.maximum(1,(abs(cmd.real)+.057*abs(rate))/(.035*30))
        sat+=(scale>1).mean(1)*(plant==2)/3000
        a=rate*.032/scale
        step=o*(cmd.real*.032/scale*np.exp(.5j*a)*np.sinc(a/(2*np.pi))+.055*np.expm1(1j*a))/.2
        hist[(k+1)%80]=q+np.where((plant==2)[:,None],step,.5*u)
        o*=np.exp(1j*a)
    for j in range(48):w.writerow([n,seeds[idx[j]],policies[pid[j]],plants[plant[j]],min(tc[j],1500),int(tc[j]<=1440),A[j],v[j]**.5,sat[j]])
    f.flush()
s.simulationQuit(0)
