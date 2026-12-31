"""Open saved sources again and exercise all action ranges."""
import bpy
from pathlib import Path
import json
root=Path(__file__).resolve().parents[1]
clips=json.loads((root/'sprites/clips.json').read_text())
import hashlib,struct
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

def geometry():
    return {o.name: signature(o) for o in bpy.context.scene.objects if o.type=='MESH'}
bpy.ops.wm.open_mainfile(filepath=str(root.parent/'hans-face/source/Hans-A.blend'))
original=geometry()
for name in [*clips,'Grove','Village']:
    bpy.ops.wm.open_mainfile(filepath=str(root/'source'/(name+'.blend')))
    scene=bpy.context.scene
    assert scene.camera.data.type=='ORTHO'
    assert not bpy.data.libraries, 'Pack external dependencies'
    if name not in clips:
        print(name,[c.name for c in scene.collection.children])
        assert len(scene.collection.children)>=(11 if name=='Grove' else 17)
        continue
    if name=='hans':
        actual=geometry()
        mismatch=[n for n,s in original.items() if actual.get(n)!=s]
        assert not mismatch, mismatch
        assert actual.keys()-original.keys()=={'Forged sword | combat only'}
        print('A + 03 verified',len(original))
    rig=next(o for o in scene.objects if o.type=='ARMATURE')
    assert rig.animation_data.action and scene.frame_start==1
    assert scene.frame_end==8*len(clips[name]['actions'])
    def sample(i):
        scene.frame_set(i)
        return [tuple(row) for b in rig.pose.bones for row in b.matrix]
    for i in range(1,scene.frame_end,8):
        assert sample(i)!=sample(i+3) or sample(i)!=sample(i+5), (name,i)
    print(name,len(rig.pose.bones),rig.animation_data.action.name,scene.frame_end)
