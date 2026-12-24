from pathlib import Path
from collections import defaultdict
import csv,numpy as np,matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
P=Path(__file__).resolve().parent; F=P/'datos'
N=[5,10,20,40]; shapes=['wedge','circle','grid']; bounds=range(45,61)
cells=defaultdict(list)
def save(file,header,rows):
    with open(F/(file+'.csv'),'w',newline='') as f:
        w=csv.writer(f);w.writerow(header.split());w.writerows(rows)
def wilson(p):
    z=1.959964
    return np.clip((p+z*z/200+np.array([-1,1])*z*np.sqrt(p*(1-p)/100+z*z/40000))/(1+z*z/100),0,1)
draw=np.random.default_rng(921).integers(100,size=(10000,100))
def interval(d):
    return [d.mean(),*np.percentile(d[draw].mean(1),[2.5,97.5])]
for n in N:
    b=np.load(F/f'inputs{n}.npz')
    assert np.allclose((abs(b['targets'])**2).mean(1),9)
    assert np.all(np.sort(b['base'][:,0].reshape(100,-1))==np.sort(b['base'][:,1].reshape(100,-1)))
    with open(F/f'n{n}.csv') as f:
        for r in csv.DictReader(f):
            key=n,r['shape'],int(r['D']),r['layout'],r['policy']
            assert int(r['seed'])==62001+len(cells[key])
            cells[key].append([float(r[k]) for k in ['success','time_cap','area','effort','final_ratio','peak']])
assert len(cells)==996,len(cells)
summary=[];stats=[];threshold=[]
for key in cells:
    x=np.array(cells[key]).T; cells[key]=x
    assert x.shape==(6,100) and np.isfinite(x).all()
    p=x[0].mean()
    summary.append([*key,p,*wilson(p),*np.percentile(x[1],[25,50,75]),x[1].mean(),*np.median(x[2:],axis=1)])
save('summary','N shape D layout policy success lo95 hi95 q25 median q75 mean med_area med_effort med_final_ratio med_peak',summary)
for n in N:
 for h in shapes:
    for layout in ['random','cluster']:
        for pol in ['reference','local']:
            vals=[cells[n,h,d,layout,pol][0].mean() for d in bounds]
            threshold.append([n,h,layout,pol,*[next((d for d,v in zip(bounds,vals) if v<cut),'>60') for cut in [.95,.5]],min(vals)])
    for d in bounds:
        for layout in ['random','cluster']:
            for pol in ['reference','local']:
                y=cells[n,h,d,layout,pol]
                if layout=='cluster':
                    delta=y-cells[n,h,d,'random',pol]
                    stats.append([n,h,d,layout,pol,'random',*interval(delta[0]),*interval(delta[1])])
                if pol=='local':
                    for other in ['reference','half','maximum','mean']:
                        if (n,h,d,layout,other) in cells:
                            delta=y-cells[n,h,d,layout,other]
                            stats.append([n,h,d,layout,pol,other,*interval(delta[0]),*interval(delta[1])])
save('paired','N shape D layout policy compared_to delta_success lo_s hi_s delta_time lo_t hi_t',stats)
save('regions','N shape layout policy first_below95 first_below50 min_success',threshold)
def pooled(p,layout='random',ds=bounds,ns=N,hs=shapes):
    return np.mean([cells[n,h,d,layout,p] for n in ns for h in hs for d in ds],axis=0)
sel=[45,50,55,60]
ag=[]
for p in ['reference','half','maximum','mean','local']:
    z=pooled(p,ds=sel)
    diff=pooled('local',ds=sel)-z
    ag.append([p,*interval(z[0]),*interval(z[1]),*interval(diff[1]),*interval(diff[2]),*interval(diff[3])])
save('ablation','policy success lo_s hi_s time lo_t hi_t delta_time lo_d hi_d delta_area lo_a hi_a delta_effort lo_e hi_e',ag)
fig,axs=plt.subplots(2,2,figsize=(11,6.6),layout='constrained')
cm=LinearSegmentedColormap.from_list('rate',['#9a3526','#efc78d','#f8f6ed','#6bc3b6','#005d69'])
for ax,(a,p) in zip(axs.flat,[('random','reference'),('cluster','reference'),('random','local'),('cluster','local')]):
    v=np.array([[cells[n,h,d,a,p][0].sum() for d in bounds] for n in N for h in shapes])
    im=ax.imshow(v,cmap=cm,vmin=0,vmax=100,aspect='auto')
    ax.set(title=f'{p.title()} / {a}',xticks=range(16),xticklabels=list(bounds),yticks=range(12),yticklabels=[f'{n}   {h}' for n in N for h in shapes])
    ax.tick_params(labelsize=8,length=0,pad=4)
    for y in [2.5,5.5,8.5]:ax.axhline(y,lw=1,color='white')
    for i,j in zip(*np.where((v>0)&(v<100))):ax.text(j,i,str(int(v[i,j])),ha='center',va='center',fontsize=6,color='white' if v[i,j]<15 or v[i,j]>85 else 'black')
fig.colorbar(im,ax=axs,label='Success (%)',shrink=.8);fig.supxlabel('Delay bound (model seconds)')
fig.savefig(P/'regions.png',dpi=190)
fig,ax=plt.subplots(1,2,figsize=(11,3.45),layout='constrained')
for p,label,color in zip(['reference','local','fixed003','local003'],['Reference 0.03/N','Local 0.03/N','Reference 0.003','Local 0.003'],['#a33925','#005d69','#d88539','#634398']):
    ax[0].plot(N,[100*pooled(p if n!=10 or not p.endswith('003') else ('local' if p=='local003' else 'reference'),ds=sel,ns=[n])[0].mean() for n in N],marker='o',color=color,label=label,ls='--' if '003' in p else '-')
ax[0].legend(fontsize=8);ax[0].set(xticks=N,xlabel='Agents',ylabel='Success (%)',title='Sensitivity to nominal gain')
for p in ['reference','half','maximum','mean','local']:
    ax[1].plot(sel,[pooled(p,ds=[d])[1].mean() for d in sel],marker='o',label=p.title())
ax[1].set(xticks=sel,xlabel='Delay bound (s)',ylabel='Mean capped time (s)',title='Random assignment / normalized gain');ax[1].legend(fontsize=8)
for a in ax:a.grid(alpha=.22);a.spines[['top','right']].set_visible(False)
fig.savefig(P/'size.png',dpi=190)

extra=[]
for n in N:
    x=pooled('local',ds=sel,ns=[n])-pooled('maximum',ds=sel,ns=[n])
    extra.append(['local_minus_maximum',n,'all',*interval(x[1])])
for h in shapes+['all']:
    hs=shapes if h=='all' else [h]
    x=pooled('reference','cluster',hs=hs)-pooled('reference',hs=hs)
    extra.append(['cluster_minus_random_pp','all',h,*interval(100*x[0])])
save('heterogeneity','comparison N shape difference lower upper',extra)
