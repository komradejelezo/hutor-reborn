"""Tiered Scots pine sprays and golden birch clusters. All dimensions in m."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from studio import *

def branch(a,b,r,k):
    rod(a,b,r,k,r*.38,7)

def tuft(p,r,key):
    rows=[]
    for z,s in [(-.7,.45),(-.28,1.),(.24,.89),(.63,.44),(.78,.15)]:
        row=[]
        for i in range(9):
            a=tau*i/9
            v=s*U(.86,1.12)
            row.append(V(p)+V((cos(a)*r*v,sin(a)*r*v*.86,r*(z+U(-.1,.1)))))
        rows.append(row)
    rings(rows,key)

fir=collection('Pine')
core='483129'
rod((0,0,0),(.18,.04,9.14),.279,core,.041,12)
for i in range(11):
    a=tau*i/11
    v=V((cos(a),sin(a),0))
    branch(v*.23+Z*.059,v*.72,.104,core)
    branch(v*.235,v*.162+V((.08,0,4)),.052,C([wood[2],wood[0],core]))
for i in range(12):
    h=U(1.49,3.32)
    a=U(0,tau)
    d=V((cos(a),sin(a),U(-.37,.18)))
    p=Z*h
    q=p+d*U(.4,1.22)
    branch(p,q,.064,core)
    branch(p.lerp(q,.76),q+Z*.21,.041,core)
flush('Root flare, deadwood and trunk')
for level in range(9):
    z=3.04+.715*level
    for j in range(6):
        angle=tau*(j+level*.426+U(-.09,.09))/6
        d=V((cos(angle),sin(angle),0))
        v=V((-d.y,d.x,0))
        r=(3-level*.302)*U(.74,1.023)
        p=V((z*.02,0,z+U(-.18,.18)))
        end=p+d*r+Z*(.26-r*.29)
        branch(p,end,.083,core)
        k=C(['204639','2b5343','28483a','30543e'])
        # overlapping horizontal fans with branching fingers and sunlit planes
        for i in range(5):
            t=(i+1)/5
            center=p.lerp(end,t)+Z*(.11*cos(t*tau))
            length=.41+r*.158
            for side in [-1,1]:
                axis=(d*(.42+t*.48)+v*side*(1.19-t)).normalized()
                tip=center+axis*length
                shoulder=center.lerp(tip,.52)+Z*.055
                rod(center,shoulder,.24*length,k,.32*length,6)
                rod(shoulder,tip+Z*U(-.31,-.14),.31*length,k,.012,6)
                for l in range(5):
                    start=center.lerp(tip,U(.18,.8))+Z*.09
                    Vd=rot(U(-.78,.78))@axis
                    rod(start,start+Vd*U(.26,.44)+Z*U(-.31,-.04),.127*length,k,.006,5)
                rod(center+Z*.12,shoulder+Z*.23,.109,C([k,'44653e','516f47']),.024,6)
    flush('Pine fan %02d'%level)

birch=collection('Birch',(7,0,0))
cream='c0bc9e'
for s in [-1,1]:
    base_pt=V((0,0,0))
    end=V((s*.91,0,6.6-(s+1)*.49))
    branch(base_pt,end,.178,cream)
    for j in range(27):
        t=U(.02,.72)
        pt=base_pt.lerp(end,t)
        rod(pt,pt+Z*U(.014,.077),.184*(1-t*.64),core,n=8)
    for j in range(11):
        a=j*2.399
        t=.34+j*.063
        d=V((cos(a),sin(a),0))
        start=base_pt.lerp(end,t)
        p=start+d*U(1.02,1.94)+Z*U(.67,1.77)
        branch(start,p,.056,core)
        k=C(['8d772e','988039','b6772b','a68532','696c34'])
        for i in range(7):
            q=p+(rot(tau*i/7)@d)*U(.19,.7)+Z*U(-.32,.31)
            branch(p,q,.022,core)
            tuft(q,U(.39,.72),k)
            for l in range(4):
                tuft(q+V((U(-.44,.44),U(-.44,.44),U(-.38,.51))),U(.13,.34),C([k,k,'c5a442','ba8c39']))
flush('Birch bark and autumn leaves')
for k in list(materials):texture(k,3,(2,2,.5) if k==core else (1,1,2),.21)
frame((3.5,0,4.27),604,392)
save('Grove')
render('pine',fir,(0,0,4.67),288,360,2,6)
render('birch',birch,(7,0,3.6),288,298,2,6)
