"""Movie 1. Run after replay.py. Renders measured and recomputed coordinates."""
import numpy as np,pandas as pd,math,sys,subprocess as sp,os,time
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
N='#102942';M='#486177';A='#00796E';B='#AD4925';G='#DAE4EA';W='#FFFFFF';BG='#F4F7FA';H='#2F60A7';L='#E2F3EE';O='#FBEDE3'
colors=[A,B];lights=[L,O]
@lru_cache(None)
def font(z,b):
 return ImageFont.truetype('C:/Windows/Fonts/'+['segoeui','segoeuib','consolab','seguisb'][b]+'.ttf',z)
def tx(x,y,s,z=21,c=N,b=0,an='lm',width=None):
 s=str(s)
 if width:
    while font(z,b).getlength(s)>width:z-=1
 D.text((x,y),s,font=font(z,b),fill=c,anchor=an)
def line(points,c=G,w=1):D.line(points,fill=c,width=w,joint='curve')
def box(x,y,r,h,col=W,rad=14,edge=None):D.rounded_rectangle((x,y,x+r,y+h),rad,fill=col,outline=edge,width=1)
def dot(x,y,r,col):D.ellipse((x-r,y-r,x+r,y+r),fill=col)
def mix(a,b,p):
 a,b=[bytes.fromhex(k[1:]) for k in (a,b)];return tuple(int(x+(y-x)*p) for x,y in zip(a,b))
def sat(t):return min(1,max(0,t))
def ease(t):
 t=sat(t);return t*t*(3-2*t)
def init():
 global I,D
 I=Image.new('RGB',(1280,720),BG);D=ImageDraw.Draw(I)
def head(i,name,title,sub):
 tx(44,30,'MOVIE 1     /     '+name.upper(),16,A,1)
 tx(44,73,title,35,N,1,width=1180)
 tx(44,119,sub,21,M,width=1180)
 line([(44,148),(1236,148)],G,2)
def foot(i,t):
 line([(44,668),(1236,668)],G)
 tx(44,688,'ANZOLA ANZOLA  &  JIMENEZ-TRIANA     /     MULTI-ROBOT FORMATION CONTROL',14,M,1)
 tx(1236,688,f'{i+1:02d}   /   {len(durations):02d}',16,M,2,'rm')
 line([(0,717),(int(1280*(sum(durations[:i])+t)/sum(durations)),717)],A,6)
def notes(s):tx(640,639,s,21,N,3,'mm',1175)
def points(a,x,y,scale):return [(x+z.real*scale,y-z.imag*scale) for z in a]
def shape(q,x,y,scale,col,r=8):
 p=points(q,x,y,scale)
 for a,b in zip(p,p[1:]):
    if math.dist(a,b)<scale*3:line([a,b],mix(W,col,.29),2)
 for xx,yy in p:
    dot(xx,yy,r+2,W);dot(xx,yy,r,col)
def get(k):
 with np.load(k+'.npz') as f:return dict(f)
records={k:get(k) for k in ['50_0','50_2','55_0','55_2','local','damped','wheel5','wheel10']}
templates=np.load('../revision2/datos/long10.npz')['targets']
durations=[8,11,13,26,26,15,14,18,13,21,12,10]
sim={
 3:('50_0','50_2',3000,'A 50 s delay bound changes the settling time','Reference feedback    /    10 agents    /    Wedge    /    Seed 82002    /    Same 90 directed link delays','Random assignment','Sorted receiver blocks','Both runs settle, but only the random layout meets the 1,500 s window.'),
 4:('55_0','55_2',6000,'At 55 s, the two responses separate','Reference feedback    /    10 agents    /    Wedge    /    Seed 82002    /    Same initial positions','Random assignment','Sorted receiver blocks','The sorted layout still exceeds the tolerance at 6,000 s.'),
 7:('local','damped',300,'What does prediction cost?','Random assignment    /    20 agents    /    Circle    /    Seed 82001    /    D = 55 s    /    First 300 s shown','Tuned local feedback','Damped prediction','Prediction settles sooner in this trial. Its integrated squared speed is higher.'),
 9:('wheel5','wheel10',500,'From point agents to motorised robots','Webots pose replay    /    Wedge    /    Reference feedback    /    D = 30 s    /    Seed 94001    /    1 mm noise per axis','5 robots','10 robots','At 1,500 s the five-robot run passed and the ten-robot run missed the deadline.')}
def modeltime(i,t):
 h=sim[i][2];u=sat((t-1)/(durations[i]-5))
 if i in (3,4):return np.interp(u,[0,.33,.58,1],[0,235,780,h])
 return h*u
def chart(x,a,end,col):
 xx=x+68;y=497;w=495
 vals=a['e'][:end*2+1]
 for v in range(4):
    yy=y+34*v
    line([(xx,yy),(xx+w,yy)],G)
    tx(xx-10,yy,['100','10','1','0.1'][v],15,M,2,'rm')
 for k in range(5):
    j=xx+w*k/4
    tx(j,611,f'{end*k/4:g}',14,M,2,'mm')
 for j in range(xx,xx+w,10):line([(j,y+68),(j+6,y+68)],'#849A98',2)
 D.rectangle((xx,y+69,xx+w,y+102),fill='#EDF7F3')
def curve(a,end,col):
 s=3;im=Image.new('RGBA',(496*s,107*s));d=ImageDraw.Draw(im)
 e=a['e'][:end*2+1]
 p=np.column_stack([np.linspace(0,495*s,len(e)),(2+np.minimum(3,-np.log10(np.maximum(e,.001)))*34)*s])
 d.line(list(map(tuple,p)),fill=col,width=6)
 return im.resize((496,107),Image.Resampling.LANCZOS)
def panel(i):
 init();n1,n2,h,title,sub,l,r,last=sim[i]
 head(i,'Paired trajectories' if i!=9 else 'Differential drive',title,sub)
 for j,(key,label) in enumerate([(n1,l),(n2,r)]):
    x=44+604*j;col=colors[j];a=records[key]
    box(x,162,588,460,W,14,G)
    box(x+17,180,6,23,col,3);tx(x+34,190,label,22,N,1)
    box(x+16,217,359,245,'#F2F6F8',8)
    for xx in range(-5,6):line([(x+195+xx*28,221),(x+195+xx*28,458)],'#E3EBF0')
    for yy in range(-4,5):line([(x+20,340+yy*28),(x+371,340+yy*28)],'#E3EBF0')
    tx(x+392,233,'RELATIVE RMS',15,M,1)
    tx(x+392,314,'Error per agent',16,M,3)
    tx(x+392,393,'Target shape',16,M,3)
    shape(a['c'],x+472,432,8,col,3)
    tx(x+17,478,'RMS error (%)    /    log scale',15,M,3)
    tx(x+565,478,'Model time (s)',15,M,3,'rm')
    chart(x,a,h,col)
 return I.copy(),[curve(records[k],h,c) for k,c in zip([n1,n2],colors)]
@lru_cache(None)
def sprite(j,ang):
 s=4;im=Image.new('RGBA',(32*s,32*s));d=ImageDraw.Draw(im)
 for x,y,w,h,c in [(7,5,18,7,N),(7,20,18,7,N),(5,9,22,14,colors[j]),(7,10,14,3,lights[j]),(21,11,4,10,W)]:
    d.rounded_rectangle((x*s,y*s,(x+w)*s,(y+h)*s),s*2,fill=c)
 return im.rotate(ang,resample=Image.Resampling.BICUBIC).resize((22,22),Image.Resampling.LANCZOS)
def show(i,t,static):
 global I,D
 I=static[0].copy();D=ImageDraw.Draw(I)
 k1,k2,h,*_=sim[i];tt=modeltime(i,t);k=int(round(tt*2));done=t>=durations[i]-4
 tx(1236,30,f'MODEL TIME   {k*.5:7.1f} s',18,N,2,'rm')
 for j,key in enumerate((k1,k2)):
    x=44+j*604;col=colors[j];a=records[key];q=a['q'][k];goal=a['goal'][k];e=a['e'][k]
    tx(x+566,191,'WHEEL MODEL' if i==9 else 'KINEMATIC',14,M,1,'rm')
    center=q.mean();scale=10+ease((tt-60)/120)*(10 if i in [7,9] else 10)
    scale=min(scale,110/max(abs((q-center).imag)),166/max(abs((q-center).real)))
    def coords(z):return points(z-center,x+195,340,scale)
    P=coords(q);T=coords(goal)
    for b,(u,v) in enumerate(T):
        line([P[b],(u,v)],'#B8C9D2',1)
        D.ellipse((u-6,v-6,u+6,v+6),outline='#758A99',width=2)
    for b,(u,v) in enumerate(P):
        trail=coords(a['q'][max(k-76,0):k+1:3,b])
        trail=[(max(x+18,min(x+372,xx)),max(221,min(458,yy))) for xx,yy in trail]
        if len(trail)>1:line(trail,mix(W,col,.46),2)
    for b,(u,v) in enumerate(P):
        if i==9:
            o=a['o'][k,b];r=sprite(j,round(np.angle(o,deg=True)/5)*5);I.paste(r,(round(u-11-4*o.real),round(v-11+4*o.imag)),r)
            dot(u,v,2,W)
        else:
            rad=4 if i==7 else 6
            dot(u+1,v+2,rad+1,'#BCCCD3');dot(u,v,rad+1,W);dot(u,v,rad,col)
    tx(x+392,271,f'{100*e:.2f}%' if e>=.0001 else '<0.01%',30,col,2)
    w=168/len(q)
    for b,v in enumerate(abs(q-goal)):
        u=x+392+b*w
        D.rectangle((u,335,u+w-2,373),fill='#EDF1F5')
        height=38*min(1,v/10)
        if height>0.5:D.rectangle((u,373-height,u+w-2,373),fill=col)
    width=round(495*k/(2*h))
    a1=static[1][j].crop((0,0,width+1,107));I.paste(a1,(x+68,495),a1)
    dot(x+68+width,497+min(3,-math.log10(max(e,.001)))*34,4,col)
 if done:notes(sim[i][-1])
 else:notes('Rings show the aligned target. The green band marks errors below 1% of the initial RMS.' if i!=9 else 'White dots mark the tracking points. Robot bodies are enlarged for visibility.')
def encode(i):
 fps=25;name=f'clip{i:02}.mp4'
 p=sp.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','25','-i','-','-an','-c:v','libx264','-threads','4','-preset','veryfast','-crf','16','-pix_fmt','yuv420p',name],stdin=sp.PIPE)
 static=panel(i) if i in sim else None
 for k in range(durations[i]*fps):
    t=k/fps
    if i in sim:show(i,t,static)
    else:scene(i,t)
    foot(i,t)
    if k==int((durations[i]-2)*25):I.save(f'proof{i}.png')
    p.stdin.write(I.tobytes())
 p.stdin.close();assert p.wait()==0
 print(i,name,os.path.getsize(name),flush=True)
S=pd.read_csv('../revision2/datos/joined.csv')
Z=pd.read_csv('../revision2/datos/horizon_summary.csv')
def reveal(x,y,v,t,title,desc,col=A):
 box(x,y,372,182,W,12,G)
 tx(x+24,y+30,title,16,M,1)
 tx(x+24,y+89,v,44,col,1,width=326)
 tx(x+24,y+143,desc,18,N,3,width=325)
def scene(i,t):
 init()
 if i==0:
    box(44,46,290,37,L,9);tx(189,64,'SUPPLEMENTARY MOVIE  1',17,A,1,'mm')
    tx(48,159,'Delay assignment and gain scheduling',48,N,1)
    tx(48,218,'in multi-robot formation control',48,N,1)
    tx(48,277,'with relative position measurements',48,N,1)
    tx(50,359,'John Petearson Anzola Anzola   ·   Alexander Jimenez-Triana',25,M,3)
    tx(50,408,'Webots R2027a    /    Simulation study',21,A,1)
    for j in range(3):
        q=templates[j];s=ease((t-.55*j)/4.4)
        z=q*s+(1-s)*records['50_0']['q'][0]*.65
        shape(z,235+j*402,544,18,[A,H,B][j],7)
        tx(235+j*402,632,['Wedge','Circle','Grid'][j],18,M,1,'mm')
 elif i==1:
    head(i,'Experimental design','Can the same delays produce different outcomes?','Agents use delayed relative positions to form a labelled shape. Translation and rotation are free.')
    for j,kind in enumerate(['Wedge','Circle','Grid']):
        x=44+j*402;box(x,176,388,295,W,14,G)
        tx(x+194,205,kind,22,N,1,'mm')
        z=templates[j];p=ease((t-1)/5)
        q=records['50_0']['q'][0]*.55*(1-p)+z*p
        for u,v in points(z,x+194,342,20):D.ellipse((u-10,v-10,u+10,v+10),outline=G,width=2)
        shape(q,x+194,342,20,[A,H,B][j],7)
    for j,(num,lbl) in enumerate([('5, 10, 20, 40','agents per team'),('100','paired seeds'),('0.5 s','model time step')]):
        tx(238+j*402,524,num,32,N,1,'mm');tx(238+j*402,566,lbl,20,M,0,'mm')
    notes('Success requires aligned RMS error below 1% of its initial value for at least the final 60 model seconds.')
 elif i==2:
    head(i,'Link assignment','Which receiver gets the oldest measurements?','Each row is a receiver. Each column is a sender. The grey diagonal excludes self-links.')
    for j,key in enumerate(['50_0','50_2']):
        x=44+604*j;box(x,165,588,419,W,14,G);mat=records[key]['L']
        tx(x+24,196,['Random assignment','Sorted receiver blocks'][j],23,colors[j],1)
        tx(x+175,233,'Sender',16,M,3,'mm');tx(x+452,233,'Row mean',16,M,3,'mm')
        row=min(9,int(t*.95))
        for ii in range(10):
            yy=253+ii*30
            if ii==row:box(x+8,yy-1,571,30,'#DFE9F4',5)
            tx(x+32,yy+13,ii+1,15,N,2,'mm')
            for jj in range(10):
                v=mat[ii,jj];c=mix('#BAE8DE','#10325B',sat((v-30)/20)) if ii!=jj else '#EBEFF3'
                box(x+53+jj*30,yy,27,27,c,3)
            v=mat[ii].sum()/9
            box(x+370,yy+6,115,15,'#EAF0F5',3)
            box(x+370,yy+6,115*(v-30)/20,15,colors[j],3)
            tx(x+568,yy+13,f'{v:.1f} s',16,N,2,'rm')
    tx(432,607,'30 s',16,M,2,'rm')
    for j in range(376):line([(452+j,600),(452+j,614)],mix('#BAE8DE','#10325B',j/375))
    tx(846,607,'50 s',16,M,2)
    notes('Same 90 delays, same 40 s mean. Only the assignment to directed links changes.')
 elif i==5:
    head(i,'Monte Carlo','The observation window changes the conclusion','Reference controller    /    100 seeds × 4 team sizes × 3 shapes = 1,200 trials per point')
    for j,d in enumerate([50,55]):
        x=44+604*j;box(x,172,588,406,W,14,G)
        tx(x+24,205,f'Delay bound   {d} s',24,N,1)
        for m,h in enumerate([1500,3000,6000]):
            y=264+m*110;tx(x+24,y+17,f'{h:,} s',18,M,2)
            for k,name in enumerate(['random','sorted']):
                v=Z[(Z.D==d)&(Z.H==h)&(Z.layout==name)].ok.iloc[0];a=ease((t-1-m*2.3)/1.6)
                yy=y-14+k*35
                box(x+125,yy,328,25,lights[k],4)
                if a*v>.1:box(x+125,yy,328*v*a/100,25,colors[k],4)
                if a==1:tx(x+564,yy+12,f'{v:.2f}%',20,colors[k],2,'rm')
    for k,label in enumerate(['Random assignment','Sorted receiver blocks']):
        dot(382+285*k,604,6,colors[k]);tx(398+285*k,604,label,18,N,3)
    notes('At 50 s the gap disappears. At 55 s the longer window reveals a 93.25 percentage point gap.')
 elif i==6:
    head(i,'Local spectral analysis','Slow decay can look like failure','1,920 sampled linear models    /    5 and 10 agents    /    Three rigid modes removed    /    Horizon 6,000 s')
    box(44,172,763,429,W,14,G)
    tx(71,199,'Capped settling time (model s)',18,N,1)
    for l in [0,1500,3000,4500,6000]:
        y=524-l/21;line([(126,y),(772,y)],G);tx(113,y,f'{l:,}',15,M,2,'rm')
    def xx(r):return 126+(r-.9965)*154000
    for l in [.997,.998,.999,1]:
        x=xx(l);line([(x,228),(x,524)],N if l==1 else G,2 if l==1 else 1)
        tx(x,544,f'{l:.3f}',15,M,2,'mm')
    tx(446,577,'Estimated spectral radius',17,M,3,'mm')
    sel=S.iloc[:int(len(S)*sat((t-.4)/6))]
    for r,tc,ok in zip(sel.rho,sel.t1,sel.ok):dot(xx(r),524-min(tc,6000)/21,2,A if ok else B)
    for k,label in enumerate(['Met deadline','Missed deadline']):
        dot(492+142*k,200,5,colors[k]);tx(505+142*k,200,label,15,M,3)
    reveal(845,178,'160 / 160',t,'ESTIMATED RADIUS ABOVE 1','missed the 6,000 s deadline',B)
    reveal(845,386,'237 / 1,760',t,'ESTIMATED RADIUS BELOW 1','also missed the deadline',N)
    notes('Spearman correlation = 0.950. Local modes help explain timing, but cannot guarantee global convergence.')
 elif i==8:
    head(i,'Independent static test','Faster settling requires more control effort here','14,400 static trajectories per policy    /    Six delay bounds    /    Two assignments    /    100 paired seeds')
    for j,(title,values,unit) in enumerate([('Mean settling time',[163.55434,146.51219],'model s'),('Integrated squared speed',[.535194,.808499],'units²/s per agent')]):
        x=44+604*j;box(x,180,588,392,W,14,G);tx(x+26,218,title,24,N,1);tx(x+26,253,unit,17,M)
        for k,v in enumerate(values):
            y=300+92*k;a=ease((t-.65*k-.45*j)/2.1)
            tx(x+26,y,['Tuned local','Damped prediction'][k],20,M,3)
            box(x+26,y+25,400,30,lights[k],6)
            if a>0:box(x+26,y+25,a*400*v/max(values),30,colors[k],6)
            tx(x+555,y+40,f'{v:.2f}' if not j else f'{v:.3f}',23,colors[k],2,'rm')
        tx(x+26,515,['10.42% less time','51.07% more effort'][j],29,N,1)
    notes('At the smallest bound, 15 s, tuned local feedback was faster. Effort measures control demand, not energy.')
 elif i==10:
    head(i,'Transfer check','What changes when the robots have wheels?','Wedge    /    D = 30 s    /    Four starts per size × four policies    /    1 mm noise in the noisy models')
    box(44,180,1192,385,W,14,G)
    for j,s in enumerate(['Simulated plant','5 agents','10 agents','Combined']):tx([76,693,899,1110][j],222,s,21,M,1,'lm' if not j else 'mm')
    for k,lab in enumerate(['Ideal point model','Noisy point model','Noisy differential drive','Motorised Webots robots']):
        y=282+75*k;line([(72,y-34),(1205,y-34)],G)
        tx(76,y,lab,23,N,1 if k==3 else 0)
        if t>.5+k*1.2:
            for j,x in enumerate([693,899,1110]):
                v=[16,4 if k==3 else 16,20 if k==3 else 32][j];total=32 if j==2 else 16
                box(x-76,y-22,152,45,L if v==total else O,7)
                tx(x,y,f'{v} / {total}',23,A if v==total else B,2,'mm')
    tx(640,597,'All 12 failures and 8 successes showed contact points above 5 mm.',21,M,3,'mm')
    notes('Four starts per size cannot isolate the cause of failure. All trials are simulations.')
 elif i==11:
    tx(61,68,'SUPPLEMENTARY MOVIE 1     /     REPRODUCIBILITY',18,A,1)
    tx(58,159,'Report the delay assignment',47,N,1)
    tx(58,221,'and the settling deadline together.',47,N,1)
    tx(62,304,'Kinematic trajectories replay the archived model and inputs.',23,M)
    tx(62,344,'Wheel animations use positions and headings recorded in Webots.',23,M)
    tx(62,384,'No physical robots were tested. Playback is accelerated.',23,M)
    box(52,452,1176,157,W,13,G)
    tx(79,485,'CODE AND EXPERIMENTAL DATA    /    VERSION 1.0.1',16,A,1)
    tx(79,532,'doi.org/10.5281/zenodo.25614193',31,N,1)
    tx(79,576,'github.com/jpanzolaa/webots-formation-delay-assignment',20,M,2)
if __name__=='__main__':
 for i in range(len(durations)):
    if i not in sim:encode(i)
