"""Render manually edited assets from .blend files without rebuilding the models."""
import bpy
from pathlib import Path
from math import pi
from mathutils import Vector

root = Path(__file__).resolve().parents[1]
(root / 'build').mkdir(exist_ok=True)

def load(name):
    bpy.ops.wm.open_mainfile(filepath=str(root / 'source' / (name + '.blend')))
    return bpy.context.scene

def render(group, name, center, w, h, scale=2):
    for collection in scene.collection.children:
        collection.hide_render = collection.name not in ('Studio', group)
    cam = scene.camera
    cam.location = Vector(center) + cam.rotation_euler.to_matrix() @ Vector((0, 0, 65))
    cam.data.ortho_scale = max(w,h) / 32
    scene.render.resolution_x = w * scale
    scene.render.resolution_y = h * scale
    scene.render.filepath = str(root / 'build' / (name + '.png'))
    bpy.ops.render.render(write_still=True)

scene = load('Buildings')
render('Izba','izba',(-4,4,2.65),384,352)
render('Well','well',(6,0,1.85),160,176)
scene = load('Yard')
render('Wayside light','lantern',(4,0,1.34),112,128)
render('Ground cover','brush',(-4,0,.23),128,80)
render('Wattle fence','fence',(0,0,.56),208,80)
scene = load('Landscape')
scene.cycles.samples = 4
render('Scots pine','pine',(10,-4,4.4),288,384)
scene.cycles.samples = 2
render('Rutted track and pasture','terrain',(0,0,0),960,540)
scene = load('Hans')
scene.cycles.samples = 4
for direction,angle in [('down',0),('right',pi/2),('up',pi),('left',-pi/2)]:
    scene.objects['Hans'].rotation_euler.z = angle
    for i in range(8):
        scene.frame_set(i+1)
        render('Hans',direction+str(i),(0,0,.912),96,96,4)
