from pathlib import Path
from PIL import Image
import numpy as np
root=Path(__file__).resolve().parents[1]
def read(path):
    return np.array(Image.open(path).convert('RGB'))
ref=read(root.parent/'HutorReborn/assets/npc/stage2/Npc/Путник.png')[508:748,32:272]
for path in sorted((root/'media').glob('*.png')):
    im=Image.open(path)
    im.load()
    print(path.name,im.size)
for t in 'ABC':
    p=root/'sprites'/t
    face=read(root/'media'/f'face-{t}.png')
    assert np.array_equal(face[155:635:2,23:503:2],ref)
    for name in ('near','open','front','turn','profile'):
        a=np.array(Image.open(p/f'{name}.png'))
        assert a.shape==(240,240,4)
        assert set(np.unique(a[:,:,3]))=={0,255}
        assert not a[0,:,3].any()
    atlas=Image.open(p/'game.png')
    assert atlas.size==(120,56)
    for j in range(3):
        box=atlas.crop((40*j,0,40*j+40,56)).getbbox()
        x,y,r,b=box
        assert 0<x<r<40 and 0<y<b<56 and 49<=b-y<=52
        print(t,j,b-y,'px')
    check=root/'build'/f'check-{t}.png'
    if check.exists():
        difference=np.abs(read(check).astype(float)-read(root/'build'/f'{t}-near.png'))
        assert difference.mean()<.1
        print('reopened',t,'mean error',difference.mean())
assert np.array_equal(read(root/'media'/'game.png')[150:390,26:266],ref)
for name in ('near','open','front','turn','profile'):
    assert len({(root/'sprites'/t/f'{name}.png').read_bytes() for t in 'ABC'})==3
