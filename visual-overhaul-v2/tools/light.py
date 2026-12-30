"""Per-pixel palette and lighting passes. Input sprites never inherit a new per-frame palette."""
from compose import *
from functools import lru_cache

# Hand-selected cool inks, clay and cedar, ochres, verdigris, steel, scarf and flame
inks="""100f1a 171520 191e27 202633 253045 314055 435771 637b89 9fb6b1 c6d0be
102124 132c2c 1a3834 244a3c 316040 497143 60844e 83a154
28332b 35452e 485638 5f6939 7d803a 979845 b9ad54 dbbb65 f5dd8a
251921 322125 442824 5a3329 724433 965238 b66940 d5864a f5ad5e
352931 493939 624944 7b5a4b 916c54 ad885d c6a778 e0c795 f8dbab
493023 594331 785237 8c672f b38537 db9336 fcb93d ffde68 fff1c3
302337 402939 592337 7a2830 9a3425 bf4727 e66225 fc8930
26242e 39373b 4e4c47 696153 827a6c 9d9681 ccc2a2
193344 204758 2c6271 55818a 87b3ad 558083 688ba5"""
def table(t):
    a=np.array([list(bytes.fromhex(k)) for k in inks.split()],float)
    if t==2:
        a=np.vstack([a,[[12,18,35],[17,29,49],[18,34,63],[29,47,74],[40,62,88],[47,77,95],[43,54,67]]])
    if t==1:a=np.vstack([a,[[54,38,53],[72,43,55],[94,56,53],[154,94,53],[178,109,57],[221,146,66]]])
    return a

@lru_cache(None)
def ramp(t):
    arr=table(t)
    return arr,cKDTree(arr*[.91,1.1,1])
def quant(a,t):
    arr,tree=ramp(t)
    return arr[tree.query(a*[.91,1.1,1])[1]]

def paint(style,t):
    a=np.array(Image.open(build/f'layout{style}.png'),float)
    z=np.array(Image.open(build/f'depth{style}.png'))
    mask=np.array(Image.open(build/f'mask{style}.png'))
    y=lum(a)
    cinematic=style==2
    # Illuminate openings only. Reserve bright ochre for window glass and brass.
    hot=(a[:,:,0]>203)&(a[:,:,1]>116)&(a[:,:,2]<127)&(a[:,:,0]>a[:,:,2]*2.5)
    panes=np.zeros_like(hot)
    sources=[(216,210,19,19),(270,215,19,19),(281,154,13,13),
             (296,225,5,8),(671,120,8,8),(734,109,8,8),(333,349,6,8),(604,165,6,7)]
    for x0,y0,w,h in sources:panes[y0-h:y0+h,x0-w:x0+w]=True
    hot &= panes
    a[hot]=[121,133,119] if not t else [255,187,65]
    mist=noise(82,26,119)
    far=sat((157-Y+mist*13)/145)*(1-np.isin(mask,[1,2,3,4,5])*.86)
    fog=far*[.44,.28,.8][style]
    if cinematic:
        fog+=.16*sat((mist+.5)*.6)*sat((370-Y)/207)
    sunproj=X+Y*(.56 if t==0 else .86)
    canopy=(np.sin(sunproj*.021)+np.cos(sunproj*.042)+np.cos(sunproj*.094)*.44+.27*mist)
    beams=sat((canopy+.24)*.56)*sat(1.53-Y/355)
    if style==0:beams=np.round(beams*3)/3
    vignette=sat(((X-481)/539)**2+((Y-264)/364)**2-.27)
    cast=sat((noise(65,31,285)+.45*noise(22,13,143))*.86+.23)
    shadow=cast*(z==0)*sat((abs(X-516)-108)/178+.33)
    # Offset, projected canopy shadows across the open ground
    for cx,cy,w,h in [(414,259,126,34),(734,320,64,20),(890,300,111,22),(160,315,105,31),(308,401,38,9)]:
        shadow+=cloud(cx,cy,w,h)*(z==0)*1.47
    shadow=sat(shadow)
    if style==0:shadow=np.round(shadow*4)/4
    # Soft lunar edge along the well and warm light reflected on its iron hoops.
    masonry=cloud(675,297,60,45)*(mask==3)
    if t==2:
        a+=masonry[:,:,None]*[29,21,20]
    if t==0:
        out=a*[1.07,1.036,.98]+[1,4,6]
        out*=1.03-.29*shadow[:,:,None]
        hue=[255,224,149]
        sky=[151,183,176]
        haze=[.072,.066,.22][style]
    elif t==1:
        out=a*[1.006,.748,.652]+[9,5,16]
        out=out*(1-.26*shadow[:,:,None])
        out+=sat((a-76)/100)*[42,6,-5]
        hue=[255,159,64]
        sky=[165,115,108]
        haze=[.118,.09,.28][style]
    else:
        out=a*[.345,.535,.737]+[3,7,21]
        out*=1-.22*shadow[:,:,None]
        out+=sat((a-96)/94)*[2,12,19]
        hue=[93,161,225]
        sky=[55,89,124]
        haze=[.084,.062,.19][style]
    if style==1:
        out=out*.76+lum(out)[:,:,None]*.24
        if t==0:
            out=out*[.955,1.017,1.05]
        if t==1:
            out=out*[1.02,1.08,.97]
        out+=np.clip((a-nd.gaussian_filter(a,(.73,.73,0)))*.16,-10,10)
    if cinematic:
        # Silver highlights and cold fill, deeper toe and haze in the far plane.
        out=(out-49)*1.08+49
        out=out*[.84,.976,1.105]+[0,6,10]
        if t==1:
            out=out*[.78,.97,1.11]+[0,4,11]
        out+=np.maximum(0,1-Y/342)[:,:,None]*np.clip((beams-.36)*1.6,0,1)[:,:,None]*[36,28,17]
        out+=np.maximum(a-121,0)*[.14,.09,.027]
    out+=beams[:,:,None]*haze*hue*(.43+.57*sat(y/116))[:,:,None]
    out=out*(1-fog[:,:,None])+sky*fog[:,:,None]
    out*=1-vignette[:,:,None]*[.32,.28,.59][style]
    light=np.zeros_like(y)
    for x0,y0,w,h,g in [(216,214,48,44,.31),(267,212,58,43,.35),(282,156,38,31,.32),(297,226,24,34,.55),
                         (335,284,48,22,.67),(333,349,41,47,.78),(337,398,66,31,1.07),
                         (604,165,36,44,.78),(600,212,64,26,.93),(687,195,67,22,.41),
                         (671,120,26,24,.46),(734,109,26,23,.47),(258,288,93,32,.53)]:
        light+=cloud(x0,y0,w,h)*g
    light*=[.21,.91,1.16][t]
    out+=light[:,:,None]*(.36+sat(y/128))[:,:,None]*[105,58,13]
    out[hot]=[156,162,136] if not t else [255,218,111]
    if style==0:
        out=quant(out,t)
    if style==1:
        out=np.round(out/6)*6
    if cinematic:
        bloom=nd.gaussian_filter(hot.astype(float),5)*.78+nd.gaussian_filter(hot.astype(float),18)*2.52
        out+=bloom[:,:,None]*[147,65,20]*[.09,.78,1.05][t]
        out+=nd.gaussian_filter(np.maximum(out-158,0),(6,6,0))*.235
        out*=1-.31*sat((Y-454)/87)[:,:,None]
        # Silvery grazing light along the upper edges only. Mask 0 includes
        # foreground blur, so it must never be interpreted as an object.
        if t==2:
            for idx in range(1,6):
                obj=mask==idx
                edge=obj & ~nd.binary_erosion(obj)
                lit=edge & ~np.roll(obj,1,0)
                strength=.51 if idx in (1,2,3) else .17
                out+=((lit*.65+nd.gaussian_filter(lit.astype(float),1.0)) * strength)[:,:,None]*[44,68,76]
                out-=(edge & ~lit)[:,:,None]*[5,8,10]
            out+=cloud(701,155,67,55)[:,:,None]*[12,6,1]
    image(out).save(art/f'{names[style]}-{times[t]}.png')

def hans():
    frames=[load(d+str(j)).resize((96,96),L) for d in directions for j in range(16)]
    for style in range(3):
        atlas=Image.new('RGBA',(1536,384))
        for i,im in enumerate(frames):
            p=np.array(process(im,style,True),dtype=float)
            a=p[:,:,:3]
            a[:]=a*[1.17,1.14,1.17]+[2,1,4]
            if style==0:a[:]=quant(a,0)
            if style==1:a[:]=np.round(a/6)*6
            if style==2:
                a[:]=a*[1.08,1,1.05]
                rim=(p[:,:,3]>0)&(np.roll(p[:,:,3],1,1)==0)
                a[rim]+=[36,57,66]
            p[p[:,:,3]==0]=0
            atlas.paste(image(p).crop((0,0,96,88)),((i%16)*96,(i//16)*96+8))
        atlas.save(art/f'hans-{names[style]}.png')
if __name__=='__main__':
    hans()
    for i in range(3):
        for j in range(3):paint(i,j)
