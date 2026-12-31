"""Extract just the head and morph deltas from MakeHuman hm08 (CC0)."""
from pathlib import Path
import hashlib
import numpy as np
import json
root=Path(__file__).resolve().parents[1]
folder=root/'build'
index=json.loads((folder/'tree.json').read_text())
files={Path(e['path']).name:e for e in index['tree']}
manifest=[]
def read(p):
    raw=p.read_bytes()
    entry=files[p.name]
    assert b'CC0' in raw[:500]
    assert hashlib.sha1(b'blob %d\0'%len(raw)+raw).hexdigest()==entry['sha']
    manifest.append('https://raw.githubusercontent.com/makehumancommunity/makehuman/'+index['sha']+'/'+entry['path'])
    return raw.decode().splitlines()
v=[]
faces=[]
for line in read(folder/'base.obj'):
    a=line.split()
    if a[0]=='v':v.append([float(i) for i in a[1:]])
    if a[0]=='g':g=a[1]
    if a[0]=='f' and g=='body':faces.append([int(x.split('/')[0])-1 for x in a[1:]])
v=np.array(v)
targets={}
for p in sorted(folder.glob('*.target')):
    values=np.loadtxt(read(p))
    t=np.zeros_like(v)
    t[values[:,0].astype(int)]=values[:,1:]
    targets[p.stem]=t
w=v+targets['caucasian-male-young']
f=np.asarray(faces)
f=f[(w[f,1].min(1)>6.84)&(np.abs(w[f,0]).max(1)<1)]
ix,remap=np.unique(f,return_inverse=True)
print('Head',len(ix),len(f))
np.savez_compressed(root/'tools/head.npz',base=v[ix],quads=remap.reshape(f.shape),
                    **{k:a[ix].astype('f') for k,a in targets.items()})
(root/'tools/assets.txt').write_text('\n'.join(manifest)+'\n')
