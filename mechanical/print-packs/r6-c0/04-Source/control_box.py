"""Goggle Lite control-box C0 rebuild from P3 planning + A0.1 dimensions (mm)."""
from pathlib import Path
import math
import tempfile
import cadquery as q
D=Path(__file__).resolve().parents[1]/'03-Control-Box-Black'
P=Path(tempfile.gettempdir())/'goggle-pack-pose'
def B(x,y,z,X,Y,Z):
 return q.Workplane('XY').box(X-x,Y-y,Z-z,centered=False).translate((x,y,z))
def cyl(x,y,z,r,h):
 return q.Workplane(obj=q.Solid.makeCylinder(r,h,q.Vector(x,y,z)))
def rounded(x,y,z,X,Y,Z,r):
 return B(x,y,z,X,Y,Z).edges('|Z').fillet(r)
corners=[(5.0,5.3),(97.0,5.3),(5.0,48.7),(97.0,48.7)]
pi_h=[(x,y) for x in (20.5,78.5) for y in (7.7,30.7)]
centers=[(23,27),(56,27),(85,27)] # source 94×44 face left margin 4
def body():
 s=rounded(0,0,0,102,54,32,3.2).cut(rounded(2.45,2.45,2.5,99.55,51.55,32.5,1.3))
 # Long common opening facing Pi connector edge; no guessed individual plug cut-outs.
 s=s.cut(B(15,-1,4.6,84,3.1,33.1))
 for x,y in pi_h:
    s=s.union(cyl(x,y,2.35,2.8,3.85))
    s=s.cut(cyl(x,y,2.95,1.08,3.55))
 for x,y in corners:
    s=s.union(cyl(x,y,2.35,2.9,29.65))
    s=s.cut(cyl(x,y,21.0,1.08,11.35))
 return s.clean()
def panel():
 s=rounded(0,0,32,102,54,35.2,3.2)
 # Broad face plate is deliberately 102×54; a 94×44 FACE cannot enclose an 86×48 board.
 for (x,y),r in zip(centers,[3.75,3.75,4.4]):s=s.cut(cyl(x,y,31.9,r,3.6))
 for x,y in corners:
    s=s.cut(cyl(x,y,31.9,1.44,3.6))
    s=s.cut(cyl(x,y,34.12,2.65,1.2))
 # Rear ventilation, outside the only nominal knob/return locations.
 for x in [29,37,45,53,61,69,77]:
    s=s.cut(rounded(x-2,41.5,31.9,x+2,48.0,35.4,1.15))
 return s.clean()
def knob():
 s=cyl(0,0,36.0,11.3,10.6)
 s=s.union(cyl(0,0,35.45,9.1,.7))
 dh=cyl(0,0,35.3,3.15,8.8).intersect(B(-3.3,-2.32,35.2,3.3,3.3,44.25))
 s=s.cut(dh)
 for i in range(24):
    ang=2*math.pi*i/24
    s=s.cut(cyl(11.55*math.cos(ang),11.55*math.sin(ang),36.3,1.15,9.95))
 s=s.cut(B(-.45,4.4,45.9,.45,9.15,46.9))
 return s.clean()
def back_cap():
 s=cyl(0,0,35.75,5.3,2.95).union(cyl(0,0,32.4,4.04,3.6))
 return s.cut(B(-1.7,-1.7,32.24,1.7,1.7,34.42)).clean()
def model(name,w,where):
 s=w.val();assert s.isValid() and len(s.Solids())==1,(name,s.isValid(),len(s.Solids()))
 q.exporters.export(w,str(where/(name+'.stl')),tolerance=.09,angularTolerance=.16)
def prepare(n,w):
 if n.startswith('05'):w=w.rotate((0,0,0),(1,0,0),180)
 b=w.val().BoundingBox();return w.translate((-b.xmin,-b.ymin,-b.zmin))
def volume(a,b):return sum(s.Volume() for s in a.val().intersect(b.val()).Solids())
if __name__=='__main__':
 D.mkdir(exist_ok=True);P.mkdir(exist_ok=True)
 K={'01_C0_Control_box_base':body(),'02_C0_Removable_control_face':panel(),
    '03_C0_EC11_X_trial_knob':knob().translate((23,27,0)),
    '04_C0_EC11_Y_trial_knob':knob().translate((56,27,0)),
    '05_C0_Back_trial_cap':back_cap().translate((85,27,0))}
 for n,w in K.items():model(n,w,P);model(n,prepare(n,w),D)
 s,t,kx,ky,bk=K.values()
 pcb=B(8.,3.,25.1,94.,51.,26.7); pi=B(17.,4.2,6.2,82.,34.2,7.8)
 # Passive adapter outline is a height/location surrogate, not socket positioning data.
 ad=B(22.,17.,16.0,78.,35.,17.6)
 def ck(tag,a,b):
    v=volume(a,b);print(f'{tag}: {v:.6f} mm3 hard overlap')
    assert v < 1e-5,(tag,v)
 for n,x,y in [('face/base',t,s),('X knob/face',kx,t),('Y knob/face',ky,t),('Back cap/face',bk,t),('A0.1 PCB outline/base',pcb,s),('A0.1 PCB outline/face',pcb,t),('Pi outline/base',pi,s),('adapter envelope/base',ad,s),
 ('common external slot screening box',B(16,-10,5.1,83,3.9,18.6),s)]:
    ck(n,x,y)
 for n,w in [('preview-panel-pcb',pcb),('preview-pi',pi),('preview-adapter',ad)]:model(n,w,P)
