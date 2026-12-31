"""Pixel masters, scene assets and clip manifest. Overrides are read last."""
import numpy as np,os,sys,json
from pathlib import Path
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter,median_filter,binary_dilation
from scipy.spatial import cKDTree
root=Path(__file__).resolve().parents[1]
os.chdir(root)
raw=Path('build/raw')
art=Path('demo/art')
art.mkdir(parents=True,exist_ok=True)
people=['hans','wood','smith','elder','guard','wolf','leshy']
clips=[['idle','walk','run','attack','block','hurt','death'],['idle','chop'],['idle','forge'],['idle','bless'],['idle','watch']]+[['idle','advance','strike','fall']]*2
palette="""09070b 100f15 131922 1b2530 253445 324457 466071 638190 849aa0 acc2b7
0f1d20 162725 1b3330 24413a 364e3c 48603e 627745 889745
252a27 2d3731 3e482f 49573b 58623d 706f38 8f8442 a4934b b4a463 c9b475
150e10 24161a 322120 422922 543328 683c2d 784433 8e5038 a76347 bb7651 cf9167 e1ae84 f2cf99
201c21 2c2528 372d2d 413532 504033 5e4c40 725747 876650 9b7959 b38e62 cba878 e3c593
412924 583821 714725 8a5d36 a3743a bf8a41 e7a244 ffb95b ffda73 fcebad
32202a 45242b 602a2c 843129 a3482e c35a2a e77b29 f89333
25262b 353538 444240 535249 676555 79766a 8f8c78 b1a68b d1c9ac
173344 294857 406571 657e83 8ba8a9 637069 4c5e53 63513b 3c3e34
22191a 1a1518 332126 39231f 533d36 604038 834f3d 9f674f b8856b d09d80 f4c49d"""
colors=np.array([list(bytes.fromhex(k)) for k in palette.split()],float)
tree=cKDTree(colors*[1,1.12,.95])
def quant(x):return colors[tree.query(x*[1,1.12,.95])[1]]
def image(a):return Image.fromarray(np.uint8(np.clip(a,0,255)))
def paint(im,size,person=False,portrait=False):
    a=np.array(im.convert('RGBA').resize(size,Image.Resampling.LANCZOS),float)
    mask=a[:,:,3]>124
    x=a[:,:,:3]
    x[~mask]=0
    x=x*.7+median_filter(x,(3,3,1))*.3
    def soft(r):
        return gaussian_filter(x,(r,r,0))/np.maximum(gaussian_filter(mask.astype(float),r)[:,:,None],.01)
    light=x*.97+.53*(x-soft(.89))+.25*(x-soft(3.3))
    if person and not portrait:light=light*1.12+3
    if not person:light=light*.91+np.array([2,4,6])
    layer=np.zeros_like(a)
    layer[mask,:3]=quant(light[mask])
    layer[mask,3]=255
    layer[binary_dilation(mask)&~mask]=[16,14,20,255]
    return image(layer)
def save(im,k,d=art):
    finish=Path('overrides')/(k+'.png')
    if finish.exists():
        fix=Image.open(finish).convert('RGBA')
        assert fix.size==im.size
        im=fix
    im.save(d/(k+'.png'))
def actors():
    info={}
    for j,key in enumerate(people):
        acts=clips[j]
        angles=4 if not j else 1
        info[key]=dict(actions=acts,frames=8,rows=angles,pivot=[64,86],cell=128)
        sheet=Image.new('RGBA',(1024,128*angles*len(acts)))
        for angle in range(angles):
            for i in range(8*len(acts)):
                name=f'{key}-{angle}-{i}' if not j else f'{key}-{i}'
                cell=paint(Image.open(raw/(name+'.png')),(128,128),True)
                sheet.paste(cell,(i%8*128,(angle*len(acts)+i//8)*128))
        save(sheet,key)
        for view,sz in [('face',196),('body',324)]:
            im=paint(Image.open(raw/f'{key}-{view}.png'),(sz,sz),True,True)
            save(im,key+'-'+view,art if view=='face' else Path('sprites'))
    Path('sprites/clips.json').write_text(json.dumps(info,indent=2)+'\n')
def village():
    for p in sorted(raw.glob('*.png')):
        if '-' in p.stem:continue
        im=Image.open(p)
        sz=tuple(round(v/2) for v in im.size)
        im=paint(im,sz)
        save(im.crop(im.getbbox()),p.stem)
    # The V2 engraved originals are deliberately versioned dependencies.
    for path in sorted(Path('../visual-overhaul-v2/sprites').glob('*-etched.png')):
        key=path.stem.split('-')[0]
        im=Image.open(path).convert('RGBA')
        a=np.array(im.crop(im.getbbox()),float)
        x=a[:,:,:3];mask=a[:,:,3]>0
        chroma=x-x.mean(2)[:,:,None]
        x=x-.15*chroma+[1,2,5]
        if key in ['pine','brush']:x=x*[.86,1.13,1.015]+[1,3,3]
        if key=='birch':x=x*[.94,.92,.73]
        a[mask,:3]=quant(x[mask])
        save(image(a),key)
    sw=image(colors.reshape(1,-1,3))
    sw.save('sprites/palette.png')
if __name__=='__main__':
    if 'actors' not in sys.argv:village()
    if 'village' not in sys.argv:actors()
