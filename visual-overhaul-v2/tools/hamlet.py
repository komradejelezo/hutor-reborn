import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from studio import *

# Hand-hewn split shakes, staggered courses, plank ends and ridge flashing.
def shingles(width,depth,high,slope,tile):
    from math import atan
    a=atan(slope)
    rows=round(width/cos(a)/tile)
    for sign in [-1,1]:
        R=rot(a*sign,'Y')
        def at(u,v,z):
            return V((0,v,high))+R@V((sign*u,0,z))
        length=rows*tile
        box(at(length*.5,0,-.1),(length,2*depth,.165),shade,R)
        for j in range(rows):
            y=-depth
            while y<depth-.02:
                d=min(depth-y,tile*(.33 if y==-depth and j%2 else U(.53,.73)))
                k=C(['694039','804433','864734','754334','643931','814332','7c4230','884d37'])
                p=at(tile*(j+.5),y+.5*d,U(.003,.017))
                box(p,(tile*U(1.11,1.2),d-.008,tile*.14),k,R@rot(sign*.113,'Y'))
                if U(0,1)<.22:
                    box(at(tile*(j+.95),y+.5*d,tile*.14),(.075,d*.93,.018),C(['544e2e','756339','78703c']),R)
                y+=d
        # Paired painted fascia boards and pierced drop details
        for offset,size,k in [(-.14,.37,shade),(-.058,.24,'97402e'),(.06,.056,'e2b77a'),(-.19,.043,'e5c695')]:
            box(at(length*.5,-depth-.06,offset),(length+.39,.206,size),k,R)
        for j in range(round(length/.21)):
            t=j*.21
            box(at(t,-depth-.168,-.061),(.106,.036,.106),'edc78d',R@rot(.785,'Y'))
            box(at(t,-depth-.193,-.061),(.048,.018,.048),shade,R@rot(.785,'Y'))
            if not j%2:
                box(at(t,-depth-.02,-.28),(.14,.094,.14),rim,R@rot(.785,'Y'))
        # Two carved horse-head finials
        y=-depth-.063
        rod((0,y,high),(sign*.435,y,high+.49),.092,wood[2])
        rod((sign*.435,y,high+.46),(sign*.666,y,high+.369),.116,rim,.074)
        rod((sign*.4,y,high+.52),(sign*.365,y,high+.66),.061,wood[1],.01)
        ball((sign*.473,y-.123,high+.469),(.029,)*3,iron)
        for j in range(3):
            rod((sign*width,-depth,high-width*slope-j*.085),(sign*width,depth,high-width*slope-j*.085),.068,wood[0])
    rod((0,-depth-.21,high+.065),(0,depth,high+.065),tile*.33,wood[0])

geo.roof=shingles
home=cottage()
# Veranda balustrade, handrail, door inlay, latch, kick plate.
for x in [.83,2.96]:
    for i in range(5):
        y=-3.93+i*.26
        rod((x,y,.44),(x,y,1.25),.043,wood[1])
        ball((x,y,.887),(.072,.071,.116),rim)
    for z in [.59,1.26]:rod((x,-3.96,z),(x,-2.79,z),.068,wood[0])
    for z in [1.55,1.64,2.49]:
        rod((x-.04,-3.35,z),(x-.04,-3.35,z+.034),.131,'b86738')
for i in range(3):
    box((1.895,-2.94,1.709),(.77-i*.183,.028,.77-i*.183),[rim,shade,wood[2]][i],rot(.785,'Y'))
for z in [.636,2.76]:
    box((1.88,-2.923,z),(1.49,.065,.09),iron)
    for j in range(8):ball((1.22+j*.181,-2.96,z),(.018,)*3,rim)
for s in [-1,1]:
    for a in [-1,1]:
        rod((1.895,-2.974,1.709),(1.895+s*.196,-2.974,1.709+a*.19),.019,rim)
flush('Turned rail and solar carving')
# Open shutters. Small worn linen curtains are inset in the reveals.
for x in [-2.19,-.32]:
    for s in [-1,1]:
        for i in range(3):
            box((x+s*(.694+i*.093),-2.744,1.91),(.087,.11,1.17),C(['305148','395b50','334840']))
        for z in [1.48,2.34]:
            box((x+s*.799,-2.812,z),(.307,.041,.063),iron)
            ball((x+s*.871,-2.851,z),(.023,)*3,rim)
        for j in [-1,1]:
            rod((x+s*.786,-2.824,1.91),(x+s*.865,-2.824,1.91+j*.164),.02,'d4b074')
    for j in range(9):
        rod((x+(j-4)*.14,-2.934,1.223),(x+(j-4)*.14,-2.934,1.07+abs(j-4)*.022),.064,rim,.006,4)
for i in range(10):
    z=4.06+.24*i
    box((-2.181,.9,z-.117),(.796,.8,.061),'372a24')
for i in range(7):
    x=-2.89+i*.34
    box((x,-2.941,.79),(.29,.43,.32),C(wood))
    for j in range(6):
        p=(x+U(-.14,.14),-2.95,U(.95,1.28))
        rod((x,-2.93,.89),p,.035,'53603b',.002)
        ball(p,(.047,)*3,C(['c05229','cf8e2e','ddd29a']))
flush('Shutters, planter, chimney courses')
# A log pile tucked against the side wall
for i in range(5):
    for j in range(9-i):
        y=-1.72+.305*j+i*.152
        z=.16+i*.252
        l=U(4.27,4.48)
        rod((3.37,y,z),(l,y,z),.157,C(wood))
        for r,k in [(.119,rim),(.073,'936037'),(.048,'b88b55')]:
            l+=.003
            rod((l-.004,y,z),(l,y,z),r,k)
flush('Stacked birch firewood')
spring=well()
for z in [.081,.824,1.12]:
    for j in range(13):
        a=j*tau/13
        box((cos(a)*1.205,sin(a)*1.205,z),(.098,.6,.073),C([shade,iron]),rot(a))
for i in [-1,1]:
    for j in range(7):
        box((i*1.14,-.128,1.5+.179*j),(.106,.03,.106),C([red,rim]),rot(.785,'Y'))
flush('Wrought hoops and painted supports')

barn=collection('Granary',(6,9,0),.38)
for x in [-1.86,1.86]:
    for y in [-1.6,1.6]:
        rod((x,y,0),(x,y,1.07),.243,shade,.193)
        box((x,y,.72),(.81,.81,.131),C(wood))
for j in range(12):
    z=.98+.198*j
    for s in [-1,1]:
        rod((-2.3,s*1.71,z),(2.3,s*1.71,z),.118,C(wood))
        rod((s*2,-1.89,z),(s*2,1.89,z),.118,C(wood))
for j in range(9):
    w=1.98-.209*j
    rod((-w,-1.71,3.31+.158*j),(w,-1.71,3.31+.158*j),.102,C(wood))
for j in range(12):
    box((-.98+.177*j,-1.878,1.96),(.168,.15,1.994),C(wood))
for s in [-1,1]:
    for z in [1.206,2.706]:box((s*.529,-1.989,z),(.99,.086,.147),shade)
    rod((s*.947,-1.978,1.27),(s*.093,-1.978,2.67),.081,rim)
    for j in range(6):
        box((s*.685,-2.146-.293*j,.928-.162*j),(1.38,.32,.162),C(wood))
    window(1.548*s,-1.849,2.36,.531)
shingles(2.58,2.28,4.937,.72,.396)
flush('Raised timber store, double doors and steps')

for k in list(materials):
    if not k.endswith('*'):
        if k in stone:texture(k,6,(1,1,2),.42)
        elif k==iron:texture(k,10,metal=.7)
        else:texture(k,3,(.43,3,7),.425)
frame((0,3,2),800,520)
save('Hamlet')
render('izba',home,(-4,4,2.59),392,364,2,8)
render('well',spring,(6,0,1.85),168,184,2,8)
render('barn',barn,(6,9,2.18),304,288,2,7)
