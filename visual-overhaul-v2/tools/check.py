"""Compare projected boundary contrast to nearby terrain at every tick.
Not a perceptual rating. The cycle samples match the Godot recording."""
from compose import *
import csv

def border(a):
    edge=a & ~nd.binary_erosion(a)
    # Nearest pixel two steps beyond the boundary, avoiding the actor's painted ink.
    indices=nd.distance_transform_edt(nd.binary_dilation(a,iterations=1),return_distances=False,return_indices=True)
    return edge,tuple(c[edge] for c in indices)

def check():
    report=[]
    labels=['izba','barn','well','birch','pine']
    for style,name in enumerate(names):
        atlas=Image.open(art/f'hans-{name}.png')
        masks=np.asarray(Image.open(build/f'mask{style}.png'))
        tiles=[]
        for j in range(4):
            for i in range(16):
                box=(96*i,96*j,96*(i+1),96*(j+1))
                tile=np.asarray(atlas.crop(box))
                inside=tile[:,:,3]>0
                assert inside.any() and not (inside[[0,-1]].any() or inside[:,[0,-1]].any())
                tiles.append((tile[:,:,:3],*border(inside)))
        assert len({im.tobytes() for im,_,_ in tiles})==64
        for h,hour in enumerate(times):
            data={'style':name,'time':hour}
            ground=lum(np.asarray(Image.open(art/f'{name}-{hour}.png'),float))
            points=[]
            for tick in range(192):
                leg=tick//48
                a,b=42.24/20,19.177/20
                dx,dy=[(a,0),(0,b),(-a,0),(0,-b)][leg]
                x0,y0=[(428,337),(428+48*a,337),(428+48*a,337+48*b),(428,337+48*b)][leg]
                x,y=round(x0+dx*(tick%48))-48,round(y0+dy*(tick%48))-82
                rgb,edge,out=tiles[[1,0,3,2][leg]*16+tick%16]
                actor=lum(np.minimum(rgb*[[1,1,1],[1,.92,.91],[.86,.96,1.12]][h],255))
                points.append(float(np.mean(abs(actor[edge]-ground[y:y+96,x:x+96][out]))))
            data['Hans_mean']=round(np.mean(points),1)
            data['Hans_min']=round(min(points),1)
            data['min_tick']=int(np.argmin(points))
            for n,label in enumerate(labels):
                edge,out=border(masks==n+1)
                data[label]=round(float(np.mean(abs(ground[edge]-ground[out]))),1)
            report.append(data)
            print(' '.join(map(str,data.values())))
    with (media/'contrast.csv').open('w') as f:
        writer=csv.DictWriter(f,fieldnames=report[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(report)
if __name__=='__main__':check()
