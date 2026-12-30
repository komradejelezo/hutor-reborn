"""Blender 4.3, metres. Each batch is editable geometry with material slots."""
import bpy, random, os, sys
from math import sin, cos, pi, radians, sqrt
from mathutils import Vector as V, Matrix as M
from pathlib import Path

root=Path(__file__).resolve().parents[1]
os.chdir(root)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=5
scene.cycles.max_bounces=2
scene.cycles.use_denoising=False
scene.render.film_transparent=True
scene.render.resolution_percentage=100
scene.view_settings.view_transform='Standard'
scene.render.fps=12
scene.frame_end=8
scene.render.image_settings.color_mode='RGBA'
bpy.context.preferences.filepaths.save_version=0
rng=random.Random(827)
U,C=rng.uniform,rng.choice
tau=2*pi
Z=V((0,0,1))
def rot(angle,axis='Z'):
    return M.Rotation(angle,3,axis)

materials={}
def material(key):
    if key not in materials:
        m=bpy.data.materials.new(key)
        m.use_nodes=True
        rgb=[(int(key[i:i+2],16)/255)**2.2 for i in (0,2,4)]+[1]
        m.diffuse_color=rgb
        bs=m.node_tree.nodes['Principled BSDF']
        bs.inputs['Base Color'].default_value=rgb
        bs.inputs['Roughness'].default_value=.91
        bs.inputs['Specular IOR Level'].default_value=.08
        if key.endswith('*'):
            bs.inputs['Emission Color'].default_value=rgb
            bs.inputs['Emission Strength'].default_value=2
        materials[key]=m
    return materials[key]

def obj(name,data):
    o=bpy.data.objects.new(name,data)
    group.objects.link(o)
    return o

def collection(name,loc=(0,0,0),angle=0):
    global group,base
    group=bpy.data.collections.new(name)
    scene.collection.children.link(group)
    base=obj(name,None)
    base.location=loc
    base.rotation_euler.z=angle
    return group

verts,faces,colors=[],[],[]
def face(ids,key):
    faces.append(ids)
    colors.append(key)

def flush(name):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],faces)
    keys=list(dict.fromkeys(colors))
    for k in keys: mesh.materials.append(material(k))
    mesh.polygons.foreach_set("material_index",[keys.index(k) for k in colors])
    mesh.update()
    o=obj(name,mesh)
    o.parent=base
    verts.clear(); faces.clear(); colors.clear()
    return o

def rings(rows,key):
    start=len(verts)
    n=len(rows[0])
    for row in rows: verts.extend(row)
    face(tuple(reversed(range(start,start+n))),key)
    for j in range(len(rows)-1):
        a=start+n*j
        for i in range(n):
            k=(i+1)%n
            face((a+i,a+k,a+k+n,a+i+n),key)
    a=start+(len(rows)-1)*n
    face(tuple(range(a,a+n)),key)

def box(p,size,key,R=None):
    x,y,z=[s/2 for s in size]
    m=R if R is not None else M.Identity(3)
    rings([[V(p)+m@V((u,v,h)) for u,v in [(-x,-y),(x,-y),(x,y),(-x,y)]] for h in [-z,z]],key)

def rod(a,b,r,key,r2=None,n=8):
    d=V(b)-V(a)
    q=d.to_track_quat('Z','Y')
    rings([[V(p)+q@V((s*cos(tau*i/n),s*sin(tau*i/n),0)) for i in range(n)]
           for p,s in [(a,r),(b,r if r2 is None else r2)]],key)

def lathe(rows,key,n=10):
    rings([[V((x+rx*cos(tau*i/n),y+ry*sin(tau*i/n),z)) for i in range(n)]
            for x,y,z,rx,ry in rows],key)

def ball(p,r,key,n=8):
    x,y,z=p
    lathe([(x,y,z+r[2]*sin(t),max(.001,r[0]*cos(t)),max(.001,r[1]*cos(t)))
           for t in [-1.56,-.67,0,.67,1.56]],key,n)

def setup():
    global cam
    collection('Studio')
    scene.world=bpy.data.worlds.new('Blue hour')
    scene.world.use_nodes=True
    scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.34,.46,.62,1)
    cam=obj('Orthographic',bpy.data.cameras.new('Pixel camera'))
    cam.data.type='ORTHO'
    cam.rotation_euler=(radians(63),0,0)
    scene.camera=cam
    for name,col,angle,power in [('Sunset',(1,.78,.53),(.85,-.65,-.35),3.7),
                                  ('Moon rim',(.56,.78,1),(-1.1,.4,0),2.1)]:
        light=obj(name,bpy.data.lights.new(name,'SUN'))
        light.data.color=col
        light.data.energy=power
        light.data.angle=.14
        light.rotation_euler=angle
setup()
def frame(target,w,h,scale=1):
    cam.location=V(target)+cam.rotation_euler.to_matrix()@V((0,0,65))
    cam.data.ortho_scale=max(w,h)/32
    scene.render.resolution_x=w*scale
    scene.render.resolution_y=h*scale
def shot(name,group,target,w,h,scale=2):
    for g in scene.collection.children: g.hide_render=g.name!='Studio' and g!=group
    frame(target,w,h,scale)
    scene.render.filepath=str(root/'build'/(name+'.png'))
    bpy.ops.render.render(write_still=True)

wood=['795136','825a39','70442e','956442','68442e']
shade='3a2722'
rim='c48d56'
stone=['676562','504b49','757067','555655','6a6257']
iron='302e32'
red='91352a'
def roof(width,depth,high,slope,tile):
    a=__import__('math').atan(slope)
    rows=round(width/cos(a)/tile)
    for s in [-1,1]:
        R=rot(s*a,'Y')
        top=V((0,0,high))
        for i in range(rows):
            y=-depth
            while y<depth-.01:
                length=min(depth-y,U(.61,.93)*tile)
                p=top+R@V((s*(i+.5)*tile,y+length/2,0))
                box(p,(tile*1.23,length*.99,tile*.135),C(['574437','473932','534338','5b5041','655143','463b36','68523a']),R@rot(s*.111,'Y'))
                if U(0,1)<.23:
                    box(p+R@V((s*.16*tile,0,.108*tile)),(.44*tile,.75*length,.025),C(['66643e','514f32','83794a']),R)
                y+=length
        for y in [-depth,depth]:
            mid=top+R@V((s*tile*rows/2,y,0))
            for z,h,k in [(0,.47,wood[0]),(.14,.075,rim),(-.17,.065,rim)]:
                box(mid+R@V((0,0,tile*z)),(tile*(rows+1.2),tile*.33,h*tile),k,R)
            for i in range(rows*2):
                p=top+R@V((s*(i+.35)*tile/2,y-tile*.19,0))
                box(p,(tile*.15,.04,tile*.15),C([rim,red]),R@rot(.785,'Y'))
        rod((s*width,-depth-.13,high-width*slope),(s*width,depth+.13,high-width*slope),tile*.21,shade)
    rod((0,-depth-.14,high+.08),(0,depth+.12,high+.08),tile*.23,wood[2])
    for s in [-1,1]:
        rod((0,-depth,high),(s*tile*.77,-depth,high+.79*tile),.16*tile,rim,.11*tile)
        ball((s*tile*.74,-depth,high+.8*tile),(.18*tile,.19*tile,.22*tile),wood[1])

def window(x,y,z,scale=1):
    def panel(dx,dy,dz,w,d,h,k):
        box((x+dx*scale,y+dy*scale,z+dz*scale),(w*scale,d*scale,h*scale),k)
    panel(0,0,0,1.29,.18,1.49,shade)
    for i in range(3):
        for j in range(3):
            panel((i-1)*.295,-.1,(j-1)*.34,.247,.06,.29,C(['ff932c*','ffac3b*','e66519*','cf601d*']))
    for s in [-1,1]:
        panel(s*.542,-.16,0,.157,.18,1.34,rim)
        panel(s*.542,-.26,0,.073,.045,1.33,red)
        for j in range(-3,4):
            panel(s*.545,-.29,.175*j,.06,.04,.07,'e6c694')
        panel(0,-.18,s*.65,1.52,.32,.15,wood[3])
        panel(0,-.22,s*.744,1.62,.31,.055,rim)
        rod((x,y-.16*scale,z+1.014*scale),(x+s*.79*scale,y-.16*scale,z+.72*scale),.08*scale,rim)
    for j in range(-2,3):
        panel(j*.19,-.17,.78,.13,.12,.34-abs(j)*.08,red)
    panel(0,-.18,1.06,.12,.13,.19,rim)

def cottage():
    g=collection('Izba',(-4,4,0),-.28)
    for y in [-2.52,2.52]:
        for i in range(14):
            ball((-3.25+.5*i,y,.18),(.38,.29,U(.22,.36)),C(stone))
    for x in [-3.34,3.34]:
        for i in range(10): ball((x,-2.3+.51*i,.2),(.31,.36,.25),C(stone))
    flush('Fieldstone footing')
    for i in range(22):
        z=.46+i*.246
        w=3.68 if i<12 else 3.54-(i-12)*.35
        for y in [-2.52,2.52]:
            rod((-w,y,z),(w,y,z),.156,C(wood),n=12)
            if y<0:
                for j in range(11):
                    x=U(-w,w)
                    rod((x,y-.153,z),(min(w,x+U(.08,.67)),y-.15,z+.01),.014,C([shade,rim]),.003,4)
        if i<12:
            for x in [-3.33,3.33]:
                rod((x,-2.88,z),(x,2.88,z),.16,C(wood),n=12)
                rod((x,-2.89,z),(x,-2.9,z),.116,rim,.116)
                rod((x,-2.9,z),(x,-2.91,z),.061,wood[0])
    flush('Notched logs')
    roof(4,3.31,6.02,.722,.486)
    flush('Split shingles, carved bargeboards and ridge')
    for x in [-2.19,-.32]:window(x,-2.69,1.91)
    window(0,-2.68,4.26,.72)
    for x in [1,2.79]:box((x,-2.72,1.72),(.21,.29,2.61),wood[2])
    box((1.89,-2.75,1.7),(1.58,.12,2.57),shade)
    for i in range(7):box((1.23+i*.217,-2.84,1.71),(.202,.13,2.34),C(wood))
    for z in [1,2.41]:
        box((2.21,-2.934,z),(.96,.053,.1),iron)
        for x in [1.81,2.12,2.51]:ball((x,-2.97,z),(.034,)*3,rim)
    ball((1.41,-3,1.61),(.092,)*3,rim)
    for i in range(3):
        box((1.85,-3.12-i*.34,.43-.155*i),(2.43,.49,.18),C(wood))
    for x in [.79,2.94]:
        rod((x,-3.35,.45),(x,-3.35,3.18),.102,wood[1])
        for z in [.63,2.6,2.77]:box((x,-3.35,z),(.29,.29,.106),rim)
        rod((x,-3.36,2.44),(x+(.52 if x<1 else -.52),-3.36,3),.08,wood[0])
    box((1.88,-3.19,3.19),(2.82,1.65,.17),shade,rot(.23,'X'))
    for i in range(11):box((.58+i*.26,-3.22,3.3),(.25,1.66,.105),C(wood),rot(.23,'X'))
    box((.78,-3.5,2.17),(.22,.22,.39),'ff9c2c*')
    for z in [1.96,2.39]:box((.78,-3.5,z),(.33,.33,.08),iron)
    flush('Carved nalichniki, porch and lantern')
    for i in range(10):
        for j in [-1,1]:
            box((-2.18+(j*.205 if i%2 else 0),.9+(j*.205 if not i%2 else 0),4.06+.24*i),
                (.4 if i%2 else .82,.82 if i%2 else .4,.233),C(stone))
    box((-2.18,.9,6.44),(1.03,1.03,.23),shade)
    flush('Chimney')
    return g

def well():
    g=collection('Well',(6,0,0),-.34)
    rod((0,0,0),(0,0,1.07),.97,"27282b",n=24)
    for i in range(4):
        for j in range(13):
            a=(j+i*.5)*tau/13
            box((cos(a),sin(a),.146+i*.28),(.42 if i<3 else .55,.514,.277),C(stone),rot(a))
    for s in [-1,1]:
        box((s*1.14,0,1.79),(.2,.24,3.58),wood[1])
        for z in [1.33,2.9]:box((s*1.14,0,z),(.23,.27,.13),iron)
        rod((s*1.14,0,2.47),(s*.32,0,3.46),.085,rim)
    rod((-1.43,0,2),(1.62,0,2),.134,wood[0])
    for j in range(10):rod((j*.055-.275,0,2),(j*.055-.23,0,2),.17,rim)
    rod((0,-.155,2),(0,-.155,.31),.034,rim)
    rod((1.53,0,2),(1.53,0,1.58),.062,iron)
    rod((1.53,0,1.58),(1.93,0,1.58),.071,rim)
    rod((0,0,.31),(0,0,1.08),.8,'14282b')
    flush('Stone ring and windlass')
    roof(1.62,1.03,4,.61,.323)
    flush('Well canopy')
    for z,r,h,k in [(1.13,.19,.48,wood[1]),(1.23,.21,.045,iron),(1.55,.25,.06,iron)]:
        rod((-.38,-.89,z),(-.38,-.89,z+h),r,k,r+h*.14)
    for i in range(10):
        def point(t):return (-.38+.24*cos(t),-.89,1.6+.26*sin(t))
        rod(point(pi*i/10),point(pi*(i+1)/10),.023,iron)
    flush('Bucket')
    return g

if __name__=='__main__' and 'props' in sys.argv:
    home=cottage()
    spring=well()
    frame((0,0,1),960,540)
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'source/Buildings.blend'),compress=True)
    shot('izba',home,(-4,4,2.65),384,352)
    shot('well',spring,(6,0,1.85),160,176)
