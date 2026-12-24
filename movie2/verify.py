"""Verify all displayed outcomes against the archived per-robot traces."""
import csv,json
from pathlib import Path
import numpy as np
rows=list(csv.DictReader(open('outcomes.csv')))
assert len(rows)==7
for n in (5,10):
 for j,(seed,shape,D,pol,layout) in enumerate(json.load(open(f'plan{n}.json'))):
  r=rows.pop(0)
  assert (int(r['N']),int(r['D']),r['layout'])==(n,D,['Random','Grouped'][layout])
  a=np.stack([np.load(f'datos/run{n}_{j}_{i}.npy') for i in range(n)])
  assert a.shape==(n,3001,6) and np.isfinite(a).all()
  np.testing.assert_allclose(a[0,:,0],np.arange(3001)*.5)
  q=a[:,:,1]+1j*a[:,:,2];q-=q.mean(0)
  i=np.arange(n);x=i-n//2
  c=dict(wedge=x-1j*abs(x),circle=np.exp(2j*np.pi*i/n),grid=i%5+1j*(i//5))[shape]
  c=c-c.mean();c*=3/np.sqrt(np.mean(abs(c)**2))
  angle=np.angle((q*c[:,None].conj()).sum(0))
  err=np.linalg.norm(q-c[:,None]*np.exp(1j*angle),axis=0)
  err/=err[0]
  np.testing.assert_allclose(a[:,:,3],np.tile(err,(n,1)),atol=1e-12)
  tc=(np.flatnonzero(err>=.01)[-1]+1)*.5
  assert (r['settling_s']=='Miss' if tc>1440 else float(r['settling_s'])==tc)
  np.testing.assert_allclose([float(r[k]) for k in ['final_RMS_pct','contact_samples','saturation_pct']],[100*err[-1],a[:,-1,4].sum(),a[:,-1,5].mean()/30],atol=1e-10)
  print(n,seed,shape,pol,r['settling_s'])
