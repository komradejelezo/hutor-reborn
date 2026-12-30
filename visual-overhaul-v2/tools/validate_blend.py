"""Blender background acceptance checks for the editable files."""
from pathlib import Path
import bpy
base=Path(__file__).resolve().parents[1]
for name in ['Hans','Hamlet','Grove','Hutor-V2']:
    bpy.ops.wm.open_mainfile(filepath=str(base/'source'/(name+'.blend')))
    scene=bpy.context.scene
    assert scene.camera.data.type=='ORTHO'
    assert not bpy.data.libraries
    meshes=[o for o in scene.objects if o.type=='MESH']
    print(name,len(meshes),'meshes',sum(len(m.data.polygons) for m in meshes),'faces')
    if name in ['Hans','Hutor-V2']:
        rig,=[o for o in scene.objects if o.type=='ARMATURE']
        assert len(rig.data.bones)==26
        assert rig.animation_data.action and rig.parent.name=='Hans'
        cloth=next(o for o in meshes if len(o.vertex_groups)==6)
        assert cloth.modifiers['Drape'].object==rig
        assert all(abs(sum(g.weight for g in v.groups)-1)<.0001 for v in cloth.data.vertices)
        samples=[]
        for f in range(1,18):
            scene.frame_set(f)
            samples.append(tuple(round(c,5) for b in rig.pose.bones for row in b.matrix for c in row))
        assert samples[0]==samples[-1] and len(set(samples))==16
    if name=='Hutor-V2':
        assert bpy.data.images['earth.png'].packed_file
        assert {'Hans','Izba','Granary','Well','Pine','Birch'} <= set(bpy.data.collections.keys())
print('PASS 4 blend files, 26 bones, seamless cycle, vertex weights, packed ground')
