"""Independent arithmetic audit of recorded Webots states, separate from the experimental count."""
import csv,numpy as np
from pathlib import Path
P=Path(__file__).resolve().parent/'datos'
def audit(n):
    data=np.load(P/f'inputs{n}.npz')
    rows=list(csv.DictReader(open(P/f'n{n}.csv')))
    ref=[r for r in rows if r['D']=='50' and r['seed']=='62001' and r['policy'] in ('local','reference','mean')]
    assert len(ref)==15
    c=data['targets'][[['wedge','circle','grid'].index(r['shape']) for r in ref]]
    a=data['base'][0,[int(r['layout']=='cluster') for r in ref]]*50
    edges=a[:,~np.eye(n,dtype=bool)].reshape(len(ref),n,n-1)
    mu=edges.mean(-1);sd=edges.std(-1)
    risk=np.array([mu[i]+.5*sd[i] if r['policy']=='local' else mu[i] if r['policy']=='mean' else mu[i]*0 for i,r in enumerate(ref)])
    gain=.03/n/np.maximum(1,risk/20)
    lag=np.floor(2*a).astype(int);w=2*a-lag
    history=np.tile(data['initial'][0],(3001,len(ref),1))
    b=np.arange(len(ref))[:,None,None];i=np.arange(n)[None,:,None];j=i.transpose(0,2,1)
    axis=np.exp(2j*np.pi*np.arange(n)/n)
    for k in range(3000):
        earlier=np.maximum(k-lag,0)
        def delta(t):
            return history[t,b,j]-history[t,b,i]
        z=((1-w)*delta(earlier)+w*delta(np.maximum(earlier-1,0)))/axis[:,None]
        rot=np.exp(1j*np.angle((z*c[:,None,:].conj()).sum(-1)))
        history[k+1]=history[k]+.5*gain*axis*(z.sum(-1)+n*rot*c)
    center=history-history.mean(-1,keepdims=True)
    rot=np.exp(1j*np.angle((center*c.conj()).sum(-1)))
    err=(abs(center-rot[:,:,None]*c)**2).mean(-1)
    v=err/err[0]
    t=np.minimum(1500,.5*(3001-np.argmax((v>=.0001)[::-1],axis=0)))
    area=np.trapezoid(v,dx=.5,axis=0)
    diff=np.max(abs(t-np.array([float(r['time_cap']) for r in ref])))
    mismatch=np.max(abs(area-np.array([float(r['area']) for r in ref])))
    assert diff==0 and mismatch<1e-6
    return n,len(ref),diff,mismatch
if __name__=='__main__':
    with open(P/'audit.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow('N cases max_time_delta max_area_delta'.split())
        for n in [5,10,20,40]:w.writerow(audit(n))
