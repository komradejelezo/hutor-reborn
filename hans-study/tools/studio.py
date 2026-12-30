"""Shared Cycles studio. Reuse the versioned V1 geometry library read-only."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent/'visual-overhaul/tools'))
import model as geo
geo.root = ROOT
from model import *
os.chdir(ROOT)
(ROOT/'build').mkdir(exist_ok=True)
scene.cycles.max_bounces=2
scene.render.fps=20
scene.frame_end=16
scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.41,.49,.61,1)
sun=bpy.data.objects['Sunset']
sun.rotation_euler=(.93,-.48,-.56)
sun.data.energy=3.25
sun.data.angle=.18
bpy.data.objects['Moon rim'].data.energy=2.55

def save(name):
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'source'/(name+'.blend')),compress=True)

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
def render(name,group,target,w,h,scale=2,samples=6,pitch=63,yaw=0,span=None):
    for g in scene.collection.children:g.hide_render=g.name not in ['Studio',group.name]
    cam.rotation_euler=(radians(pitch),0,radians(yaw))
    frame(target,w,h,scale)
    if span:cam.data.ortho_scale=span
    scene.cycles.samples=samples
    scene.render.filepath=str(ROOT/'build'/f'{name}.png')
    bpy.ops.render.render(write_still=True)
