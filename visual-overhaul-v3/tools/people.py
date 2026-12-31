"""Shared portrait topology and eye / spline tools from the approved face study."""
from mathutils.bvhtree import BVHTree
from mathutils import Vector as V,Matrix as M
import sys,bpy,random
import numpy as np
from math import *
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import stage as st
ROOT=st.ROOT
hm=np.load(ROOT.parent/'hans-face/tools/head.npz')
body=np.load(ROOT/'tools/hm08.npz')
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
def features():
    global surface
    p=head_shape(['C','A','B','A'][idn])
    x,z,d=p.T
    if old:
        v=body['female-old'][body['index']]
        p[:]=(v-[0,6.661,.67])*[119,119,116]
    def g(x0,z0,rx,rz):
        return np.exp(-((abs(x)-x0)/rx)**2-((z-z0)/rz)**2)*np.clip((d-8)*.025,0,1)
    if farmer:
        d-=5*g(0,-46,14,17)
        x+=np.sign(x)*4*g(45,-70,20,22)
        z+=4*g(28,-78,12,13)
    if smith:
        x+=np.sign(x)*(9*g(46,-72,23,31)+5*g(15,-45,9,12))
        d+=6*g(27,12,25,16)
        d-=7*g(1,-39,12,17)
        z+=4*g(0,-87,33,17)
    if guard:
        z-=6*g(0,-102,48,26)
        d+=4*g(2,-37,10,14)
        x-=np.sign(x)*3*g(40,-65,22,35)
    if old:
        z-=3*g(33,-74,14,14)
        x-=np.sign(x)*5*g(42,-74,21,32)
        d+=4*g(20,-28,20,13)
    m=mat('Complexion','925e43',.78,232)
    o=mesh('hm08 | face',p,hm['quads'].tolist(),[m],sub=2)
    attr=o.data.color_attributes.new('Flush','FLOAT_COLOR','POINT')
    tint=np.array([[166,111,73],[148,90,63],[179,129,103],[193,142,104]][idn])
    c=np.tile(tint.astype(float),(len(x),1))
    c*=1-(.71*g(32,0,25,10)+.14*g(52,-55,17,24)+.32*g(26,-11,20,4))[:,None]
    c+=g(43,-28,22,14)[:,None]*[16,-7,-6]
    c+=g(7,-39,10,15)[:,None]*[21,3,1]
    c-=g(17,-81,28,7)[:,None]*[18,33,30]
    c-=g(24-.41*(z+55),-66,2.9,16)[:,None]*[32,23,16]
    c-=g(7,-52,9,6)[:,None]*[59,41,28]+g(25,-64,4,18)[:,None]*[32,23,16]
    c*=np.random.default_rng(idn).uniform(.88,1.12,(len(c),1))
    if not old and not guard:c*=1-np.clip((abs(x)*.75-88-z)/30,0,.63)[:,None]
    for i,val in enumerate(c):
        attr.data[i].color=tuple((np.maximum(val,1)/255)**2.2)+(1,)
    tree=m.node_tree
    n=tree.nodes.new('ShaderNodeVertexColor');n.layer_name='Flush';n.location=(-480,280)
    tree.links.new(n.outputs[0],tree.nodes['Principled BSDF'].inputs[0])
    bpy.context.view_layer.update()
    surface=BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())
    eyes()
    hair=[['221712','452c20','62432a','925e32'],['150f11','291919','432b23','593e31'],['463e36','756553','ad9c86','d0bfa0'],['42261c','6f3523','955332','ac7643']][idn]
    hairs=Fibres([mat('Groom '+str(i),k,.61) for i,k in enumerate(hair)])
    for s in (-1,1):
        for i in range(200):
            t=U(0,1)
            x=s*(11+42*t)
            z=(5 if old else 3)+sin(t*2.7)*(8 if old else 5)+s+U(-2,3)
            d=depth(x,z)
            hairs.put([(x,z,d),(x+4*s,z+2,d+1.9),(x+8*s,z+U(-1,4),d+.4)],U(.24,.75),rand.choice([0,1,1,2]))
    if not old:
        for i in range(3600):
            x=U(-73,73);u=abs(x)
            z=U(-131,-37)
            if z>-95+.009*u*u and not (u<36 and -76-.009*u*u<z<-64-.2*u):continue
            d=depth(x,z)
            if d<39:continue
            if guard and z<-88:continue
            l=U(.4,1)*[23,46,0,10][idn]
            dx=x*.17 if z>-89 and u<37 else -x*.057
            if z>-89 and u<37:l=12 if not guard else 21
            hairs.put([(x,z,d-1),(x+dx*.4,z-l*.3,d+3),(x+dx,z-l,d+U(-4,4))],U(.44,1.7),rand.choice([0,1,1,2,3]))
    # Crown, blocked sideburns, topknot or loose grey temple curls.
    for i in range(282):
        a=tau*i/282
        q=sin(a)
        r=U(86,99)
        z=U(-76,-33)+137*max(0,q)**2
        if smith:z+=28
        path=[(cos(a)*16,126,17+sin(a)*20),(r*.77*cos(a),101,20+q*84),
              (cos(a)*r,51+max(0,q)*43,12+q*105),(cos(a)*r*.98,z,9+q*110)]
        if guard or old:
            if q>.16:continue
        if smith and q>.32:continue
        path=[(x+U(-6,6),z+U(-5,5),d+U(-5,5)) for x,z,d in path]
        hairs.put(spline(path,4),U(4,9),rand.choice([0,1,2,1]),.14,6)
    if not guard and not old:
        for i in range(480):
            a=U(0,tau);x=cos(a);q=sin(a)
            if smith and q>.24:continue
            pts=[(16*x,123,20+q*27),(79*x,96,17+q*92),(94*x,55+max(0,q)*31,15+q*111),(x*89+U(-15,12),U(-50,-10)+135*max(0,q)**2,11+q*115)]
            hairs.put(spline(pts,4),U(.8,2.9),rand.choice([0,1,1,2,3]),.08,4)
    if old or guard:
        for s in (-1,1):
            for i in range(55):
                x=s*U(56,85)
                hairs.put(spline([(x*.47,59,88),(x,34,91),(x*1.08,4,80),(x*.97,U(-53,-11),81)],4),U(.8,3),rand.choice([1,2,3]))
    if old or farmer:
        for i in range(40):
            s=rand.choice([-1,1]);x=U(61,83)*s
            hairs.put(spline([(x*.5,107,83),(x,64,100),(x*1.07,20,94),(x,0,95)],4),U(1,4),rand.choice([1,2,3]))
    hairs.finish('Brows | beard | hair')
    if old or smith:
        folds=Fibres([mat('Creases','6f4133')])
        for j in range(4):
            points=[]
            for x in range(-38,40,2):
                z=23+j*7+2*cos(x*.15+j)
                points.append((x,z,depth(x,z)+.23))
            folds.put(points,.52,0,.61)
        folds.finish('Forehead lines')

def threads(path,k,r=.003):
    for a,b in zip(path,path[1:]):
        a,b=V(a),V(b)
        n=max(1,int((b-a).length/.026))
        for i in range(n):st.rod(a.lerp(b,i/n),a.lerp(b,(i+.53)/n),r,k)
def wear():
    from stage import rod,box,ball,lathe,curve,rot,bind,rings
    fabric=['92705a','644435','54503a','622c28'][idn]
    edge=['c1a27a','a17a50','b49369','c69e6b'][idn]
    dark='362219';brass='ab7840';metal='565854';red='8d3725'
    leather=['5e3824','42231a','663931','452422'][idn]
    skin=['aa7954','985f43','ae8066','bc835c'][idn]
    width=[1.07,1.17,.84,.95][idn]
    def cloth(rows,k,n=44,flute=.004):
        rings([[(x+(w+flute*sin(a*11+z*13))*cos(a),y+(d+flute*sin(a*9+z*8))*sin(a),
                z+.007*cos(3*a+z*18)+.005*sin(8*a)) for a in (tau*i/n for i in range(n))]
                for x,y,z,w,d in rows],k)
    def coat(rows,k,flute=.004):
        cloth([(0,0,z,w*width,d) for z,w,d in rows],k,52,flute)
    coat([(1.37,.109,.113),(1.5,.093,.084),(1.635,.083,.085)],skin)
    coat([(.89,.198,.148),(1,.189,.147),(1.12,.187,.148),(1.26,.22,.166),
           (1.35,.228,.187),(1.43,.238,.16),(1.47,.211,.119),(1.51,.105,.104)],fabric,.009)
    for z,w in [(1.48,.134),(1.501,.125)]:
        coat([(z,w,w),(z+.022,w*.92,w)],dark if farmer else leather)
    if farmer:
        # Sheepskin shoulder mantle, cross braces and high knot from idle_v2.
        for s in (-1,1):
            path=[(.183*s,-.108,1.458),(.106*s,-.188,1.32),(-.16*s,-.15,1.05)]
            curve(path,.032,leather)
            threads([(x,y-.031,z) for x,y,z in path],edge)
        for i in range(310):
            a=U(-.49,pi+.5)
            t=U(.2,1)
            x=.344*cos(a)*t;y=.193*sin(a)
            z=1.57-.2*t*t
            curve([(x*.69,y*.86,z+.013),(x,y,z),(x*1.06,y*1.15,z-U(.048,.116))],
                  U(.014,.035),rand.choice(['534031','826047','664733','473326']))
    if smith:
        for s in (-1,1):
            curve([(s*.168,.094,1.451),(s*.17,-.07,1.488),(s*.148,-.195,1.349)],.029,leather)
        panel=[]
        for z,w,d in [(.602,.197,.19),(.76,.224,.2),(1.04,.212,.171),(1.23,.19,.199),(1.37,.158,.201)]:
            panel.append([(w*i/12,-d+.041*(i/12)**2+.005*sin(i+z*3),z+.006*cos(i+z)) for i in range(-12,13)])
        for a,b in zip(panel,panel[1:]):
            for i in range(24):
                n=len(st.verts);st.verts.extend([a[i],a[i+1],b[i+1],b[i]])
                st.face((n,n+1,n+2,n+3),leather)
            for j in [0,-1]:threads([a[j],b[j]],edge)
        for s in (-1,1):ball((s*.129,-.193,1.345),(.014,)*3,brass)
        for i in range(105):
            x=U(-.174,.174);z=U(.68,1.295)
            ball((x,-.201+x*x*.8,z),(.003,.003,.006),rand.choice([dark,'754632']))
    if guard:
        for z in [1.125+i*.064 for i in range(5)]:
            for j in range(12):
                a=pi*(1.04+j*.083)
                x=.225*cos(a);y=.196*sin(a)
                box((x,y,z),(.056,.024,.074),rand.choice([metal,'464342','62605b']),rot(a+pi/2))
                ball((x*1.09,y*1.102,z+.009),(.006,)*3,brass)
        for s in (-1,1):curve([(s*.19,.126,1.44),(s*.202,-.07,1.465),(s*.135,-.19,1.345)],.043,leather)
    if old:
        for j in range(6):
            for s in [-1,1]:
                path=[(0,-.196,1.22+j*.036),(s*.224,-.118,1.368+j*.025),(s*.165,.118,1.418+j*.02)]
                curve(path,.034,'654531' if j else dark)
                if not j:threads(path,edge,.008)
        rod((0,-.21,1.328),(0,-.232,1.328),.04,brass)
        for i in range(29):
            a=tau*i/29
            ball((.136*cos(a),-.019+.165*sin(a),1.39+.07*sin(a)),(.013,)*3,red)
    if farmer:
        for i in range(620):
            a=U(-.91,pi+.91)
            p=V((.319*cos(a),.188*sin(a),U(1.397,1.502)))
            st.rod(p,p+V((.051*cos(a),.031*sin(a),U(-.107,-.034))),U(.006,.023),rand.choice(['725037','8e6944','493729','584536']),.001)
    bind('Doublet | individual outer layers','chest')
    if not smith:
        sections=[(.12,.396,.284),(.45,.35,.267),(.82,.317,.216),(1.06,.193,.17)] if old else [(.731,.253,.182),(.857,.236,.173),(1.05,.19,.16)]
        coat(sections,fabric,.013)
        z,w,d=sections[0]
        for dt in [.018,.052]:
            path=[((w*width+.012)*cos(a),(d+.011)*sin(a),z+dt+.008*cos(7*a)) for a in (tau*i/72 for i in range(73))]
            curve(path,.008,red if old else dark)
            threads(path,edge,.005)
    coat([(1.005,.218,.192),(1.08,.211,.191)],leather)
    box((0,-.199,1.047),(.102,.023,.069),brass)
    box((0,-.216,1.047),(.077,.012,.044),dark)
    ball((.166,-.147,.97),(.081,.061,.099),leather)
    ball((.166,-.194,.998),(.076,.029,.049),dark)
    ball((.166,-.229,.987),(.011,)*3,brass)
    bind('Hem | wide belt and purse','hips')
    for s,side in [(-1,'.R'),(1,'.L')]:
        # Articulated limbs follow the armature of the approved costume.
        w=[.093,.108,.075,.081][idn]
        cloth([(s*x,0,z,r,r*1.05) for x,z,r in [(.341,1.1,w*.75),(.326,1.21,w),(.31,1.236,w*1.11),(.29,1.28,w),
          (.25,1.41,w*1.22),(.227,1.479,w*.83),(.218,1.492,w*.37)]],fabric)
        for z in [1.15,1.185,1.23]:
            rod((s*.332,0,z),(s*.332,0,z+.027),w*1.1,edge if not guard else metal,n=18)
        bind('Gathered linen'+side,'upper'+side)
        x=.343*s
        cloth([(x,0,z,r,r*1.08) for z,r in [(.837,.045),(.919,w*.63),(1.072,w*.857),(1.148,w*.79)]],fabric if old or guard else skin)
        for z,r in [(.877,.059),(.949,.072)]:
            rod((x,0,z),(x,0,z+.043),r,leather,n=18)
            ball((x,-r,z+.023),(.011,)*3,brass)
        bind('Bracers'+side,'fore'+side)
        # Full hm08 hand including finger loops, fitted to the local wrist.
        key='female-old' if old else 'male-young'
        origin=np.array([4.304,1.705,2.306] if old else [4.882,2.634,2.068])
        u=body[key].astype(float)
        u[:,0]*=s
        f=body['quads'];f=f[(u[f,0].min(1)>origin[0]-.45)&(u[f,2].min(1)>origin[2]-.45)]
        idx,faces=np.unique(f,return_inverse=True)
        v=u[idx]-origin
        a=np.array([.49,-.53,.87]);a/=np.linalg.norm(a)
        b=np.cross(a,[0,0,1]);b/=np.linalg.norm(b)
        c=np.cross(a,b)
        for p in v:st.verts.append((x+s*(.092*(p@b)-.11*max(0,p@a-.63)**2),-.094*(p@c),.846-.095*(p@a)+.066*max(0,p@a-.79)**2))
        for q in faces.reshape(-1,4):st.face(tuple(q if s>0 else q[::-1]),skin if not guard else dark)
        ball((x,0,.851),(.044,.048,.055),skin if not guard else dark)
        bind('Fingers'+side,'hand'+side)
        x=.11*s
        cloth([(x,0,z,r,1.12*r) for z,r in [(.452,.077),(.53,.102),(.6,.11),(.64,.097),(.83,.117),(1,.102)]],'443831')
        bind('Wool trousers'+side,'thigh'+side)
        cloth([(x,0,z,r,r*1.11) for z,r in [(.086,.069),(.17,.064),(.19,.078),(.223,.068),(.37,.092),(.5,.093),(.55,.075)]],leather)
        for z,r in [(.18,.08),(.391,.104),(.462,.103)]:rod((x,0,z),(x,0,z+.028),r,dark,n=18)
        bind('Gaiter'+side,'shin'+side)
        lathe([(x,y,z,w,d) for y,z,w,d in [(-.065,.01,.079,.157),(-.065,.042,.08,.156),(-.065,.081,.077,.15),(0,.144,.064,.082)]],leather,20)
        ball((x,-.146,.063),(.072,.088,.051),leather)
        bind('Boot'+side,'foot'+side)
    if farmer:
        ball((0,.021,1.817),(.066,.067,.059),'3f2a1b',22)
        rod((0,.022,1.821),(0,.021,1.831),.071,dark,n=25)
    if guard:
        lathe([(0,0,z,r,r*1.08) for z,r in [(1.704,.141),(1.746,.145),(1.806,.096),(1.847,.019),(1.91,.004)]],metal,40)
        for z in [1.698,1.726]:rod((0,0,z),(0,0,z+.014),.142,brass,n=36)
        for s in [-1,1]:
            for j in range(7):rod((s*.106,-.071+j*.023,1.727),(s*.123,-.064+j*.022,1.524),.016,metal)
    if old:
        lathe([(0,.024,z,w,d) for z,w,d in [(1.706,.133,.177),(1.748,.142,.165),(1.797,.107,.123),(1.825,.048,.056)]],'866b4d',32)
        for s in [-1,1]:
            lathe([(s*x,y,z,r,d) for x,y,z,r,d in [(.13,.045,1.414,.07,.08),(.113,-.033,1.568,.046,.11),(.11,-.048,1.642,.036,.085),(.094,-.06,1.73,.042,.084),(.067,-.065,1.775,.038,.061)]],'795f43',24)
            threads([(s*.099,-.09,1.744),(s*.096,-.09,1.553)],edge,.004)
        ball((0,-.123,1.523),(.044,.032,.046),'896346')
    if old or guard or farmer:bind('Headwear','head')
    x=-.35
    if farmer or smith:
        rod((x,.111,.789),(x,-.53,.82),.026,leather)
        if farmer:
            rings([[(x+i*w,y,z) for i,y in [(-1,-.535),(1,-.535),(1,-.405),(-1,-.405)]] for w,z in [(.012,.596),(.059,.756),(.052,.892)]],metal)
        else:
            box((x,-.457,.811),(.136,.131,.262),metal)
            for z in [.68,.942]:box((x,-.457,z),(.129,.133,.016),'969183')
    if old or guard:
        rod((x,-.023,-.014),(x,-.056,1.963 if guard else 1.146),.022,leather)
        if guard:
            rod((x,-.056,1.91),(x,-.061,2.23),.055,metal,.003)
            for j in range(14):rod((x,-.056,1.74+j*.012),(x,-.056,1.75+j*.012),.026,red)
        else:ball((x,-.056,1.159),(.043,.039,.046),dark)
    bind('Tool','hand.R',False)
    if guard:
        for j in range(-5,6):
            h=.33*sqrt(1-(j/5.6)**2)
            box((.421,-.031+.056*j,.896),(.073,.055,2*h),leather if j%2 else dark)
        rod((.455,-.031,.896),(.543,-.031,.896),.12,metal,.068,20)
        curve([(.461,-.031+.314*cos(a),.896+.33*sin(a)) for a in (tau*i/48 for i in range(49))],.024,metal)
        bind('Round shield','fore.L',False)
    for k in list(st.materials):st.texture(k,59 if k!=metal else 86,power=.4,metal=.52 if k==metal else 0)
def motion():
    rig.animation_data_clear()
    for k in range(2):
        st.clip('idle' if not k else ['chop','forge','bless','watch'][idn],1+8*k)
        for i in range(8):
            st.reset()
            t=tau*i/8
            strike=[0,.22,.71,1,.85,.08,.01,0][i]*k
            breath=sin(t)
            st.pose('hips',st.rot(.013*breath,'Y'),(0,0,-.012+.009*breath))
            st.pose('chest',st.rot(.151 if old else .044+.16*k*(1-strike) if not guard else .03,'X')@st.rot(.043*breath+.18*strike))
            st.pose('head',st.rot(.11*breath if not guard else (.61 if k else .16)*breath)@st.rot(-.113 if old else .079*k-.034,'X'))
            for s,side in [(-1,'.R'),(1,'.L')]:
                st.pose('thigh'+side,st.rot(-.13-(.021 if old else .116)*s,'X')@st.rot(-s*(.019 if old else .096),'Y'))
                st.pose('shin'+side,st.rot(.259,'X'))
                st.pose('foot'+side,st.rot(.116*s-.129,'X'))
                a=0
                if old and s>0:a=.86*strike
                if s<0 and not old and not guard:a=strike
                st.pose('upper'+side,st.rot(-1.16*a-.02-.07*k,'X')@st.rot(-s*(.065+.135*a),'Y'))
                st.pose('fore'+side,st.rot(-.18-.82*a-.17*(s<0 and smith),'X'))
                st.pose('hand'+side,st.rot(.23+.07*k+.79*a+.16*smith,'X'))
            st.store(k*8+i+1)
    rig.animation_data.action.name=who+' • two loops'
    st.base.scale=[(1.03,1,1),(1.075,1.02,1.049),(.89,.91,.895),(.986,1,1.027)][idn]
    st.save(16)
    st.showcase(2.68 if guard else 2.34,[1.666,1.74,1.476,1.717][idn])
    scene.render.use_simplify=True
    scene.render.simplify_subdivision_render=1
    for i in range(16):
        scene.frame_set(i+1)
        st.snap(str(i),[46,-58,-18,24][idn],222,3)
for idn,who in enumerate(['wood','smith','elder','guard']):
    if '--' in sys.argv and who not in sys.argv:continue
    farmer,smith,old,guard=[i==idn for i in range(4)]
    scene,rig=st.init(who,False)
    rig.animation_data_clear()
    st.reset()
    group=st.group
    cache={}
    rand=random.Random(234+idn)
    U=rand.uniform
    features()
    wear()
    motion()
