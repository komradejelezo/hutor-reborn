"""Village map and isolated 1:1 surface kit. Positions match the demo in pixels."""
from export import *
import random,math
from scipy.ndimage import zoom
R=random.Random(515)
pick=R.choice
def ground():
    w,h=1664,1216
    y,x=np.mgrid[:h,:w].astype('f')
    def noise(a,b):
        z=np.random.default_rng(a).normal(size=(h//b,w//a)).astype('f')
        return zoom(z,(h/z.shape[0],w/z.shape[1]),order=1)
    b,m,f,g=noise(45,29),noise(14,8),noise(5,3),noise(2,1)
    route=774-58*np.cos((y-490)/112)+31*np.sin((y-522)/62)
    main=abs(x-route)-51-12*np.cos(y/61)
    def lane(x1,x2,center,half):
        return np.hypot(np.maximum(0,np.maximum(x1-x,x-x2))*.83,y-center)-half
    east=lane(556,1113,524+17*np.sin((x-421)/109),42)
    west=lane(240,732,755-.32*(x-230)+19*np.sin(x/87),24)
    wild=lane(810,1510,916+36*np.cos((x-680)/91),38)
    barn=lane(1055,1305,480-.41*(x-1050),26)
    margin=np.minimum.reduce([main,east,west,wild,barn])+b*5+m*4+f*2+g*.74
    track=np.maximum(0,1-abs(abs(x-route+1.75*m)-26)*.28)
    track+=np.maximum(0,1-abs(east+25)*.44)
    v=b*6+m*4+f*3+g*2
    variation=np.maximum(0,noise(97,49))
    shade=np.maximum(0,y-760)/25+np.maximum(0,294-y)/22
    turf=np.array([67,79,44])+(v+b*6-shade)[:,:,None]*[.91,1,.48]+variation[:,:,None]*[20,9,1]
    dirt=[121,91,64]+(v-track*22-shade+np.clip(-margin/28,0,1)*9)[:,:,None]*[1,.95,.83]
    a=np.where((margin>0)[...,None],turf,dirt)
    im=image(a);d=ImageDraw.Draw(im)
    for j in range(28530):
        xx=R.randrange(w);yy=R.randrange(h)
        if margin[yy,xx]>-1:continue
        size=R.randrange(1,8)
        d.line((xx,yy,xx+size,yy),pick(['#9b7654','#664936','#8f6943','#a37b50','#6f563d']))
        if not j%9:
            d.line((xx,yy-1,xx+size//2,yy-1),'#aa9270')
    for cx,cy in [(548,475),(1028,488),(840,556),(711,516),(845,764),(310,737),(1299,370)]:
        for j in range(50):
            u=cx+R.randrange(-58,52);v=cy+R.randrange(-22,25)
            r=R.randrange(3,10)
            d.polygon([(u-r,v+1),(u-r+2,v-3),(u+r-1,v-3),(u+r,v+1),(u+2,v+3)],pick(['#847363','#655644','#8b7862']),'#554435')
            d.line((u-r+2,v-3,u+r-2,v-3),'#ac9072')
    for j in range(12600):
        xx=R.randrange(w);yy=R.randrange(h)
        if margin[yy,xx]<R.randrange(-4,14):continue
        warm=m[yy,xx]+.66*b[yy,xx]+R.uniform(-.8,.8)>0
        dark,mid,light=('#424128','#706e32','#9d8d44') if warm else ('#293627','#495d30','#718342')
        for k in range(R.randint(5,13)):
            i=xx+R.randint(-14,14);z=yy+R.randint(-6,6);n=R.randint(2,6)
            d.line((i-2,z,i+4,z),dark)
            d.polygon([(i-3,z-n+1),(i,z-1),(i+1,z-n),(i+1,z-1),(i+4,z-n+1),(i,z)],mid)
            if not k%3:d.line((i,z-n,i,z-2),light)
        if j%11==0:
            for k in range(12):
                i=xx+R.randrange(-15,15);z=yy+R.randrange(-6,6)
                d.line((i,z,i+3,z-8),mid)
                d.line((i+2,z-8,i+4,z-8),pick(['#cb9948','#ba6341','#b9b586']))
    save(im,'paths')
def room():
    im=Image.new('RGB',(620,376),'#2a1d1c');d=ImageDraw.Draw(im)
    for j in range(27):
        x=0
        y=j*14
        while x<620:
            w=R.randint(63,173)
            d.rectangle((x+1,y+1,x+w-1,y+13),pick(['#67432f','#714933','#744a32','#6d4634']))
            for i in range(19):
                p=x+R.randrange(w-5);q=y+R.randrange(2,13)
                d.line((p,q,min(x+w-2,p+R.randrange(3,41)),q),pick(['#573426','#82563c','#855939']))
            for q in [3,10]:d.rectangle((x+3,y+q,x+4,y+q+1),'#382521')
            x+=w
    save(im,'floor')
    wall=Image.new('RGB',(154,121),'#211b19');d=ImageDraw.Draw(wall)
    for j in range(10):
        y=j*12
        d.rectangle((0,y+1,153,y+9),pick(['#714734','#724633','#623c2a']))
        d.line((0,y+2,154,y+2),'#98623d')
        d.line((0,y+9,154,y+9),'#472b26')
        for l in range(14):
            a=R.randint(0,138);b=y+R.randint(3,7)
            d.line((a,b,a+R.randint(4,27),b),'#593627')
    for x in [3,142]:
        d.rectangle((x,0,x+9,120),'#472a20','#281915')
        for y in [4,109]:d.rectangle((x,y,x+9,y+6),'#302624')
    save(wall,'logs')
    rug=Image.new('RGBA',(191,94),'#703025');d=ImageDraw.Draw(rug)
    for n in [2,4,9,12]:d.rectangle((n,n,190-n,93-n),outline='#b28d56' if n%2 else '#49231e')
    for x in range(28,187,33):
        for y in [30,63]:
            for n in [14,10,5]:
                d.polygon([(x-n,y),(x,y-n),(x+n,y),(x,y+n)],'#b28d56' if n!=10 else '#49231e')
    save(rug,'rug')
    im=Image.new('RGBA',(51,67));d=ImageDraw.Draw(im)
    for s in range(5):
        d.rectangle((s,s,50-s,66-s),outline=['#241915','#965f3b','#c6934d','#49291d','#2b1816'][s])
    for j in range(3):
        for i in range(2):
            x=7+i*20;y=8+j*18
            d.rectangle((x,y,x+16,y+14),'#e3ac61' if j>0 else '#aea06d')
            d.line((x,y,x+15,y),'#846338')
    save(im,'window')
    im=Image.new('RGBA',(56,79));d=ImageDraw.Draw(im)
    for s in range(8):
        d.rectangle((s*7,0,s*7+6,78),pick(['#513329','#6a4836','#845137']),'#33221e')
    for y in [10,59]:
        d.rectangle((0,y,55,y+6),'#393136')
        for x in range(3,54,9):d.point((x,y+2),'#b2865e')
    d.ellipse((41,32,47,42),outline='#c69a5f',width=2)
    save(im,'door')
def effects():
    y,x=np.mgrid[-1:1:192j,-1:1:192j]
    for typ in ['halo','shade','smoke']:
        d=np.maximum(0,1-np.hypot(x,y))
        a=d**(2.2 if typ=='halo' else 1.45)
        base=np.zeros((192,192,4))
        base[:,:,:3]=[8,13,23] if typ=='shade' else [255,255,255]
        base[:,:,3]=a*255
        save(image(base),typ)
    for n in range(3):
        im=Image.new('RGBA',(48,24))
        pen=ImageDraw.Draw(im)
        for j in range(36):
            x=R.randint(5,42);y=R.randint(15,23)
            pen.line((x,y,x+R.randint(-5,5),y-R.randint(4,14)),pick(['#45512a','#283727','#787b33','#8b813c']))
            if j%6==0:pen.line((x,y-13,x+2,y-14),['#e3c275','#bc5934','#d2c7aa'][n])
        save(im,'herb'+str(n))
if __name__=='__main__':
    ground()
    room()
    effects()
