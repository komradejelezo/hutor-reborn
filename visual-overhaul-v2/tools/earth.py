"""Pixel clusters painted on a 960 x 540 grid. Coordinates and seeds are shared by the nine passes."""
from pathlib import Path
import os,math,random
import numpy as np
from scipy import ndimage as nd
from PIL import Image,ImageDraw,ImageFilter
root=Path(__file__).resolve().parents[1]
os.chdir(root)
build=Path('build')
media=Path('media')
art=Path('demo/art')
W,H=960,540
Y,X=np.mgrid[:H,:W]
def image(a):
    return Image.fromarray(np.clip(a,0,255).astype('uint8'))
def sat(a):
    return np.clip(a,0,1)
def noise(sx,sy,seed):
    r=np.random.default_rng(seed)
    return nd.zoom(r.normal(size=(H//sy,W//sx)),(H/(H//sy),W/(W//sx)),order=1)
def cloud(x,y,a,b):
    return np.exp(-(((X-x)/a)**2+((Y-y)/b)**2))
def path(y):
    return 531+44*np.sin((y-172)/77)+19*np.sin(y/37)
def landscape():
    rng=random.Random(332)
    R=rng.randint
    C=rng.choice
    broad=noise(38,19,810)
    mid=noise(11,6,12)
    fine=noise(4,2,91)
    grit=noise(2,1,711)
    r=X-path(Y)
    d=np.abs(r)-53+13*np.cos(Y/37)
    turn=np.hypot(np.maximum(0,abs(X-511)-157)*.63,Y-313-16*np.cos((X-474)/82))-27
    fork=np.hypot(np.maximum(0,abs(X-614)-51)*.68,Y-198-.31*(X-619))-17
    margin=np.minimum(np.minimum(d,turn),fork)+broad*5+mid*4+fine*1.9+grit*.69
    # Build clusters of exposed clay, worn grass and wet seams from broad to small.
    cuts=np.abs(np.abs(r+mid*1.37)-31)
    wheel=sat((3.7-cuts)/3.3)*sat((1-broad*.3))*sat((d+51)/9)
    cross=sat((2-abs(np.abs(Y-315-15*np.cos((X-474)/82)+mid)-14))/2)*(turn<0)
    softness=sat(margin/-25)
    v=(broad*5+mid*3+fine*2.7+grit*1.8+softness*9).astype(float)
    clay=[122,89,62]+(v-(wheel+cross)*19)[:,:,None]*[1.07,1,.86]
    shade=nd.gaussian_filter((margin>0).astype(float),5)
    grass=np.array([83,99,46])+(v+mid*3+broad*6)[:,:,None]*[1.25,1,.5]
    grass+=np.maximum(0,noise(96,62,43))[:,:,None]*[23,7,0]
    img=image(np.where((margin>0)[:,:,None],grass,clay)-shade[:,:,None]*[9,8,2])
    pen=ImageDraw.Draw(img)
    def line(x,y,l,c):pen.line((x,y,x+l-1,y),fill=c)
    def stone(x,y,r,k):
        h=max(1,int(r*.59))
        line(x-r,y+1,2*r+4,'#463a30')
        pen.polygon([(x-r,y),(x-r+1,y-h),(x+r//2,y-h-1),(x+r,y-1),(x+r-1,y+1),(x-r+2,y+1)],k)
        line(x-r+1,y-h,r+1,C(['#ad9570','#b39f81','#96835f']))
        if r>4: line(x-r+1,y,2*r-2,'#655446')
    for i in range(7800):
        x,y=R(1,958),R(0,539)
        m=margin[y,x]
        if m>2:continue
        if R(0,10):line(x,y,R(1,6),C(['#956f50','#986f4a','#705035','#af895d','#674932']))
        else: stone(x,y,R(1,4),C(['#856d54','#785b45','#917453']))
    # Groups of slate pavers, broken edges and rainwater.
    for cx,cy in [(359,320),(640,311),(577,218),(420,331),(621,331)]:
        for j in range(19):
            stone(cx+R(-32,31),cy+R(-10,11),R(3,10),C(['#847461','#827466','#776351']))
    for cx,cy,w in [(463,482,34),(555,283,17),(502,398,12),(570,128,27),(615,309,16)]:
        for j in range(14):
            l=R(3,w)
            x,y=cx+R(-9,9),cy+R(-5,5)
            pen.ellipse((x-l,y-2,x+l,y+2),fill='#645445')
            line(x-l+1,y,l*2-2,'#69787a')
            line(x-l+1,y+1,R(1,l),C(['#8c9285','#b2aa93']))
    # Broad islands of blades. A single patch has one coherent warm/cool ramp.
    for i in range(3100):
        x,y=R(0,959),R(0,539)
        if margin[y,x]<R(-9,9): continue
        bright=mid[y,x]+broad[y,x]*.7+R(-1,1)
        colors=('#384728','#637432','#919246') if bright>0 else ('#32442b','#465a2f','#6a7b3a')
        for j in range(R(4,15)):
            a,b=x+R(-14,14),y+R(-5,5)
            h=R(2,6)
            line(a-2,b,4,colors[0])
            pen.polygon([(a-3,b-h+1),(a,b-1),(a+1,b-h),(a+1,b-1),(a+4,b-h+1),(a+1,b)],fill=colors[1])
            if not R(0,2):pen.line((a,b-2,a+1,b-h),fill=colors[2])
    # Ferns with paired leaflets and small yarrow blooms.
    for i in range(194):
        x,y=R(5,953),R(80,539)
        if margin[y,x]<4:continue
        k=C(['#e5d497','#da762b','#b33619','#e0b13b'])
        for j in range(R(4,10)):
            a,b=x+R(-17,17),y+R(-7,7)
            h=R(5,13)
            pen.line((a,b,a-2,b-h),fill='#354126')
            for n in range(1,h,3):
                line(a-4,b-n,3,'#8d953b')
                line(a-1,b-n-1,3,'#747c33')
            if i%3:line(a-3,b-h,R(1,4),k)
    for cx,cy in [(163,347),(303,478),(541,469),(698,383),(771,281),(422,379),(577,254)]:
        for j in range(10):
            x,y=cx+R(-21,21),cy+R(-7,7)
            line(x,y,5,C(['#bb7332','#dc9234','#b74e1f']))
            line(x+1,y-1,3,'#e1ae4c')
    img.save(build/'earth.png')
if __name__=='__main__':landscape()
