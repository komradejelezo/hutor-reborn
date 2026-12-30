# Reuse the unchanged V1 auxiliary models, rendered into the V2 scratch folder.
import bpy
from mathutils import Vector
from pathlib import Path
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root.parent/'visual-overhaul/source/Yard.blend'))
scene=bpy.context.scene
for key,name,p,w,h in [('Wayside light','lantern',(4,0,1.34),112,128),
                         ('Wattle fence','fence',(0,0,.56),208,80),
                         ('Ground cover','brush',(-4,0,.23),128,80)]:
    for c in scene.collection.children:c.hide_render=c.name not in ('Studio',key)
    cam=scene.camera
    cam.location=Vector(p)+cam.rotation_euler.to_matrix()@Vector((0,0,65))
    cam.data.ortho_scale=max(w,h)/32
    scene.render.resolution_x=w*2
    scene.render.resolution_y=h*2
    scene.render.filepath=str(root/'build'/f'{name}.png')
    bpy.ops.render.render(write_still=True)
