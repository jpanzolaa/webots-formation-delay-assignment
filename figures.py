import pandas as pd,numpy as np,matplotlib.pyplot as plt
from pathlib import Path
import shutil
d=Path('output')
b=pd.read_csv(d/'by_delay.csv').to_dict('records')
A=pd.read_csv(d/'horizon_summary.csv');B=pd.read_csv(d/'joined.csv')
plt.rcParams.update({'axes.spines.top':False,'axes.spines.right':False,'font.size':9,'axes.grid':True,'grid.alpha':.2})
for es,folder in enumerate(['Figures','Figuras']):
    def tr(en,s):return s if es else en
    folder='output/'+folder
    Path(folder).mkdir(exist_ok=True)
    fig,ax=plt.subplots(1,2,figsize=(7.1,2.95),layout='constrained')
    for p,label,col,m in zip(['local','damped','cv','mean','fixed','v2'],tr(['Tuned local','Damped','Linear','Mean','Fixed','Local v2'],['Local ajustada','Amortiguada','Lineal','Media','Fija','Local v2']),['#006764','#234391','#ad4020','#775183','#282828','#9c7512'],['o','s','v','^','D','x']):
     y=[r for r in b if r['factor']=='D' and r['policy']==p]
     for j,k in enumerate(['time','effort']):
      ax[j].plot([int(r['value']) for r in y],[float(r[k]) for r in y],label=label,color=col,marker=m,ms=4,lw=1.3,ls='--' if p in ['v2','fixed','mean'] else '-')
      ax[j].set(xlabel=tr('Delay bound (s)','Retardo máximo (s)'),xticks=[15,30,45,50,55,60])
    ax[0].set_ylabel(tr('Settling time (s)','Tiempo de convergencia (s)'))
    ax[1].set_ylabel(tr('Effort per agent (units²/s)','Esfuerzo por agente (unidades²/s)'))
    ax[0].legend(fontsize=7,ncol=2,loc='upper left')

    fig.savefig(folder+'/Fig1.png',dpi=320);plt.close(fig)
    fig,axes=plt.subplots(2,2,figsize=(7,4.7),sharex=True,sharey=True,layout='constrained')
    for ax,D in zip(axes.flat,[48,50,52,55]):
        for x,name,col,m in zip(['random','group','sorted','shuffle'],tr(['Random','Grouped','Sorted','Shuffled'],['Aleatoria','Agrupada','Ordenada','Permutada']),['#096c68','#d05119','#233c89','#804594'],['o','s','^','x']):
            a=A[(A.D==D)&(A.layout==x)]
            ax.plot(a.H,a.ok,label=name,color=col,marker=m,ms=5,ls='--' if x=='shuffle' else '-',lw=1.35)
        ax.set(title=f'D = {D} s',xticks=[1500,3000,6000],yticks=[0,25,50,75,100],ylim=(-6,107))
    axes[0,0].legend(loc='lower right',fontsize=8)
    fig.supxlabel(tr('Observation window (s)','Ventana de observación (s)'),fontsize=10)
    fig.supylabel(tr('Success (%)','Éxito (%)'),fontsize=10)
    fig.savefig(folder+'/Fig2.png',dpi=320);plt.close(fig)
    fig,ax=plt.subplots(figsize=(7,3.1),layout='constrained')
    for flag,color,label in [(1,'#086c6e',tr('Met deadline','Cumplió el plazo')),(0,'#b94418',tr('Missed deadline','Incumplió el plazo'))]:
        a=B[B.ok==flag]
        ax.scatter((a.rho-1)*1000,np.minimum(a.t1,6000),s=8,alpha=.5,color=color,label=label,edgecolors='none')
    ax.axvline(0,ls='--',color='#222',lw=1)
    ax.set(xlabel=tr('Estimated radius','Radio estimado')+r'   $10^3(\hat{\rho}-1)$',ylabel=tr('Capped settling time (s)','Tiempo de establecimiento limitado (s)'))
    ax.legend(loc='upper left')
    fig.savefig(folder+'/Fig3.png',dpi=320);plt.close(fig)
