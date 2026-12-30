"""Editable pine, rough pasture and fork in the village track."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from model import *

def pine():
    g=collection('Scots pine',(10,-4,0))
    rod((0,0,0),(.12,0,9.65),.34,'503025',.048,11)
    for i in range(10):
        a=i*tau/10
        rod((cos(a)*.89,sin(a)*.89,.02),(0,0,.71),.09,C(wood),.17)
        rod((cos(a)*.302,sin(a)*.302,.08),(.08+cos(a)*.14,sin(a)*.14,4.75),.063,C(wood),.016,5)
    for i in range(14):
        a=U(0,tau)
        z=U(1.5,3.82)
        v=V((cos(a),sin(a),U(-.6,.4)))
        rod((0,0,z),V((0,0,z))+v*U(.55,1.6),.088,shade,.024)
    flush('Bark, roots, broken limbs')
    for level in range(13):
        z=2.84+level*.54
        length=(10.27-z)*.427
        for j in range(9):
            a=(j+U(-.31,.31))*tau/9+level*1.4
            d=V((cos(a),sin(a),0))
            start=V((.09,0,z+U(-.22,.22)))
            end=start+d*length*U(.68,1.06)-Z*length*U(.12,.41)
            rod(start,end,.075,shade,.021,5)
            for k in range(7):
                p=start.lerp(end,.24+k*.122)
                for side in (-1,1):
                    f=(rot(side*(7-k)*.19)@d)
                    l=U(.36,.67)*(.49+length*.19)
                    tip=p+l*f-Z*U(.02,.32)
                    v=V((-f.y,f.x,0))
                    tint=C(['203b34','304f42','263d35','29473a','395442','334738'])
                    rod(p,tip,l*.33,tint,.016,5)
                    for q in range(6):
                        b=p.lerp(tip,U(.14,1))+v*U(-.15,.15)
                        rod(b,b+f*U(.11,.33)+v*U(-.12,.12)+Z*U(-.21,.27),.095,
                            C([tint,tint,'486246','577048','273e37']),.003,4)
        flush('Boughs %02d'%level)
    return g

def path(y):
    return .95+2.24*sin((y+4)*.22)+.18*sin(1.35*y)
def distance(x,y):
    return min(abs(x-path(y)),1.35*sqrt((max(0,abs(x+1.08)-2.12))**2+(y+2.34+.16*x+.34*sin(x*1.65))**2),
               1.47*sqrt((max(0,abs(x-4)-2.1))**2+(y+2+.3*sin(x*2))**2))
def terrain():
    g=collection('Rutted track and pasture')
    grasses=['455333','596034','49512d','565832','404e34','5b6138']
    mud=['76583e','845f44','715340','805f45']
    for i in range(112):
        for j in range(136):
            x,y=-15.54+i*.28,-19+j*.28
            d=distance(x,y)
            k='89674a' if d<1.79+.14*sin(y*2+x)+U(-.15,.15) else '495133'
            box((x,y,-.061),(.28,.28,.102),k)
    flush('Soil, verge and path')
    for j in range(3200):
        y=U(-19,19)
        dx=C([-1,1])*(U(.64,1.08)+.1*sin(y))
        x=path(y)+dx
        ball((x,y,0),(U(.04,.16),U(.11,.32),.016),C(['644536','674936','785139']),5)
    flush('Wheel tracks')
    for j in range(6200):
        x,y=U(-15,15),U(-18.8,18.8)
        r=U(.024,.163)
        if distance(x,y)<1.7:r*=.45
        ball((x,y,.01),(r,r*.76,r*.73),C(stone+wood),5)
    flush('Gravel')
    for it in range(6):
        for i in range(2600):
            x,y=U(-15,15),U(-18.8,18.8)
            if distance(x,y)<U(1.32,2.29):continue
            h=U(.085,.32)*(1+.28*sin(x*2+y))
            k=C(grasses+['797642','949051','77763a','717b42','384633'])
            for j in range(5):
                p=V((x+U(-.11,.11),y+U(-.11,.11),.005))
                b=len(verts)
                verts.extend([p,p+V((.039,0,0)),p+V((U(-.14,.15),U(-.08,.1),h*U(.67,1.35)))])
                face((b,b+1,b+2),k)
            if U(0,1)<.044:
                ball((x,y,h),(.046,.047,.06),C(['e7d5aa','b78032','cc542e']),5)
        flush('Meadow tufts %02d'%it)
    return g

tree=pine()
field=terrain()
frame((0,0,0),960,540)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'source/Landscape.blend'),compress=True)
scene.cycles.samples=4
shot('pine',tree,(10,-4,4.4),288,384)
scene.cycles.samples=2
shot('terrain',field,(0,0,0),960,540)
