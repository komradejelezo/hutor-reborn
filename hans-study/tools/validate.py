"""Reload the three deliverables, check skinning, animation and scene locality."""
from pathlib import Path
import bpy
root=Path(__file__).resolve().parents[1]
previous=set()
for tier in [1,2,3]:
    bpy.ops.wm.open_mainfile(filepath=str(root/'source'/f'Hans-0{tier}.blend'))
    scene=bpy.context.scene
    rig=next(o for o in scene.objects if o.type=='ARMATURE')
    assert len(rig.data.bones)==23
    assert scene.camera.data.type=='ORTHO'
    assert scene.frame_end==16 and scene.render.fps==20
    active={o.name for o in scene.objects if o.type=='MESH' and not o.hide_render}
    assert active>previous
    previous=active
    for o in scene.objects:
        if o.type!='MESH':continue
        assert o.hide_render==o.hide_viewport==(o['tier']>tier)
        if o.parent_type=='BONE':
            assert o.parent_bone in rig.pose.bones
        else:
            assert o.modifiers['Drape'].object==rig
            assert all(abs(sum(g.weight for g in v.groups)-1)<1e-5 for v in o.data.vertices)
    assert any(im.packed_file for im in bpy.data.images)
    assert all(im.packed_file for im in bpy.data.images if im.source=='FILE' and im.users)
    def pose(i):
        scene.frame_set(i)
        return tuple(round(x,4) for b in rig.pose.bones for row in b.matrix for x in row)
    assert len(set(pose(i) for i in range(1,17)))==16
    assert pose(1)==pose(17)
    print('CHECK',tier,len(active),'visible meshes',sum(len(scene.objects[n].data.vertices) for n in active),'vertices')
    if 'proof' in __import__('sys').argv:
        scene.frame_set(5)
        scene.cycles.samples=3
        scene.render.resolution_x=168
        scene.render.resolution_y=252
        scene.render.filepath=str(root/'build'/f'reopened-{tier}.png')
        bpy.ops.render.render(write_still=True)
