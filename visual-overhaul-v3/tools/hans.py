import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from stage import *
import stage
scene,rig=init('hans')
# The original walk is sampled from the approved armature in local space.
walk=[]
for i in range(8):
    scene.frame_set(1+i*2)
    walk.append({b.name:b.matrix_basis.copy() for b in rig.pose.bones})
rig.animation_data.action.use_fake_user=True
rig.animation_data_clear()
p=V((-.343,-.02,.79))
D=V((0,-.98,.2))
rod(p-.16*D,p+.135*D,.021,'643c29')
for j in range(6):rod(p+D*(-.14+j*.046),p+D*(-.129+j*.046),.024,'231c19')
ball(p-.165*D,(.034,)*3,'b8945b')
rod(p+D*.14-V((.15,0,0)),p+D*.14+V((.15,0,0)),.023,'b8945b')
for s in [-1,1]:
    a=p+D*.14+V((s*.15,0,0))
    ball(a,(.03,)*3,'876336')
rings([[p+D*t+V((i*r,j*.003,j*.016)) for i,j in [(1,0),(0,1),(-1,0),(0,-1)]]
       for t,r in [(.145,.052),(.77,.037),(.948,.001)]],'b6beb9')
rod(p+D*.16,p+D*.77,.009,'5c6a70')
blade=bind('Forged sword | combat only','hand.R',False)
for k in ['b6beb9','b8945b']:texture(k,57,metal=.55)
def bend(bone,x=0,y=0,z=0,p=(0,0,0)):
    pose(bone,rot(z)@rot(y,'Y')@rot(x,'X'),p)
names=['idle','walk','run','attack','guard','hurt','death']
for k,name in enumerate(names):
    clip(name,k*8+1)
    for i in range(8):
        n=k*8+i+1
        t=pi*i/4
        f=i/7
        v=sin(pi*f)
        reset()
        if k in (1,2):
            for b in rig.pose.bones:b.matrix_basis=walk[i][b.name]
            if k==2:
                bend('hips',0,.032*sin(t),0,(.015*sin(t),0,-.075+.096*sin(t-.2)**2))
                bend('chest',.22+.038*cos(2*t),0,.19*cos(t))
                bend('head',-.15,0,-.13*cos(t))
                for s,side in [(1,'.L'),(-1,'.R')]:
                    a=s*cos(t)
                    lift=max(0,-s*sin(t))
                    bend('thigh'+side,-.59*a-.38-.18*lift)
                    bend('shin'+side,.77+1.05*lift)
                    bend('foot'+side,.58*a-.37-.36*lift)
                    bend('upper'+side,.67*a+.21,-s*.11)
                    bend('fore'+side,-1.19+.16*s*sin(t))
                    for j in range(3):bend('cape%d'%j+side,.066+.105*s*cos(t-j*.6))
        else:
            bend('hips',0,0,0,(.005*sin(t),0,-.01+.009*sin(t)))
            bend('chest',.035+.014*sin(t),.01*cos(t),.04*sin(t))
            bend('head',-.033+.022*cos(t),0,.05*sin(t-.9))
            for s,side in [(1,'.L'),(-1,'.R')]:
                bend('upper'+side,.055,-.022*s)
                bend('fore'+side,-.14+.024*sin(t))
                bend('thigh'+side,-.1*s-.12,-.044*s)
                bend('shin'+side,.24)
                bend('foot'+side,.1*s-.12)
                for j in range(3):bend('cape%d'%j+side,.021*sin(t-.45*j))
            if k==3:
                strike=[0,.13,.38,.9,1,.86,.5,.1][i]
                twist=[-.05,-.34,-.58,-.25,.39,.56,.28,0][i]
                bend('hips',0,0,0,(0,-.12*strike,-.065*strike))
                bend('chest',.1+.23*strike,0,twist)
                bend('upper.R',[-.22,-.6,-1.47,-1.85,-1.53,-1.15,-.6,-.22][i],.46*v)
                bend('fore.R',-.36-.73*(1-strike)*v)
                bend('hand.R',[-.1,-.33,-.66,.72,1.32,1.43,.73,0][i])
                bend('upper.L',.36*v,-.36*v)
                bend('fore.L',-.5-.66*v)
                bend('thigh.L',-.78*strike)
                bend('shin.L',.7*strike)
            if k==4:
                bend('chest',.13,0,-.29)
                bend('upper.R',-.36+.055*sin(t),.13,-.11)
                bend('fore.R',-1.15)
                bend('hand.R',.52,.17,-.8)
                bend('upper.L',-.46,-.13,.1)
                bend('fore.L',-1.43)
                bend('thigh.L',-.55)
                bend('shin.L',.52)
            if k==5:
                bend('chest',-.38*v,0,.36*v)
                bend('head',-.22*v)
                bend('hips',0,-.13*v,0,(0,.135*v,-.064*v))
                for s,side in [(1,'.L'),(-1,'.R')]:
                    bend('upper'+side,.31*v,-s*.39*v)
                    bend('fore'+side,-1.21*v)
                    bend('shin'+side,.51*v)
            if k==6:
                q=f*f*(3-2*f)
                bend('hips',-1.55*q,.09*v,0,(0,-.04*q,-.748*q))
                bend('chest',.38*v-.03*q)
                bend('head',-.14*v,0,.68*q)
                for s,side in [(1,'.L'),(-1,'.R')]:
                    bend('upper'+side,-.37*v,-s*(.61*q+.2*v))
                    bend('fore'+side,-.69*v-.05*q)
                    bend('thigh'+side,-.47*v,-s*.14*q)
                    bend('shin'+side,.99*v)
                    for j in range(3):bend('cape%d'%j+side,-.1*q)
        store(n)
        blade.hide_render=blade.hide_viewport=k not in (3,4)
        for a in ['hide_render','hide_viewport']:blade.keyframe_insert(a,frame=n)
rig.animation_data.action.name='Hans | seven clips, eight poses each'
save(56)
showcase()
scene.render.use_simplify=True
scene.render.simplify_subdivision_render=1
for j in range(4):
    for i in range(56):
        scene.frame_set(i+1)
        snap(f'{j}-{i}',j*90,192,2)
