"""In Blender, compare saved models with the untouched Hans-03 source."""
import bpy, hashlib, struct, sys
from pathlib import Path
from collections import Counter
root=Path(__file__).resolve().parents[1]
def signature(obj):
    h=hashlib.sha256()
    def add(data):h.update(str(data).encode())
    me=obj.data
    add((obj.name,obj.parent.name,obj.parent_type,obj.parent_bone,obj.hide_viewport,obj.hide_render))
    for mat in me.materials:
        add((mat.name,tuple(mat.diffuse_color)))
        if mat.use_nodes:
            for n in mat.node_tree.nodes:
                add((n.name,n.type))
                for i in n.inputs:
                    if hasattr(i,'default_value'):
                        v=i.default_value
                        add(tuple(v) if hasattr(v,'__len__') and not isinstance(v,str) else v)
    for m in [obj.matrix_parent_inverse,obj.matrix_basis]:
        for row in m:add(tuple(row))
    for v in me.vertices:
        h.update(struct.pack('fff',*v.co))
        for g in v.groups:add((g.group,g.weight))
    for q in me.polygons:add((tuple(q.vertices),q.material_index,q.use_smooth))
    for m in obj.modifiers:add((m.name,m.type,m.show_render,m.show_viewport))
    return h.digest()
def load(p):
    bpy.ops.wm.open_mainfile(filepath=str(p))
    scene=bpy.context.scene
    arm=next(o for o in scene.objects if o.type=='ARMATURE')
    meshes={o.name:signature(o) for o in scene.objects if o.type=='MESH' and o.parent_bone!='head'}
    bones={b.name:(tuple(b.head_local),tuple(b.tail_local)) for b in arm.data.bones}
    action=arm.animation_data.action
    keys=[(f.data_path,f.array_index,[(tuple(k.co),k.interpolation) for k in f.keyframe_points]) for f in action.fcurves]
    return meshes,bones,keys
orig=load(root.parent/'hans-study/source/Hans-03.blend')
print('SOURCE:',len(orig[0]),'non-head meshes,',len(orig[1]),'bones,',len(orig[2]),'animation channels')
coords=set()
for t in ('A' if 'quick' in sys.argv else 'ABC'):
    data=load(root/'source'/f'Hans-{t}.blend')
    if data[0]!=orig[0]:
        print('DIFF:',[n for n in orig[0] if orig[0][n]!=data[0].get(n)])
    assert data==orig
    scene=bpy.context.scene
    face=scene.objects['Hans | craniofacial surface']
    assert len(face.data.polygons)==4214
    assert len(face.data.shape_keys.key_blocks)==3
    assert all(len(p.vertices)==4 for p in face.data.polygons)
    assert all(o.parent_bone=='head' for o in bpy.data.collections['Portrait | '+t].objects)
    im=next(n.image for n in face.active_material.node_tree.nodes if n.type=='TEX_IMAGE')
    ref=(root.parent/'HutorReborn/assets/npc/stage2/Npc/Путник.png').read_bytes()
    assert im.packed_file.data==ref
    coords.add(tuple(tuple(v.co) for v in face.data.vertices))
    print('PASS',t,'body, clothes, equipment, rig, action, packed portrait and head topology')
    if 'render' in sys.argv:
        scene.render.filepath=str(root/'build'/f'check-{t}.png')
        scene.cycles.samples=12
        bpy.ops.render.render(write_still=True)
assert len(coords)==(1 if 'quick' in sys.argv else 3)
