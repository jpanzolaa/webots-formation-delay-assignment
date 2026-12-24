from controller import Supervisor
import numpy as np, csv, math,time
from pathlib import Path
s=Supervisor()
n=10 if s.getFromDef('R9') else 5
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
nodes=[s.getFromDef('R%d'%i) for i in range(n)]
me=int(s.getName()[1:]);mot=[[s.getDevice(f'{side}{i}') for side in ('left','right')] for i in [me]]
for pair in mot:
 for m in pair:m.setPosition(float('inf'));m.setVelocity(0)
s.step(32)
start=time.time()
import os
file=f'w{n}_agent{me}.csv'
nodes[me].enableContactPointsTracking(32,True)
with open(out/file,'w',newline='') as f:
 w=csv.writer(f);w.writerow('seed shape D policy t ok area end sat zmin zmax init contact_steps rmse'.split())
 num=0
 import json
 for num,(seed,shape,D,pol,layout) in enumerate(json.loads((out.parent/f'plan{n}.json').read_text())):
  q0,M=inputs([seed],n);theta=np.arange(n)*2*np.pi/n
  pos=.2*q0[0]-.055*np.exp(1j*theta)
  if True:
   L=D*M[0,layout];mu=L.sum(1)/(n-1);sd=np.sqrt((L**2).sum(1)/(n-1)-mu**2)
   lags=[[(int(2*z),2*z%1,-16*math.expm1(-z/16)/5) for z in row] for row in L]
   for C in [templates(n)[['wedge','circle','grid'].index(shape)]]:
    c=C.tolist()
    for T in [dict(ref=100,mean=14,local=15,damped=24)[pol]]:
     trace=[]
     rng=np.random.default_rng([seed,n,me,17])
     noise=(rng.normal(size=(3000,n))+1j*rng.normal(size=(3000,n)))*(.005 if D==30 else 0)
     noise[:,me]=0
     hits=err=0;prev=None
     for i,node in [(me,nodes[me])]:
      node.getField('translation').setSFVec3f([pos[i].real,pos[i].imag,.0351])
      node.getField('rotation').setSFRotation([0,0,1,float(theta[i])])
      for m in mot[0]:m.setVelocity(0)
     if not me:s.simulationResetPhysics()
     s.step(32)
     gain=(.03/n/np.maximum(1,(mu+(.5 if pol=='local' else 0)*sd)/T)).tolist()
     hist=[];tc=A=sat=0;lo=1;hi=0
     for k in range(3001):
      q=[];ori=[]
      for node in nodes:
       x,y,z=node.getPosition();a=node.getOrientation();o=complex(a[0],a[3]);ori.append(o)
       q.append((complex(x,y)+.055*o)/.2);lo=min(z,lo);hi=max(z,hi)
      if any(pt.point[2]>.005 for pt in nodes[me].getContactPoints(True)):hits+=1
      if prev is not None:err+=abs(q[me]-prev)**2
      hist.append(q)
      corr=sum(z*r.conjugate() for z,r in zip(q,c));R=corr/abs(corr) if corr else 1
      avg=sum(q)/n;e=sum(abs(z-avg-R*r)**2 for z,r in zip(q,c))
      if not k:e0=e;init=max(abs(q0[0]-q))
      v=e/e0;A+=v*(.25 if k in [0,3000] else .5)
      if v>=.0001:tc=(k+1)*.5
      trace.append([k*.5,q[me].real,q[me].imag,v**.5,hits,sat])
      if k==3000:break
      for i in [me]:
       total=corr=0j
       for j,(d,r,H) in enumerate(lags[i]):
        b=hist[max(0,k-d)];p=hist[max(0,k-d-1)]
        a=(b[j]-b[i])*(1-r)+(p[j]-p[i])*r
        if pol=='damped':
         b=hist[max(0,k-d-10)];p=hist[max(0,k-d-11)]
         a+=H*(a-(b[j]-b[i])*(1-r)-(p[j]-p[i])*r)
        a+=noise[k,j]
        total+=a;corr+=a*c[j].conjugate()
       cmd=gain[i]*(total+n*c[i]*(corr/abs(corr) if corr else 0))*.2*.5/.032/ori[i]
       prev=q[i]+cmd*ori[i]*.032/.2
       l=(cmd.real-.057*cmd.imag/.055)/.035;r=(cmd.real+.057*cmd.imag/.055)/.035
       scale=max(1,abs(l)/30,abs(r)/30);sat+=scale>1
       for m,u in zip(mot[0],[l,r]):m.setVelocity(max(-30,min(30,u/scale)))
      if s.step(32)<0:raise SystemExit
     np.save(out/f"run{n}_{num}_{me}.npy",trace)
     w.writerow([seed,shape,D,pol,min(tc,1500),int(tc<=1440),A,v**.5,sat/3000,lo,hi,init,hits,.2*math.sqrt(err/3000)]);f.flush()
     if not me: print(num,shape,D,pol,tc,round(time.time()-start,1),flush=True)
s.step(32)
if not me:s.simulationQuit(0)
