import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from studio import *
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
    bone('upper'+side,(s*.217,0,1.45),(s*.28,0,1.14),'chest')
    bone('fore'+side,(s*.28,0,1.14),(s*.28,0,.863),'upper'+side)
    bone('hand'+side,(s*.28,0,.863),(s*.28,0,.711),'fore'+side)
    bone('coat'+side,(s*.134,.09,1.075),(s*.134,.17,.47),'hips')
    for j in range(3):
        bone('cape%d'%j+side,(s*.13,.15+.066*j,1.48-.364*j),(s*.13,.216+.066*j,1.116-.364*j),'chest' if not j else 'cape%d'%(j-1)+side)
bone('sword',(.213,0,1.05),(.246,.61,.42),'hips')
bone('satchel',(-.166,-.131,1.08),(-.18,-.15,.946),'hips')
bone('pack',(0,.16,1.436),(0,.16,1.23),'chest')
bpy.ops.object.mode_set(mode='OBJECT')

def bind(bone_name,label):
    o=flush(label)
    o.parent=rig
    o.parent_type='BONE'
    o.parent_bone=bone_name
    b=rig.data.bones[bone_name]
    o.matrix_parent_inverse=(b.matrix_local @ M.Translation((0,b.length,0))).inverted()

from math import exp, acos, atan2
def oval(p,r,k):
    x,y,z=p
    lathe([(x,y,z+r[2]*sin(t),r[0]*cos(t),r[1]*cos(t)) for t in [-1.55+i*.31 for i in range(11)]],k,18)
def organic(b,name):
    bind(b,name)
    o=bpy.data.objects[name]
    smooth(o)
    return o

def profile(rows,k,n=24):
    lathe([(0,y,z,rx,ry) for z,y,rx,ry in rows],k,n)
def wirepath(pts,r,k):
    curve(pts,r,k)
    for p in pts[1:-1]: ball(p,(r,)*3,k)
def strand(pts,r,k):
    for j,(p,q) in enumerate(zip(pts,pts[1:])):
        rod(p,q,r*(1-j/(len(pts)-1)),k,r*(1-(j+1)/(len(pts)-1))+.00015,6)

wine='892b26'
rust='b5432b'
wool='203e47'
indigo='19303c'
coal='211b1c'
hide='62301d'
calf='874832'
thread='c69355'
gold='e2b45d'
steel='8aa3aa'
skin='d79166'
deep='9b513d'
hair='402520'
hazel='674235'
black='20141a'
# Parametric facial cross-sections. Eye sockets and cheek planes are displaced
# on the same surface, with sculpted jaw taper and a projecting chin.
points=[(1.589,-.037,.024,.038),(1.604,-.028,.047,.064),(1.636,-.012,.064,.082),
        (1.662,-.005,.074,.091),(1.693,.0,.08,.096),(1.717,.002,.079,.096),
        (1.739,.003,.08,.102),(1.777,.009,.081,.098),(1.804,.01,.069,.078),
        (1.827,.02,.04,.049),(1.835,.022,.003,.008)]
rows=[]
for a,b in zip(points,points[1:]):
    for step in range(5):
        z,y,w,d=[v+(t-v)*step/5 for v,t in zip(a,b)]
        row=[]
        for j in range(80):
            t=tau*j/80
            x=w*cos(t)
            def gauss(x0,z0,rx,rz):return exp(-((abs(x)-x0)/rx)**2-((z-z0)/rz)**2)
            f=(.012*gauss(.032,1.705,.018,.014)-.009*gauss(.044,1.679,.019,.015)
              -.008*gauss(.021,1.727,.027,.011)-.005*gauss(0,1.641,.024,.013))
            row.append((x,y+sin(t)*d+f*max(0,-sin(t)),z))
        rows.append(row)
rings(rows,skin)
profile([(1.656,-.104,.007,.006),(1.663,-.11,.015,.013),(1.671,-.11,.014,.017),
         (1.698,-.098,.011,.014),(1.726,-.09,.01,.012),(1.738,-.086,.014,.01)],skin)
for s in [-1,1]:
    oval((.074*s,.002,1.672),(.016,.019,.033),skin)
    oval((.082*s,-.008,1.675),(.008,.009,.021),deep)
    oval((.013*s,-.105,1.664),(.008,.012,.007),skin)
    oval((.011*s,-.114,1.660),(.005,.004,.0022),hair)
    x=.033*s
    oval((x,-.081,1.703),(.019,.011,.0068),'d6b694')
    oval((x-.001,-.0915,1.703),(.0056,.002,.0058),'426058')
    oval((x-.001,-.0934,1.703),(.0029,.001,.004),black)
    oval((x-.003,-.0944,1.705),(.001,.0006,.001),'fff4cf*')
    wirepath([(s*.015,-.092,1.701),(s*.027,-.093,1.708),(s*.04,-.091,1.708),(s*.053,-.08,1.704)],.0019,hair)
    wirepath([(s*.016,-.093,1.699),(s*.033,-.092,1.697),(s*.052,-.08,1.703)],.0024,skin)
    strand([(s*.014,-.102,1.717),(s*.032,-.096,1.722),(s*.048,-.086,1.723),(s*.064,-.063,1.716)],.0067,hair)
    strand([(s*.019,-.095,1.692),(s*.035,-.091,1.69),(s*.054,-.075,1.695)],.0012,deep)
    strand([(s*.016,-.105,1.656),(s*.027,-.093,1.646),(s*.031,-.093,1.633)],.001,deep)
# Layered dark beard and moustache with grey guard hairs
profile([(1.563,-.068,.014,.024),(1.58,-.06,.042,.044),(1.612,-.039,.065,.064),
         (1.627,-.029,.071,.071),(1.649,-.007,.071,.068)],hair)
oval((0,-.097,1.635),(.025,.006,.005),'a35d47')
wirepath([(-.027,-.096,1.635),(0,-.104,1.638),(.026,-.096,1.635)],.0016,black)
for s in [-1,1]:
    for i in range(51):
        t=U(0,1)
        v=t*pi*.47
        k=C([hair,hair,coal,hazel,'976e4a' if i%4==0 else hair])
        strand([(s*.071*sin(v),-.038-.058*cos(v),1.624+.05*t*t+U(0,.007)),
                (s*.066*sin(v),-.04-.066*cos(v),1.603+.031*t),
                (s*.055*sin(v),-.057-.048*cos(v),1.578+.028*t),
                (s*.041*sin(v),-.09,1.552+.03*t+U(-.011,.022))],U(.002,.006),k)
    for i in range(18):
        t=U(0,1)
        strand([(s*.003,-.106,1.651+t*.007),(s*.019,-.107,1.646+t*.007),
                (s*.034,-.098,1.635+t*.009),(s*U(.035,.05),-.096,1.612+t*.016)],.0036,C([hazel,hair,coal]))
    for j in range(13):
        t=U(-.016,.018)
        strand([(s*.07,t,1.739),(s*.074,t-.022,1.687),(s*.069,t-.016,1.621)],.011,C([hair,coal,hazel]))
# Swept hair at the open edge of the hood
for j in range(42):
    x=U(-.068,.07)
    strand([(x-.009,-.031,1.812),(x,-.083+x*x*7,1.776),(x-.024,-.101+x*x*8,U(1.735,1.769))],.009,C([hair,hazel,coal]))
organic('head','Face • eyes, brows and beard')
# Folded open-front hood, double stitched at the edge
hood=[]
for i in range(19):
    t=i/18
    row=[]
    for j in range(35):
        a=-1.24+(pi+2.48)*j/34
        r=.119*(1+.36*(1-t)**5-.94*t**8)+.006*sin(9*a+4*t)
        row.append((r*cos(a),.019+r*sin(a)*1.22-.028*t,1.565+.314*t+.008*sin(4*a)*t))
    hood.append(row)
def patch(rows,k):
    start=len(verts)
    n=len(rows[0])
    for row in rows: verts.extend(row)
    for j in range(len(rows)-1):
        for i in range(n-1):
            q=start+j*n+i
            face((q,q+1,q+n+1,q+n),k)
# widen the hood opening at the cheeks
for i,row in enumerate(hood):
    for j,p in enumerate(row):
        x,y,z=p
        row[j]=(x*(1+.99*exp(-((z-1.678)/.107)**2)*exp(-(min(j,34-j)/5)**2)),y,z)
patch(hood,indigo)
for j in [0,34]:
    wirepath([row[j] for row in hood],.007,'395361')
    wirepath([(row[j][0],row[j][1]-.006,row[j][2]) for row in hood],.0013,thread)
o=organic('head','Travel hood')
o.modifiers.new('Lining','SOLIDIFY').thickness=.004

profile([(1.42,0,.103,.096),(1.53,.0,.078,.083),(1.655,.009,.066,.067)],skin)
profile([(.948,0,.186,.129),(1.038,0,.169,.118),(1.124,.004,.159,.119),
         (1.204,.004,.172,.132),(1.32,-.01,.204,.152),(1.391,-.012,.219,.15),
         (1.459,.004,.227,.124),(1.502,0,.174,.111),(1.531,0,.092,.084)],hide)
for s in [-1,1]:
    for i in range(5):
        pts=[(s*.029,-.155,1.265+i*.039),(s*.108,-.142,1.24+i*.04),(s*.178,-.081,1.193+i*.045)]
        curve(pts,.004,calf)
        for p in pts:ball(p,(.006,)*3,gold)
    # Cloak folds spread over clavicles
    for i in range(6):
        pts=[(s*(.039+.018*i),-.167+i*.008,1.42-i*.03),
             (s*(.173+.012*i),-.105,1.495-i*.018),(s*(.195+.01*i),-.015,1.482-i*.015),
             (s*.168,.137,1.44-i*.029)]
        curve(pts,.032,C([wool,wool,indigo]))
    for i in range(17):
        x=s*U(.075,.224)
        strand([(x,-.105,1.482),(x*1.14,-.13,1.443),(x*1.21,-.14,U(1.385,1.423))],.009,C(['665142','83654a','574235']))
for i in range(5):
    wraps=[]
    for k in range(8):
        a=tau*k/8
        wraps.append([((.186-.009*i+.023*cos(a))*cos(t),-.015+(.172-.003*i+.024*cos(a))*sin(t),
            1.50+i*.018+.026*sin(a)+.034*sin(t*2+i*.68)+.018*sin(t)+.004*cos(t*6+i))
            for t in [j*tau/48 for j in range(48)]])
    rings(wraps+[wraps[0]],C([wine,rust]))
strand([(.104,-.15,1.561),(.113,-.186,1.49),(.057,-.201,1.354)],.038,wine)
for r,y,k in [(.042,-.178,gold),(.032,-.185,coal),(.024,-.189,gold),(.014,-.195,'97321d')]:
    rod((-.115,y+.01,1.458),(-.115,y,1.458),r,k,n=16)
organic('chest','Quilted leather, fox collar and brooch')
# Curved baldrics, stitching, buckles
for s in [-1,1]:
    pts=[(s*.158,-.131,1.47),(s*.105,-.171,1.375),(s*.024,-.184,1.272),
         (-s*.071,-.147,1.17),(-s*.156,-.093,1.072)]
    for dx in [-.013,.013]:
        curve([(x+dx,y,z) for x,y,z in pts],.015,'49251c')
        curve([(x+dx,y-.015,z) for x,y,z in pts],.0018,thread)
    for x,y,z in pts[1:-1]:ball((x,y-.018,z),(.005,)*3,gold)
box((.074,-.201,1.334),(.068,.012,.068),gold,rot(.64,'Y'))
box((.074,-.21,1.334),(.05,.011,.046),calf,rot(.64,'Y'))
bind('chest','Cross belts and stitches')
# Belts, scabbard and mechanical attachments
profile([(.9,0,.216,.149),(.96,0,.21,.145),(1.072,0,.18,.132)],wool)
for z,r,k,h in [(1.028,.196,hide,.077),(1.025,.199,thread,.006),(1.102,.195,calf,.006)]:
    profile([(z,0,r,.158),(z+h,0,r,.158)],k)
for i in range(20):
    a=tau*i/20
    ball((.202*cos(a),.157*sin(a),1.066),(.009,)*3,gold)
for w,d,k in [(.115,-.164,gold),(.089,-.175,hide),(.041,-.181,steel)]:
    box((.011,d,1.067),(w,.013,w*.731),k,rot(.056,'Y'))
bind('hips','Leather belt • brass studs')
oval((-.166,-.136,.994),(.079,.053,.086),hide)
oval((-.166,-.168,1.025),(.076,.039,.048),calf)
box((-.166,-.209,.992),(.025,.009,.053),'41221a')
ball((-.166,-.22,1.003),(.011,)*3,gold)
organic('satchel','Medicine case')
# Steel blade sits inside a removable leather scabbard
A=V((.231,-.083,1.048))
D=V((.025,.747,-.665)).normalized()
P=V((0,.665,.747))
rod(A,A+D*.829,.028,steel,.008)
rod(A-P*.144,A+P*.144,.018,steel)
for s in [-1,1]:ball(A+P*.147*s,(.025,)*3,gold)
rod(A,A-D*.224,.021,hide)
for j in range(11):
    p=A-D*(.019+j*.018)
    rod(p,p-D*.005,.023,gold if j%5==0 else coal)
ball(A-D*.245,(.036,)*3,steel,12)
bind('sword','Sword • steel blade, guard and wire grip')
rod(A+D*.024,A+D*.857,.044,'3f2620',.028)
for t in [.025,.084,.24,.77,.813]:
    rod(A+D*t,A+D*(t+.019),.046-.017*t,steel if t>.1 else gold)
rod(A+D*.845,A+D*.886,.032,gold,.004)
bind('sword','Scabbard • remove to reveal blade')
oval((0,.235,1.31),(.175,.08,.158),hide)
for x in [-.109,.109]:
    box((x,.302,1.281),(.039,.029,.206),calf)
    ball((x,.324,1.333),(.019,)*3,gold)
rod((-.21,.222,1.465),(.21,.222,1.465),.079,'946a40',n=18)
for x in [-.15,.123]:rod((x,.222,1.465),(x+.034,.222,1.465),.084,hide,n=16)
for s in [-1,1]:
    for j in range(3):rod((s*(.211+.004*j),.222,1.465),(s*(.215+.004*j),.222,1.465),.062-.019*j,C([calf,hide]),n=14)
bind('pack','Oilskin roll and pack')
# Fitted chausses, tapered limbs, boot welts, individual digits
for s,side in [(1,'.L'),(-1,'.R')]:
    x=.105*s
    def form(rows,k):
        lathe([(x,y,z,w,d) for z,y,w,d in rows],k,18)
    form([(.5,0,.064,.067),(.55,-.012,.08,.087),(.602,0,.082,.092),
          (.619,0,.079,.086),(.735,0,.091,.107),(.82,0,.103,.121),(.951,0,.101,.123),(1,0,.072,.085)],'423537')
    form([(.787,0,.118,.156),(.813,0,.115,.143),(.966,0,.107,.127)],indigo)
    for z in [.802,.821]:rod((x,0,z),(x,0,z+.007),.125,calf)
    oval((x,-.067,.548),(.068,.048,.079),hide)
    organic('thigh'+side,'Quilted thigh and knee'+side)
    form([(.085,0,.058,.065),(.144,0,.058,.061),(.184,0,.065,.07),(.204,0,.061,.066),
          (.337,.014,.076,.085),(.422,.012,.078,.081),(.481,0,.069,.073),(.548,0,.068,.069)],'432a23')
    for z,r in [(.153,.073),(.189,.071),(.342,.085),(.429,.089),(.465,.086)]:
        rod((x,.01,z),(x,.01,z+.024),r,calf)
        box((x+s*r,-.008,z+.012),(.01,.031,.021),steel)
    for j in range(9):
        z=.193+j*.031
        rod((x-.028,-.062,z),(x+.028,-.062,z+.035),.004,thread)
        rod((x+.028,-.062,z),(x-.028,-.062,z+.035),.004,thread)
    organic('shin'+side,'Laced gaiter'+side)
    form([(.004,-.065,.069,.14),(.026,-.065,.075,.148),(.043,-.06,.072,.151)],coal)
    form([(.038,-.065,.071,.147),(.067,-.065,.073,.152),(.081,-.066,.072,.142),
          (.104,-.019,.067,.091),(.158,0,.057,.06)],'502d20')
    oval((x,-.162,.068),(.063,.064,.028),'653c2a')
    organic('foot'+side,'Stitched boot'+side)
    x=.28*s
    lathe([(x,0,1.114,.062,.066),(x,0,1.188,.07,.074),(.263*s,0,1.304,.084,.079),
           (.236*s,0,1.4,.093,.102),(.233*s,0,1.456,.086,.093),(.22*s,0,1.489,.054,.066)],wool,18)
    for j in range(4):
        z=1.338+j*.033
        x0=s*(.249-.004*j)
        rod((x0,0,z),(x0,0,z+.036),.102,hide if not j%2 else calf,.093,18)
        ball((x0+s*.078,-.062,z+.014),(.009,)*3,steel)
    organic('upper'+side,'Layered shoulder'+side)
    form([(.851,0,.045,.048),(.927,0,.052,.055),(1.071,0,.071,.077),(1.142,0,.069,.068),(1.171,0,.065,.062)],indigo)
    rod((x,0,.895),(x,0,1.062),.058,hide,.079,16)
    for z,r in [(.888,.059),(.925,.065),(1.038,.081)]:
        rod((x,0,z),(x,0,z+.023),r,calf)
        ball((x,-r,z+.011),(.011,)*3,steel)
    organic('fore'+side,'Leather bracer'+side)
    oval((x,0,.82),(.04,.056,.076),hide)
    for j in range(4):
        y=-.036+.023*j
        p=(x,y,.8)
        q=(x-.012*s,y-.004,.74+.007*abs(j-1))
        rod(p,q,.014,'48281f')
        ball(q,(.014,)*3,calf)
    rod((x,-.033,.839),(x-.034*s,-.048,.777),.021,calf)
    organic('hand'+side,'Glove'+side)

# Cloth skinning on two chains of three bones. Weight interpolation along
# both axes prevents cracks along the back seam as the cloth trails the hips.
cape=[]
for i in range(34):
    t=i/33
    row=[]
    for j in range(39):
        u=(j-19)/19
        x=u*(.221+.188*t**1.65)
        y=.185+.192*t-.169*u*u+(.023+.019*t)*cos(19*u+2*t)
        z=1.488-1.084*t+.045*u*u+.022*cos(13*u)*t**4
        row.append((x,y,z))
    cape.append(row)
patch(cape,wool)
for j in range(38):
    for i in [28,30,32]:
        colors[i*38+j]=thread if i==30 and j%2 else wine
o=smooth(flush('Mantle • six weighted controls'))
o.parent=rig
for s,side in [(1,'.L'),(-1,'.R')]:
    for k in range(3):
        vg=o.vertex_groups.new(name='cape%d'%k+side)
        for i in range(34):
            for j in range(39):
                around=min(1,max(0,.5+s*(j-19)/19))
                weight=around*max(0,1-abs(min(2,max(0,i/11-.46))-k))
                if weight:vg.add([i*39+j],weight,'REPLACE')
o.modifiers.new('Drape','ARMATURE').object=rig
o.modifiers.new('Heavy wool','SOLIDIFY').thickness=.01

for k in (gold,steel):texture(k,78,metal=.67)
for k in (wine,wool,indigo,rust):texture(k,79,(1,1,2),.32)
for k in (calf,hide,skin,hair):texture(k,55,power=.1 if k==skin else .38)

for i in range(17):
    t=tau*i/16
    def pose(name,m,offset=None):
        b=rig.pose.bones[name]
        axes=b.bone.matrix_local.to_3x3()
        b.rotation_quaternion=(axes.inverted()@m@axes).to_quaternion()
        b.keyframe_insert('rotation_quaternion',frame=i+1)
        if offset is not None:
            b.location=axes.inverted()@V(offset)
            b.keyframe_insert('location',frame=i+1)
    h=.912+.041*sin(t-.205)**2
    roll=.031*sin(t)
    twist=.145*cos(t-.14)
    pose('hips',rot(roll,'Y'),(.022*sin(t),.008*sin(2*t),h-.975))
    pose('chest',rot(twist)@rot(.083+.017*cos(2*t),'X')@rot(-1.5*roll,'Y'))
    pose('head',rot(-twist*.87)@rot(-.087+.014*sin(2*t),'X'))
    pose('pack',rot(.049*sin(2*t-.72),'X'))
    pose('satchel',rot(.144*sin(t-.64),'X'))
    pose('sword',rot(.092*sin(t-.24),'X')@rot(.031*cos(2*t)))
    for s,side in [(1,'.L'),(-1,'.R')]:
        phase=(i/16+(0 if s==1 else .5))%1
        u=phase*2%1
        y=.264*((2*u-1) if phase<.5 else cos(pi*u))-.008*sin(2*t)
        lift=0 if phase<.5 else .148*sin(pi*u)**1.42*(1.18-.52*u)
        down=h-.115-lift-.105*s*roll
        knee=acos(min(1,sqrt(y*y+down*down)/.86))
        thigh=atan2(y,down)-knee
        pose('thigh'+side,rot(-roll*.64,'Y')@rot(thigh,'X'))
        pose('shin'+side,rot(2*knee,'X'))
        pose('foot'+side,rot(-thigh-2*knee+lift*2.5-.046*cos(t)*s,'X'))
        arm=s*cos(t-.23)
        pose('upper'+side,rot(.39*arm+.117,'X')@rot(-s*.075,'Y'))
        pose('fore'+side,rot(-.345+.157*arm,'X'))
        pose('hand'+side,rot(.081+.069*sin(t)*s,'X'))
        pose('coat'+side,rot(.145+.21*s*cos(t-.49),'X'))
        for j in range(3):
            pose('cape%d'%j+side,rot(.05+.08*s*cos(t-j*.48-.42)+.038*sin(2*t-j*.71),'X')@rot(.042*sin(t-j*.6),'Y'))
rig.animation_data.action.name='Forest stride • 01 to 16'
scene.frame_set(1)
frame((0,0,.89),96,96,6)
save('Hans')
render('portrait',g,(0,-.05,1.617),480,540,1,22,86,10,.653)
render('figure',g,(0,0,.89),460,816,1,12,83,22,2.05)
for d,a in [('down',0),('right',pi/2),('up',pi),('left',-pi/2)]:
    rig.parent.rotation_euler.z=a
    for i in range(16):
        scene.frame_set(i+1)
        render(d+str(i),g,(0,0,.91),96,96,3,3)
