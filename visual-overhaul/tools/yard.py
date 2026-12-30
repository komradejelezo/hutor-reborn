"""Small foreground details and pine undergrowth."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from model import *

fence=collection('Wattle fence')
for i in range(7):
    x=(i-3)*.94
    rod((x,0,0),(x+U(-.11,.11),0,U(.88,1.18)),.097,C(wood),.069)
    for j in range(8):
        if i==6:break
        y=.113*(-1)**(i+j)
        z=.124+j*.093
        rod((x,y,z),(x+.94,-y,z+.03),.048,C(wood),.042,5)
flush('Woven hazel and posts')
brush=collection('Ground cover')
for i in range(41):
    a=U(0,tau)
    x,y=cos(a)*U(.41,1.25),sin(a)*U(.35,.95)
    r=U(.13,.39)
    ball((x,y,r*.43),(r,r*.84,r*.79),C(stone+['4d553b','444f2e','394931']))
    for j in range(14):
        d=U(0,tau)
        p=V((x+U(-.2,.2),y+U(-.2,.2),.06))
        rod(p,p+V((cos(d)*.31,sin(d)*.25,U(.16,.51))),U(.035,.073),
            C(['636835','797038','505829','44502b','3d532f']),.001,4)
flush('Moss, stones and ferns')
lamp=collection('Wayside light')
rod((0,0,0),(.06,0,2.83),.131,wood[0],.091)
rod((-.33,0,2.64),(.97,0,2.64),.092,wood[3])
rod((.01,0,1.96),(.54,0,2.62),.068,wood[0])
for z in [.25,.34,2.31,2.55,2.73]:rod((.01,0,z),(.01,0,z+.06),.137,iron)
rod((.794,0,2.64),(.794,0,2.26),.026,iron)
box((.794,0,1.99),(.33,.33,.49),'ffaf39*')
for x in [.624,.964]:
    for y in [-.17,.17]:box((x,y,1.99),(.035,.035,.51),iron)
for z in [1.71,2.26]:box((.794,0,z),(.46,.44,.065),iron)
rod((.794,0,2.28),(.794,0,2.48),.34,iron,.04,4)
flush('Hanging lantern')
frame((0,0,1),192,160)
for group,x in [(lamp,4),(brush,-4)]:group.objects[0].location.x=x
bpy.ops.wm.save_as_mainfile(filepath=str(root/'source/Yard.blend'),compress=True)
shot('lantern',lamp,(4,0,1.34),112,128)
shot('brush',brush,(-4,0,.23),128,80)
shot('fence',fence,(0,0,.56),208,80)
