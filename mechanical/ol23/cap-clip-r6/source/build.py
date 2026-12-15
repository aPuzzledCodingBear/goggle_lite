"""B/E R0 dimensions in mm, CadQuery 2.x. Build: python source/build.py"""
from pathlib import Path
import cadquery as q
import math
import trial_shell as ol
from trial_envelope import render_stl
OUT=Path(__file__).resolve().parents[1]
PARTS=OUT/'parts'
PARTS.mkdir(exist_ok=True)
def box(x,y,z,X,Y,Z):
    return q.Workplane("XY").box(X-x,Y-y,Z-z,centered=False).translate((x,y,z))
def prism(x,points,L):
    return q.Workplane("YZ",origin=(x,0,0)).polyline(points).close().extrude(L)
def hole_y(x,y,z,r,L):
    return q.Workplane(obj=q.Solid.makeCylinder(r,L,q.Vector(x,y,z),q.Vector(0,1,0)))
def hole_z(x,y,z,r,L):
    return q.Workplane(obj=q.Solid.makeCylinder(r,L,q.Vector(x,y,z),q.Vector(0,0,1)))
# Rail coordinates: x insertion axis; the far end at x=26 is the end stop.
# Pin centre x=18, z=2.95. Captive while clipped; load on shoulders, not cable.
male_pts=[(-6.8,.25),(6.8,.25),(6.8,1.55),(4.8,4.80),(-4.8,4.80),(-6.8,1.55)]
def shoe(g=.27):
    s=box(0,-10,-3,28.5,10,5.0)
    cavity=[(-6.8-g,0),(6.8+g,0),(6.8+g,1.55+g),(4.8+g,4.8-g/3),(4.8+g,6),(-4.8-g,6),(-4.8-g,4.8-g/3),(-6.8-g,1.55+g)]
    s=s.cut(prism(-1,cavity,27))
    # lead-in at entry, no second exit
    wide=[(p[0]+math.copysign(.65,p[0]),p[1]) for p in cavity]
    s=s.cut(prism(-.01,wide,1.2))
    return s.cut(hole_y(18,-14,2.95,1.70,28))
def rail():
    return prism(1,male_pts,25).union(box(1,-4.65,4.75,25.8,4.65,7.2)).cut(hole_y(18,-14,2.95,1.62,28))
# Shared carrier extends upward and forward of the rail stop.
PIV=(38,0,17)
def carrier():
    a=rail().union(box(17,-7.8,6.2,33.7,7.8,13.4))
    for y in [-7.8,4.25]:
        a=a.union(box(31.6,y,12,42.3,y+3.55,17))
        a=a.union(hole_y(38,y,17,4.3,3.55))
    return a.cut(hole_y(38,-9,17,1.65,18))
def from_ol():
    F=[ol.LENS_SETBACK,ol.BODY_WIDTH+ol.FIT_CLEARANCE,ol.TAIL_WIDTH+ol.FIT_CLEARANCE,ol.TAIL_WIDTH+ol.FIT_CLEARANCE+ol.WALL]
    Y=[-ol.FIT_CLEARANCE-ol.WALL,-ol.FIT_CLEARANCE,ol.EDGE_LENGTH+ol.FIT_CLEARANCE,ol.EDGE_LENGTH+ol.FIT_CLEARANCE+ol.WALL]
    Z=[0,ol.BODY_THICKNESS-ol.TAIL_START_ALLOWANCE,ol.TOTAL_THICKNESS]
    s=None
    for i in range(3):
        for j in range(3):
            for k in range(2):
                if j!=1 or i>=1+k:
                    a=box(F[i],Y[j],Z[k],F[i+1],Y[j+1],Z[k+1])
                    s=a if s is None else s.union(a)
    return s.clean().rotate((0,0,0),(0,1,0),-90).translate((52,-7.5,7))
# Axis of OL23 shell is offset ahead, underside. Tail stays open.
# First fit dummy; the stock C-shell is NOT a positive real-optics retention device.
def optical_cradle():
    s=from_ol().translate((15,0,-2))
    # boss touches backside only; no change to optical cavity
    s=s.union(box(46,-3.3,16.75,54,3.3,19.2))
    s=s.union(box(38,-3.9,15.8,47,3.9,19.2))
    s=s.union(hole_y(38,-3.9,17,3.15,7.8))
    return s.cut(hole_y(38,-5,17,1.65,10))
def B(g=.27):
    # Thread 20 mm webbing down one slot, across underneath, up the other.
    # The webbing cinches this dock to an existing rigid crown headband.
    s=shoe(g).union(box(-10,-13.2,-6.4,38,13.2,-2.8))
    for x in [-5,33.5]:
        s=s.cut(box(x-1.65,-10.6,-7,x+1.65,10.6,-2.7))
    return s
# Brim jaw: brim enters from +Y; pair of bolts at outer edge, not through fabric.
def E_top():
    s=shoe().union(box(-3,-18,-6.5,31,10,-2.8))
    for x in [3,25]:
        s=s.cut(hole_z(x,-14,-7,1.65,6))
    return s
def E_lower():
    s=box(-3,-18,-14,31,8,-11)
    for x in [3,25]:
        s=s.cut(hole_z(x,-14,-15,1.65,5))
    return s
def clip(d):
    # Open-sided split ring. A removable adhesive-backed foot mounts outside.
    xo=2.0
    z=d/2+2.1
    ro=d/2+1.25
    a=hole_y(xo,-3,z,ro,6).union(box(-3.4,-4.2,0,5.2,4.2,1.55))
    a=a.cut(hole_y(xo,-4,z,d/2+.15,8))
    a=a.cut(box(xo-d*.32,-4,z-.1,xo+d*.32,4,z+ro+1))
    return a
def solid(a):return a.val()
def position(W,angle):
    x,y,z=PIV
    return W.rotate((x,0,z),(x,1,z),angle)
def export(name,W):
    S=solid(W)
    assert S.isValid() and len(S.Solids())==1,(name,S.isValid(),len(S.Solids()))
    q.exporters.export(W,str(PARTS/(name+'.stl')),tolerance=.06,angularTolerance=.12)
    print(name,round(S.Volume(),2),tuple(round(getattr(S.BoundingBox(),p),2) for p in ['xlen','ylen','zlen']))
def intersect(W,V):
    return sum(s.Volume() for s in solid(W).intersect(solid(V)).Solids())
def assembly(name,pieces):
    A=q.Assembly(name=name)
    for k,v,col in pieces:
        A.add(v,name=k,color=q.Color(*col))
    A.export(str(OUT/(name+'.step')))
if __name__=='__main__':
    parts={'01_shared_carrier':carrier(),'02_OL23_trial_cradle':optical_cradle(),'03_B_headband_strap_dock':B(),'04_E_cap_brim_dock':E_top(),'05_E_lower_jaw':E_lower()}
    for d in (3,4,5):
        parts[f'06_external_clip_d{d}']=clip(d)
    for g,n in [(0.20,'020'),(.27,'027'),(.36,'036')]:
        parts[f'07_shoe_coupon_{n}']=shoe(g)
    parts['08_rail_coupon']=rail()
    for n,w in parts.items():export(n,w)
    c,s,b,e,j=list(parts.values())[:5]
    for n,d in [('B',b),('E',e)]:
        for k in range(-90,1,5):
            sv=position(s,k)
            i0=intersect(c,sv)
            i1=intersect(d,sv)
            assert i0 < 1e-5 and i1 < 1e-5,(n,k,i0,i1)
            print(f'hinge {n} {k:4d} overlap carrier/dock mm3 {i0:.5f} {i1:.5f}')
        # Simulate moving the male from outside the entry until it hits the stop.
        for x in range(-27,1):
            assert intersect(d,c.translate((x,0,0)))<1e-5,(n,x,intersect(d,c.translate((x,0,0))))
        key=[('dock',d,(.25,.28,.34)),('carrier',c,(.27,.3,.32)),('cradle',s,(.07,.39,.3))]
        if n=='E':key+=[('jaw',j,(.40,.41,.43))]
        key+=[('quick_release_pin',hole_y(18,-11.5,2.95,1.5,23),(.90,.30,.1)),('hinge_axis',hole_y(38,-8.8,17,1.5,18),(.65,.66,.68))]
        assembly('BE-'+n+'_assembly',key)
        key[2]=('cradle_folded', position(s,-90),(.07,.39,.3))
        assembly('BE-'+n+'_folded',key)
