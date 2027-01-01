"""Original unpitched foley, resonant surfaces, rainfall and animal calls. No sample inputs."""
from pathlib import Path
import numpy as np, subprocess,json
r=np.random.default_rng(606)
rate=24000
base=Path(__file__).resolve().parents[2]/'HutorReborn'
cfg=base/'data/atmosphere/sounds.json'
catalog=json.loads(cfg.read_text())
def timeline(length):return np.arange(int(rate*length))/rate
def noise(t,w):
 return np.convolve(r.standard_normal(len(t)),np.ones(w)/np.sqrt(w),mode='same')
def pulse(t,hz):return np.sin(2*np.pi*np.cumsum(np.broadcast_to(hz,t.shape))/rate)
def write(key,a,db,dist=530):
 a=np.asarray(a)*.74/max(abs(a))
 a[:80]*=np.linspace(0,1,80);a[-100:]*=np.linspace(1,0,100)
 p=base/'assets/audio/ambient'/('living_'+key+'.ogg')
 subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar',str(rate),'-ac','1','-i','-','-c:a','libvorbis','-q:a','4',str(p)],input=a.astype('<f4').tobytes(),check=True)
 catalog[key]=dict(files=[p.stem],db=db,distance=dist)
for name,w in [('board',34),('trail',12),('mud',6)]:
 for k in range(2):
  t=timeline(.31);a=np.zeros_like(t)
  for start in [0,.105+r.uniform(0,.025)]:
   u=(t-start).clip(0)
   a+=(noise(t,w)+.3*noise(t,2))*np.exp(-u*27)*(1-np.exp(-u*420))
   if name=='board':a+=1.4*pulse(t,110+20*k)*np.exp(-u*23)*(1-np.exp(-u*700))
   if name=='mud':a+=.46*noise(t,42)*np.exp(-((u-.08)/.06)**2)
  write(name+str(k),a,-15)
 catalog[name]=dict(files=[catalog.pop(name+str(i))['files'][0] for i in range(2)],db=-16,distance=400)
t=timeline(10)
a=(.45*noise(t,2)+noise(t,12)+.4*noise(t,70))*(.94+.14*np.cos(t*1.88))
for i in range(1200):
 k=r.integers(len(t)-1300)
 u=t[:1200]
 a[k:k+1200]+=r.uniform(.3,2.7)*pulse(u,r.uniform(800,4700)*(1+u*3))*np.exp(-u*120)
write('rain',a,-17)
t=timeline(3.5)
a=noise(t,28)*.002
for start,length in [(.27,.54),(1.52,.17),(1.93,.7)]:
 u=(t-start)/length
 env=np.sin(np.pi*u.clip(0,1))**1.35
 f=380+48*np.sin(u*3.25)+3*np.sin(t*41)
 a+=env*(pulse(t,f)+.14*pulse(t,2*f)+.027*noise(t,16))
write('night_animal',a,-24,1300)
for key in ['dishes','brew','dry_herbs','paper','water','crickets']:
 t=timeline(1.55);a=np.zeros_like(t)
 if key in ('dry_herbs','paper'):
  a=(noise(t,3)-noise(t,8)*.22)*np.maximum(0,np.sin(t*11))**2
 elif key=='crickets':
  a=pulse(t,4060+17*np.sin(t*121))*np.maximum(0,np.sin(t*105))**4*np.exp(-((t-.48)/.31)**2)
 else:
  for i in range(3 if key=='dishes' else 28):
   start=r.uniform(0,1.2);u=(t-start).clip(0)
   f=r.uniform(390,900)
   tone=pulse(t,f)+.37*pulse(t,2.7*f) if key=='dishes' else pulse(t,f*(.45+u*6))
   a+=(tone+.2*noise(t,3))*np.exp(-u*(18 if key=='dishes' else 56))*(1-np.exp(-u*900))
  if key=='water':a+=.56*noise(t,10)*np.sin(t*2)**2
 write(key,a,-22 if key!='crickets' else -32,650)
cfg.write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+'\n')
