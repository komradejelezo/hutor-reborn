"""Autumn plates for the original TileSets. All source UVs and alpha stay intact."""
import random,sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy.ndimage import binary_dilation,gaussian_filter
base=Path(__file__).resolve().parents[1]
dest=base/'build/art'
dest.mkdir(exist_ok=True,parents=True)
game=base.parent/'HutorReborn'
src=game/'assets/environment/krivaya_sosna'
def rgba(rgb,alpha):
    return Image.fromarray(np.dstack((np.uint8(np.clip(rgb,0,255)),alpha)))
def tooth(im,r=1):
    return np.array(im.convert('RGB').filter(ImageFilter.GaussianBlur(r)),np.float32)
def leaf(d,x,y,p):
    shade,tint,light=p
    d.line((x-2,y+1,x+1,y+2),shade)
    d.line((x-2,y,x+1,y+1),tint)
    d.line((x-1,y+1,x+1,y),light)
def plate(path,ground=False):
    im=Image.open(path).convert('RGBA')
    a=np.array(im)[:,:,3]
    c=np.array(im.convert('RGB'),np.float32)
    l=(c[:,:,0:1]*.28+c[:,:,1:2]*.57+c[:,:,2:3]*.15)
    dark=np.clip((128-l)/109,0,1)
    rgb=c*.76+l*.24+dark*np.float32([4,10,16])
    rnd=random.Random(101+len(path.stem))
    w,h=im.size
    if ground:
        # Separate the saturated blossoms from the actual path and field colours.
        vivid=np.clip((c[:,:,0]-c[:,:,2]-59)/65,0,1)
        wet=np.clip((c[:,:,0]-c[:,:,1]-10)/25,0,1)
        rgb=rgb*.64+tooth(im,1.3)*.36
        rgb+=dark*np.float32([2,4,10])
        rgb+=wet[:,:,None]*np.float32([-10,-6,2])
        rgb+=vivid[:,:,None]*np.float32([-51,-35,-9])
        if path.stem in ['world_ground','extension_ground']:
            # Multi-scale swathes of dead grass in the original ground UV.
            broad=np.asarray(Image.frombytes('L',(w//58,h//43),rnd.randbytes((w//58)*(h//43))).resize((w,h),Image.Resampling.BILINEAR),np.float32)
            rgb+=((broad-110)/128)[:,:,None]*np.float32([14,6,-4])
        rgb=np.round(rgb/3)*3
        im=rgba(rgb,a)
        d=ImageDraw.Draw(im)
        solid=path.stem in ('world_ground','extension_ground')
        if solid:
            for j in range(w*h//3100):
                u=rnd.randrange(w);v=rnd.randrange(h)
                if wet[v,u]>.5 or a[v,u]<254:continue
                for i in range(rnd.randint(5,17)):
                    x=u+int(rnd.gauss(0,15));y=v+int(rnd.gauss(0,5))
                    if rnd.random()<.52:
                        tone=rnd.choice(['#5d5945','#68614b','#514d40','#8e7c53'])
                        d.line((x-2,y+1,x+1,y-rnd.randint(1,4)),tone)
                    else:leaf(d,x,y,rnd.choice([('#382f2b','#7e4934','#ad7441'),('#413630','#68513a','#877048'),('#4a3930','#a65f39','#c59657')]))
        else:
            # Small, broken reflections inside path silhouettes, never across UV cuts.
            for j in range(w*h//3650):
                x=rnd.randrange(12,w-12);y=rnd.randrange(6,h-6)
                if wet[y,x]<.35 or a[y,x]<222:continue
                u=x if path.stem=='world_overlay' else x//32*32+16
                if path.stem=='new_paths' and y%32 not in range(6,27):continue
                for i in range(-4,5):
                    length=rnd.randrange(8,16)-abs(i)*2
                    if length<1:continue
                    left=u-length+rnd.randint(-1,1)
                    d.line((left,y+i,u+length,y+i),rnd.choice(['#514b43','#54504a','#5d5750','#4a4844']))
                    if not i%4:d.line((left+1,y+i,left+length,y+i),'#716957' if i else '#888577')
    else:
        foliage=path.stem.startswith(('pine','shrub','mixed','crooked','grass','herb_bed','flowers'))
        if foliage:
            green=np.maximum(c[:,:,1]-c[:,:,0],0)[:,:,None]
            rgb+=green*np.float32([.39,-.34,.05])
            rgb+=l*np.float32([.035,-.035,.006])
            if path.stem.startswith(('pine','crooked')):rgb+=np.float32([-5,0,2])
            else:rgb+=np.float32([7,0,-3])
        else:
            # Damp lower logs, silvery exposed edges, occasional oxidised wood.
            wear=np.linspace(0,1,h,dtype=np.float32)[:,None,None]
            rgb+=(c-tooth(im,1.1))*.23+wear*np.float32([-6,-5,-5])
            rgb+=np.clip((l-55)/86,0,1)*np.float32([7,3,-2])
        im=rgba(rgb,a)
    im.putalpha(Image.fromarray(a))
    im.save(dest/path.name)
def hero():
    atlas=Image.new('RGBA',(1024,1024))
    for direction in range(4):
        for j in range(16):
            im=Image.open(base/f'build/poses/{direction}-{j}.png').convert('RGBA').resize((128,128),Image.Resampling.LANCZOS)
            data=np.array(im)
            mask=data[:,:,3]>124
            x=data[:,:,:3].astype(float)
            x[~mask]=0
            bg=gaussian_filter(x,(1,1,0))/np.maximum(gaussian_filter(mask.astype(float),1)[:,:,None],.01)
            x=x*1.18+.66*(x-bg)+[8,6,5]
            x=np.round(x/[8,8,8])*8
            x[binary_dilation(mask)&~mask]=[16,15,19]
            cell=rgba(x,np.uint8(binary_dilation(mask))*255)
            # Preserve motion above the ground, remove sub-pixel variations of the contact foot.
            left,top,right,bottom=cell.getbbox()
            assert 43<bottom-top<56
            atlas.alpha_composite(cell,(j%8*128,(direction*2+j//8)*128+87-bottom))
    atlas.save(dest/'hans.png')
if 'hero' in sys.argv:hero()
else:
    for folder,key in [('surface_polish','world_ground world_overlay common_house_ground garden_ground'),('stage42','extension_ground new_paths')]:
        for k in key.split():plate(src/folder/(k+'.png'),True)
    for k in 'elder_house miller_house herbalist_house carpenter_house crooked_pine pine_0 pine_1 pine_2 pine_3 grass flowers mixed_tree shrub well'.split():
        plate(src/'objects'/(k+'.png'))
    for k in 'inn_body inn_left_wing inn_right_wing abandoned_house herb_bed'.split():plate(src/'stage42'/(k+'.png'))
    plate(src.parent/'visual_fixes_5_3/common_house.png')
