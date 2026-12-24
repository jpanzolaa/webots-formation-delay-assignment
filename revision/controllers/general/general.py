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
def simulate(conf,initial,C,L,switch,last=3000,kick=None):
    count=len(conf)*len(C)
    targets=np.ascontiguousarray(np.tile(C,(len(conf),1)))
    hist=np.repeat(np.tile(initial,(len(conf),1))[:,None,:],133,axis=1)
    target,hor,ages=parameters(conf,L);G=target.copy()
    res=np.zeros((count,6))
    cuts=np.linspace(0,count,9,dtype=int).tolist()
    def block(pair):
        left,right=pair
        ptrs=[ptr+left*stride for ptr,stride in zip(args,[133*n*16,n*16,n*n*8,n*8,48,n*n*8,n*8])]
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
    return res.reshape(len(conf),len(C),6)
start=time.time()
pol=[('ref',100,0),('mean',14,0),('mean15',15,0),('local',15,.5),('matched',15,.5),('damped',24,16)]
names=['wedge','circle','grid']
def save(rows,conf,Q,C,L,sw={},last=3000,kick=None):
    ans=simulate(conf,Q,C,L,sw,last,kick)
    mu=L.sum(2)/(n-1)
    between=mu.std(1)
    within=np.sqrt(np.maximum(0,(L**2).sum(2)/(n-1)-mu**2)).mean(1)
    for cand,vals in zip(conf,ans):
        for j,(e,v,t,I,peak,F) in enumerate(vals):
            if last!=3000:I-=.25*v
            tc=min(t,last/2);ok=int(t<=last/2-60)
            wr.writerow([*rows[j],*cand,tc,ok,I,F,peak,np.sqrt(v),tc+2*min(I,1500)+1500*(1-ok),np.sqrt(e/n)/3,between[j],within[j]])
    f.flush()
    print(rows[0],len(conf)*len(rows),round(time.time()-start,1),flush=True)
extra=os.environ.get('EXTRA_RUN')=='1'
for phase in (['dev','confirm','reverse'] if extra else ['wheelpair','localbound','static','dynamic']):
 with open(out/(phase+'.csv'),'w',newline='') as f:
    wr=csv.writer(f);wr.writerow('N shape seed D layout policy T beta time success area effort peak end loss rel0 between within'.split())
    for n in ([5,10] if phase=='wheelpair' else [5,10,20,40]):
        if extra:
            first={'dev':84001,'confirm':85001,'reverse':82001}[phase]
            seeds=np.arange(first,first+(100 if phase=='reverse' else 24))
            q,M=inputs(seeds,n);C=templates(n)
            np.savez_compressed(out/f'{phase}{n}.npz',initial=q,base=M,targets=C,seeds=seeds)
            i=np.repeat(np.arange(len(seeds)),3);t=np.tile(np.arange(3),len(seeds))
            if phase=='reverse':
                for D in [50,55]:
                    save([[n,names[b],seeds[a],D,'reverse'] for a,b in zip(i,t)],pol[:1],q[i],C[t],np.ascontiguousarray(M[i,0].transpose(0,2,1))*D)
            else:
                cells=(i+4*t+[5,10,20,40].index(n))%12
                d=np.array([15,30,45,50,55,60])[cells%6];l=cells//6
                save([[n,names[b],seeds[a],D,['random','group'][z]] for a,b,D,z in zip(i,t,d,l)],[('local',T,w) for T in (11,13,15,17) for w in (0,.25,.5)],q[i],C[t],M[i,l]*d[:,None,None])
            continue
        seeds=np.arange({'localbound':81001,'static':82001,'dynamic':83001,'wheelpair':88101}[phase],{'localbound':81101,'static':82101,'dynamic':83031,'wheelpair':88151}[phase])
        q,M=inputs(seeds,n);C=templates(n)
        np.savez_compressed(out/f'{phase}{n}.npz',initial=q,base=M,targets=C,seeds=seeds)
        if phase=='wheelpair':
            good=[j for j,Q in enumerate(q) if np.min(abs((p:=.2*Q-.055*np.exp(2j*np.pi*np.arange(n)/n))[:,None]-p)+np.eye(n))>=.21][:2]
            for seed in ([88001] if n==5 else [88003])+list(seeds[good]):
                Q,B=inputs([seed],n)
                save([[n,x,seed,55,'random'] for x in names],[pol[i] for i in (0,1,3,5)],Q[[0]*3],C,B[[0]*3,0]*55)
            continue
        i=np.repeat(np.arange(len(seeds)),3);t=np.tile(np.arange(3),len(seeds))
        def rows(D,x):return [[n,names[b],seeds[a],D,x] for a,b in zip(i,t)]
        if phase=='localbound':
            err=q-q.mean(1,keepdims=True);err*=3/np.sqrt(np.mean(abs(err)**2,axis=1,keepdims=True))
            for D in [0,.5,1,1.5,2]:
                save(sum([rows(D,str(r)) for r in [5,10,20,30,40]],[]),pol[:1],np.vstack([C[t]+r*err[i]/100 for r in [5,10,20,30,40]]),np.tile(C[t],(5,1)),np.tile(M[i,0]*D,(5,1,1)),last=600)
        if phase=='static':
            for D in [50,55]:
                for l,x in enumerate(['random','group','sorted','shuffle']):
                    save(rows(D,x),pol,q[i],C[t],M[i,l]*D)
        if phase=='dynamic':
            rng=np.random.default_rng(1234+n)
            for x in ['periodic','jumps','drift']:
                sw={}
                for step in range(1,15):
                    d,l=([15,60][step%2],step%2) if x=='periodic' else (rng.choice([15,30,45,60],len(seeds))[i,None,None],rng.integers(4,size=len(seeds))[i]) if x=='jumps' else (15+45*step/14,0)
                    sw[200*step]=M[i,l]*d
                save(rows(15,x),pol,q[i],C[t],15*M[i,0],sw,kick=.25*(q[i]-q[i].mean(1,keepdims=True)))
s.simulationQuit(0)
