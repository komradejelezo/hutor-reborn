"""Reopen saved files in Blender and check the delivered scene, not just the generator."""
from pathlib import Path
import bpy

base = Path(__file__).resolve().parents[1] / 'source'
for name in ['Buildings', 'Landscape', 'Yard', 'Hans', 'Hutor']:
    bpy.ops.wm.open_mainfile(filepath=str(base / (name + '.blend')))
    scene = bpy.context.scene
    assert not bpy.data.libraries
    assert scene.camera.data.type == 'ORTHO'
    meshes = [o for o in scene.objects if o.type == 'MESH']
    assert meshes and all(o.data.materials for o in meshes)
    print(name, len(meshes), 'meshes', sum(len(o.data.polygons) for o in meshes), 'faces')
    if name in ('Hans', 'Hutor'):
        rig, = [o for o in scene.objects if o.type == 'ARMATURE']
        assert rig.parent and rig.parent.name == 'Hans'
        assert rig.animation_data.action and len(rig.data.bones) == 17
        assert all(o.parent == rig for o in meshes if o.parent_type == 'BONE')
        positions = []
        for frame in range(1, 10):
            scene.frame_set(frame)
            boot = bpy.data.objects['Boot.L']
            positions.append(tuple(round(v, 5) for v in boot.matrix_world.translation))
        assert positions[0] == positions[-1] and len(set(positions)) == 8
        print('Walk checked', rig.animation_data.action.name, positions)
    if name == 'Hutor':
        assert {'Izba','Scots pine','Well','Hans','Rutted track and pasture'} <= set(bpy.data.collections.keys())
print('PASS saved files')
