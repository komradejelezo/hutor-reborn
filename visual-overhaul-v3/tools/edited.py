"""Render saved, possibly hand-edited models. Never save over a .blend or an atlas."""
import sys,bpy,json,re
from pathlib import Path
from math import radians
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).parent))
import stage as s
root=s.ROOT
options=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def load(key):
    bpy.ops.wm.open_mainfile(filepath=str(root/'source'/(key+'.blend')))
    s.scene=bpy.context.scene
    s.cam=s.scene.camera
    s.scene.render.use_persistent_data=True
    s.scene.frame_set(1)
    return s.scene

for name,desc in json.loads((root/'sprites/clips.json').read_text()).items():
    if options and name not in options:continue
    sc=load(name)
    s.key=name
    s.base=next(o for o in sc.objects if o.type=='ARMATURE').parent
    if name in ('wolf','leshy'):
        tree=name=='leshy'
        s.snap('body',-46 if tree else -23,504,9,2.96,.978 if tree else .698)
        s.snap('face',-51,384,9,1.11 if tree else .92,1.563 if tree else .968,85,-.451 if tree else -.704,.35 if tree else .54)
        views=[-43 if tree else -24]
        dims=(232,3)
    else:
        torso,eye,views=dict(hans=(2.24,1.665,[0,90,180,270]),wood=(2.34,1.666,[46]),
                             smith=(2.34,1.74,[-58]),elder=(2.34,1.476,[-18]),guard=(2.68,1.717,[24]))[name]
        s.showcase(torso,eye)
        sc.render.use_simplify=True
        sc.render.simplify_subdivision_render=1
        dims=(192,2) if name=='hans' else (222,3)
    if 'portrait' in options:continue
    for j,az in enumerate(views):
        for i in range(len(desc['actions'])*8):
            sc.frame_set(i+1)
            s.snap(f'{j}-{i}' if len(views)>1 else str(i),az,*dims)

# Read the object crop settings without regenerating any geometry.
if not options or 'Village' in options:
    sc=load('Village')
    for key,z,w,h in re.findall(r"^asset\('([a-z]+)',([.0-9]+),([0-9]+),([0-9]+)",(root/'tools/village.py').read_text(),re.M):
        group=bpy.data.collections[key]
        for c in sc.collection.children:c.hide_render=c.name not in ['Studio',key]
        p=next(o for o in group.objects if o.parent is None).location.copy()
        p.z+=float(z)
        cam=sc.camera
        cam.rotation_euler=(radians(63),0,0)
        cam.location=p+cam.rotation_euler.to_matrix()@Vector((0,0,65))
        cam.data.ortho_scale=max(int(w),int(h))/32
        sc.render.resolution_x=int(w)*2
        sc.render.resolution_y=int(h)*2
        sc.cycles.samples=5
        sc.render.filepath=str(s.out/(key+'.png'))
        bpy.ops.render.render(write_still=True)
