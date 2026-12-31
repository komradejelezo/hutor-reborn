"""Prepare the CC0 hm08 core including hands and three sex/age bases."""
from pathlib import Path
import hashlib,numpy as np
root=Path(__file__).resolve().parents[1]
d=root/'build'
v=[];faces=[];joints={}
for l in (d/'base.obj').read_text().splitlines():
    a=l.split()
    if a[0]=='v':v.append([float(x) for x in a[1:]])
    if a[0]=='g':g=a[1]
    if a[0]=='f':
        f=[int(x.split('/')[0])-1 for x in a[1:]]
        if g=='body':faces.append(f)
        if g.startswith('joint-'):joints.setdefault(g,set()).update(f)
v=np.array(v)
data={}
for key in ['male-young','male-old','female-old']:
    file=d/f'caucasian-{key}.target'
    assert 'CC0' in file.read_text()[:500]
    w=v.copy()
    a=np.loadtxt(file)
    w[a[:,0].astype(int)]+=a[:,1:]
    data[key]=w[:np.max(faces)+1].astype('f')
    for j in joints:
        if j in ['joint-l-eye','joint-l-hand','joint-l-wrist','joint-l-shoulder','joint-l-elbow','joint-l-knee','joint-l-upper-arm','joint-l-finger-3-1']:print(key,j,w[list(joints[j])].mean(0).round(3))
f=np.asarray(faces)
w=data['male-young']
sub=f[(w[f,1].min(1)>6.84)&(np.abs(w[f,0]).max(1)<1)]
data['index']=np.unique(sub)
np.savez_compressed(root/'tools/hm08.npz',**data,quads=f)
