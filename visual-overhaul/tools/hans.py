"""Rigid garment pieces driven by an editable bone hierarchy, eight poses plus wrap."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from model import *
g=collection('Hans')
# Rest pose faces -Y. Local limb lengths are in metres.
rig=obj('Hans • walk',bpy.data.armatures.new('Hans skeleton'))
rig.parent=g.objects[0]
rig.show_in_front=True
rig.data.display_type='STICK'
bpy.context.view_layer.objects.active=rig
rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
def bone(name,head,tail,parent=None):
    b=rig.data.edit_bones.new(name)
    b.head=head
    b.tail=tail
    if parent:b.parent=rig.data.edit_bones[parent]
bone('hips',(0,0,.975),(0,0,1.1))
bone('chest',(0,0,1.1),(0,0,1.55),'hips')
bone('head',(0,0,1.55),(0,0,1.85),'chest')
for s,side in [(1,'.L'),(-1,'.R')]:
    x=s*.105
    bone('thigh'+side,(x,0,.975),(x,0,.545),'hips')
    bone('shin'+side,(x,0,.545),(x,0,.115),'thigh'+side)
    bone('foot'+side,(x,0,.115),(x,-.19,.06),'shin'+side)
    bone('upper'+side,(s*.217,0,1.45),(s*.26,0,1.14),'chest')
    bone('fore'+side,(s*.26,0,1.14),(s*.26,0,.863),'upper'+side)
    bone('hand'+side,(s*.26,0,.863),(s*.26,0,.711),'fore'+side)
    bone('coat'+side,(s*.134,.09,1.075),(s*.134,.17,.47),'hips')
bpy.ops.object.mode_set(mode='OBJECT')

def bind(bone_name,label):
    o=flush(label)
    o.parent=rig
    o.parent_type='BONE'
    o.parent_bone=bone_name
    b=rig.data.bones[bone_name]
    o.matrix_parent_inverse=(b.matrix_local @ M.Translation((0,b.length,0))).inverted()

cloth='303842'
blue='45505a'
leather='66341f'
boot='43251c'
gold='e5aa53'
skin='df9763'
lathe([(0,0,.88,.19,.14),(0,0,1.09,.171,.123),(0,0,1.32,.226,.155),(0,0,1.46,.23,.135),(0,0,1.53,.113,.105)],'664135')
for s in [-1,1]:
    rod((s*.163,-.046,1.493),(s*.115,-.09,1.04),.082,cloth,.057)
    rod((s*.16,-.113,1.45),(s*.116,-.145,1.04),.018,'a07247')
for j in range(5):ball((0,-.159,1.16+j*.064),(.015,)*3,gold)
for a,b in [((-.169,-.14,1.475),(.13,-.16,1.08)),((-.169,.13,1.475),(.13,.16,1.08))]:
    rod(a,b,.032,leather)
box((-.058,-.185,1.333),(.069,.035,.054),gold,rot(-.61,'Y'))
ball((0,.098,1.345),(.239,.142,.238),cloth)
box((.044,.207,1.216),(.224,.118,.246),leather)
box((.044,.269,1.278),(.24,.034,.088),'945538')
box((.044,.293,1.242),(.04,.013,.054),gold)
rod((-.197,.218,1.408),(.195,.218,1.408),.072,'92714e')
for x in [-.124,.124]:rod((x-.022,.218,1.408),(x+.022,.218,1.408),.076,boot)
for z,r,k in [(1.51,.189,red),(1.557,.165,'b14127')]:
    ball((0,-.018,z),(r,r*.93,.079),k)
rod((.104,-.134,1.54),(.064,-.214,1.38),.051,red,.018)
bind('chest','Gambeson, mantle, scarf and bedroll')
lathe([(0,0,1.035,.211,.159),(0,0,1.116,.204,.158)],boot)
box((0,-.169,1.077),(.107,.023,.078),gold)
box((0,-.189,1.077),(.065,.02,.044),boot)
for x in [-.149,.149]:
    box((x,-.136,1.046),(.092,.064,.106),leather)
    ball((x,-.18,1.066),(.015,)*3,gold)
rod((.221,-.071,1.045),(.247,.566,.459),.043,boot,.026)
rod((.21,-.217,1.175),(.221,-.071,1.045),.023,leather)
rod((.213,-.151,.965),(.223,.009,1.125),.022,gold)
ball((.21,-.22,1.18),(.036,)*3,gold)
bind('hips','Belt, pouches and sword')
# Deep cowl with opening, visible face, nose, beard and brow.
lathe([(0,.033,1.541,.16,.141),(0,.025,1.67,.166,.163),(0,.004,1.8,.142,.142),
       (0,.038,1.87,.084,.081),(0,.065,1.896,.015,.024)],cloth,12)
ball((0,-.09,1.693),(.142,.104,.148),'211b20')
ball((0,-.147,1.681),(.095,.078,.114),skin)
ball((0,-.179,1.622),(.089,.06,.072),'48261c')
ball((0,-.229,1.674),(.021,.026,.038),skin)
for s in [-1,1]:
    box((s*.043,-.22,1.711),(.062,.028,.017),'291716',rot(-s*.145,'Y'))
    ball((s*.044,-.217,1.693),(.018,.015,.011),'221819')
    rod((0,-.194,1.824),(s*.122,-.167,1.743),.025,blue)
    rod((s*.122,-.167,1.743),(s*.133,-.133,1.588),.024,blue,.04)
    rod((s*.129,-.144,1.74),(s*.118,-.06,1.801),.043,cloth)
bind('head','Hood, beard and face')
for s,side in [(1,'.L'),(-1,'.R')]:
    x=s*.105
    rod((x,0,.967),(x,0,.534),.106,'514342',.079)
    ball((x,0,.542),(.086,.09,.09),'574940')
    bind('thigh'+side,'Breeches'+side)
    rod((x,0,.539),(x,0,.1),.079,boot,.064)
    for z,r,k in [(.45,.092,leather),(.39,.083,'865037'),(.181,.069,leather)]:
        rod((x,0,z),(x,0,z+.045),r,k)
    bind('shin'+side,'Gaiter'+side)
    ball((x,-.061,.077),(.082,.156,.076),boot)
    box((x,-.065,.028),(.155,.27,.044),'21191c')
    bind('foot'+side,'Boot'+side)
    ball((s*.217,0,1.435),(.106,.103,.101),blue)
    rod((s*.217,0,1.45),(s*.26,0,1.14),.093,cloth,.067)
    rod((s*.226,0,1.367),(s*.231,0,1.332),.099,leather)
    bind('upper'+side,'Sleeve'+side)
    x=s*.26
    rod((x,0,1.15),(x,0,.86),.074,blue,.051)
    rod((x,0,1.045),(x,0,.871),.076,leather,.055)
    for z in [.9,1.017]:rod((x,0,z),(x,0,z+.022),.072,boot)
    bind('fore'+side,'Bracer'+side)
    ball((x,-.004,.807),(.051,.061,.094),boot)
    ball((x*.937,-.049,.82),(.036,.032,.043),leather)
    bind('hand'+side,'Glove'+side)
    lathe([(s*.168,.13,.463,.094,.153),(s*.142,.103,.734,.113,.168),
           (s*.119,.015,1.052,.102,.131)],cloth)
    rod((s*.221,.034,.509),(s*.197,-.041,1.015),.019,'876044')
    bind('coat'+side,'Split coat'+side)

# Solve planted foot positions analytically. Rotations are relative to the rest axes.
for i in range(9):
    t=tau*i/8
    f=i+1
    def pose(name,m,offset=None):
        b=rig.pose.bones[name]
        axes=b.bone.matrix_local.to_3x3()
        b.rotation_quaternion=(axes.inverted()@m@axes).to_quaternion()
        b.keyframe_insert('rotation_quaternion',frame=f)
        if offset is not None:
            b.location=axes.inverted()@V(offset)
            b.keyframe_insert('location',frame=f)
    h=.907+.036*sin(t)**2
    pose('hips',M.Identity(3),(.028*sin(t),0,h-.975))
    twist=.15*cos(t)
    pose('chest',rot(twist)@rot(.063,'X'))
    pose('head',rot(-twist*.9))
    for s,side in [(1,'.L'),(-1,'.R')]:
        phase=(i/8+(0 if s==1 else .5))%1
        u=(phase*2)%1
        y=.267*(2*u-1) if phase<.5 else .267*cos(pi*u)
        lift=0 if phase<.5 else .149*sin(pi*u)
        down=h-.115-lift
        from math import acos,atan2
        knee=acos(min(1,sqrt(y*y+down*down)/.86))
        thigh=atan2(y,down)-knee
        pose('thigh'+side,rot(thigh,'X'))
        pose('shin'+side,rot(2*knee,'X'))
        pose('foot'+side,rot(-thigh-2*knee+lift*1.49,'X'))
        pose('upper'+side,rot(.433*s*cos(t)+.08,'X'))
        pose('fore'+side,rot(-.264+.114*s*cos(t),'X'))
        pose('hand'+side,rot(.1,'X'))
        pose('coat'+side,rot(.137+.225*s*cos(t-.69),'X'))
rig.animation_data.action.name='Walk • planted feet • loop 1–8'
scene.frame_set(1)
frame((0,0,.912),96,96,4)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'source/Hans.blend'),compress=True)
scene.cycles.samples=4
for d,angle in [('down',0),('right',pi/2),('up',pi),('left',-pi/2)]:
    rig.parent.rotation_euler.z=angle
    for i in range(8):
        scene.frame_set(i+1)
        shot(d+str(i),g,(0,0,.912),96,96,4)
