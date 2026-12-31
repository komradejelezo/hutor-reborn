"""Editable model companions for the eight engraved sprites, with a foliage variant template."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from workshop import *

def append(filename, items):
    with bpy.data.libraries.load(str(ROOT.parent/filename),link=False) as (src,dst):
        assert set(items).issubset(src.collections), src.collections
        dst.collections=list(items)
    for c in dst.collections:
        scene.collection.children.link(c)
        c.hide_render=False
        base=next(o for o in c.objects if not o.parent)
        base.location=(*items[c.name],0)
        c.asset_mark()

def sapling(name,at,scale,splay):
    c=collection(name,at)
    for i in range(5):
        a=i*2.4
        d=V((cos(a),sin(a),0))
        h=scale*U(.54,1.15)
        p=V((0,0,0))
        for j in range(6):
            q=d*(splay*(j+1)**.68)+V((0,0,h*(j+1)/6))
            rod(p,q,.014*scale,'553729',.011*scale,6)
            for side in [-1,1]:
                spread=V((-d.y,d.x,0))*side*scale*.125
                mid=q+spread+d*.037
                end=q+1.8*spread+V((0,0,.064))
                for sign in [-1,1]:
                    n=len(verts)
                    verts.extend([q,mid+sign*.054*scale*d, end,mid+V((0,0,.048))])
                    face([n,n+1,n+2,n+3],C(['394b2b','525c33','676531','94813b']))
            p=q
    flush('Leaves and stems')
    c.asset_mark()

append('visual-overhaul-v2/source/Grove.blend',{'Pine':(-13,5),'Birch':(-6,5)})
append('visual-overhaul-v2/source/Hamlet.blend',{'Izba':(3,7),'Granary':(14,6),'Well':(10,-2)})
append('visual-overhaul/source/Yard.blend',{'Wayside light':(4,-2),'Wattle fence':(-1,-2),'Ground cover':(-6,-2)})
sapling('Hazel | study',(-10,-2,0),1.31,.18)
sapling('Hazel | young',(-12,-2,0),.85,.1)
frame((1,2,3.8),1280,608)
save('Grove')
scene.render.filepath=str(ROOT/'build/grove.png')
scene.cycles.samples=4
bpy.ops.render.render(write_still=True)
