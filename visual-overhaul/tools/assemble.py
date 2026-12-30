"""Create an independent master shot with an editable action and all geometry."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from model import *
groups={}
for file in ['Buildings','Hans','Landscape','Yard']:
    with bpy.data.libraries.load(str(root/'source'/(file+'.blend'))) as (src,dst):
        dst.collections=[c for c in src.collections if c!='Studio']
    for c in dst.collections:
        scene.collection.children.link(c)
        groups[c.name]=next(o for o in c.objects if o.parent is None)
for key,position in [('Izba',(-4.75,1.65,0)),('Scots pine',(11,-4,0)),('Ground cover',(11,-4,0)),
                     ('Wattle fence',(-8,-8,0)),('Wayside light',(-4,-8,0)),('Hans',(0,-6,0))]:
    groups[key].location=position
frame((0,0,0),960,540)
scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'source/Hutor.blend'),compress=True)
scene.render.film_transparent=False
scene.cycles.samples=10
scene.render.filepath=str(root/'media/blender.png')
bpy.ops.render.render(write_still=True)
