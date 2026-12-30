"""Composite linear layers in deterministic order. Store masks for review."""
from earth import *
from functools import lru_cache
from scipy.spatial import cKDTree
N=Image.Resampling.NEAREST
L=Image.Resampling.LANCZOS
names=['etched','natural','cinema']
times=['day','dusk','night']
directions=['down','right','up','left']
@lru_cache(None)
def load(key):
    return Image.open(build/(key+'.png')).convert('RGBA')
def lum(a):
    return a[...,0]*.27+a[...,1]*.58+a[...,2]*.15
def process(im,style,is_person=False):
    rgba=np.asarray(im,float)
    rgb=rgba[:,:,:3]
    alpha=rgba[:,:,3]
    silhouette=alpha>123
    if style==0:
        # Remove isolated speckle before outlining. Occluding edges are shade-side ink.
        if not is_person:
            rgb=rgb*.5+.5*nd.median_filter(rgb,size=(3,3,1))
        rgb=(rgb-68)*1.18+68
        rgb+=.68*(rgb-nd.gaussian_filter(rgb,(.88,.88,0)))
        if not is_person:
            l=lum(rgb)
            rgb[np.roll(l,1,0)>l+43]*=.66
        edge=nd.binary_dilation(silhouette)&~silhouette
        rgb[edge]=[22,21,29]
        alpha=255*(silhouette|edge)
    if style==1:
        rgb=rgb+.58*(rgb-nd.gaussian_filter(rgb,(1.1,1.1,0)))
        alpha=255*silhouette
    if style==2 and is_person:
        alpha=255*silhouette
    return image(np.dstack([rgb,alpha]))

def layout(style):
    rng=random.Random(305)
    img=load('earth').copy()
    depth=Image.new('L',(W,H))
    mask=Image.new('L',(W,H))
    def put(key,x,y,scale=1,tint=None,blend=0,flip=False,tag=0,blur=0):
        raw=load(key)
        im=raw.resize(tuple(round(v*scale/2) for v in raw.size),L)
        if flip:im=im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        if key in ['birch','pine']:
            # Small groups of leaf tips break up the straight canopy edges.
            pen=ImageDraw.Draw(im)
            r=random.Random(3792)
            arr=np.asarray(im)
            yy,xx=np.where((arr[:,:,3]>130)&(np.indices(arr.shape[:2])[0]<im.height*.72))
            for _ in range(len(yy)//19):
                i=r.randrange(len(yy))
                a,b=int(xx[i]),int(yy[i])
                k=tuple(np.clip(arr[b,a,:3]*r.uniform(.78,1.32),0,255).astype('uint8'))+(255,)
                length=r.randint(1,4)
                pen.line((a-length,b+1,a+length,b-1),k,width=r.randint(1,3))
        im=process(im,style)
        if tint:
            c=Image.blend(im.convert('RGB'),Image.new('RGB',im.size,tint),blend)
            c.putalpha(im.getchannel('A'))
            im=c
        if style==2 and blur:im=im.filter(ImageFilter.GaussianBlur(blur))
        dest=(round(x-im.width/2),round(y-im.height/2))
        img.alpha_composite(im,dest)
        box=dest+(dest[0]+im.width,dest[1]+im.height)
        depth.paste(min(255,max(0,round(y*.51+46))),box,im.getchannel('A'))
        mask.paste(tag,box,im.getchannel('A'))
    def shade(x,y,w,h,amount):
        x0,y0=max(0,int(x-2*w)),max(0,int(y-2*h))
        x1,y1=min(W,int(x+2*w)),min(H,int(y+2*h))
        if x0>=x1 or y0>=y1:return
        yy,xx=np.mgrid[y0:y1,x0:x1]
        p=amount*np.exp(-(((xx-x)/w)**2+((yy-y)/h)**2))
        img.paste((13,23,29,255),(x0,y0,x1,y1),image(255*p))
    # Cool aerial perspective. Small distant pines disappear into the wooded pass.
    for level in range(3):
        for x in range(-40,1040,73+level*25):
            y=rng.randint(-123,-94)+level*38
            put('pine',x,y,.78+level*.14,'#749497',.61-.178*level,x%2,blur=2-level*.45)
    for x,y,size in [(14,126,1.2),(158,107,.84),(606,61,.57),(745,105,.92),(901,164,1.22)]:
        shade(x,y,88,20,.68)
        put('pine',x,y-132*size,size,'#17343b',.29,blur=1.15)
    for x in [446,575]:
        shade(x,97,45,14,.82)
        put("brush",x,97,.59,"#304531",.49)
    shade(690,169,116,29,.9)
    put('barn',687,100,.704,'#475452',.12,tag=2)
    shade(111,203,75,27,.69)
    put('birch',118,90,1.05,tag=4)
    shade(348,235,186,48,.9)
    shade(287,262,133,30,.94)
    shade(345,293,62,11,.79)
    put('izba',304,162,.945,tag=1)
    shade(683,324,77,24,.87)
    put('well',680,273,.98,tag=3)
    for x,y,size in [(42,358,1.2),(827,302,1.12),(948,337,1.25),(111,281,.667)]:
        shade(x,y,91,32,.69)
        put('pine',x,y-134*size,size,flip=x%2,tag=5)
        put('brush',x,y-3,.72*size,'#233628',.45)
    for x,y,scale in [(192,268,.62),(232,271,.43),(401,280,.49),(269,277,.315),
                      (610,173,.37),(729,182,.36),(645,327,.32),(718,315,.36),
                      (130,341,.78),(781,349,.62),(741,397,.7),(287,408,.57)]:
        shade(x,y+7,43*scale,9,.72)
        put('brush',x,y,scale,'#253b24',.24)
    for x,y in [(192,387),(811,382)]:
        shade(x,y+22,127,11,.92)
        put('fence',x,y,1.026,flip=x>600)
        for j in [-79,37,55,102]:
            put('brush',x+j,y+19,rng.uniform(.22,.461),'#4c532e',.4)
    for x,y,sz in [(311,364,.9),(587,175,.66)]:
        shade(x,y+47*sz,31,7,.67)
        put('lantern',x,y,sz)
    for x,y,s in [(21,457,1.45),(939,462,1.2),(154,593,1.18),(810,564,1.31),
                  (-34,533,1.41),(331,668,1.15),(660,693,1.35),(992,512,1.22)]:
        put('pine',x,y,s,'#0a1824',.46,flip=x%2,blur=2.1)
    return np.asarray(img.convert('RGB'),float),np.asarray(depth),np.asarray(mask)
if __name__=='__main__':
    for i in range(3):
        rgb,d,m=layout(i)
        image(rgb).save(build/f'layout{i}.png')
        image(m).save(build/f'mask{i}.png')
        image(d).save(build/f'depth{i}.png')
