import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from workshop import *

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

# A forge with an open loggia, worked masonry, quench tub and wrought sign.
import math
targets=[]
def asset(key,z,w,h,angle=.27,pitch=63):
    x=len(targets)%6*13
    y=len(targets)//6*10
    c=collection(key,(x,y,0),angle)
    targets.append((key,c,(x,y,z),w,h,pitch))
def wall(x,y,w,n,across=True,start=0):
    for j in range(n):
        z=.134+j*.244+start
        a=V((x,y,z));d=V((w*.5,0,0) if across else (0,w*.5,0))
        rod(a-d,a+d,.138,C(wood),.143,12)
        for s in [-1,1]:
            for r,k in [(.118,rim),(.076,wood[2]),(.04,wood[1])]:
                p=a+d*s
                rod(p,p+d*s*(.009-r*.049),r,k,n=11)
        if across:
            for i in range(int(w*2)):
                p=a+V((U(-.47,.42)*w,-.139,U(-.038,.038)))
                rod(p,p+V((U(.071,.53),0,U(-.021,.021))),.009,C([rim,shade]),.002)
def rune(x,y,z,r):
    for k in range(8):
        a=k*tau/8
        d=V((cos(a),0,sin(a)))
        c=V((x,y,z))
        rod(c+d*r*.16,c+d*r,.018,rim)
        ball(c+d*r,(.039,)*3,red)
    rod((x,y,z),(x,y-.04,z),.057,rim)
def chimney(x,y,z,rows):
    for j in range(rows):
        for k in [-1,1]:
            box((x+.206*k,y,z+.222*j),(.399,.802,.212),C(stone))
            box((x,y+.205*k,z+.222*j+.109),(.8,.392,.071),shade)
    box((x,y,z+.222*rows),(.972,.98,.171),iron)
def hearth(x,y,z):
    for j in range(8):
        for s in [-1,1]:
            box((x+.654*s,y,z+.202*j+.106),(.295,.956,.192),C(stone))
        if j<3 or j>6:box((x,y,z+.202*j+.106),(1.18,.965,.197),C(stone))
    box((x,y+.09,z+.985),(1.16,.44,.912),'201412')
    for i in range(19):
        p=(x+U(-.46,.46),y-.32,z+U(.6,.743))
        rod(p,(p[0]+U(-.08,.08),p[1]+.07,z+U(.79,1.253)),.106,C(['df4d1d*','e79827*','bc3012*']),.014)
    for j in range(4):
        w=1.65-.19*j
        box((x,y,z+1.69+j*.166),(w,.921,.153),C(stone))
    chimney(x,y,z+2.4,3)
def table(x,y,z):
    for i in range(6):box((x,y-.449+i*.179,z+.873),(2.24,.174,.095),C(wood))
    for s in [-1,1]:
        for t in [-1,1]:box((x+s*.928,y+t*.395,z+.419),(.128,.128,.846),wood[0])
def jug(x,y,z,k):
    lathe([(x,y,z+h,r,r) for h,r in [(0,.096),(.099,.163),(.188,.145),(.26,.069),(.297,.084)]],k,16)
    rod((x,y,z+.299),(x,y,z+.31),.065,shade)
def timber(x,y,h):
    box((x,y,.5*h),(.227,.226,h),wood[2])
    for t in [.12,.45,.5,.86,.924]:
        box((x,y,h*t),(.265,.265,.07),iron if t<.9 else rim)
def drum(x,y,z,h=.974):
    for i in range(16):
        a=tau*i/16
        box((x+.369*cos(a),y+.369*sin(a),z+h*.5),(.11,.153,h),C(wood),rot(a))
    for t in [.092,.193,.816,.934]:
        rod((x,y,z+h*t),(x,y,z+h*t+.052),.431,iron,n=16)
    rod((x,y,z+h*.89),(x,y,z+h*.974),.386,wood[2],n=16)
    for i in range(-2,3):
        box((x+i*.143,y,z+h*.979),(.135,.742-abs(i)*.137,.017),C(wood))
def wheel(x,y,z,r):
    path=[(x+r*cos(a),y,z+r*sin(a)) for a in (tau*i/24 for i in range(25))]
    curve(path,.069,iron)
    curve([(x+.91*r*cos(a),y,z+.91*r*sin(a)) for a in (tau*i/24 for i in range(25))],.05,wood[3])
    for p in path[::2]:rod((x,y,z),p,.037,wood[1])
    rod((x,y-.123,z),(x,y+.123,z),.114,wood[0])
def crate(x,y,z):
    for j in range(5):
        for s in [-1,1]:
            box((x+s*.445,y,z+.085+j*.163),(.113,.888,.148),C(wood))
            box((x,y+s*.451,z+.085+j*.163),(.913,.087,.148),C(wood))
        box((x-.371+j*.184,y,z+.806),(.174,.873,.079),C(wood))
    for s in [-1,1]:
        box((x+s*.416,y-.512,z+.41),(.084,.09,.84),wood[1])
        box((x,y-.523,z+.41),(1.143,.055,.077),rim,rot(.718*s,'Y'))
asset('forge',2.68,406,372,-.24)
wall(0,2.07,7.15,13)
for s in [-1,1]:
    wall(3.184*s,.81,3.078,12,False)
    wall(2.39*s,-.48,1.94,12)
    for y in [-2.5,-.51]:
        timber(s*3.044,y,3.19)
        rod((3.044*s,y,2.033),(2.104*s,y,3.03),.107,C(wood))
    window(s*2.241,-.675,1.89,.73)
for j in range(11):
    wall(0,-2.47,6.59-.542*j,1,True,3.05+j*.215)
for x in [-2.47,0,2.47]:
    rune(x,-2.657,3.36,.213)
for i in range(8):
    box((0,-.559-i*.296,.093),(6.54,.286,.19),C(wood))
hearth(-1.301,-1.47,.163)
chimney(-1.301,-1.471,3.291,15)
drum(2.16,-2.12,.168)
table(.811,-1.49,.175)
for j in range(6):
    rod((.802,-1.72,.113*j+1.12),(1.401,-1.72,.113*j+1.121),.049,iron)
shingles(3.894,2.917,5.843,.686,.48)
for i in range(7):rod((2.67,-2.761,3.011-i*.124),(2.67,-2.761,2.925-i*.124),.019,iron)
box((2.672,-2.746,2.292),(.877,.111,.556),shade)
box((2.672,-2.837,2.29),(.521,.131,.132),rim)
box((2.615,-2.841,2.188),(.261,.133,.152),rim)
rod((2.91,-2.841,2.298),(3.068,-2.841,2.32),.067,rim,.013)
flush('Open smithy | hanging anvil sign')
asset('lodge',2.42,358,331,-.195)
for s in [-1,1]:
    wall(2.68*s,0,5.04,12,False)
    wall(0,2.22*s,5.93,12)
for i in range(11):wall(0,-2.227,5.571-i*.497,1,True,2.912+i*.2)
for x in [-1.721,1.721]:
    window(x,-2.455,1.581,.905)
    for s in [-1,1]:
        box((x+s*.712,-2.483,1.564),(.328,.107,1.26),'375455')
        rune(x+s*.712,-2.56,1.56,.112)
for j in range(7):box((-.515+j*.17,-2.475,1.17),(.16,.18,2.05),C(wood))
for z in [.38,1.849]:box((0,-2.57,z),(1.146,.09,.08),iron)
rune(0,-2.61,1.45,.216)
rune(0,-2.432,3.49,.416)
for j in range(3):box((0,-2.61-.246*j,.252-.093*j),(1.73,.269,.148),C(wood))
shingles(3.38,2.71,5.27,.709,.404)
chimney(1.574,.644,3.91,10)
flush('Weaver cottage | teal shutters')
asset('cart',.89,201,131,-.36)
for j in range(7):box((0,j*.185-.55,.649),(2.32,.18,.087),C(wood))
for s in [-1,1]:
    wheel(0,s*.768,.572,.52)
    for j in range(3):box((0,s*.598,.828+j*.212),(2.303,.091,.179),C(wood))
    for x in [-1,0,1]:box((x,.633*s,.99),(.088,.124,.787),shade)
    rod((-.51,.46*s,.465),(2.81,.46*s,.165),.059,wood[2])
crate(.455,.03,.692)
drum(-.582,0,.695)
flush('Handcart and provisions')
asset('gate',1.62,241,168,0)
for s in [-1,1]:
    timber(2.37*s,0,2.937)
    rod((2.37*s,0,1.947),(1.457*s,0,2.865),.107,C(wood))
    for j in range(6):
        x=s*(2.65+j*.176)
        rod((x,0,0),(x,0,1.62),.089,C(wood))
        rod((x,0,1.62),(x,0,1.84),.089,rim,.003)
box((0,0,2.839),(5.877,.393,.293),wood[1])
for j in range(25):
    for s in [-1,1]:box((-2.904+j*.244,.339*s,3.081),(.239,.941,.086),C(wood),rot(-s*.59,'X'))
rune(0,-.29,2.838,.277)
flush('Solar gate')
asset('barrel',.49,62,67);drum(0,0,0);flush('Oak staves')
asset('crate',.45,76,72);crate(0,0,0);flush('Trade chest')
asset('charm',1.17,76,107)
timber(0,0,1.91)
box((0,0,1.691),(.897,.164,.831),shade)
rune(0,-.121,1.651,.348)
for s in [-1,1]:
    box((.292*s,0,2.106),(.794,.531,.094),C(wood),rot(s*.563,'Y'))
    for i in range(4):
        a=s*(.205+.065*i)
        rod((a,0,1.393),(a+.092*s,-.06,U(.61,1.024)),.038,C([red,rim]))
flush('Wayside sun wheel')
asset('anvil',.53,84,78)
rod((0,0,0),(0,0,.596),.329,wood[2],.261,13)
for z,w,h in [(.596,.64,.121),(.74,.371,.207),(.907,.761,.154)]:box((0,0,z),(w,.383,h),iron)
rod((.376,0,.929),(.764,0,.978),.105,iron,.003)
flush('Anvil')
asset('stove',1.76,162,164,.02)
hearth(0,0,0);flush('Masonry hearth')
asset('table',.61,124,98,0)
table(0,0,0)
for i in range(5):jug(U(-.948,.992),U(-.311,.309),.923,C([wood[2],red,rim]))
flush('Kitchen table and pots')
asset('bench',.346,121,66,0)
for s in [-1,1]:box((s*.811,0,.222),(.148,.404,.444),wood[2])
for j in range(3):box((0,-.167+j*.16,.481),(2.193,.146,.114),C(wood))
flush('Bench')
asset('bed',.529,118,119,.06)
for s in [-1,1]:
    for t in [-1,1]:box((s*.713,t*1.1,.524),(.135,.135,1.06),C(wood))
    box((0,s*1.05,.661),(1.482,.113,.471),wood[3])
box((0,0,.46),(1.498,2.17,.438),'856c4b')
ball((0,.69,.728),(.646,.324,.19),'ccae7e')
for j in range(20):
    box((0,.334-j*.067,.704),(1.555,.068,.079),red if j%6 else rim)
    for s in [-1,1]:rod((s*.754,.334-j*.067,.709),(s*.749,.334-j*.067,.371),.042,red if j%6 else rim)
flush('Bed and woven coverlet')
asset('shelf',1.03,124,113,0)
for s in [-1,1]:box((s*1.11,0,1.02),(.108,.48,2.04),wood[0])
for j in range(5):
    box((0,0,.201+j*.425),(2.232,.507,.068),C(wood))
    for i in range(5-j%2):jug(-.826+.418*i,0,.244+j*.425,C([red,rim,wood[2],'436255']))
flush('Crockery shelves')
asset('candle',.305,32,44,0)
rod((0,0,0),(0,0,.063),.124,iron)
rod((0,0,.041),(0,0,.461),.048,'d6af68')
rod((0,0,.465),(0,0,.631),.053,'ffba49*',.003)
flush('Tallow light')
asset('tools',.964,87,118)
for j in range(3):
    x=j*.368-.478
    rod((x,0,0),(x+.21,0,1.66),.029,C(wood))
    box((x+.209,0,1.54),(.339,.118,.18),iron)
    if j==1:
        for k in [-1,0,1]:rod((x+.191+.138*k,0,1.54),(x+.242+.138*k,0,1.945),.025,iron,.011)
box((0,0,.534),(1.386,.185,.104),C(wood))
flush('Tool rack')
asset('fire',.351,97,69,0)
for i in range(13):
    a=tau*i/13
    ball((.643*cos(a),.643*sin(a),.107),(.168,.152,.154),C(stone))
    rod((.57*cos(a),.57*sin(a),.092),(.031,.033,.438),.077,C(wood))
    rod((.2*cos(a),.21*sin(a),.188),(.13*sin(a),.031,U(.55,.872)),.093,C(['ffaf35*','f27429*']),.002)
flush('Embers')
for k in list(materials):
    if not k.endswith('*'):texture(k,8 if k in stone else 4,(.64,2.7,6),.46,.46 if k==iron else 0)
frame((31,8,1),900,500)
cam.data.ortho_scale=83
save('Village')
for name,c,p,w,h,pitch in targets:render('raw/'+name,c,p,w,h,2,5,pitch)
