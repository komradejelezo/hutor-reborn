"""Offline QA for the distribution. Runs the actual Godot project in test and tour modes."""
from pathlib import Path
import subprocess,json,os
from PIL import Image
from hashlib import sha256
os.chdir(Path(__file__).resolve().parents[1])
Path('build').mkdir(exist_ok=True)
run=subprocess.run
def godot(*args):
    log=run(['godot','--headless','--path','demo',*args],text=True,capture_output=True)
    out=log.stdout+log.stderr
    assert log.returncode==0 and 'ERROR:' not in out,out[-2200:]
    return out
run(['sha256sum','-c','REFERENCE.sha256'],check=True)
godot('--import')
for name,n in [('test',30),('tour',1152)]:
    log=godot('--fixed-fps','16','--quit-after',str(n),'--','--'+name)
    Path('build',name+'.log').write_text(log)
    if name=='test':
        assert 'QA '+json.dumps([True]*14) in log
    else:
        for word in ['На колее','Возьми настойку','Изба у колодца','Взята настойка','Наружу','Студёная','Держи клинок','За воротами','Блок','Серый волк повержен','Урон 5','Леший повержен','Лесная тропа свободна','Настойка восстановила силы']:
            assert word in log,word
    print('Godot',name,'OK')
art=Path('demo/art')
count=0
for key,c in json.loads(Path('sprites/clips.json').read_text()).items():
    im=Image.open(art/(key+'.png'))
    n=c['rows']*len(c['actions'])
    assert im.size==(1024,n*128) and c['pivot']==[64,86] and c['frames']==8 and c['cell']==128
    for i in range(n):
        poses=set()
        for j in range(8):
            cell=im.crop((j*128,i*128,j*128+128,i*128+128))
            x,y,r,b=cell.getbbox()
            assert min(x,y)>0 and max(r,b)<128,(key,i,j)
            poses.add(cell.tobytes())
            count+=1
        assert len(poses)>=5,(key,i)
    assert Image.open(art/(key+'-face.png')).size==(196,196)
    assert Image.open('sprites/'+key+'-body.png').size==(324,324)
assert count==352
print('Atlas cells',count)
for png in art.glob('*.png'):
    cfg=png.with_suffix('.png.import').read_text()
    assert 'compress/mode=0' in cfg and 'mipmaps/generate=false' in cfg
    Image.open(png).verify()
hashes=set()
for shot in 'square wood zoom3 interior dusk smith rain wolf leshy dawn return'.split():
    p=Path('media',shot+'.png')
    assert Image.open(p).size==(960,540)
    hashes.add(sha256(p.read_bytes()).digest())
assert len(hashes)==11
for k in ['hans','villagers','forest']:
    gif=Image.open('media/'+k+'.gif')
    assert gif.n_frames==8
    for i in range(8):
        gif.seek(i)
        gif.load()
for k in ['cast','comparison','scale','kit']:Image.open('media/'+k+'.png').verify()
mp4='media/gameplay.mp4'
probe=run(['ffprobe','-v','error','-of','json','-show_streams',mp4],capture_output=True,check=True)
video=json.loads(probe.stdout)['streams'][0]
assert video['width']==960 and video['height']==540 and int(video['nb_frames'])==1152 and float(video['duration'])==72
run(['ffmpeg','-v','error','-xerror','-threads','2','-i',mp4,'-f','null','-'],check=True)
print('Screenshots, boards, GIF and full video decode OK')
