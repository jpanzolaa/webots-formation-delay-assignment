import subprocess as sp, tempfile, json, math, functools, sys, csv
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
tmp=Path(tempfile.gettempdir())/'timcam'
navy='#0a2034';white='#f7fbff';mint='#5ce1c5';gray='#b4cbd9';gold='#ffb256';panel='#16354c'
@functools.lru_cache(None)
def font(sz,b):return ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib' if b else 'segoeui')+'.ttf',sz)
def txt(x,y,s,z=30,c=white,b=False):
 f=font(z,b)
 assert x+f.getlength(s)<=1910,s
 d.text((x,y),s,c,font=f,anchor='lt')
def start(tag,title):
 global im,d
 im=Image.new('RGB',(1920,1080),navy);d=ImageDraw.Draw(im)
 txt(80,48,'SUPPLEMENTARY MOVIE 2      /      WEBOTS R2027a',24,mint,1)
 txt(1510,48,tag,24,gray,1)
 txt(76,102,title,49,white,1)
 d.line((80,179,1840,179),panel,3)
def save(sec):
 im.save(tmp/f'page{seq[0]}.jpg',quality=93)
 seq[0]+=1
 if not preview:
  raw=im.tobytes()
  for _ in range(sec*30):enc.stdin.write(raw)
seq=[0];preview='preview' in sys.argv
if not preview:
 enc=sp.Popen('ffmpeg -loglevel error -y -f rawvideo -pix_fmt rgb24 -s 1920x1080 -r 30 -i - -an -c:v libx264 -threads 6 -preset veryfast -crf 17 -maxrate 3150k -bufsize 6000k -pix_fmt yuv420p -movflags +faststart Movie2.mp4'.split(),stdin=sp.PIPE)
start('01     /     STUDY','Delay assignment and gain scheduling')
txt(80,216,'in multi-robot formation control with relative position measurements',41)
im.paste(Image.open(tmp/'5_0_0_600.jpg').resize((840,630)),(80,330))
txt(980,366,'Differential-drive robots in Webots',42,mint,1)
for j,(name,uni) in enumerate([('John Petearson Anzola Anzola','Fundación Universitaria Los Libertadores'),('Alexander Jimenez-Triana','Universidad Distrital Francisco José de Caldas')]):
 txt(980,495+140*j,name,36,white,1);txt(980,550+140*j,uni,30,gray)
txt(980,850,'Seven illustrative simulations',33,gold,1)
txt(980,905,'Direct camera footage and recorded telemetry',30)
save(10)
start('02     /     METHOD','How to read each run')
im.paste(Image.open(tmp/'5_0_1_5.jpg').resize((800,450)),(80,238))
txt(80,731,'Robot R0   /   tracking camera',36,gold,1)
txt(80,803,'35 mm wheel radius   ·   114 mm track',30)
txt(80,860,'The white stripe marks the front.',30)
txt(80,917,'Colour identifies R0 only. All robots are peers.',29,gray)
for i,(h,l,m) in enumerate([('Time scale','0.5 model s per 32 ms of Webots time.','Each second of video spans 15 model s.'),('Formation error','Aligned RMS as a percentage of its initial value.','The dashed line marks the 1% threshold.'),('Settling test','Cameras show the first 300 model s.','The final 60 s of 1500 must stay below 1%.'),('Plant diagnostics','Contacts count robot samples above 5 mm.','Saturation is the share of scaled motor pairs.')]):
 y=243+i*198;txt(962,y,h,34,mint,1);txt(962,y+58,l,30);txt(962,y+106,m,30,gray)
save(14)
def movie(path,w,h):
 p=sp.Popen(['ffmpeg','-loglevel','error','-threads','2','-i',str(path),'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=sp.PIPE)
 for k in range(600):yield Image.frombytes('RGB',(w,h),p.stdout.read(w*h*3))
 assert p.wait()==0
rows=[]
for n in (5,10):
 for j,(seed,shape,D,pol,group) in enumerate(json.load(open(f'plan{n}.json'))):
  num=len(rows)+1
  a=np.stack([np.load(f'datos/run{n}_{j}_{i}.npy') for i in range(n)])
  rms=a[0,:,3]*100;hits=a[:,:,4].sum(0);sat=a[:,:,5].sum(0)/n*100/np.maximum(np.arange(3001),1)
  tc=(np.flatnonzero(rms>=1)[-1]+1)*.5
  policy=dict(ref='Reference',local='Local statistics',damped='Damped predictor')[pol]
  layout='Grouped' if group else 'Random'
  form=dict(wedge='Wedge',circle='Circle',grid='Rectangle')[shape]
  rows.append([n,form,D,layout,policy,tc if tc<=1440 else 'Miss',rms[-1],int(hits[-1]),sat[-1]])
  print(rows[-1],flush=True)
  start(f'03     /     RUN   0{num}   OF   07',f'{form}    /    {n} robots    /    {policy}')
  txt(80,1000,f'{layout} delays     ·     D = {D} model s     ·     Seed {seed}     ·     '+('1 mm noise per axis' if D==30 else 'No added noise'),28,gray)
  im.paste(Image.new('RGB',(640,434),panel),(1200,550))
  txt(1224,575,'ALIGNED RMS    /    LOG SCALE',22,mint,1)
  def point(k):return (1298+k*.84,660-48*math.log10(max(.01,rms[k])/100))
  for m in range(5):
   y=660+m*48;txt(1213,y-8,['100%','10%','1%','0.1%','≤.01%'][m],20,gold if m==2 else gray)
   if m==2:
    for x in range(1298,1802,18):d.line((x,y,x+9,y),gold,2)
   else:d.line((1298,y,1802,y),'#345268',1)
  for k in range(0,601,200):txt(1290+k*.84,865,str(k//2),19,gray)
  txt(1490,900,'Model seconds',19,gray)
  bg=im.copy()
  frames=[(Image.open(tmp/f'{n}_{j}_{i}_300.jpg') for i in (0,1))] if preview else zip(movie(tmp/f'{n}_{j}_0.mp4',1080,810),movie(tmp/f'{n}_{j}_1.mp4',640,360))
  pts=[]
  for k,(main,detail) in enumerate(frames,1):
   if preview:k=300;pts=[point(l) for l in range(k)]
   im=bg.copy();d=ImageDraw.Draw(im);im.paste(main,(80,185));im.paste(detail,(1200,185))
   d.rectangle((98,202,385,254),navy);txt(115,216,f'{k/2:05.1f}   model s',25,white,1)
   d.rectangle((1216,200,1398,241),navy);txt(1228,210,'R0   /   DETAIL',20,gold,1)
   pts.append(point(k));d.line(pts,mint,4)
   x,y=pts[-1];d.ellipse((x-5,y-5,x+5,y+5),fill=white)
   txt(1680,571,f'{rms[k]:.2f}%' if rms[k]>=.01 else '<0.01%',27,white,1)
   txt(1224,942,f'Contacts    {int(hits[k])}       /       Saturation    {sat[k]:.2f}%',23,white)
   if preview:im.save(tmp/f'test{num}.jpg')
   else:enc.stdin.write(im.tobytes())
  d.rectangle((1200,550,1840,984),panel)
  txt(1230,588,'FULL RECORD    /    1500 MODEL S',26,gray,1)
  txt(1230,669,f'Settled at {tc:g} s' if tc<=1440 else 'Criterion missed',42,mint if tc<=1440 else gold,1)
  for i,l in enumerate([f'Final relative RMS       {rms[-1]:.3f}%' if rms[-1]>=.001 else 'Final relative RMS       <0.001%',f'Contact samples         {int(hits[-1])}',f'Motor saturation        {sat[-1]:.3f}%']):txt(1230,766+i*61,l,30)
  d.rectangle((98,202,636,254),navy);txt(115,216,'Camera held at 300 model s',25,white,1)
  save(6)
start('04     /     OUTCOMES','Which runs met the settling criterion?')
for i,row in enumerate([['N','Target','D (s)','Layout','Feedback','Settling (s)','Final RMS','Contacts']]+rows):
 y=233+i*84
 if i%2:d.rectangle((78,y-20,1840,y+55),panel)
 for l,(x,v) in enumerate(zip([100,205,449,602,860,1230,1460,1685],row)):
  txt(x,y,(f'{v:.3f}%' if v>=.001 else '<0.001%') if i and l==6 else str(v),29,mint if not i or l==5 and v!='Miss' else gold if v=='Miss' else white,not i)
txt(80,946,'Selected examples only. Contact counts include repeated samples. All times are in model seconds.',29,gray)
save(14)
start('05     /     ARCHIVE','Reproduce the simulations')
for i,(h,t) in enumerate([('Study data and numerical analyses','doi.org/10.5281/zenodo.25614193'),('Webots worlds, camera controller and run logs','github.com/jpanzolaa/webots-formation-delay-assignment   /   v1.2.0   /   movie2'),('Scope','These simulations illustrate the controller behaviour. The statistical sample is unchanged.')]):
 txt(80,254+i*207,h,38,mint,1);txt(80,327+i*207,t,35)
txt(80,941,'Project ING-63-26    /    Fundación Universitaria Los Libertadores and Universidad Distrital Francisco José de Caldas',26,gray)
save(10)
with open('outcomes.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('N shape D layout policy settling_s final_RMS_pct contact_samples saturation_pct'.split());w.writerows(rows)
if not preview:enc.stdin.close();assert enc.wait()==0

