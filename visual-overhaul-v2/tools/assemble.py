"""Editable master, the same model collection origins projected to the glade."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from studio import *
import bpy
source=ROOT/'source'
groups={}
for blend in [source/'Hans.blend',source/'Grove.blend',source/'Hamlet.blend',ROOT.parent/'visual-overhaul/source/Yard.blend']:
    with bpy.data.libraries.load(str(blend)) as (src,dst):
        dst.collections=[k for k in src.collections if k!='Studio']
    for g in dst.collections:
        scene.collection.children.link(g)
        groups[g.name]=next(o for o in g.objects if o.parent is None)
pitch=radians(27)
def place(key,x,y,s=1):
    o=groups[key]
    o.location=((x-480)/32,(270-y)/(32*sin(pitch)),0)
    o.scale=(s,s,s)
def layer(key,x,y,s,z):
    place(key,x,y+32*s*z*cos(pitch),s)
layer('Izba',304,162,.945,2.59)
layer('Granary',687,100,.704,2.18)
layer('Well',680,273,.98,1.85)
layer('Pine',827,302-134*1.12,1.12,4.67)
layer('Birch',118,90,1.05,3.6)
layer('Wattle fence',192,387,1.026,.56)
layer('Wayside light',311,364,.9,1.34)
place('Ground cover',822,302,.72)
place('Hans',529,337)
# Terrain with packed pixel texture. Editable UVs project to the orthographic view.
bpy.ops.mesh.primitive_plane_add(size=2,location=(0,0,-.015))
plane=bpy.context.object
plane.name='Meadow and fork • packed ground'
plane.scale=(15,540/64/sin(pitch),1)
m=material('5c6932')
tex=m.node_tree.nodes.new('ShaderNodeTexImage')
tex.image=bpy.data.images.load(str(ROOT/'build/earth.png'))
tex.image.pack()
tex.interpolation='Closest'
tex.location=(-650,120)
m.node_tree.links.new(tex.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs[0])
plane.data.materials.append(m)
frame((0,0,0),960,540)
scene.frame_set(1)
save('Hutor-V2')
