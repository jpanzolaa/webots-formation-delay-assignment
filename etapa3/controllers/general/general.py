from controller import Supervisor
from concurrent.futures import ThreadPoolExecutor
pool=ThreadPoolExecutor(8)
import ctypes as ct, numpy as np, os,time,csv
from pathlib import Path
s=Supervisor()
dir=Path(__file__).resolve().parent
out=dir.parents[1]/'datos'
dllpath=os.add_dll_directory(str(Path(os.environ['WEBOTS_HOME'])/'msys64/ucrt64/bin'))
run=ct.CDLL(str(dir/'core.dll')).advance
run.argtypes=[ct.c_int]*4+[ct.c_void_p]*7
run.restype=None
nodes=[s.getFromDef(f'G{i}').getField('translation') for i in range(40)]
import json, itertools
def center(x):
    return x-x.mean()
def templates(n):
    j=np.arange(n);x=j-n//2
    w={5:2,10:5,20:5,40:8}[n]
    grid=(j%w)+1j*(j//w) if n!=5 else np.array([-2-1j,2-1j,-2+1j,2+1j,0])
    return np.array([3*center(a)/np.sqrt(np.mean(abs(center(a))**2)) for a in [x-1j*abs(x),np.exp(2j*np.pi*j/n),grid]])


# All splits, tuning grid and objective fixed before training.
splits={'train':np.arange(71001,71025),'validation':np.arange(72001,72025),'test':np.arange(73001,73101)}
bounds=[15,30,45,50,55,60]
grid={'local':list(itertools.product([15,18,21,24],[.25,.5,1.])),
      'fixed':[(k,0) for k in [8,10,11,12,13,14,15,16,18,20,25,30]],
      'mean':[(k,0) for k in range(12,36,2)],
      'cv':[(k,0) for k in range(10,34,2)],
      'damped':list(itertools.product([16,20,24,28],[8,16,32]))}
def parameters(conf,L):
    mu=L.sum(2)/(n-1);sd=np.sqrt(np.maximum(0,(L**2).sum(2)/(n-1)-mu*mu))
    gs=[];hs=[]
    for name,k,beta in conf:
        risk=mu+beta*sd if name in ('local','v2') else mu
        K=np.full_like(mu,k*.001/n) if name=='fixed' else .03/n/np.maximum(1,risk/k)
        H=L if name=='cv' else -beta*np.expm1(-L/beta) if name=='damped' else np.zeros_like(L)
        gs.append(K);hs.append(H/5)
    return [np.ascontiguousarray(v) for v in (gs,hs,np.tile(L,(len(conf),1,1)))]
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
def simulate(conf,initial,C,L,switch):
    count=len(conf)*len(C)
    targets=np.ascontiguousarray(np.tile(C,(len(conf),1)))
    hist=np.repeat(np.tile(initial,(len(conf),1))[:,None,:],133,axis=1)
    target,hor,ages=parameters(conf,L);G=target.copy()
    res=np.zeros((count,6))
    cuts=np.linspace(0,count,9,dtype=int).tolist()
    def block(pair):
        left,right=pair
        ptrs=[ptr+left*stride for ptr,stride in zip(args,[133*n*16,n*16,n*n*8,n*8,48,n*n*8,n*8])]
        run(n,right-left,k,min(k+100,3001),*ptrs)
    for i in range(n,40):nodes[i].setSFVec3f([100+i,100,0])
    for k in range(0,3001,100):
        if k in switch:target,hor,ages=parameters(conf,switch[k])
        args=[x.ctypes.data for x in [hist,targets,ages,G,res,hor,target]]
        for node,z in zip(nodes,hist[0,k%133]):node.setSFVec3f([z.real,z.imag,0])
        if s.step(50000 if k<3000 else 500)<0:raise SystemExit
        sample=np.array([complex(*node.getSFVec3f()[:2]) for node in nodes[:n]])
        assert np.max(abs(sample-hist[0,k%133]))<1e-7
        hist[0,k%133]=sample
        list(pool.map(block,zip(cuts,cuts[1:])))
    assert np.isfinite(res).all()
    return res.reshape(len(conf),len(C),6)
start=time.time()
candidates=[(p,k,w) for p in grid for k,w in grid[p]]
matched=os.environ.get("MATCHED_ONLY")=="1"
if matched:
    chosen=json.loads((out/'validation_selection.json').read_text())['nextset']
    _,tau,horizon=next(c for c in chosen if c[0]=='damped')
    candidates=[('mean',tau,0),('cv',tau,0),('damped',tau,horizon)]
    splits={'matched':np.arange(74001,74101)}
for phase,seeds in splits.items():
    losses={c:[] for c in candidates}
    with open(out/(phase+'.csv'),'w',newline='') as f:
        wr=csv.writer(f);wr.writerow('policy k beta N shape seed D layout time success area effort peak end_ratio loss'.split())
        for n in [5,10,20,40]:
            q,mat=inputs(seeds,n);C=templates(n)
            np.savez(out/f'{phase}{n}.npz',initial=q,base=mat,targets=C,seeds=seeds)
            scenarios=[55] if matched else bounds+['switch'] if phase=='test' else ['balanced']
            for scenario in scenarios:
                rows=[];idx=[];sh=[];l=[];ds=[]
                for j,seed in enumerate(seeds):
                    for t in range(3):
                        if scenario=='balanced':
                            cell=(j+4*t+[5,10,20,40].index(n))%12
                            options=[(bounds[cell%6],cell//6)]
                        elif scenario=='switch':options=[(15,0)]
                        else:options=[(scenario,0),(scenario,1)]
                        for d,a in options:
                            rows.append([n,['wedge','circle','grid'][t],seed,d,'switch' if scenario=='switch' else ['random','cluster'][a]])
                            idx.append(j);sh.append(t);l.append(a);ds.append(d)
                L=mat[idx,l]*np.array(ds)[:,None,None]
                sw={100:mat[idx,1]*60,200:mat[idx,0]*30,400:mat[idx,0]*60} if scenario=='switch' else {}
                # Bound memory while preserving paired initial states.
                for offset in range(0,len(candidates),6):
                    conf=candidates[offset:offset+6]
                    ans=simulate(conf,q[idx],C[sh],L,sw)
                    for cand,vals in zip(conf,ans):
                        for row,(e,v,t,I,peak,F) in zip(rows,vals):
                            tc=min(t,1500);ok=int(t<=1440)
                            loss=tc+2*min(I,1500)+1500*(1-ok)
                            losses[cand].append(loss)
                            wr.writerow([*cand,*row,tc,ok,I,F,peak,np.sqrt(v),loss])
                f.flush()
                print(phase,n,scenario,len(rows)*len(candidates),round(time.time()-start,1),flush=True)
    if phase not in ('test','matched'):
        ranking=sorted([(float(np.mean(v)),*c) for c,v in losses.items()])
        nextset=[r[1:] for p in grid for r in [r for r in ranking if r[1]==p][:3 if phase=='train' else 1]]
        if phase=='validation': nextset.append(('v2',20,.5))
        (out/(phase+'_selection.json')).write_text(json.dumps(dict(scores=ranking,nextset=nextset),indent=2))
        candidates=nextset
s.simulationQuit(0)

