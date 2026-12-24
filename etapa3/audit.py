"""Arithmetic check of Webots outputs. No observations are added to the study."""
from pathlib import Path
import numpy as np,csv,json
P=Path(__file__).resolve().parent/'datos'
def check(n,rows):
    z=np.load(P/f'test{n}.npz')
    sample=[r for r in rows if int(r['N'])==n and r['seed']=='73001' and r['shape']=='wedge' and (r['D']=='55' or r['layout']=='switch')]
    assert len(sample)==18
    B=len(sample)
    c=z['targets'][0]
    q=np.tile(z['initial'][0],(3001,B,1))
    frame=np.exp(2j*np.pi*np.arange(n)/n)
    b=np.arange(B)[:,None,None];i=np.arange(n)[None,:,None];j=i.transpose(0,2,1)
    def configure(t):
        gains=[];delay=[];horizon=[]
        for r in sample:
            d=int(r['D']);layout=int(r['layout']=='cluster')
            if r['layout']=='switch':
                d,layout=[(15,0),(60,1),(30,0),(60,0)][np.searchsorted([50,100,200],t,side='right')]
            L=z['base'][0,layout]*d
            m=L[~np.eye(n,dtype=bool)].reshape(n,-1)
            k=float(r['k']);w=float(r['beta']);p=r['policy']
            risk=m.mean(1)+(w*m.std(1) if p in ['v2','local'] else 0)
            gains.append(np.full(n,k*.001/n) if p=='fixed' else np.minimum(1,k/risk)*.03/n)
            delay.append(L)
            horizon.append(L if p=='cv' else w*(1-np.exp(-L/w)) if p=='damped' else L*0)
        return np.array(gains),np.array(delay)*2,np.array(horizon)
    target,age,H=configure(0);K=target.copy()
    for k in range(3000):
        if k in (100,200,400):target,age,H=configure(k/2)
        K=.8*K+.2*target
        def sample_at(time):
            prev=np.maximum(0,time-age)
            left=prev.astype(int);right=np.minimum(k,left+1)
            def dif(t):return q[t,b,j]-q[t,b,i]
            return (dif(left)*(1-(prev-left))+dif(right)*(prev-left))/frame[:,None]
        a=sample_at(k)
        a+=H*(a-sample_at(k-10))/5
        R=np.exp(1j*np.angle((a*c.conj()).sum(-1)))
        q[k+1]=q[k]+.5*frame*K*(a.sum(-1)+n*R*c)
    center=q-q.mean(-1,keepdims=True)
    R=np.exp(1j*np.angle((center*c.conj()).sum(-1)))
    e=(abs(center-R[:,:,None]*c)**2).sum(-1)
    v=e/e[0]
    tc=np.minimum(1500,.5*(3001-np.argmax((v>=1e-4)[::-1],axis=0)))
    area=np.trapezoid(v,dx=.5,axis=0)
    dt=max(abs(tc-float(r['time'])) for tc,r in zip(tc,sample))
    err=max(abs(I-float(r['area']))/max(1,float(r['area'])) for I,r in zip(area,sample))
    assert dt==0 and err<1e-7,(dt,err)
    return n,B,dt,err
if __name__=='__main__':
    rows=list(csv.DictReader(open(P/'test.csv')))
    with open(P/'audit.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow('N count max_delta_time max_relative_delta_area'.split())
        for n in [5,10,20,40]:w.writerow(check(n,rows))
