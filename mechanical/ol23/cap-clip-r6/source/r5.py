"""OL23 right module in wearer coordinates (+X right, +Y up, +Z toward wearer). mm."""
import os
import cadquery as q
from pathlib import Path
from build import box,hole_y,shoe,rail,export,solid,intersect,assembly
P=Path(__file__).resolve().parents[1]
V=Path(os.environ.get('OL23_VENDOR_STEP', str(P.parent/'ol23-vendor-r5'/'DMGTX0023WGNA.STEP')))
def hx(x,y,z,r,L):
 return q.Workplane(obj=q.Solid.makeCylinder(r,L,q.Vector(x,y,z),q.Vector(1,0,0)))
def rz(w):
 return w.rotate((0,0,0),(0,1,0),-90).rotate((0,0,0),(0,0,1),90).translate((73,22,-8))
def casing(include_rail=True):
 # Continuous inboard wall plus two outboard edges, one accessible side.
 a=box(66.8,-11.45,1.0,78.30,11.45,126)
 a=a.cut(box(65.4,-8.23,-.6,79.1,8.23,22.85),clean=False)
 a=a.cut(box(68.42,-6.65,22.4,79.2,6.65,79.0),clean=False)
 a=a.cut(box(68.52,-8.12,77.6,79.25,8.12,126.36),clean=False)
 for cy,z in fasteners():
   a=a.cut(hx(73.55,cy,z,1.15,5.07),clean=False)
 for z in [88,110]:
   a=a.cut(hx(66.6,0,z,1.38,2.22),clean=False)
 a=a.union(box(68.72,10.22,2.05,77.38,15.22,17.46),clean=False)
 a=a.union(box(68.71,13.25,-1.03,77.37,15.24,17.45),clean=False)
 if include_rail: a=a.union(rz(rail()),clean=False)
 a=a.clean()
 assert a.val().BoundingBox().zlen>125 and a.val().Volume()>4500, (a.val().BoundingBox().zlen,a.val().Volume())
 return a
def fasteners():
 return [(-9.3,5),(9.3,16),(-8.5,33),(8.5,48),(-8.5,66),(8.8,82),(-9.5,91),(9.3,114)]
def lid(z0,z1,w):
 a=box(78.30,-w,z0,80.5,w,z1)
 for y,z in fasteners():
   if z0+1.5<z<z1-1.5:
    a=a.cut(hx(78.1,y,z,1.19,3))
 return a.clean()
def corridor():
 return lid(1.8,77.8,11.45)
def boardlid():
 return lid(78,123,11.45)
def slideboard():
 a=box(68.57,-7.42,79.5,70.17,7.42,122.7)
 # Mount either intact board with isolated pads or dummy: no assumed actual PCB screw holes.
 for z in [88,110]:
   a=a.cut(box(68.4,-1.4,z-2.8,70.3,1.4,z+2.8))
   for ee in [z-2.8,z+2.8]:
    a=a.cut(hx(68.4,0,ee,1.4,2))
 return a.clean()
def jawlow():
 a=rz(shoe(.27))
 # Receiver lives under the lower jaw and opens forward so display can slide out.
 a=a.union(box(63.0,24.90,-10.7,88.0,28.2,18.6))
 a=a.union(box(64.0,28.0,-10.7,88.0,31.0,18.6))
 for z in (-4.8,12.8): a=a.cut(hole_y(83.4,26.8,z,1.7,5.8))
 return a.clean()
def jawupper():
 a=box(64,35.6,-10.7,88,39.0,18.6)
 for z in (-4.8,12.8):a=a.cut(hole_y(83.4,35.3,z,1.7,4.2))
 return a.clean()
def keeper():
 # Removable lip on temporal side, outside the glass silhouette.
 # Pocket is a hard catch only; add thin compliant pad after real fit.
 a=box(80.5,-11.35,-3.65,82.25,-7.1,8.0)
 a=a.union(box(70.3,-10.4,-3.65,82.15,-5.05,-3.03))
 return a.cut(hx(80.3,-9.3,5,1.19,2.15)).clean()
def vendor():
 S=q.importers.importStep(str(V)).val().Solids()
 assert len(S)==26
 def trans(s):
   return q.Workplane(obj=s).rotate((0,0,0),(0,1,0),-90).translate((66.04,0,21.658))
 return {i:trans(S[i]) for i in [6,7,9,10,11,19,20,21,22,23,24,25]}
def loadparts():
 return {'01_Optical_head_and_FPC_raceway':casing(),'02_Optics_FPC_side_cover':corridor(),'03_HDMI_board_side_cover':boardlid(),'04_Adjustable_HDMI_board_sled':slideboard(),'05_E_lower_jaw_and_quick_socket':jawlow(),'06_E_upper_jaw':jawupper(),'07_40p5x12p5_PCB_dummy':box(71.15,-6.25,76.5,72.75,6.25,117.0),'08_Removable_outboard_optics_keeper':keeper()}
def prepare_print(name,w):
 # Lay removable plates on broad side, keep original assemblies positioned independently.
 if name.startswith(('02','03','04')):
   w=w.rotate((0,0,0),(0,1,0),-90)
 b=solid(w).BoundingBox()
 return w.translate((-b.xmin,-b.ymin,-b.zmin))
def report(tag,a,b):
 v=intersect(a,b)
 print(f'{tag}: {v:.6f} mm3')
 assert v<1e-5,(tag,v)
def export_pose(name,obj):
 q.exporters.export(obj,str(P/'poses'/(name+'.stl')),tolerance=.09,angularTolerance=.16)
if __name__=='__main__':
 parts=loadparts(); optics=vendor()
 for n,w in parts.items():
    export(n,prepare_print(n,w));export_pose(n,w)
 H,C,D,S,J,K,B,U=parts.values()
 for k in [9,10,11,19,20,21,22,23,24,25]:
  for n,w in [('main',H),('front cover',C),('rear cover',D),('sled',S),('cap jaws',J),('top jaw',K),('outboard keeper',U)]:
    report(f'Vendor component {k} / {n}',optics[k],w)
 for n,a,b in [('face-cover to frame',C,H),('board-cover to frame',D,H),('board-sled to case',S,H),('board dummy to case',B,H),('board dummy to sled',B,S),('keeper to cover',U,C),('keeper to frame',U,H)]:
  report(n,a,b)
 # Slide away toward the front (Z−), preserving fixed offset and mount.
 for k in range(-30,1):
  for n,w in [('head',H),('front cover',C),('back cover',D),('lens upper',optics[10]),('keeper',U)]:
    report(f'slide Z={k}, {n} / lower jaw',w.translate((0,0,k)),J)
 for k,w in optics.items():export_pose(f'vendor-{k:02}',w)
 pin=rz(hole_y(18,-10.85,2.95,1.5,21.7))
 export_pose('quick_pin_reference',pin)
 brim=box(54.5,31.32,-28.3,79.1,35.16,17.5)
 export_pose('brim_fit_volume_reference_only',brim)
 col=[(.22,.42,.54),(.44,.58,.72),(.44,.58,.72),(.23,.37,.52),(.25,.39,.54),(.21,.33,.49),(.17,.46,.28),(.30,.47,.60)]
 key=[(n,w,c) for (n,w),c in zip(parts.items(),col)]
 key.append(('pin nominal',pin,(.95,.48,.14)))
 socket=box(69.95,-5.3,74.85,73.5,5.3,78.25);export_pose('board_socket_reference',socket);key.append(('board_socket_reference',socket,(.64,.66,.60)))
 key.extend((f'right_vendor_{k}',w, (.37,.70,.77) if k in (9,10) else (.92,.53,.10) if k==19 else (.16,.2,.23)) for k,w in optics.items())
 assembly('OL23-E-Right-R5-deployed',key)
 (P/'VERIFIED').write_text('Vendor solids + lens clearances and 31 positions of nominal receiver withdrawal checked.\n')
