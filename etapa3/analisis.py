from pathlib import Path
from collections import defaultdict
import numpy as np,csv,json,matplotlib.pyplot as plt
root=Path(__file__).resolve().parent
P=root/'datos'
names=['v2','fixed','mean','local','cv','damped']
labels=['Local v2','Fixed','Mean','Tuned local','Linear','Damped']
colors=['#87949c','#cf843a','#6b51a7','#006c78','#ba3a34','#267346']
def save(name,head,rows):
    with open(P/(name+'.csv'),'w',newline='') as f:
        w=csv.writer(f);w.writerow(head.split());w.writerows(rows)
def read(name):
    with open(P/(name+'.csv')) as f:return list(csv.DictReader(f))
def key(r):return r['policy'],float(r['k']),float(r['beta'])
seeds=[];ranking=[]
for phase in ['train','validation','test']:
    rows=read(phase);seeds.append(set(r['seed'] for r in rows))
    assert len(rows)==dict(train=17280,validation=4320,test=93600)[phase]
    if phase=='test':break
    groups=defaultdict(list)
    for r in rows:groups[key(r)].append(float(r['loss']))
    scores=sorted((np.mean(v),*k) for k,v in groups.items())
    assert all(len(v)==288 for v in groups.values())
    selected=json.loads((P/(phase+'_selection.json')).read_text())['nextset']
    for p in names[1:]:
        sub=[r for r in scores if r[1]==p]
        assert [list(r[1:]) for r in sub[:3 if phase=='train' else 1]]==[r for r in selected if r[0]==p]
        for rank,(score,_,k,w) in enumerate(sub,1):
            ranking.append([phase,p,k,w,score,rank,int([p,k,w] in selected)])
save('ranking','split policy k beta loss rank retained',ranking)
assert len(set.union(*seeds))==148
assert set(map(key,rows))==set(map(tuple,selected))
def pairkey(r):return int(r['seed']),int(r['N']),r['shape'],r['layout'],int(r['D'])
groups=[sorted([r for r in rows if r['policy']==p],key=pairkey) for p in names]
keys=[pairkey(r) for r in groups[0]]
assert len(set(keys))==15600 and all([pairkey(r) for r in g]==keys for g in groups)
seed,n,shape,layout,d=map(np.array,zip(*keys))
cols='success time area effort peak end_ratio loss'.split()
x=np.array([[[float(r[c]) for c in cols] for r in g] for g in groups])
assert np.isfinite(x).all()
assert np.allclose(x[:,:,6],x[:,:,1]+2*np.minimum(x[:,:,2],1500)+1500*(1-x[:,:,0]))
draw=np.random.default_rng(333).integers(100,size=(20000,100))
def interval(v,p=2.5):
    return np.percentile(v[draw].mean(1),[p,100-p])
summary=[];paired=[];detail=[]
for group,mask in [('static',layout!='switch'),('switch',layout=='switch'),('all',n>0)]:
    panel=x[:,mask].reshape(6,100,-1,7).mean(2)
    for j,p in enumerate(names):
        v=panel[j];means=v.mean(0)
        summary.append([group,p,mask.sum(),int(x[j,mask,0].sum()),*means,*interval(v[:,6]),*interval(v[:,1])])
        if j!=3:
            diff=panel[3]-v
            for k,metric in enumerate(cols):
                if k not in [0,1,2,3,6]:continue
                u=diff[:,k]
                paired.append([group,p,metric,u.mean(),*interval(u),*interval(u,.5),int((u<0).sum()),int((u==0).sum())])
save('test_summary','regime policy count successes '+' '.join(cols)+' loss_lo loss_hi time_lo time_hi',summary)
save('test_contrasts','regime comparator metric local_minus_other low95 high95 low99 high99 seeds_lower ties',paired)
for idx in range(0,len(keys)//100):
    sub=np.arange(idx,len(keys),156)
    for j,p in enumerate(names):
        detail.append([*keys[idx][1:],p,*x[j,sub].mean(0)])
save('cells','N shape layout D policy '+' '.join(cols),detail)
plt.rcParams.update({'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.18,'font.size':10})
fig,ax=plt.subplots(1,2,figsize=(11,3.8),layout='constrained')
by=[]
for j,p in enumerate(names):
    for field,values in [('D',[15,30,45,50,55,60]),('N',[5,10,20,40]),('layout',['random','cluster']),('shape',['wedge','circle','grid'])]:
        series=[]
        for val in values:
            v=x[j,((dict(D=d,N=n,shape=shape,layout=layout)[field]==val)&(layout!='switch'))].mean(0)
            by.append([field,val,p,*v]);series.append(v)
        if field=='D':ax[0].plot(values,np.array(series)[:,1],marker='o',ms=4,color=colors[j],label=labels[j])
        if field=='N':ax[1].plot(values,np.array(series)[:,6],marker='o',ms=4,color=colors[j],label=labels[j])
save('breakdown','factor value policy '+' '.join(cols),by)
ax[0].set(xlabel='Delay bound (s)',ylabel='Mean capped time (s)',xticks=[15,30,45,50,55,60])
ax[1].set(xlabel='Agents',ylabel='Mean penalized score (s)',xticks=[5,10,20,40])
ax[0].legend(fontsize=8,ncol=2)
fig.savefig(root/'test.png',dpi=180)
fig,ax=plt.subplots(1,2,figsize=(11,3.5),layout='constrained')
for i,(group,title) in enumerate([('static','Fixed delays'),('switch','Switching delays')]):
    for j,p in enumerate(names):
        score=[a for a in summary if a[0]==group and a[1]==p][0]
        ax[i].barh(5-j,score[10],color=colors[j],height=.6)
        ax[i].plot(score[11:13],[5-j,5-j],color='black',lw=2)
        ax[i].text(score[12]+5,5-j,f'{score[10]:.1f}',va='center',fontsize=9)
    ax[i].set(yticks=range(6),yticklabels=labels[::-1],title=title,xlabel='Score (s), lower is better')
    ax[i].set_xlim(0,1.25*max(a[12] for a in summary if a[0]==group))
fig.savefig(root/'score.png',dpi=180)
