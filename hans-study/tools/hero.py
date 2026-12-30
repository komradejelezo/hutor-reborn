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
    bone('upper'+side,(s*.235,0,1.45),(s*.343,0,1.14),'chest')
    bone('fore'+side,(s*.343,0,1.14),(s*.343,0,.863),'upper'+side)
    bone('hand'+side,(s*.343,0,.863),(s*.343,0,.711),'fore'+side)
    for j in range(3):
        bone('cape%d'%j+side,(s*.13,.15+.066*j,1.45-.34*j),(s*.13,.216+.066*j,1.11-.34*j),'chest' if not j else 'cape%d'%(j-1)+side)
bone('satchel',(-.166,-.131,1.08),(-.18,-.15,.946),'hips')
bone('pack',(0,.16,1.436),(0,.16,1.23),'chest')
bpy.ops.object.mode_set(mode='OBJECT')

def bind(bone_name,label,tier=1):
    o=flush(label)
    o['tier']=tier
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

wool='383338'
ash='463e3e'
slate='282429'
coal='1e191c'
hide='533020'
dark='321b15'
calf='76422a'
thread='b17449'
gold='bd8852'
skin='ca865e'
deep='853e29'
hair='241614'
hazel='40241a'
black='130e10'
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
# Stubble follows the cheek and jaw surface.
for i,poly in enumerate(faces):
    x,y,z=V(verts[poly[0]])
    if z < 1.623+.053*(x/.073)**2+.004*cos(370*x) and y<.04:
        colors[i]='553027' if z<1.615+.05*(x/.073)**2 else '854934'

profile([(1.656,-.104,.007,.006),(1.663,-.11,.015,.013),(1.671,-.11,.014,.017),
         (1.698,-.098,.011,.014),(1.726,-.09,.01,.012),(1.738,-.086,.014,.01)],skin)
for s in [-1,1]:
    oval((.074*s,.002,1.672),(.016,.019,.033),skin)
    oval((.082*s,-.008,1.675),(.008,.009,.021),deep)
    oval((.013*s,-.105,1.664),(.008,.012,.007),skin)
    oval((.011*s,-.114,1.660),(.005,.004,.0022),hair)
    x=.033*s
    oval((x,-.081,1.703),(.019,.011,.0068),'d6b694')
    oval((x-.001,-.0915,1.703),(.0056,.002,.0058),'39221b')
    oval((x-.001,-.0934,1.703),(.0029,.001,.004),black)
    oval((x-.003,-.0944,1.705),(.001,.0006,.001),'fff4cf*')
    wirepath([(s*.015,-.092,1.701),(s*.027,-.093,1.708),(s*.04,-.091,1.708),(s*.053,-.08,1.704)],.0019,hair)
    wirepath([(s*.016,-.093,1.699),(s*.033,-.092,1.697),(s*.052,-.08,1.703)],.0024,skin)
    strand([(s*.014,-.102,1.714),(s*.032,-.096,1.722),(s*.048,-.086,1.723),(s*.064,-.063,1.716)],.0078,hair)
    strand([(s*.019,-.095,1.692),(s*.035,-.091,1.69),(s*.054,-.075,1.695)],.0012,deep)
    strand([(s*.016,-.105,1.656),(s*.027,-.093,1.646),(s*.031,-.093,1.633)],.001,deep)
oval((0,-.097,1.635),(.025,.006,.005),'a35d47')
wirepath([(-.027,-.096,1.635),(0,-.104,1.638),(.026,-.096,1.635)],.0016,black)
for s in [-1,1]:
    for i in range(18):
        t=U(0,1)
        strand([(s*.003,-.106,1.651+t*.007),(s*.019,-.107,1.646+t*.007),
                (s*.034,-.098,1.635+t*.009),(s*U(.035,.05),-.096,1.625+t*.016)],.0024,C([hazel,hair,coal]))
    for j in range(13):
        t=U(-.016,.018)
        strand([(s*.07,t,1.739),(s*.074,t-.022,1.687),(s*.069,t-.016,1.621)],.011,C([hair,coal,hazel]))
def patch(rows,k):
    start=len(verts)
    n=len(rows[0])
    for row in rows: verts.extend(row)
    for j in range(len(rows)-1):
        for i in range(n-1):
            q=start+j*n+i
            face((q,q+1,q+n+1,q+n),k)
# Split fringe, sharp locks disappearing into the shadow under the hood.
for s in [-1,1]:
    for j in range(27):
        u=j/27
        x=(.012+.061*u)*s
        y=-.104+.033*u*u
        strand([(x*.62,-.083,1.805),(x*.87,y,1.774),
                (x,y-.005,1.746+.014*cos(7*u)),
                (x+.008*s,y+.005,1.727+U(-.01,.024)+.012*cos(13*u+s))],
               U(.006,.012),C([hair,black,hair,hazel]))
    for j in range(16):
        x=s*.021*j/16
        strand([(x,-.094,1.621),(x*.7,-.092,1.605+U(-.003,.008))],.0019,hair)
for i,(x,y,z) in enumerate(verts):
    verts[i]=(1.21*x,1.12*y-.045,1.542+(z-1.589)*1.08)
head=organic('head','Hans • face and fringe')

# Anchor a small sample of walk_down_02 to brow, cheek and chin geometry.
# UVs are in rest space and stay with the head as it turns. The eyes, hair,
# eyebrows, nostrils and lips remain independently shaded geometry.
def complexion(o):
    ref=ROOT.parent/'HutorReborn/assets/characters/hans/frames/walk_down_02.png'
    im=bpy.data.images.load(str(ref))
    im.pack()
    im.filepath='//walk_down_02.png'
    mesh=o.data
    uv=mesh.uv_layers.new(name='Face • original down 02')
    for loop in mesh.loops:
        x,y,z=mesh.vertices[loop.vertex_index].co
        uv.data[loop.index].uv=((480+610*x)/960,1-(251-748*(z-1.665))/1344)
    for slot in o.material_slots:
        if slot.material not in [material(k) for k in [skin,'553027','854934']]:continue
        m=slot.material.copy()
        slot.material=m
        tree=m.node_tree
        img=tree.nodes.new('ShaderNodeTexImage')
        img.image=im
        img.location=(-825,150)
        mix=tree.nodes.new('ShaderNodeMixRGB')
        mix.location=(-455,100)
        mix.inputs[1].default_value=m.diffuse_color
        mix.inputs[0].default_value=.77
        tree.links.new(img.outputs['Color'],mix.inputs[2])
        tree.links.new(mix.outputs[0],tree.nodes['Principled BSDF'].inputs['Base Color'])
complexion(head)


def seam(pts,r=.0016,k=thread):
    for a,b in zip(pts,pts[1:]):
        a,b=V(a),V(b)
        n=max(1,int((a-b).length/.014))
        for i in range(n):
            rod(a.lerp(b,(i+.16)/n),a.lerp(b,(i+.68)/n),r,k,n=5)

# Front to rear cloth sections: the mouth of the hood peaks above the brow.
hood=[]
for y,w,h,bend in [(-.189,.169,1.814,.135),(-.151,.179,1.85,.097),
                   (-.115,.181,1.88,.078),(-.055,.17,1.897,.05),
                   (.016,.174,1.904,.032),(.085,.169,1.876,0),
                   (.136,.145,1.835,.009),(.168,.105,1.774,.016),
                   (.173,.045,1.689,.026),(.169,.002,1.58,.03)]:
    row=[]
    for j in range(49):
        u=(j-24)/24
        t=abs(u)
        a=1.55*u
        x=w*(sin(a)*(1.065+.19*t**4)+.019*sin(16*a+15*y)*t)
        z=h-(h-1.459)*(1-cos(a))+.021*(1-t)*t
        row.append((x,y+bend*(1-cos(a*2.32))*.5+.005*sin(11*a+z*16)*t,z))
    hood.append(row)
patch(hood,wool)
wirepath(hood[0],.007,hide)
o=organic('head','Peaked travelling hood')
o.modifiers.new('Heavy cloth','SOLIDIFY').thickness=.008
wirepath([row[24] for row in hood],.004,coal)
wirepath(hood[2],.0028,slate)
wirepath([(x,y-.006,z) for x,y,z in hood[0]],.0028,calf)
bind('head','Hood • turned seams',2)
seam([(x,y-.009,z) for x,y,z in hood[0]],.0022)
for j in (23,25):seam([(x,y,z+.002) for x,y,z in (row[j] for row in hood)],.0012,'84634c')
bind('head','Hood • saddle stitching',3)
profile([(1.419,0,.112,.099),(1.535,0,.08,.087),(1.65,-.008,.068,.067)],'553027')
profile([(.84,0,.19,.154),(.872,0,.204,.157),(1.032,0,.182,.135),
         (1.137,0,.178,.131),(1.273,-.01,.205,.15),(1.373,-.01,.235,.155),
         (1.431,0,.249,.136),(1.487,0,.202,.119),(1.52,0,.107,.085)],slate)
for i in range(4):
    wraps=[]
    for k in range(10):
        a=-tau*k/10
        wraps.append([((.162-.009*i+.021*cos(a))*cos(t),-.029+(.16-.002*i+.025*cos(a))*sin(t),
            1.426+i*.038+.026*sin(a)+.014*sin(t*2+i*1.9)+(.065-.014*i)*sin(t))
            for t in [j*tau/48 for j in range(48)]])
    rings(wraps+[wraps[0]],'2b2624')
organic('chest','Wrapped cowl and dark doublet')
wirepath([(0,-.161,.857),(0,-.141,1.038),(0,-.165,1.258),(0,-.17,1.4)],.006,coal)
for i in range(9):
    z=.89+i*.053
    ball((0,-(.168 if z<.96 or z>1.16 else .15),z),(.006,)*3,'885b36')
bind('chest','Placket and buttons',2)

# One continuous, open coat with flutes and torn tails. Control half width,
# half depth and the front opening independently at each cross section.
coat=[]
for z,w,d,y,gap in [(1.514,.19,.136,0,.125),(1.466,.26,.166,0,.163),
                   (1.38,.26,.19,0,.136),(1.26,.226,.184,0,.114),
                   (1.15,.216,.174,0,.119),(1.042,.221,.176,0,.128),
                   (.92,.239,.202,.012,.146),(.823,.257,.214,.018,.158),
                   (.702,.283,.23,.025,.17),(.579,.312,.246,.038,.192),
                   (.48,.35,.257,.052,.206),(.452,.379,.268,.091,.215),
                   (.36,.421,.28,.117,.236)]:
    row=[]
    for j in range(105):
        u=(j-52)/52
        a=u*(pi-__import__('math').asin(gap/w))
        fold=(.011+.03*max(0,1-z))*(cos(39*u+z*3)+.57*cos(68*u-z*4)+.27*sin(92*u+z))
        tear=(.043*cos(42*u)+.024*sin(91*u)+.015*cos(75*u)+U(-.021,.021)+.03*sin(11*u)) if z<.4 else 0
        row.append(((w+fold)*sin(a),y+(d+fold)*cos(a)-.05*u**8,z+tear))
    coat.append(row)
patch(coat,wool)
for j in (0,-1):wirepath([r[j] for r in coat],.008,dark)
def drape(label,tier):
    o=smooth(flush(label))
    o['tier']=tier
    o.parent=rig
    for s,side in [(1,'.L'),(-1,'.R')]:
        for k in range(3):
            vg=o.vertex_groups.new(name='cape%d'%k+side)
            for i,v in enumerate(o.data.vertices):
                x,y,z=v.co
                weight=min(1,max(0,.5+s*x*5))*max(0,1-abs(min(2,max(0,(1.31-z)/.38))-k))
                if weight:vg.add([i],weight,'REPLACE')
    o.modifiers.new('Drape','ARMATURE').object=rig
    return o
drape('Weathered long coat',1).modifiers.new('Wool lining','SOLIDIFY').thickness=.009
for j in (0,-1):
    wirepath([(x,y-.007,z) for x,y,z in (r[j] for r in coat)],.0036,calf)
for j in (6,28,52,76,98):
    wirepath([r[j] for r in coat],.0045,slate)
wirepath(coat[-1],.004,hide)
drape('Panels and binding',2)
for j in (0,-1):
    seam([(x,y-.011,z) for x,y,z in (r[j] for r in coat)],.0017)
for i in range(510):
    j=int(U(0,104))
    k=int(U(1,12))
    p=V(coat[k][j]).lerp(V(coat[k+1][j]),U(0,1))
    strand([p,p+V((U(-.006,.006),0,U(.003,.016)))],U(.001,.0038),C([calf,ash,thread,coal]))
drape('Frayed edges and wear',3)
# Leatherwork. Bent ribbons, rolled edges and solid brass buckles.
def buckle(x,y,z,w,h,side=-1):
    pts=[(x+i*w/2,y,z+j*h/2) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1),(-1,-1)]]
    wirepath(pts,.005,gold)
    rod((x-w/2,y+side*.003,z),(x+w*.09,y+side*.003,z),.003,gold)
def ribbon(pts,w,k):
    rows=[[(x+dx,y,z) for dx in (-w/2,w/2)] for x,y,z in pts]
    patch(rows,k)
    for j in [0,1]:
        wirepath([r[j] for r in rows],.004,dark)
def disc(x,y,z,r):
    rod((x,y+.005,z),(x,y-.005,z),r,gold,n=16)
    rod((x,y+.008,z),(x,y-.008,z),r*.63,dark,n=16)
paths=[]
for s in [-1,1]:
    pts=[(s*.132,-.141,1.388),(s*.097,-.17,1.322),(s*.025,-.188,1.238),
         (-s*.054,-.177,1.167),(-s*.145,-.141,1.085)]
    strap=[(s*.127,.193,1.355),(s*.164,.158,1.436),(s*.198,.048,1.49),
           (s*.211,-.062,1.474),(s*.204,-.144,1.421),(s*.189,-.16,1.297),
           (s*.19,-.118,1.07)]
    for path in [pts,strap]:
        ribbon(path,.062,hide)
        paths.append(path)
disc(0,-.203,1.213,.027)
bind('chest','Shoulder straps • crossed harness')
for path in paths:
    for dx in [-.017,.017]:
        seam([(x+dx,y+(.004 if y>0 else -.004),z+.003) for x,y,z in path],.0014,'a36944')
    for x,y,z in path[1:-1]:ball((x,y-.006,z),(.004,)*3,gold)
bind('chest','Oiled leather • stitches',3)
profile([(.999,0,.209,.169),(1.079,0,.204,.161)],dark)
box((0,-.17,1.04),(.088,.019,.068),hide)
buckle(0,-.186,1.04,.08,.061)
bind('hips','Belt and rectangular buckle')
for x in [-.082,.09]:
    box((x,-.16,1.041),(.021,.021,.092),hide)
    ball((x,-.175,1.06),(.005,)*3,gold)
bind('hips','Belt keepers',2)

def pouch(x,y,z,w,d,h,side):
    def shell(z0,depth,width,height,k):
        rows=[]
        for v,b in [(-1,.7),(-.91,.92),(-.71,1),(.66,1),(.93,.94),(1,.75)]:
            def rounded(a):return abs(a)**.46*(1 if a>0 else -1)
            rows.append([(x+width*b*rounded(cos(t))/2,y+depth*b*rounded(sin(t))/2,z0+height*v/2)
                for t in [j*tau/24 for j in range(24)]])
        rings(rows,k)
    shell(z,d,w,h,hide)
    shell(z+h*.278,d*1.11,w*1.035,h*.41,calf)
    py=y+side*d*.56
    wirepath([(x+w*i,py,z+h*(.065+.12*i*i)) for i in [-.44,-.28,0,.28,.44]],.005,dark)
    box((x,py,z),(.17*w,.014,h*.43),dark)
    ball((x,py+side*.01,z),(.008,)*3,gold)
for s in [-1,1]:
    pouch(s*.214,-.146,.977,.096,.087,.165,-1)
pouch(.135,-.188,.946,.069,.069,.092,-1)
organic('satchel','Belt pouches')
oval((0,.176,1.267),(.148,.069,.148),dark)
pouch(0,.263,1.259,.321,.189,.358,1)
pouch(0,.346,1.185,.281,.105,.141,1)
for s in [-1,1]:
    pouch(s*.162,.255,1.186,.064,.12,.148,1)
    ribbon([(s*.089,.19,1.41),(s*.089,.247,1.453),(s*.089,.341,1.432),
            (s*.089,.376,1.388),(s*.089,.389,1.273),(s*.089,.412,1.217),
            (s*.089,.41,1.141),(s*.089,.333,1.085)],.03,dark)
    buckle(s*.089,.39,1.337,.034,.033,1)
    buckle(s*.089,.421,1.203,.034,.031,1)
for z,h,r,k in [(1.071,.169,.033,'825034'),(1.24,.023,.019,gold),(1.26,.018,.016,dark)]:
    rod((-.202,.245,z),(-.202,.245,z+h),r,k,n=16)
organic('pack','Flap pack and side flask')
for z in [1.075,1.103,1.216,1.239]:
    rod((-.202,.245,z),(-.202,.245,z+.008),.035,gold,n=16)
for s in [-1,1]:
    for i in range(6):ball((s*.089,.398,1.26+i*.022),(.003,)*3,calf)
    seam([(s*.071,.366,1.42),(s*.071,.383,1.32),(s*.071,.422,1.161)])
bind('pack','Flask rims and strap holes',2)

def cloth(rows,k):
    rings([[(x+w*cos(a)*(1+.08*sin(8*a+z*29)),y+d*sin(a)*(1+.07*cos(7*a+z*21)),
            z+.014*sin(3*a+z*39)+.009*cos(a+z*23)) for a in [tau*j/32 for j in range(32)]]
            for x,y,z,w,d in rows],k)
for s,side in [(1,'.L'),(-1,'.R')]:
    x=.111*s
    def form(rows,k):
        lathe([(x,y,z,w,d) for z,y,w,d in rows],k,24)
    cloth([(x,0,z,w,d) for z,w,d in [(.464,.078,.081),(.506,.091,.092),(.536,.096,.11),
        (.567,.088,.094),(.59,.096,.105),(.628,.092,.101),(.739,.101,.123),
        (.858,.113,.14),(.962,.104,.129),(1,.082,.09)]],'302b29')
    for z,r in [(.546,.114),(.61,.115),(.729,.132)]:
        strand([(x-.076,-.053,z+.036*s),(x-.021,-r,z+.002),(x+.061,-.081,z-.021*s)],.016,'36302d')
    oval((x,-.014,.54),(.089,.092,.087),'302b29')
    organic('thigh'+side,'Trousers'+side)
    form([(.074,0,.062,.065),(.147,0,.066,.072),(.177,0,.07,.08),(.19,0,.062,.068),
          (.217,0,.072,.08),(.246,0,.066,.073),(.34,.006,.087,.09),(.434,0,.091,.098),
          (.491,0,.087,.092),(.54,0,.069,.078)],dark)
    form([(.387,0,.09,.101),(.406,0,.099,.103),(.475,0,.102,.109),(.489,0,.092,.097)],hide)
    organic('shin'+side,'Turned boot shafts'+side)
    for z,r in [(.163,.073),(.202,.074),(.27,.077),(.398,.1),(.473,.103)]:
        wirepath([(x+r*cos(a),r*1.07*sin(a),z+.011*sin(2*a+z*40)) for a in [j*tau/24 for j in range(25)]],.005,hide if z<.3 else dark)
    bind('shin'+side,'Ankle creases'+side,2)
    form([(.004,-.065,.072,.145),(.026,-.065,.078,.152),(.04,-.065,.077,.15)],coal)
    form([(.035,-.065,.076,.148),(.069,-.065,.078,.153),(.084,-.066,.072,.142),
          (.113,-.029,.067,.111),(.158,0,.064,.071)],hide)
    oval((x,-.161,.069),(.068,.064,.033),hide)
    organic('foot'+side,'Boot and sole'+side)
    seam([(x+.077*cos(a),-.065+.15*sin(a),.042) for a in [j*tau/36 for j in range(37)]],.002)
    bind('foot'+side,'Stitched welt'+side,3)
    x=.343*s
    cloth([(s*a,0,z,w,w*1.12) for a,z,w in [(.336,1.095,.066),(.339,1.153,.079),
        (.326,1.181,.074),(.32,1.22,.09),(.311,1.254,.082),(.296,1.354,.094),
        (.264,1.428,.102),(.245,1.468,.086),(.231,1.49,.048)]],wool)
    oval((x,0,1.143),(.078,.086,.079),wool)
    for i in range(3):
        z=1.18+i*.042
        a=x-s*(z-1.18)*.26
        strand([(a+s*.066,-.012,z-.009),(a+s*.048,-.066,z-.008),(a,-.098,z+.012),(a-s*.044,-.064,z+.033)],.013,wool)
    organic('upper'+side,'Shoulder and sleeve'+side)
    cloth([(x,0,z,w,w*1.09) for z,w in [(.837,.061),(.88,.069),(.964,.071),(.994,.081),
          (1.014,.074),(1.052,.086),(1.082,.078),(1.122,.084),(1.159,.066)]],wool)
    for z,r in [(.884,.072),(.968,.081)]:
        rod((x,0,z),(x,0,z+.019),r,hide,n=20)
    for i in range(4):
        z=1.009+i*.032
        strand([(x+s*.067,0,z+.027),(x+s*.048,-.066,z-.001),(x,-.094,z-.015),(x-s*.055,-.059,z+.002)],.012,wool)
    organic('fore'+side,'Cuffed sleeve'+side)
    buckle(x+s*.031,-.077,.976,.028,.024)
    bind('fore'+side,'Sleeve fastener'+side,2)
    for b,lo,hi,r in [('upper',1.19,1.44,.093),('fore',.9,1.14,.081)]:
        for i in range(85):
            z=U(lo,hi)
            a=U(0,tau)
            p=(x-s*max(0,z-1.18)*.29+r*cos(a),r*1.1*sin(a),z)
            strand([p,V(p)+V((.003,0,U(.003,.013)))],U(.001,.003),C([ash,calf,thread,coal]))
        bind(b+side,'Mottled '+b+side,3)
    oval((x,-.009,.824),(.051,.068,.078),slate)
    for j in range(4):
        y=-.055+.031*j
        a=(x+.009*s,y,.803)
        b=(x+.004*s,y,.752+.007*abs(j-1))
        c=(x-.022*s,y-.005,b[2]-.026+.005*abs(j-1))
        rod(a,b,.018,slate,.016)
        rod(b,c,.015,skin,.012)
        ball(b,(.015,)*3,skin)
        ball(c,(.012,)*3,skin)
    rod((x,-.048,.839),(x-.036*s,-.068,.775),.022,slate)
    oval((x-.037*s,-.069,.765),(.016,.016,.027),skin)
    organic('hand'+side,'Fingerless glove'+side)

for k in (gold,'825034'):texture(k,78,metal=.49)
for k in (wool,slate,coal):texture(k,68,(1,1,2),.51)
for k in (dark,calf,hide,skin,hair):texture(k,51,power=.11 if k==skin else .46)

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
        pose('upper'+side,rot(.35*arm+.091,'X')@rot(-s*.026,'Y'))
        pose('fore'+side,rot(-.276+.125*arm,'X'))
        pose('hand'+side,rot(.081+.069*sin(t)*s,'X'))
        for j in range(3):
            pose('cape%d'%j+side,rot(.01+.064*s*cos(t-j*.48-.42)+.038*sin(2*t-j*.71),'X')@rot(.042*sin(t-j*.6),'Y'))
rig.animation_data.action.name='Forest stride • 01 to 16'
def detail(tier):
    for o in g.objects:
        o.hide_render=o.hide_viewport=o.get('tier',1)>tier

# Oblique warm key and a soft bounce under the brim.
sun.rotation_euler=(1.13,-.31,-.81)
sun.data.energy=3.6
scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.31,.32,.38,1)
fill=obj('Bounce',bpy.data.lights.new('Warm bounce','AREA'))
fill.location=(.54,-2,1.42)
fill.rotation_euler=(V((0,0,1.39))-fill.location).to_track_quat('-Z','Y').to_euler()
fill.data.color=(1,.78,.61)
fill.data.energy=11
fill.data.shape='DISK'
fill.data.size=1.15
scene.frame_set(5)
rig.data.pose_position='REST'
views=[('front',0),('right',pi/2),('back',pi),('left',-pi/2)]
# Save independently editable scenes. Higher tiers remain available in the
# Outliner, hidden in both viewport and render in the lighter editions.
if 'proof' in sys.argv:
    for name,a in [('front',0),('angle',.59),('profile',pi/2)]:
        rig.parent.rotation_euler.z=a
        render('proof-'+name,g,(0,-.05,1.618),384,384,1,8,86,0,.64)
    sys.exit(0)
for tier in [3,2,1]:
    detail(tier)
    rig.parent.rotation_euler.z=0
    rig.data.pose_position='POSE'
    scene.frame_set(5)
    rig.show_in_front=False
    cam.rotation_euler=(radians(86),0,0)
    frame((0,0,.94),432,648)
    cam.data.ortho_scale=2.11
    scene.render.filepath='//renders/'
    scene.cycles.samples=24
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.overlay.show_overlays=False
            space.shading.color_type='MATERIAL'
            space.region_3d.view_perspective='CAMERA'
    if 'sides' not in sys.argv:save('Hans-0%d'%tier)
    if 'sides' not in sys.argv:
        rig.data.pose_position='REST'
        for d,a in views:
            rig.parent.rotation_euler.z=a
            render(f'{tier}-{d}',g,(0,0,.94),384,576,1,10,86,0,2.11)
        rig.parent.rotation_euler.z=.55
        render(f'{tier}-angle',g,(0,0,.94),384,576,1,10,86,0,2.11)
        rig.parent.rotation_euler.z=0
        render(f'{tier}-face',g,(0,-.05,1.618),400,400,1,22,86,0,.64)
    rig.data.pose_position='POSE'
    for d,a in views:
        rig.parent.rotation_euler.z=a
        if 'sides' in sys.argv and d in ['front','back']:continue
        # Keep space behind the heels for the flying hem in both profiles.
        target=(-.094*sin(a),0,.94)
        for i in range(16):
            scene.frame_set(i+1)
            render(f'{tier}-{d}-{i}',g,target,168,252,1,3,86,0,2.11)
