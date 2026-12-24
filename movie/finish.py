import film,subprocess as sp
from pathlib import Path
for i in range(len(film.durations)):
 if i not in film.sim:film.encode(i)
Path('join.txt').write_text(''.join(f"file 'clip{i:02}.mp4'\n" for i in range(len(film.durations))))
sp.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i','join.txt','-c','copy','-movflags','+faststart','-metadata','title=Delay assignment and gain scheduling in multi-robot formation control','-metadata','artist=John Petearson Anzola Anzola and Alexander Jimenez-Triana','Movie1.mp4'],check=True)
