"""Common rig, editable object batches, clip markers and orthographic camera."""
import bpy,random,sys,os
from pathlib import Path
from math import *
from mathutils import Vector as V, Matrix as M
ROOT=Path(__file__).resolve().parents[1]
os.chdir(ROOT)
out=ROOT/'build/raw'
out.mkdir(exist_ok=True,parents=True)
rng=random.Random(634)
C,U=rng.choice,rng.uniform
def rot(angle,axis='Z'):return M.Rotation(angle,3,axis)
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

def texture(key, scale, stretch=(1,1,1), power=.27, metal=0):
    m=material(key)
    if 'finished' in m:return
    m['finished']=1
    tree=m.node_tree
    bs=tree.nodes['Principled BSDF']
    bs.inputs['Metallic'].default_value=metal
    bs.inputs['Roughness'].default_value=.42 if metal else .77
    bs.inputs['Specular IOR Level'].default_value=.42 if metal else .1
    def node(t,x,y=0):
        a=tree.nodes.new('ShaderNode'+t)
        a.location=(x,y)
        return a
    wire=tree.links.new
    coord=node('TexCoord',-1260)
    v=node('VectorMath',-1040)
    v.operation='MULTIPLY'
    v.inputs[1].default_value=stretch
    wire(coord.outputs['Object'],v.inputs[0])
    noise=node('TexNoise',-820)
    noise.inputs['Scale'].default_value=scale
    noise.inputs['Detail'].default_value=3
    noise.inputs['Distortion'].default_value=.18
    wire(v.outputs[0],noise.inputs['Vector'])
    ramp=node('ValToRGB',-560)
    for e,s,pos in zip(ramp.color_ramp.elements,[1-power,1+power],[.28,.72]):
        e.position=pos
        e.color=tuple(c*s for c in m.diffuse_color[:3])+(1,)
    wire(noise.outputs[0],ramp.inputs[0])
    wire(ramp.outputs[0],bs.inputs['Base Color'])
    bump=node('Bump',-460,-280)
    bump.inputs['Distance'].default_value=.037/scale
    bump.inputs['Strength'].default_value=.42
    wire(noise.outputs[0],bump.inputs['Height'])
    wire(bump.outputs[0],bs.inputs['Normal'])

def curve(points,r,key,n=7):
    for a,b in zip(points,points[1:]):rod(a,b,r,key,n=n)
def smooth(o):
    for p in o.data.polygons:p.use_smooth=True
    return o
def init(who,human=True):
    global scene,cam,rig,base,group,materials,key
    key=who
    materials={}
    bpy.ops.wm.open_mainfile(filepath=str(ROOT.parent/'hans-face/source/Hans-A.blend'))
    scene=bpy.context.scene
    rig=next(o for o in scene.objects if o.type=='ARMATURE')
    base=rig.parent
    rig.data.pose_position='POSE'
    group=bpy.data.collections.new(who+' | attachments')
    scene.collection.children.link(group)
    if not human:
        for ob in list(scene.objects):
            if ob.type=='MESH':bpy.data.objects.remove(ob,do_unlink=True)
    cam=scene.camera
    scene.render.use_persistent_data=True
    scene.cycles.max_bounces=1
    scene.render.fps=10
    scene.render.filepath='//proof/'
    bpy.context.preferences.filepaths.save_version=0
    return scene,rig
def boneparent(o,name):
    o.parent=rig
    o.parent_type='BONE'
    o.parent_bone=name
    b=rig.data.bones[name]
    o.matrix_parent_inverse=(b.matrix_local@M.Translation((0,b.length,0))).inverted()
    return o
def bind(name,bone,soft=True):
    o=flush(name)
    if soft:smooth(o)
    return boneparent(o,bone)
def pose(name,m,p=(0,0,0)):
    b=rig.pose.bones[name]
    a=b.bone.matrix_local.to_3x3()
    b.rotation_quaternion=(a.inverted()@m@a).to_quaternion()
    b.location=a.inverted()@V(p)
def reset():
    for b in rig.pose.bones:b.matrix_basis=M.Identity(4)
def store(frame):
    for b in rig.pose.bones:
        b.keyframe_insert('rotation_quaternion',frame=frame)
        b.keyframe_insert('location',frame=frame)
def save(end):
    scene.frame_start=1
    scene.frame_end=end
    scene.frame_set(1)
    scene.cycles.samples=24
    scene.render.use_persistent_data=False
    cam.rotation_euler=(radians(83),0,0)
    cam.location=V((0,0,.94))+cam.rotation_euler.to_matrix()@V((0,0,8))
    cam.data.ortho_scale=2.21
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'source'/f'{key}.blend'),compress=True)
    scene.render.use_persistent_data=True
def snap(name,angle=0,size=216,samples=2,span=4.8,z=.82,pitch=82,y=0,x=0):
    base.rotation_euler.z=radians(angle)
    cam.rotation_euler=(radians(pitch),0,0)
    cam.location=V((x,y,z))+cam.rotation_euler.to_matrix()@V((0,0,8))
    cam.data.ortho_scale=span
    scene.render.resolution_x=scene.render.resolution_y=size
    scene.cycles.samples=samples
    scene.render.filepath=str(out/f'{key}-{name}.png')
    bpy.ops.render.render(write_still=True)
def showcase(tall=2.24,head=1.665):
    snap('face',-21,396,12,.565,head,88,-.045)
    snap('body',15,510,8,tall,.95,86)
def clip(name,start):
    scene.timeline_markers.new(name,frame=start)
