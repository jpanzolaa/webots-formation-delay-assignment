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
run.argtypes=[ct.c_int]*4+[ct.c_void_p]*5
run.restype=None
nodes=[s.getFromDef(f'G{i}').getField('translation') for i in range(40)]
seeds=np.arange(62001,62101)
def center(x):
    return x-x.mean()
def templates(n):
    j=np.arange(n);x=j-n//2
    w={5:2,10:5,20:5,40:8}[n]
    grid=(j%w)+1j*(j//w) if n!=5 else np.array([-2-1j,2-1j,-2+1j,2+1j,0])
    return np.array([3*center(a)/np.sqrt(np.mean(abs(center(a))**2)) for a in [x-1j*abs(x),np.exp(2j*np.pi*j/n),grid]])
begin=time.time()
for n in [5,10,20,40]:
    mask=~np.eye(n,dtype=bool)
    q0=[];base=[];C=templates(n)
    for seed in seeds:
        rq,rd=[np.random.default_rng(g) for g in np.random.SeedSequence([seed,n]).spawn(2)]
        q0.append(rq.uniform(-9,9,n)+1j*rq.uniform(-9,9,n))
        u=np.r_[.001,rd.uniform(.001,.499,n*(n-1)//2-1)]
        v=.6+.4*np.r_[u,1-u]
        pair=np.zeros((2,n,n));pair[0][mask]=rd.permutation(v)
        pair[1][mask]=v.reshape(n,-1)[rd.permutation(n)].ravel()
        assert np.array_equal(np.sort(pair[0][mask]),np.sort(pair[1][mask]))
        base.append(pair)
    q0=np.array(q0);base=np.array(base)
    np.savez(out/f'inputs{n}.npz',initial=q0,targets=C,base=base,seeds=seeds)
    with open(out/f'n{n}.csv','w',newline='') as f:
        wr=csv.writer(f);wr.writerow('N D layout policy shape seed rms0 final_ratio time_cap success area peak effort'.split())
        for D in [0,*range(45,61)]:
            specs=[(0,'reference'),(0,'local'),(1,'reference'),(1,'local')] if D else [(0,'reference')]
            if D in [45,50,55,60]:
                specs.extend([(0,'half'),(0,'maximum'),(0,'mean')])
                if n!=10:specs.extend([(0,'fixed003'),(0,'local003')])
            count=len(specs)*300
            targets=np.ascontiguousarray(np.tile(np.repeat(C,100,axis=0),(len(specs),1)))
            hist=np.ascontiguousarray(np.repeat(np.tile(q0,(3*len(specs),1))[:,None,:],122,axis=1))
            lag=[];gains=[]
            for a,p in specs:
                L=base[:,a]*D
                mu=L.sum(2)/(n-1)
                sd=np.sqrt(np.maximum(0,(L**2).sum(2)/(n-1)-mu**2))
                risk={'reference':0,'fixed003':0,'half':40,'maximum':L.max(2),'mean':mu,'local':mu+.5*sd,'local003':mu+.5*sd}[p]
                K=.003 if p.endswith('003') else .03/n
                gains.append(np.broadcast_to(K/np.maximum(1,risk/20),(100,n)))
                lag.append(L)
            ages=np.ascontiguousarray(np.repeat(np.array(lag)[:,None],3,axis=1))
            G=np.ascontiguousarray(np.repeat(np.array(gains)[:,None],3,axis=1))
            res=np.zeros((count,6))
            args=[x.ctypes.data for x in [hist,targets,ages,G,res]]
            def block(pair):
                left,right=pair
                ptrs=[ptr+left*stride for ptr,stride in zip(args,[122*n*16,n*16,n*n*8,n*8,48])]
                run(n,right-left,k,min(k+100,3001),*ptrs)
            cuts=np.linspace(0,count,9,dtype=int).tolist()
            for i in range(n,40):nodes[i].setSFVec3f([100+i,100,0])
            watch=300 if D else 0
            for k in range(0,3001,100):
                for node,z in zip(nodes,hist[watch,k%122]):node.setSFVec3f([z.real,z.imag,0])
                if s.step(50000 if k<3000 else 500)<0:raise SystemExit
                sample=np.array([complex(*node.getSFVec3f()[:2]) for node in nodes[:n]])
                assert np.max(abs(sample-hist[watch,k%122]))<1e-7
                hist[watch,k%122]=sample
                list(pool.map(block,zip(cuts,cuts[1:])))
            assert np.isfinite(res).all()
            if D==0: assert (res[:,2]==152.5).all()
            for b,(e,v,t,I,peak,F) in enumerate(res):
                a,p=specs[b//300]
                wr.writerow([n,D,['random','cluster'][a],p,['wedge','circle','grid'][b//100%3],seeds[b%100],np.sqrt(e/n),np.sqrt(v),min(t,1500),int(t<=1440),I,peak,F])
            f.flush()
            print(n,D,count,round(time.time()-begin,2),flush=True)
s.simulationQuit(0)

