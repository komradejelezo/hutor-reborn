"""Palette-locked, hard-alpha pixel masters and 1:1 game scale studies."""
import os
from pathlib import Path
from functools import lru_cache
import numpy as np
from PIL import Image, ImageFilter
from scipy.ndimage import gaussian_filter, binary_dilation, binary_erosion, median_filter
from scipy.spatial import cKDTree
os.chdir(Path(__file__).resolve().parents[1])
hero=Path('../HutorReborn/assets/characters/hans/frames')
dirs=['front','right','back','left']
# Tone targets for cold cloth, worn leather, warm skin and metal.
ramps=[
    '080508 151216 221e21 342d2f 4a4041 695753 23110d 472419 743e25 9e6240 d09161 f9d49e',
    '100b0e 1b181b 2c2628 3d3638 584c4b 341910 573021 854b31 b47751 e7b283',
    '100d13 1c1716 252123 2c2320 3d3030 514243 735d54 171011 2b1612 3b211a 4d281b 623420 8e5139 b46840 cc8260 ecc395 e2a166 e6b59b'
]
@lru_cache(None)
def samples():
    blocks=[]
    for f in sorted(hero.glob('*.png')):
        a=np.asarray(Image.open(f).convert('RGBA'))[::6,::6]
        blocks.append(a[a[:,:,3]==255,:3])
    return cKDTree(np.concatenate(blocks))
@lru_cache(None)
def palette(tier):
    anchors=np.array([list(bytes.fromhex(v)) for r in ramps[:tier] for v in r.split()])
    colors=samples().data[samples().query(anchors)[1]]
    return cKDTree(colors)
def finish(im,tier,h,portrait=False):
    w=round(im.width*h/im.height)
    a=np.asarray(im.resize((w,h),Image.Resampling.LANCZOS)).astype(float)
    mask=a[:,:,3]>=126
    if not portrait and h>=90:
        # Avoid stray single-pixel flecks on the outer edge of the sleeves.
        band=slice(h//4,h//2)
        mask[band]&=binary_dilation(binary_erosion(mask))[band]
    rgb=a[:,:,:3]
    # Suppress isolated Monte Carlo flecks, keep high-contrast material boundaries.
    soft=median_filter(rgb,(3,3,1))
    rgb=rgb*.78+soft*.22
    rgb[~mask]=0
    # Local contrast at the scale of a leather strap and a single stitch.
    def blur(radius):
        return gaussian_filter(rgb,(radius,radius,0))/np.maximum(.01,gaussian_filter(mask.astype(float),radius)[:,:,None])
    warm=np.clip((rgb[:,:,0]-rgb[:,:,2]-14)/50,0,1)
    pigment=rgb*(.89+.04*warm[:,:,None]) + .53*(rgb-blur(.83))+.38*(rgb-blur(h*.029))
    pigment+=np.minimum(rgb,70)*np.array([.025,.057,.072])
    pigment+=np.clip((rgb-80)*.13,0,18)
    if h<=56:
        pigment+=.21*rgb
    if portrait:
        # Occlusion from the travelling hood across the brow and neck.
        y,x=np.mgrid[0:h,0:w]/h
        shadow=.28*np.exp(-((y-.383)/.077)**2)+.37*np.exp(-((y-.637)/.053)**2)
        pigment*=1-shadow[:,:,None]*warm[:,:,None]
    pal=palette(tier)
    out=np.zeros((h,w,4),np.uint8)
    edge=binary_dilation(mask)&~mask
    out[edge,:3]=pal.data[0]
    out[mask|edge,3]=255
    out[mask,:3]=pal.data[pal.query(pigment[mask])[1]]
    return Image.fromarray(out)
def sprite(tier,d,i=None,h=None):
    suffix='' if i is None else f'-{i}'
    return finish(Image.open(f'build/{tier}-{d}{suffix}.png'),tier,
                  h or (96,192,384)[tier-1],d=='face')
def export(tier):
    dest=Path('sprites')/f'0{tier}'
    dest.mkdir(exist_ok=True)
    for d in dirs+['angle','face']:
        im=sprite(tier,d)
        im.save(dest/(d+'.png'))
    for name,w,h,count in [('study',80,120,16),('game',40,56,16),('stand',40,56,1)]:
        atlas=Image.new('RGBA',(count*w,4*h))
        for j,d in enumerate(dirs):
            for i in range(count):
                im=sprite(tier,d,i if count>1 else None,h-2 if h==56 else h)
                atlas.paste(im,(i*w+(w-im.width)//2,j*h+(h-im.height)//2))
        atlas.save(dest/(name+'.png'))
if __name__=='__main__':
    for t in (1,2,3):export(t)
