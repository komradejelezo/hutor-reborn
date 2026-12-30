"""Deterministic, palette-locked processing of our own Cycles passes."""
import os
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw, ImageFont
os.chdir(Path(__file__).resolve().parents[1])
art=Path('demo/art')
media=Path('media')
build=Path('build')
old=Path('../HutorReborn/assets')
dirs=['down','right','up','left']
N=Image.Resampling.NEAREST
# Shared ramps from the audit. Extra transition shades preserve small forms.
colors="""101419 121719 162026 202d2c 273936 354536 475636 5c663c 777344 928b50 bbaa68
142326 1b3030 203a36 28463b 32503e 416247 567653 71915f 7da56e
19181f 211f26 292831 34343b 454348 596265 687378 849694 aab4a8 d2c8ab
1a232e 24313e 314457 415769 587183 7d939a
221b20 302223 3c2926 4c342a 593d2d 654731 815539 a17a50 bba681 d7b678 fadd99
332b2c 483832 584639 6d5643 866b51 9a825b b08b63
411f25 6d2929 933625 b44b26 da6533 e79a44 ffbd56 ffe397 fff2c7"""
palette=np.array([list(bytes.fromhex(k)) for k in colors.split()],dtype=np.float32)
tree=cKDTree(palette)
def indexed(rgb):
    return palette[tree.query(rgb)[1]].astype('uint8')
def noise(h,w,d,rng):
    return nd.zoom(rng.normal(size=(max(2,h//d),max(2,w//d))), (h/max(2,h//d),w/max(2,w//d)),order=1)
def raster(name,s):
    im=Image.open(build/(name+'.png')).convert('RGBA')
    im=im.resize((im.width//s,im.height//s),Image.Resampling.LANCZOS)
    a=np.asarray(im,dtype=float)
    return a[:,:,:3],a[:,:,3]>117

def sprite(name,hero=False):
    rgb,mask=raster(name,4 if hero else 2)
    blur=nd.gaussian_filter(rgb,(.83,.83,0))
    rgb=rgb+(.62 if hero else .24)*(rgb-blur)
    rgb=rgb*[1.02,.983,1.035]+[0,0,4]
    if hero:rgb=rgb*[1.17,1.14,1.14]
    else:
        h,w=mask.shape
        rng=np.random.default_rng(9)
        rgb+=(noise(h,w,2,rng)*5+noise(h,w,7,rng)*4+noise(h,w,1,rng)*1.35)[:,:,None]
    border=nd.binary_dilation(mask)&~mask
    rgb[border]=[19,20,25]
    pixels=indexed(rgb)
    pixels[~(border|mask)]=0
    return Image.fromarray(np.dstack([pixels,(border|mask).astype('uint8')*255]))

def terrain():
    rgb,mask=raster('terrain',2)
    h,w=mask.shape
    rng=np.random.default_rng(104)
    y,x=np.mgrid[:h,:w]
    t=noise(h,w,42,rng)*.087+noise(h,w,10,rng)*.062+noise(h,w,2,rng)*.072
    t+=.057*noise(h,w,1,rng)
    light=.815+.14*np.cos(x/98+y/60)+t
    light-=.24*(np.minimum(1,abs((x-480)/510)**2+(y-270)**2/115000))
    light-=.27*np.clip(1-y/164,0,1)
    rgb=rgb*light[:,:,None]*[.94,.99,1.04]+[0,5,9]
    return Image.fromarray(indexed(rgb))
def shadow(bg,x,y,w,h,power,color=(8,13,19)):
    yy,xx=np.mgrid[:bg.height,:bg.width]
    a=power*np.exp(-(((xx-x)/w)**2+((yy-y)/h)**2))
    bg.paste(color,(0,0,bg.width,bg.height),Image.fromarray(np.clip(a*255,0,255).astype('uint8')))
def scene():
    ground=terrain()
    ground.save(art/'terrain.png')
    for name in ['pine','well','izba','brush','lantern','fence']:
        sprite(name).save(art/(name+'.png'))
    pine=Image.open(art/'pine.png')
    def detail(name,x,y,scale=1):
        im=Image.open(art/(name+'.png'))
        im=im.resize((int(im.width*scale),int(im.height*scale)),N)
        ground.paste(im,(int(x-im.width/2),int(y-im.height/2)),im)
    # Reuse the same pine as depth layers with atmospheric perspective.
    rng=np.random.default_rng(21)
    def plant(x,y,s,tint,strength):
        p=pine.resize((int(288*s),int(384*s)),N)
        if rng.random()>.5:p=p.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        col=Image.blend(p.convert('RGB'),Image.new('RGB',p.size,tint),strength)
        ground.paste(col,(int(x-144*s),int(y-317*s)),p)
        detail('brush',x,y,s*.78)
    for level in range(3):
        for x in range(-20,1060,93+level*16):
            if 309<x<535: continue
            plant(x,45+level*39+rng.integers(-17,17),.76+level*.12,'#567175',.52-level*.19)
    for x,y,s in [(45,236,1.21),(144,209,.88),(920,229,1.19),(845,181,.76),(69,359,1.22),(955,375,1.1)]:
        shadow(ground,x,y,94,37,.76)
        plant(x,y,s,'#0e1b25',.2)
    # Irregular overlapping pools of warm window light and cool contact shadows.
    for spec in [(363,249,189,57,.88),(312,270,141,33,.97),(292,259,110,16,1),(362,299,48,12,.78),(680,266,71,27,.89),
                 (735,250,76,27,.41),(816,319,94,30,.89),(185,391,116,24,.36),
                 (860,441,160,41,.5),(125,465,124,35,.52),(552,72,116,70,.53)]:
        shadow(ground,*spec)
    for spec in [(243,285,64,34,.26),(364,305,53,23,.31),(314,313,122,56,.09),(329,404,63,36,.51)]:
        shadow(ground,*spec,color=(255,144,51))
    ground=ground.convert('RGBA')
    for name,x,y in [('izba',328,171),('well',672,217),('pine',844,211)]:
        ground.alpha_composite(Image.open(art/(name+'.png')),(x-(192 if name=='izba' else 80 if name=='well' else 144),y-(176 if name=='izba' else 88 if name=='well' else 192)))
    for x,y,w in [(849,339,1.12),(808,335,.74),(167,244,.65),(202,264,.59),(412,301,.51),
                  (235,269,.4),(274,278,.36),(639,277,.36),(711,271,.46),(767,356,.46)]:
        detail('brush',x,y,w)
    for x,y in [(174,379),(762,411)]:
        shadow(ground,x,y+17,110,15,.74)
        detail('fence',x,y)
        for j in [-68,-28,52,94]:
            detail('brush',x+j,y+19,.38)
    detail('lantern',292,355)
    detail('brush',293,396,.49)
    # Low blue mist and edge falloff
    y,x=np.mgrid[:540,:960]
    a=np.asarray(ground.convert('RGB'),dtype=float)
    mist=np.clip((125-y+15*noise(540,960,65,rng))/132,0,1)[:,:,None]*.46
    a=a*(1-mist)+[87,116,120]*mist
    a*=1-.45*np.clip(((x-480)/550)**2+((y-256)/405)**2-.29,0,1)[:,:,None]
    ground=Image.fromarray(indexed(a))
    ground.save(art/'clearing.png')
    ground=Image.new('RGBA',(960,540))
    for x,y,s in [(-35,645,1.1),(110,692,.95),(185,765,1.14),(758,726,.99),(887,684,1.07),(1001,619,1.2)]:
        plant(x,y,s,'#09151b',.63)
    ground.save(art/'foreground.png')

def walks():
    sheet=Image.new('RGBA',(768,384))
    previews=[]
    for row,d in enumerate(dirs):
        frames=[]
        for i in range(8):
            im=sprite(d+str(i),True)
            sheet.paste(im.crop((0,0,96,88)),(96*i,96*row+8))
            frames.append(im)
        previews.append(frames)
    sheet.save(art/'hans.png')
    for i in range(8):
        panel=Image.new('RGB',(256,84),'#536059')
        for row in range(4):
            im=previews[row][i]
            x=row*64+32
            ImageDraw.Draw(panel).ellipse((x-12,64,x+12,71),fill='#24332e')
            panel.paste(im,(x-48,-6),im)
        panel.resize((1024,336),N).save(build/('gif%d.png'%i))
    gif=[Image.open(build/('gif%d.png'%i)) for i in range(8)]
    for j,name in enumerate(dirs+['walk']):
        frames=[im.crop((256*j,0,256*j+256,336)) if j<4 else im for im in gif]
        frames[0].save(media/(name+'.gif'),save_all=True,append_images=frames[1:],loop=0,duration=[80,80,90,80,80,90,80,90])
if __name__=='__main__':
    walks()
    scene()
