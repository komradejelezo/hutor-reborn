"""Standalone objects at 32 pixels per metre, before placement, tint and haze."""
from compose import *
out=root/'sprites'
out.mkdir(exist_ok=True)
for key in ('izba','barn','well','pine','birch','fence','lantern','brush'):
    src=load(key)
    for i,name in enumerate(names):
        im=process(src.resize((src.width//2,src.height//2),L),i)
        if not i:
            from light import quant
            data=np.array(im)
            data[:,:,:3]=quant(data[:,:,:3],0)
            im=image(data)
        im.save(out/f'{key}-{name}.png')
load('earth').convert('RGB').save(out/'earth.png')
