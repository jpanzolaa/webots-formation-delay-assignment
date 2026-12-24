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


def parameters(conf,L):
    mu=L.sum(2)/(n-1);sd=np.sqrt(np.maximum(0,(L**2).sum(2)/(n-1)-mu*mu))
    gs=[];hs=[]
    for name,k,beta in conf:
        risk=mu+beta*sd if name in ('local','matched','low') else mu
        K=np.full_like(mu,k*.001/n) if name=='fixed' else .03/n/np.maximum(1,risk/k)
        H=L if name=='cv' else -beta*np.expm1(-L/beta) if name=='damped' else np.zeros_like(L)
        if name=="matched":K=np.broadcast_to(K.mean(1,keepdims=True),K.shape)
        gs.append(K);hs.append(H/5)
    return [np.ascontiguousarray(v) for v in (gs,hs,np.tile(L,(len(conf),1,1)))]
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
def simulate(conf,initial,C,L,switch,last=12000,kick=None):
    count=len(conf)*len(C)
    targets=np.ascontiguousarray(np.tile(C,(len(conf),1)))
    hist=np.repeat(np.tile(initial,(len(conf),1))[:,None,:],133,axis=1)
    target,hor,ages=parameters(conf,L);G=target.copy()
    res=np.zeros((count,21))
    cuts=np.linspace(0,count,9,dtype=int).tolist()
    def block(pair):
        left,right=pair
        ptrs=[ptr+left*stride for ptr,stride in zip(args,[133*n*16,n*16,n*n*8,n*8,168,n*n*8,n*8])]
        run(n,right-left,k,min(k+100,last+1),*ptrs)
    for i in range(n,40):nodes[i].setSFVec3f([100+i,100,0])
    for k in range(0,last+1,100):
        if k==1800 and kick is not None:hist[:,k%133]+=np.tile(kick,(len(conf),1))
        if k in switch:target,hor,ages=parameters(conf,switch[k])
        args=[x.ctypes.data for x in [hist,targets,ages,G,res,hor,target]]
        for node,z in zip(nodes,hist[0,k%133]):node.setSFVec3f([z.real,z.imag,0])
        if s.step(50000 if k<last else 500)<0:raise SystemExit
        sample=np.array([complex(*node.getSFVec3f()[:2]) for node in nodes[:n]])
        assert np.max(abs(sample-hist[0,k%133]))<1e-7
        hist[0,k%133]=sample
        list(pool.map(block,zip(cuts,cuts[1:])))
    assert np.isfinite(res).all()
    return res.reshape(len(conf),len(C),21)
start=time.time()
seeds=np.arange(82001,82101)
with open(out/'long.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('N shape seed D layout H end t1 t05 t2 tabs'.split())
 for n in [5,10,20,40]:
    q,M=inputs(seeds,n);C=templates(n)
    np.savez_compressed(out/f'long{n}.npz',initial=q,base=M,targets=C,seeds=seeds)
    i=np.repeat(np.arange(100),3);t=np.tile(np.arange(3),100)
    for D in [48,50,52,55]:
        for l,x in enumerate(['random','group','sorted','shuffle']):
            ans=simulate([('ref',100,0)],q[i],C[t],M[i,l]*D,{})[0]
            for j,row in enumerate(ans):
                for h,k in [(1500,6),(3000,11),(6000,16)]:
                    w.writerow([n,['wedge','circle','grid'][t[j]],seeds[i[j]],D,x,h,*row[k:k+5]])
            f.flush();print(n,D,x,round(time.time()-start,1),flush=True)
s.simulationQuit(0)
