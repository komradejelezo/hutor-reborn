from pixels import palette, dirs, Image, np
from pathlib import Path
import subprocess
for t in (1,2,3):
    p=Path('sprites')/f'0{t}'
    colors=set(map(tuple,palette(t).data))
    for f in p.glob('*.png'):
        im=Image.open(f)
        assert im.mode=='RGBA'
        for count,rgba in im.getcolors(256):
            assert rgba[3] in (0,255)
            if rgba[3]:assert rgba[:3] in colors
    for name,w,h,n in [('stand',40,56,1),('game',40,56,16),('study',80,120,16)]:
        a=Image.open(p/(name+'.png'))
        assert a.size==(w*n,4*h)
        sizes=[]
        for j,d in enumerate(dirs):
            bucket=set()
            for i in range(n):
                fr=a.crop((w*i,j*h,w*(i+1),h*(j+1)))
                bucket.add(fr.tobytes())
                x,y,r,b=fr.getbbox()
                assert 0<x<r<w and 0<y<b<h,(t,name,i,j,fr.getbbox())
                sizes.append(b-y)
            assert len(bucket)==n
        print(t,name,min(sizes),max(sizes))
    gif=Image.open(f'media/walk-0{t}.gif')
    assert gif.n_frames==16 and gif.info['duration']==50
    for i in range(16):
        gif.seek(i)
        gif.load()
assert Image.open('media/game-1x.png').size==(960,540)
n=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-count_frames','-show_entries','stream=nb_read_frames','-of','csv=p=0','media/walk.mp4'])
assert int(n)==320
print('MP4 frames',int(n))
