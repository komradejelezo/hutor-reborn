"""Animal and forest-spirit rigs. Rest faces +X. Coordinates in metres."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from stage import *
import stage
def bone(name,p,q,parent='body'):
    b=rig.data.edit_bones.new(name)
    b.head=p;b.tail=q
    if parent:b.parent=rig.data.edit_bones[parent]
def fur(p,q,w,k):
    d=V(q)-V(p)
    m=V(p)+.43*d+V((0,0,w*.69))
    rod(p,m,w,k,w*.72,6)
    rod(m,q,w*.73,k,.001,6)
def paw(p,w,k):
    x,y,z=p
    ball((x,y,z),(w,w*.74,w*.43),k)
    for j in [-1,0,1]:
        q=V((x+w*.64,y+j*w*.32,z-.016))
        ball(q,(w*.54,w*.28,w*.32),k)
        rod(q,q+V((w*.61,0,-.016)),.013,'251e1d',.001)
def path(nodes,r,k):
    for i,(p,q) in enumerate(zip(nodes,nodes[1:])):
        rod(p,q,r*(1-.145*i),k,r*(.89-.145*i),9)
        ball(q,(r*(.85-.145*i),)*3,k)
def wolf():
    bone('body',(-.52,0,.71),(.48,0,.78),None)
    bone('head',(.39,0,.84),(.92,0,.92))
    bone('jaw',(.793,0,.854),(1.21,0,.753),'head')
    bone('tail',(-.487,0,.791),(-1.256,0,.246))
    for s in [-1,1]:
        for f in [-1,1]:
            j=str(s)+'_'+str(f)
            bone('leg'+j,(f*.426,.154*s,.74),(.54 if f==1 else -.31,.154*s,.419))
            bone('hock'+j,(.54 if f==1 else -.31,.154*s,.419),(.5 if f==1 else -.65,s*.154,.106),'leg'+j)
    bpy.ops.object.mode_set(mode='OBJECT')
    k='403734';deep='231f22';ash='766456';white='ab9479'
    furcoat=[k,deep,'594a43','302b2e','62524b']
    ball((-.09,0,.727),(.68,.234,.26),k,21)
    ball((.289,0,.735),(.373,.284,.391),k,21)
    ball((-.436,0,.713),(.26,.226,.242),k)
    for i in range(480):
        x=U(-.53,.54);a=U(0,tau)
        r=.22+.08*exp(-((x-.32)/.25)**2)
        p=V((x,.86*r*cos(a),.752+r*sin(a)))
        fur(p,p+V((U(-.22,-.11),.055*cos(a),-.047+.052*sin(a))),U(.027,.062),C(furcoat if sin(a)<.6 else [deep,k]))
    bind('Winter coat','body')
    path([(-.48,0,.813),(-.722,0,.652),(-.94,0,.42),(-1.171,0,.338)],.118,k)
    for j in range(94):
        a=j*2.398
        u=U(0,1)
        p=V((-.564-u*.557,.091*sin(a),.76-u*.455+.067*cos(a)))
        fur(p,p+V((-.193,.03*sin(a),-.084+.03*cos(a))),.051,C(furcoat if u<.65 else [deep,k]))
    bind('Brush','tail')
    for s in [-1,1]:
        y=.154*s
        for f in [-1,1]:
            j=str(s)+'_'+str(f)
            p=(f*.42,y,.762);q=(.54 if f==1 else -.31,y,.419)
            h=(.491 if f==1 else -.68,y,.217)
            ankle=(.532 if f==1 else -.635,y,.095)
            rod(p,q,.129,k,.068)
            ball((p[0],y,.69),(.166,.126,.23),k)
            ball(q,(.083,.071,.107),k)
            for n in range(28):
                a=n*.365
                v=V((p[0]+.129*cos(a),y+.11*sin(a),U(.598,.78)))
                fur(v,v+V((-.065,.007*s,-.153)),.029,C(furcoat))
            bind('Scapula or haunch '+j,'leg'+j)
            path([q,h,ankle],.062,k)
            paw((ankle[0]+.015,y,.058),.109,ash)
            bind('Hock and toes '+j,'hock'+j)
    ball((.644,0,.874),(.327,.246,.294),k,24)
    ball((.865,0,.947),(.235,.194,.223),ash,24)
    for i in range(195):
        a=U(0,tau);x=U(.493,.858)
        p=V((x,.199*sin(a),.895+.224*cos(a)))
        fur(p,p+V((-.223,.082*sin(a),-.105+.08*cos(a))),U(.03,.064),C(furcoat))
    for s in [-1,1]:
        for k0,rad,dy in [(deep,.096,0),('6f4941',.056,.036)]:
            rod((.793+dy,s*.12,1.027),(.76+dy,s*.194,1.304),rad,k0,.006,13)
        for j in range(25):
            a=j*.24
            fur((.943,s*.122,.913+.069*cos(a)),(.737,s*U(.192,.25),.707+.115*cos(a)),.03,C([ash,white,k]))
        ball((.999,s*.123,.988),(.067,.043,.041),deep)
        ball((1.028,s*.151,.989),(.022,.015,.012),'e1ad57*')
        rod((1.045,s*.105,1.0),(.89,s*.173,1.079),.029,k,.018)
    rod((.913,0,.931),(1.234,0,.857),.116,ash,.063,14)
    ball((1.227,0,.863),(.069,.084,.049),'181519',14)
    for s in (-1,1):
        rod((.961,s*.076,.853),(1.21,s*.04,.816),.048,white,.032)
        for j in range(6):
            p=V((1.028+j*.03,s*(.072-.004*j),.818-j*.007))
            rod(p,p+V((0,0,-.052 if j==4 else -.024)),.011,'d9bb91',.001)
    bind('Mask and ears','head')
    rod((.82,0,.796),(1.212,0,.764),.111,k,.037,13)
    rod((.933,0,.812),(1.204,0,.782),.087,'392021',.034)
    bind('Lower jaw','jaw')

def leshy():
    bone('body',(-.155,0,.819),(.243,0,1.545),None)
    bone('head',(.25,0,1.553),(.619,0,1.539))
    for s in (-1,1):
        bone('arm'+str(s),(.148,s*.346,1.416),(.446,s*.58,.586))
        bone('leg'+str(s),(-.1,s*.227,.809),(.04,s*.328,.097))
    bpy.ops.object.mode_set(mode='OBJECT')
    bark=['51321b','302219','694720','35291a']
    moss=['5b5e1b','3c4519','353818','726522']
    glow='c9ee70*'
    lathe([(-.164,0,.63,.212,.286),(-.154,0,.937,.26,.282),(-.111,0,1.24,.385,.397),(.125,0,1.487,.39,.474),(.15,0,1.62,.299,.339)],bark[0],22)
    for i in range(156):
        a=tau*i/156
        path([(-.18+.207*cos(a),.262*sin(a),.768),(-.156+.331*cos(a+.28),.294*sin(a+.28),1.105),
              (.065+.36*cos(a+.51),.39*sin(a+.51),1.378),(.225+.262*cos(a+.4),.357*sin(a+.4),1.556)],U(.015,.045),C(bark))
    for i in range(192):
        a=tau*i/192
        p=V((.1+.26*cos(a),.378*sin(a),1.534+U(-.03,.079)))
        fur(p,p+V((-.451,.21*sin(a),U(-.47,-.18))),U(.037,.098),C(moss))
    for i in range(19):
        p=V((.21,U(-.34,.34),1.549))
        q=p+V((U(-1.04,-.52),U(-.4,.38),U(.02,.53)))
        m=p.lerp(q,.59)+V((0,.02,.094))
        path([p,m,q],U(.018,.045),C(bark))
        fur(m,q+V((.08,.09,.146)),.022,C(bark))
    for s in (-1,1):
        for i in range(10):
            p=V((U(-.294,.038),s*U(.38,.487),U(1.31,1.587)))
            rod(p,p+V((0,s*.068,.058)),.014,'ae894c')
            ball(p+V((0,s*.069,.064)),(.057,.061,.031),'bf682e')
    for i in range(145):
        a=U(0,tau)
        p=V((.32+.26*cos(a),.445*sin(a),1.527))
        fur(p,p+V((-.16,.083*sin(a),U(-.41,-.098))),U(.013,.043),C(moss))
    bind('Twisted trunk | fungi | moss','body')
    for s in [-1,1]:
        path([(-.13,s*.202,.814),(.156,s*.31,.517),(-.258,s*.365,.219),(-.125,s*.365,.096)],.148,bark[0])
        paw((-.034,s*.368,.066),.167,bark[1])
        for j in range(19):
            p=V((.024,s*.328,.62))+V((U(-.1,.137),U(-.088,.091),0))
            fur(p,p+V((-.245,.012,-.267)),.044,C(moss))
        bind('Roots '+str(s),'leg'+str(s))
        hand=V((.69 if s>0 else .314,s*.62,.92 if s>0 else .63))
        elbow=V((.184,s*.58,1.02))
        for i in range(20):
            a=tau*i/20
            path([(.135+.158*cos(a),s*.407+.12*sin(a),1.48),elbow+V((.115*cos(a),.13*sin(a),0)),hand+V((.058*cos(a),.064*sin(a),0))],.036,C(bark+moss))
        ball(hand,(.112,.119,.109),bark[0])
        for j in range(5):
            p=hand+V((.046,j*.044-.084,0))
            path([p,p+V((.101,0,-.109)),p+V((.081,0,-.228))],.028,bark[2])
        if s>0:
            path([(.649,.61,0),hand,(.764,.61,1.52),(.667,.61,1.91),(.744,.61,2.071),(.984,.61,2.112),(1.077,.61,1.934)],.063,bark[0])
            for i in range(19):fur((.746,.61,1.81),(.78+U(-.1,.14),.63,1.52+U(-.1,.06)),.019,C(moss))
        for i in range(62):
            a=U(0,tau)
            p=V((.2+.13*cos(a),s*.556+.12*sin(a),U(.985,1.291)))
            fur(p,p+V((-.083,.068*sin(a),U(-.242,-.085))),.033,C(moss+bark))
        bind('Branch arm '+str(s),'arm'+str(s))
    ball((.448,0,1.515),(.299,.251,.305),bark[0],24)
    ball((.597,0,1.391),(.158,.157,.117),bark[1])
    for s in [-1,1]:
        ball((.674,s*.114,1.529),(.061,.087,.048),'221917')
        ball((.728,s*.123,1.526),(.023,.041,.019),glow)
        rod((.734,s*.036,1.549),(.563,s*.255,1.66),.051,bark[2],.023)
        path([(.431,s*.12,1.716),(.221,s*.336,1.854),(.026,s*.419,2.128)],.048,bark[1])
        fur((.235,s*.323,1.855),(.353,s*.55,2.014),.028,bark[0])
        for i in range(27):
            p=V((.609,s*U(.04,.171),1.399))
            fur(p,p+V((.046,-s*.037,U(-.317,-.13))),.027,C(moss))
    rod((.682,0,1.597),(.844,0,1.397),.079,bark[2],.02)
    for j in range(-4,5):
        rod((.764-.003*j*j,j*.033,1.403),(.754-.003*j*j,j*.033,1.348),.016,'c6a778',.002)
    bind('Antlers | beard | ember eyes','head')
for name in ['wolf','leshy']:
    scene,rig=init(name,False)
    rig.animation_data_clear()
    arm=bpy.data.armatures.new(name)
    rig.data=arm
    bpy.context.view_layer.objects.active=rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    wolf() if name=='wolf' else leshy()
    for k in list(stage.materials):
        if not k.endswith('*'):texture(k,61,(.6,1,2),power=.49)
    for k,state in enumerate(['idle','advance','strike','fall']):
        clip(state,1+8*k)
        for i in range(8):
            t=i*pi/4;f=i/7
            reset()
            hit=sin(pi*f)**2 if k==2 else 0
            fall=f if k==3 else 0
            pose('body',rot(.047*sin(t)+hit*.14,'Y')@rot(1.54*fall,'X'),(.23*hit,0,.02*sin(2*t)-.54*fall))
            pose('head',rot(.06*sin(t+.63)-hit*.27,'Y')@rot(.079*cos(t)))
            if name=='wolf':
                pose('jaw',rot(.044+.29*hit+.024*cos(t),'Y'))
                pose('tail',rot(.31*sin(t))@rot(.053*cos(t),'Y'))
                for s in [-1,1]:
                    for side in [-1,1]:
                        j=str(s)+'_'+str(side)
                        a=.53*s*side*sin(t) if k==1 else 0
                        pose('leg'+j,rot(a-.25*hit,'Y'))
                        pose('hock'+j,rot(-a*.7+.31*max(0,s*side*cos(t))*(k==1),'Y'))
            else:
                for s in [-1,1]:
                    pose('leg'+str(s),rot(.38*s*sin(t)*(k==1),'Y'))
                    pose('arm'+str(s),rot(.088*s*sin(t)-(.86 if s<0 else .135)*hit,'Y'))
            store(k*8+i+1)
    rig.animation_data.action.name=name+' | forest encounter'
    save(32)
    snap('body',-46 if name=='leshy' else -23,504,9,2.96,.978 if name=='leshy' else .698)
    snap('face',-51,384,9,1.11 if name=='leshy' else .92,1.563 if name=='leshy' else .968,85,-.451 if name=='leshy' else -.704,.35 if name=='leshy' else .54)
    for i in range(32):
        scene.frame_set(i+1)
        snap(str(i),-43 if name=='leshy' else -24,232,3)
