"""Media checks and visual contract for the standalone branch, after gallery & capture."""
from pathlib import Path
import os,subprocess as sp,json
from PIL import Image,ImageChops
root=Path(__file__).resolve().parents[1]
os.chdir(root.parent)
game=Path('HutorReborn')
art=game/'assets/roots'
sheet=Image.open(art/'hans.png')
assert sheet.size==(1024,1024)
for i in range(8):
    frames=[]
    for j in range(8):
        cell=sheet.crop((128*j,128*i,128*(j+1),128*(i+1)))
        x,y,r,b=cell.getbbox()
        assert x>0 and r<128 and b==87 and y>0
        frames.append(cell.tobytes())
    assert len(set(frames))>=5
for p in sorted(art.glob('*.png')):
    meta=p.with_suffix('.png.import').read_text()
    assert 'compress/mode=0' in meta and 'mipmaps/generate=false' in meta
    if p.stem in ['hans','smoke','halo']:continue
    originals=list((game/'assets/environment').rglob(p.name))
    def matching(q):
        src=Image.open(q).convert('RGBA')
        new=Image.open(p).convert('RGBA')
        return src.size==new.size and ImageChops.difference(src.getchannel('A'),new.getchannel('A')).getbbox() is None
    assert any(matching(q) for q in originals), p
shots=0
for sub in ['original','v4','play']:
    for p in (root/'media'/sub).glob('*.png'):
        im=Image.open(p)
        assert im.size==(960,540) and im.convert('L').getextrema()[1]>64,p
        shots+=1
video='v4/media/play.mp4'
v=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',video]))['streams'][0]
assert 120<=float(v['duration'])<=180 and (v['width'],v['height'])==(960,540)
sp.run(['ffmpeg','-loglevel','error','-xerror','-threads','2','-i',video,'-f','null','-'],check=True)
sp.run(['sha256sum','-c','SHA256SUMS'],cwd=root/'download',check=True)
print(shots,'screenshots, 64 poses, 26 original alpha masks, full decode',v['nb_frames'])
