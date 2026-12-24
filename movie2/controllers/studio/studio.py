from controller import Supervisor
from pathlib import Path
import math,json,subprocess,tempfile
s=Supervisor()
n=10 if s.getFromDef('R9') else 5
base=Path(__file__).resolve().parents[2]
out=Path(tempfile.gettempdir())/'timcam';out.mkdir(exist_ok=True)
robots=[s.getFromDef(f'R{i}') for i in range(n)]
cams=[s.getDevice(k) for k in ['main','detail']]
rig=[s.getFromDef(k) for k in ['RIG','CLOSE']]
def aim(i,x,y,d,a):
 c=math.sqrt(.5);u=math.sin(a/2);v=math.cos(a/2);m=math.sqrt(1-(c*v)**2)
 rig[i].getField('rotation').setSFRotation([-c*u/m,c*u/m,c*v/m,2*math.acos(c*v)])
 rig[i].getField('translation').setSFVec3f([x,y-d*math.cos(a),.035+d*math.sin(a)])
s.step(32)
for t,case in enumerate(json.loads((base/f'plan{n}.json').read_text())):
 procs=[]
 for i,cam in enumerate(cams):
  procs.append(subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pixel_format','bgra','-video_size',f'{cam.getWidth()}x{cam.getHeight()}','-framerate','30','-i','-','-an','-c:v','libx264','-threads','2','-preset','ultrafast','-crf','12','-pix_fmt','yuv420p',str(out/f'{n}_{t}_{i}.mp4')],stdin=subprocess.PIPE))
 s.step(32)
 for k in range(3001):
  if k<=600:
   p=[r.getPosition() for r in robots]
   x,y,z=zip(*p)
   a=1.565-.62*min(1,max(0,(k-300)/230))
   d=max(2.45,1.15*(max(x)-min(x)+.35),1.35*(max(y)-min(y)+.35))
   target=[(min(x)+max(x))/2,(min(y)+max(y))/2,d]
   pose=target if not k else [j+.045*(l-j) for j,l in zip(pose,target)]
   aim(0,*pose,a);aim(1,x[0],y[0],.45+.3*min(k/300,1),.52)
   for i,cam in enumerate(cams):
    if not k:cam.enable(32)
    else:
     if k in [5,300,600]:cam.saveImage(str(out/f'{n}_{t}_{i}_{k}.jpg'),93)
     procs[i].stdin.write(cam.getImage())
     if k==600:
      cam.disable();procs[i].stdin.close();procs[i].wait()
  if k<3000 and s.step(32)<0:raise SystemExit
s.step(32)
