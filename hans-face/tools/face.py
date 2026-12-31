"""Portrait study using the untouched Hans-03 rig and the CC0 hm08 face loops."""
import sys, random, math
from math import exp, sin, cos, pi, radians, sqrt
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector as V, Matrix as M
from mathutils.bvhtree import BVHTree

ROOT=Path(__file__).resolve().parents[1]
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
source=ROOT.parent/'hans-study/source/Hans-03.blend'
portrait=ROOT.parent/'HutorReborn/assets/npc/stage2/Npc/Путник.png'
hm=np.load(ROOT/'tools/head.npz')
tau=2*pi
# Millimetres in head space, x right, z up, d towards the nose.
def xyz(x,z,d):return (x*.001,-.033-d*.001,1.675+z*.001)
def cols(rgb):return tuple((int(rgb[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
def mat(name,key,rough=.7,grain=0):
    if name in cache:return cache[name]
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    m.diffuse_color=cols(key)
    tree=m.node_tree
    shader=tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value=m.diffuse_color
    shader.inputs['Specular IOR Level'].default_value=.23
    shader.inputs['Roughness'].default_value=rough
    if grain:
        n=tree.nodes.new('ShaderNodeTexNoise')
        n.location=(-700,-310)
        n.inputs['Scale'].default_value=grain
        n.inputs['Detail'].default_value=4.3
        bump=tree.nodes.new('ShaderNodeBump')
        bump.location=(-260,-250)
        bump.inputs['Strength'].default_value=.38
        bump.inputs['Distance'].default_value=.00048
        tree.links.new(n.outputs['Fac'],bump.inputs['Height'])
        tree.links.new(bump.outputs[0],shader.inputs['Normal'])
    cache[name]=m
    return m
def bind(o):
    group.objects.link(o)
    o.parent=rig
    o.parent_type='BONE'
    o.parent_bone='head'
    b=rig.data.bones['head']
    o.matrix_parent_inverse=(b.matrix_local@M.Translation((0,b.length,0))).inverted()
    return o
def mesh(name,vs,fs,materials,indices=None,sub=0):
    me=bpy.data.meshes.new(name)
    me.from_pydata([xyz(*p) for p in vs],[],fs)
    for m in materials:me.materials.append(m)
    for f in me.polygons:f.use_smooth=True
    if indices is not None:me.polygons.foreach_set('material_index',indices)
    me.update()
    ob=bind(bpy.data.objects.new(name,me))
    if sub:
        md=ob.modifiers.new('Surface refinement','SUBSURF')
        md.levels=sub
        md.render_levels=sub
    return ob

def head_shape(t):
    # The same man at three interpretations of the brow, midface and jaw.
    a,b,c=(float(i==t) for i in 'ABC')
    p=hm['base']+hm['caucasian-male-young']
    p+=.095*(hm['caucasian-male-old']-hm['caucasian-male-young'])
    p+=hm['head-age-incr']*(.42+.1*b)
    p+=hm['head-fat-decr']*(.62+.32*b-.16*c)
    p+=hm['head-rectangular']*(.22+.2*c)
    p+=hm['chin-width-incr']*(.33+.47*c-.19*b)
    p+=hm['chin-prominent-incr']*(.38+.23*c)
    p+=hm['chin-cleft-incr']*.32
    p+=hm['chin-bones-incr']*.12
    p+=hm['eyebrows-trans-forward']*(.24+.14*c)
    p+=hm['eyebrows-trans-down']*(.46+.14*b)
    p+=hm['eyebrows-angle-down']*.26
    p+=hm['nose-scale-vert-incr']*(.72+.24*b)
    p+=hm['nose-scale-depth-incr']*(.08+.19*b)
    p+=hm['nose-curve-convex']*(.07+.14*b)
    p+=hm['nose-hump-incr']*.04
    p+=hm['nose-point-down']*(.19+.09*b)
    p+=hm['mouth-angles-down']*(.32+.21*c)
    p+=hm['mouth-upperlip-volume-decr']*.51
    p+=hm['mouth-scale-horiz-incr']*(.18+.28*c)
    for k,s in [('l',1),('r',-1)]:
        p+=hm[k+'-cheek-bones-incr']*(.34+.14*b+.035*s)
        p+=hm[k+'-cheek-volume-decr']*(.61+.21*b-.16*c)
        p+=hm[k+'-cheek-inner-decr']*.54
        p+=hm[k+'-eye-bag-incr']*(.49+.07*s+.21*b)
        p+=hm[k+'-eye-height2-decr']*(.53+.09*s+.24*c)
    x,z,d=((p-[0,8.215,0.52])*[119+4*c,116+2*b,116]).T
    z+=2
    # Separate masseter, submalar hollow, philtrum and glabellar crease.
    def G(q,h,w,r):
        return np.exp(-((abs(x)-q)/w)**2-((z-h)/r)**2)*np.clip((d-3)*.025,0,1)
    d+=(3.0+1.9*b)*G(48,-27,19,11)-(4.2+1.2*b)*G(49,-54,17,22)
    d+=3.1*G(23,12,21,9)-2*G(31,-10,20,6)
    d-=1.4*G(2,17,1.7,13)+1.3*G(0,-69,3,6)
    d+=2.4*G(6,19,4,11)+.9*G(7,-68,3,8)
    x+=1.6*G(0,-42,11,19)-1.4*G(0,-110,35,25)
    x+=np.sign(x)*((3+1.2*c)*G(57,-88,20,22)-1.4*G(15,-43,8,9))
    z+=np.tanh(x/13)*(1.25*G(29,15,28,14)-1.1*G(22,-81,19,10))
    d+=np.tanh(x/24)*(.96*G(32,-27,22,19)+.73*G(17,-76,27,14))
    # Compress the palpebral fissure, retain the anatomical lid rims.
    z-=z*G(34,0,21,11)*(.1+.066*c)
    # Secondary sculpt passes, in mm, leaving the cranium and neck joint fixed.
    x+=np.sign(x)*(-3.8*b*G(48,-72,18,26)+4.3*c*G(52,-86,29,32))
    z+=-4.4*b*G(0,-96,49,37)+2.2*c*G(0,-104,60,33)
    d+=b*(2.4*G(42,-24,22,11)-3.3*G(36,-45,17,19))+c*2.5*G(5,-104,23,21)
    d-=1.7*G(28,-67,5,16)+1.3*G(30,-14,15,2.8)
    z-=c*1.55*G(31,9,24,9)
    return np.column_stack((x,z,d))
def skin():
    p=head_shape(tier)
    m=mat('Weathered skin','ab775d',.71,225)
    o=mesh('Hans | craniofacial surface',p,hm['quads'].tolist(),[m],sub=2)
    # Shape keys keep a reversible comparison of the underlying anatomy.
    o.shape_key_add(name='Basis')
    for name in 'ABC':
        if name==tier:continue
        key=o.shape_key_add(name='Study '+name)
        for v,q in zip(key.data,head_shape(name)):v.co=xyz(*q)
    me=o.data
    uv=me.uv_layers.new(name='Putnik | painted planes')
    tint=me.color_attributes.new('Complexion','FLOAT_COLOR','POINT')
    for i,(x,z,d) in enumerate(p):
        u=abs(x)
        def g(x0,z0,rx,rz):return exp(-((u-x0)/rx)**2-((z-z0)/rz)**2)
        c=np.array([163.,113.,87.])
        c+=np.array([25,17,11])*g(4,8,35,48)
        c+=np.array([9,-4,-4])*g(48,-31,20,15)
        c*=1-.79*g(32,0,26,10)-.28*g(52,-55,17,24)
        if tier=='B':c*=1-.16*g(46,-54,15,16)-.11*g(33,-11,25,7)
        if tier=='C':c*=1-.19*g(23,-98,47,23)
        c*=1-.45*g(27,-10,18,3)-.31*g(3,20,2.8,16)
        c*=1-.33*g(21+.35*(-55-z),-65,2.6,16)
        c+=np.array([36,27,21])*g(5,-34,5,22)+np.array([21,17,15])*g(37,-24,13,8)
        c*=1-.25*g(0,-56,19,4)
        c*=1-.71*g(16,-70,22,7)-.35*g(32,-79,8,14)
        edge=-102+min(77,75*(u/70)**2)+2*sin(.4*x)
        stubble=np.clip((edge-z+10)/17,0,1)
        c=c*(1-.79*stubble)+np.array([47,36,30])*.79*stubble
        if -91<z<-74 and u<31 and d>115:c*=np.array([.88,.74,.77])
        # Fade pigment transfer at silhouette, behind ears, below chin, on eyelids.
        strength=np.clip((d-75)/24,0,1)*np.clip((66-u)/16,0,1)*np.clip((z+136)/17,0,1)
        # Keep the painted hair out of the skin. The fringe is modelled independently.
        strength*=np.clip((23-z)/15,0,1)*np.clip((59-u)/11,0,1)
        strength*=1-.97*g(32,0,18,6)-.6*g(0,-82,30,4)
        tint.data[i].color=tuple((c/255)**2.2)+(float(.68*strength),)
    for l in me.loops:
        x,z,d=p[l.vertex_index]
        uv.data[l.index].uv=((125+.627*x-.194*(d-110))/1536,1-(643-.646*z)/1024)
    tree=m.node_tree
    def node(kind,x,y):
        n=tree.nodes.new('ShaderNode'+kind)
        n.location=(x,y)
        return n
    ref=node('TexImage',-1150,430)
    ref.image=bpy.data.images.load(str(portrait))
    ref.image.pack()
    ref.image.filepath='//Путник.png'
    attr=node('VertexColor',-790,140)
    attr.layer_name='Complexion'
    mix=node('MixRGB',-410,240)
    wire=tree.links.new
    wire(attr.outputs['Alpha'],mix.inputs[0])
    wire(attr.outputs[0],mix.inputs[1])
    wire(ref.outputs['Color'],mix.inputs[2])
    bs=tree.nodes.get('Principled BSDF')
    wire(mix.outputs[0],bs.inputs['Base Color'])
    bs.inputs['Subsurface Weight'].default_value=.013
    bs.inputs['Subsurface Scale'].default_value=.0012
    bpy.context.view_layer.update()
    return BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())
def depth(x,z):
    hit=surface.ray_cast(V(xyz(x,z,230)),(0,1,0))[0]
    return -1000*hit.y-33 if hit else 0

def eyes():
    # Four concentric materials on a single corneal surface per eye.
    for s in (-1,1):
        x=s*35
        z=-3.42+s*.57

        d=88.2
        vs=[];fs=[];ks=[]
        rings=[(.001,0),(.095,0),(.198,0),(.23,1),(.31,1),(.36,2),(.38,2),(.4,3),(.54,3),(.83,3),(1.1,3),(1.5,3),(2,3),(2.9,3),(3.14,3)]
        n=64
        for j,(a,colour) in enumerate(rings):
            for i in range(n):
                angle=i*tau/n
                r=17.5*sin(a)
                vs.append((x+r*cos(angle),z+r*sin(angle),d+17.5*cos(a)))
                if j:
                    l=(j-1)*n+i
                    k=(j-1)*n+(i+1)%n
                    fs.append((l,l+n,k+n,k))
                    ks.append(colour)
        mesh('Orbit '+str(s),vs,fs,[mat('Pupil','080606',.17),mat('Iris','1b130e',.19),
                                   mat('Limbus','231814',.28),mat('Sclera','846b56',.33)],ks)
        # Tiny irregular wet highlights tucked below the upper eyelid.
        wet=mat('Tear film','c7ab82',.17)
        bs=wet.node_tree.nodes['Principled BSDF']
        bs.inputs['Emission Color'].default_value=cols('c7ab82')
        bs.inputs['Emission Strength'].default_value=.68
        glint=Fibres([wet])
        glint.put([(x-3,z+.2,d+17.34),(x-2,z+.5,d+17.52)],.48,0,.78,6)
        glint.finish('Corneal glint '+str(s))
        lids=Fibres([mat('Lash roots','261a14'),mat('Waterline','875439')])
        above=[]
        below=[]
        for h in range(15,55):
            gaps=[i*.5 for i in range(-21,7) if depth(h*s,i*.5)<87]
            if not gaps:continue
            for edge,height in [(above,max(gaps)+.75),(below,min(gaps)-.75)]:
                edge.append((h*s,height,depth(h*s,height)+.25))
        if len(above)>2:
            lids.put(above,1.06,0,.94,6)
            lids.put(below,.55,1,.72,5)
            lids.finish('Lid margin '+str(s))

def spline(points,n):
    a=np.array([points[0],*points,points[-1]],float)
    path=[]
    for j in range(len(points)-1):
        A,B,C,D=a[j:j+4]
        for t in np.arange(n)/n:
            path.append(B+.5*t*((C-A)+t*((2*A-5*B+4*C-D)+t*(3*(B-C)+D-A))))
    return path+[a[-1]]

class Fibres:
    """Continuous tapered strands, independent material slots in each groom."""
    def __init__(self,mats):
        self.v=[];self.f=[];self.k=[];self.m=mats
    def put(self,points,r,k,end=.04,n=4):
        path=[V(tuple(p)) for p in points]
        u=None
        for j,p in enumerate(path):
            tangent=(path[min(j+1,len(path)-1)]-path[max(j-1,0)]).normalized()
            if u is None:u=tangent.orthogonal().normalized()
            v=tangent.cross(u).normalized()
            u=v.cross(tangent)
            a=r*(1-(1-end)*(j/(len(path)-1))**1.4)
            start=len(self.v)
            for i in range(n):
                q=p+a*(u*cos(tau*i/n)+v*sin(tau*i/n))
                self.v.append(tuple(q))
                if j:
                    l=start+i
                    h=start+(i+1)%n
                    self.f.append((l-n,h-n,h,l))
                    self.k.append(k)
    def finish(self,name):return mesh(name,self.v,self.f,self.m,self.k)
def groom():
    m=[mat('Hair '+str(i),k,.55) for i,k in enumerate(['100d0e','1c1513','2c1e18','473027','644838'])]
    hairs=Fibres(m)
    for s in (-1,1):
        for i in range(255):
            u=U(0,1)
            x=s*(11.5+44*u)
            z=1.8+5*sin(u*2.9)+U(-2.85,2.8)+.86*s
            endx=x+s*U(3,9)
            endz=z+U(1.6,5.5)-6*u**1.7
            hairs.put([(x,z,depth(x,z)-.2),((x+endx)/2,(z+endz)/2,depth((x+endx)/2,(z+endz)/2)+1.3),
                       (endx,endz,depth(endx,endz)+.9)],U(.43,.83),rand.choice([0,0,1,1,2,3]))
    hairs.finish('Groom | uneven brows')
    # Short guard hairs grow out of the submental and cheek regions.
    hairs=Fibres(m)
    for i in range(dict(A=7600,B=7100,C=10400)[tier]):
        x=U(-70,70)
        z=U(-135,-31)
        d=depth(x,z)
        u=abs(x)
        if d<48 or z<-124 and d<76:continue
        jaw=z<-100+min(68,68*(u/68)**2)+U(-4,5)+3*sin(x*.31)
        moustache=(u<37 and -76-.01*u*u<z<-65-.18*u+U(-3,2))
        if not jaw and not moustache and not (u<10 and z<-91):continue
        if z>-50 and u<56:continue
        length=U(1.1,5.9 if tier=="C" else 4.2) if jaw else U(2,6)
        dx=(1 if x>0 else -1)*(.55 if moustache else -.24)
        hairs.put([(x,z,d-.32),(x+dx*length*.44,z-length*.4,d+.82),
                   (x+dx*length+U(-.7,.7),z-length,d+U(.3,1.6))],
                   U(.145,.35),rand.choice([0,0,1,1,2,2,3,4]),.12,3)
    hairs.finish('Groom | beard and moustache')
    # Irregular locks crossing brow and temples, based on both drawings on the sheet.
    locks=[ [(-13,110,62),(-18,86,96),(-26,59,120),(-20,33,128),(-9,16,129)],
            [(-16,112,63),(-25,86,94),(-33,54,117),(-35,25,119),(-31,15,123)],
            [(-12,113,65),(-4,90,96),(14,65,123),(22,32,131),(33,1,128)],
            [(-9,112,66),(10,86,103),(21,61,119),(32,32,121),(43,13,114)],
            [(3,115,66),(29,83,98),(40,57,108),(48,32,110),(53,19,113)] ]
    for s in (-1,1):
        locks+=[[(s*20,110,71),(s*43,87,87),(s*56,56,99),(s*61,19,103),(s*66,-22,93),(s*64,-54,91)],
                [(s*30,109,62),(s*63,73,79),(s*72,44,82),(s*79,8,75),(s*74,-26,82),(s*72,-63,72)],
                [(s*52,96,53),(s*76,65,59),(s*83,26,57),(s*90,-17,54),(s*80,-72,47)],
                [(s*56,83,35),(s*91,34,24),(s*102,-18,18),(s*87,-86,9),(s*85,-110,23)]]
    if tier=='B':
        locks[0]=[(-16,114,68),(-24,86,95),(-31,60,118),(-27,28,126),(-12,12,127)]
        locks[2]=[(-14,113,65),(5,90,96),(20,65,119),(31,25,125),(42,-8,119)]
        locks[-1]=[(16,101,89),(43,75,103),(48,38,118),(49,6,122),(55,-28,119),(48,-61,111)]
    if tier=='C':
        locks[0]=[(-8,112,68),(-18,86,98),(-20,52,124),(-10,30,133),(0,8,131)]
        locks[2]=[(-9,113,65),(1,90,98),(10,65,120),(14,31,130),(21,4,129)]
    clumps=Fibres(m)
    fringe=Fibres(m)
    locks.append([(16,101,89),(47,75,103),(54,38,116),(53,6,116),(58,-28,115),(54,-55,101)])
    for h,lock in enumerate(locks):
        k=1 if h<5 else 0
        clumps.put(spline(lock,5),5.1 if h<5 else (2 if h==len(locks)-1 else 12),k,.032,9)
        for i in range(40):
            w=U(-6,6) if h<5 else U(-3,3) if h==len(locks)-1 else U(-11,11)
            layer=U(2,9)
            dx=U(-5,5)
            dz=U(-15,12)
            track=[]
            for j,(x,z,d) in enumerate(lock):
                a=j/(len(lock)-1)
                track.append((x+w*(1-a*.7)+dx*a+U(-2.3,2.3),z+dz*a**2,d+layer*(1-.75*a)+U(-1.7,1.7)))
            fringe.put(spline(track,3),U(.24,1.36),rand.choice([0,0,1,1,1,2,2,3]),.045,4)
    clumps.finish('Groom | forelocks')
    fringe.finish('Groom | wet flyaways')

def hood():
    # Draped cross sections run over the crown. The leading edge leans towards
    # one temple, and opens into two asymmetric folds at the collar.
    sections=[
        [(0,119,166),(43,97,151),(76,55,122),(95,6,89),(105,-56,72),(112,-103,70),(104,-160,104)],
        [(0,139,131),(47,123,124),(91,78,92),(111,14,62),(123,-56,47),(137,-108,50),(138,-175,85)],
        [(0,158,74),(57,141,69),(103,82,56),(122,20,31),(130,-47,21),(157,-104,18),(157,-189,63)],
        [(0,162,9),(66,145,9),(110,75,-4),(127,13,-8),(148,-48,-14),(169,-113,9),(174,-181,11)],
        [(0,146,-56),(58,130,-52),(104,79,-60),(120,0,-67),(154,-63,-64),(160,-120,-44),(174,-183,-34)],
        [(0,104,-106),(50,94,-104),(88,39,-111),(102,-5,-107),(133,-64,-114),(157,-118,-98),(168,-188,-88)],
        [(0,38,-137),(42,22,-137),(66,0,-139),(88,-28,-137),(109,-69,-139),(147,-116,-133),(149,-197,-105)],
        [(0,-39,-148),(18,-45,-148),(39,-55,-148),(63,-69,-149),(84,-89,-152),(108,-132,-146),(125,-196,-133)],
        [(0,-101,-151),(14,-104,-151),(29,-113,-152),(41,-121,-154),(60,-130,-159),(77,-156,-161),(84,-194,-149)],
        [(0,-160,-158),(6,-165,-158),(12,-168,-159),(18,-173,-160),(25,-180,-165),(34,-188,-162),(36,-194,-159)]]
    rows=[]
    for i,section in enumerate(sections):
        row=[]
        for j,(x,z,d) in enumerate(spline([(-x,z,d) for x,z,d in section[:0:-1]]+section,7)):
            t=(j-42)/42
            h=(1-i/11)
            f=max(0,(68-z)/200)
            fold=f*(sin(14*t+.67*i)+.49*sin(27*t-i*.4)+.21*sin(49*t+.3*i))
            x+=h*(-8*(1-t*t)+3*sin(t*9-i*.8))+12*fold
            z+=h*(7*sin(5*t+.71*i)+3*sin(t*9))+4*fold
            if tier=='B':
                x+=h*(5*sin(4*t)+1)
                z+=h*(6-3*t)
            if tier=='C':
                x-=h*7*sin(4*t)
                z-=h*(7+4*t)
            d+=3.5*sin(t*10+.54*i)+6*fold+5*t
            row.append((x,z,d))
        rows.append(row)
    grid=np.array([spline(col,4) for col in zip(*rows)]).transpose(1,0,2)
    w=grid.shape[1]
    quads=[]
    for j in range(len(grid)-1):
        for i in range(w-1):
            k=j*w+i
            quads.append((k+1,k+w+1,k+w,k))
    fabric=mat('Hood | boiled wool','383338',.91,98)
    tree=fabric.node_tree
    ramp=tree.nodes.new('ShaderNodeValToRGB')
    ramp.location=(-410,200)
    col=ramp.color_ramp
    col.elements[0].position=.26
    col.elements[0].color=cols('16141a')
    col.elements[1].position=.78
    col.elements[1].color=cols('614837')
    col.elements.new(.59).color=cols('393336')
    tree.links.new(next(n for n in tree.nodes if n.type=='TEX_NOISE').outputs[0],ramp.inputs[0])
    tree.links.new(ramp.outputs[0],tree.nodes.get('Principled BSDF').inputs[0])
    cloth=mesh('Hood | bias folds',grid.reshape(-1,3),quads,[fabric],sub=1)
    mod=cloth.modifiers.new('Underlining','SOLIDIFY')
    mod.thickness=.004
    mod.offset=0
    trim=Fibres([mat('Turned edge','36241c'),mat('Worn yarn','987052'),mat('Seam','211c1b')])
    trim.put(grid[0],4.2,0,1,8)
    trim.put(grid[:,42],2.55,2,1,6)
    trim.put(grid[3],1.92,2,1,6)
    for p,q in zip(grid[0],grid[0][1:]):
        p=p+[0,0,4]
        q=q+[0,0,4]
        if U(0,1)>.13:trim.put([p,p+(q-p)*U(.48,.92)],U(.7,1.8),1,.83,5)
    for i in range(460):
        x=rand.randrange(w-1)
        y=rand.randrange(0,23)
        p,q=grid[y,x],grid[y,x+1]
        norm=np.cross(q-p,grid[y+1,x]-p)
        p=p+(q-p)*U(0,1)+norm/np.linalg.norm(norm)*U(1.5,2.1)
        trim.put([p,p+[U(-2,2),U(1,4),U(-1,1)]],U(.48,1.22),rand.choice([0,1,1,2]),.18,3)
    trim.finish('Hood | worn binding')

def render(name,yaw,size,samples,span=.43,target=(0,-.061,1.663),pitch=89):
    cam=scene.camera
    cam.rotation_euler=(radians(pitch),0,radians(yaw))
    cam.location=V(target)+cam.rotation_euler.to_matrix()@V((0,0,5))
    cam.data.ortho_scale=span
    scene.render.resolution_x=scene.render.resolution_y=size
    scene.cycles.samples=samples
    scene.render.filepath=str(ROOT/'build'/(name+'.png'))
    bpy.ops.render.render(write_still=True)

for tier in 'ABC':
    if 'test' in args and tier!='A':continue
    bpy.ops.wm.open_mainfile(filepath=str(source))
    scene=bpy.context.scene
    rig=next(o for o in scene.objects if o.type=='ARMATURE')
    rig.data.pose_position='REST'
    group=bpy.data.collections.new('Portrait | '+tier)
    scene.collection.children.link(group)
    cache={}
    rand=random.Random(903)
    U=rand.uniform
    for obj in list(scene.objects):
        if obj.parent_bone=='head':bpy.data.objects.remove(obj,do_unlink=True)
    surface=skin()
    eyes()
    groom()
    hood()
    if 'test' in args:
        for view,angle in [('front',0),('ref',19),('side',90)]:
            render('test-'+view,angle,432,10,.432)
        break
    # Save with the original rig action intact. Pose Position resumes the walk.
    cam=scene.camera
    cam.rotation_euler=(radians(89),0,radians(23))
    cam.location=V((0,-.061,1.663))+cam.rotation_euler.to_matrix()@V((0,0,5))
    cam.data.ortho_scale=.417
    scene.render.resolution_x=scene.render.resolution_y=480
    scene.render.filepath='//proofs/'
    bpy.context.preferences.filepaths.save_version=0
    scene.cycles.samples=32
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'source'/('Hans-'+tier+'.blend')),compress=True)
    for view,angle in [('near',23),('front',0),('turn',43),('profile',90)]:
        render(tier+'-'+view,angle,480,12,.417)
    for view,angle in [('front',0),('turn',43),('profile',90)]:
        render(tier+'-game-'+view,angle,270,4,2.11,(0,0,.94),86)
    for o in group.objects:
        if o.name.startswith(('Hood','Groom | forelocks','Groom | wet')):o.hide_render=True
    render(tier+'-open',23,384,9,.334)
    # Untextured anatomy render, with the original mesh topology intact.
    clay=mat('Proof | clay','9b8b78',.82)
    for o in group.objects:
        o.hide_render=not o.name.startswith(('Hans |','Orbit '))
        if not o.hide_render:
            for slot in o.material_slots:slot.material=clay
    render(tier+'-clay',32,384,7,.334)
