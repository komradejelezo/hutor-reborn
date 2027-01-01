"""Rebake the approved V3 rig with unchanged poses. Blender 4.3 + Cycles."""
import bpy,sys
from pathlib import Path
from math import radians
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
out=root/'build/poses'
out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(root/'source/Hans-A03.blend'))
scene=bpy.context.scene
cam=scene.camera
anchor=next(o for o in scene.objects if o.type=='ARMATURE').parent
scene.render.film_transparent=True
scene.render.use_persistent_data=True
scene.render.use_simplify=True
scene.render.simplify_subdivision_render=1
scene.cycles.samples=3
scene.render.resolution_x=scene.render.resolution_y=256
cam.rotation_euler=(radians(82),0,0)
cam.location=Vector((0,0,.82))+cam.rotation_euler.to_matrix()@Vector((0,0,8))
cam.data.ortho_scale=4.8
for lamp in scene.objects:
    if lamp.type=='LIGHT':
        lamp.data.color=Vector(lamp.data.color).lerp(Vector((.73,.83,1)),.27)
for angle in range(4):
    anchor.rotation_euler.z=radians(90*angle)
    for i in range(16):
        scene.frame_set(i+1)
        scene.render.filepath=str(out/f'{angle}-{i}.png')
        bpy.ops.render.render(write_still=True)
