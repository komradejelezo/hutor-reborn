"""Re-render the three independent source files after hand edits, preserving each .blend."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import studio as s
import model as m
from math import pi
import bpy
def open_source(name):
    bpy.ops.wm.open_mainfile(filepath=str(s.ROOT/'source'/(name+'.blend')))
    m.scene=s.scene=bpy.context.scene
    m.cam=s.cam=m.scene.camera
def shot(key,group,*args):
    s.render(key,bpy.data.collections[group],*args)
open_source('Hamlet')
shot('izba','Izba',(-4,4,2.59),392,364,2,8)
shot('well','Well',(6,0,1.85),168,184,2,8)
shot('barn','Granary',(6,9,2.18),304,288,2,7)
open_source('Grove')
shot('pine','Pine',(0,0,4.67),288,360,2,6)
shot('birch','Birch',(7,0,3.6),288,298,2,6)
open_source('Hans')
shot('portrait','Hans',(0,-.05,1.617),480,540,1,22,86,10,.653)
shot('figure','Hans',(0,0,.89),460,816,1,12,83,22,2.05)
for d,a in [('down',0),('right',pi/2),('up',pi),('left',-pi/2)]:
    bpy.data.objects['Hans'].rotation_euler.z=a
    for i in range(16):
        s.scene.frame_set(i+1)
        shot(d+str(i),'Hans',(0,0,.91),96,96,3,3)
