"""R6: outward HDMI board face, +Y edge window; screw C-clamp, separate pitch joint."""
import math
import os
import cadquery as q
from r5 import (box,hx,hole_y,shoe,rz,rail,casing,corridor,boardlid,slideboard,keeper,prepare_print,vendor,export,export_pose,solid,intersect,assembly)
Y,Z=22.,5.
R=11.5
def pitch(W,a): return W.rotate((0,Y,Z),(1,Y,Z),a)
def window():return box(68.25,4.65,108.20,82.1,29,124.95)
def rz_rev(w):return rz(w).rotate((73,0,5),(73,1,5),180)
def head():
 a=casing(include_rail=False).union(rz_rev(rail()),clean=False).cut(window(),tol=.0001).clean()
 return a
def backcover():return boardlid().cut(window(),tol=.0001).clean()
def tray():return slideboard().cut(box(68.4,5.5,109.4,71,10,122.8)).clean()
# Broad fixed C hook, fed from inner brim side. Upper and lower members built as one structural part.
def c_body():
 a=box(62.7,34,-43.6,91.3,37.3,-14.2)
 a=a.union(box(62.7,19.3,-43.6,91.3,25.7,-14.2))
 a=a.union(box(81.8,25.5,-43.6,91.3,34.2,-14.2))
 # Return toe at the brim root serves only as a locating lip, not the load-producing part.
 a=a.union(box(79.95,32.1,-41.8,82.3,34.25,-16.1))
 # Keep hinge fixed member outboard of the movable disc.
 a=a.union(box(89.23,23.25,-18.0,94.5,29.25,1.80))
 a=a.union(hx(89.25,Y,Z,15.15,5.25))
 a=a.cut(hole_y(72.4,18.8,-29.0,2.12,7.3))
 # side-loaded 7 mm across-flats M4 hex nut trap, insertion through open z direction.
 a=a.cut(box(68.77,21.02,-44.1,76.03,24.42,-24.85))
 # parallel guide holes in lower jaw, keep screw and moving pad independent.
 for z in [-37.,-21.]:
    a=a.cut(hole_y(75.1,18.9,z,1.72,7.25))
 a=a.cut(hx(88.9,Y,Z,2.13,6.0))
 a=a.cut(hx(88.9,Y,Z+R,1.67,6.0))
 return a.clean()
def slider_pad():
 a=box(64.3,28.,-40.0,80.2,29.85,-18.0)
 for z in [-37.,-21.]:a=a.union(hole_y(75.1,20.15,z,1.49,8.10))
 a=a.cut(hole_y(72.4,27.7,-29.0,1.98,.85))
 return a.clean()
def angle_receiver():
 a=rz_rev(shoe(.27))
 a=a.union(box(81.4,18.1,1.75,85.5,25.75,9.3))
 a=a.union(hx(84.45,Y,Z,14.75,4.50))
 a=a.cut(hx(84.2,Y,Z,2.13,5.9))
 # arcuate M3 slot in moving plate; use exact ring sector + round ends. Angle measured about +X.
 b=-15.0;e=15.0
 # angle local is measured from Z+ toward Y-. Slot section polygon in YZ plane.
 arc=[]
 for rr,ks in [(R+1.68,range(-15,16)),(R-1.68,range(15,-16,-1))]:
    arc.extend([(Y-rr*math.sin(math.radians(k)),Z+rr*math.cos(math.radians(k))) for k in ks])
 sweep=q.Workplane("YZ",origin=(84.2,0,0)).polyline(arc).close().extrude(5.0)
 for k in [b,e]:
    theta=math.radians(k);sweep=sweep.union(hx(84.2,Y-R*math.sin(theta),Z+R*math.cos(theta),1.68,5))
 return a.cut(sweep).clean()
def knob_ref():
 # nonprinting hand knob and nominal M4 screw shaft (metal/commercial).
 return hole_y(72.4,16.95,-29,2,11.2).union(hole_y(72.4,15.3,-29,7,2.0))
def plug_ref():
 return box(69.9,5.8,110.1,78.7,23.2,122.0)
def pin_ref():return rz_rev(hole_y(18,-10.85,2.95,1.5,21.7))
def hdmi_socket_ref():return box(70.7,4.5,109.2,76.5,7.05,117.55)
def dummy():return box(71.15,-6.25,76.5,72.75,6.25,117.0)
def P(name,w):
 assert solid(w).BoundingBox().zlen>0
 export(name,prepare_print(name,w))
def C(name,a,b,lim=1e-5,hard=True):
 v=intersect(a,b);print(name,round(v,6))
 if hard:assert v<lim,(name,v)
if __name__=='__main__':
 H=head(); F=corridor(); L=backcover(); T=tray(); U=keeper(); E=c_body(); M=angle_receiver(); J=slider_pad()
 parts={'01_Head_HDMI_side_exit':H,'02_Optics_FPC_cover':F,'03_HDMI_cover_with_window':L,
        '04_PCB_sled':T,'05_One_piece_C_clamp':E,'06_Guided_pressure_pad':J,'07_Pitch_quick_socket':M,'08_Optics_keeper':U}
 for n,w in parts.items():P(n,w);export_pose(n,w)
 assert 100<solid(H).BoundingBox().zlen<140
 C('nominal HDMI plug sweep vs head along side face',plug_ref(),H)
 C('nominal HDMI plug sweep vs cover',plug_ref(),L)
 C('nominal HDMI plug sweep vs tray',plug_ref(),T)
 C('pressure shoe nominal position vs clamp',J,E)
 for dy in [-1.5,-.75,0,.75,1.5,2.25]:
    C(f'pressure shoe travel {dy}',J.translate((0,dy,0)),E,hard=False)
 moved=[('head',H,(.21,.43,.55)),('front cover',F,(.42,.61,.75)),('HDMI cover',L,(.42,.61,.75)),
        ('PCB sled',T,(.21,.43,.55)),('PCB nominal',dummy(),(.23,.57,.34)),('optic keeper',U,(.38,.56,.7)),
        ('pitch receiver',M,(.36,.56,.72)),('HDMI socket indicator',hdmi_socket_ref(),(.63,.65,.63)),
        ('HDMI plug corridor indicator',plug_ref(),(.87,.61,.13)),('quick insert pin metal',pin_ref(),(.87,.45,.13))]
 fixed=[('C-clamp',E,(.19,.34,.50)),('pressure shoe',J,(.28,.44,.58)),('M4 clamp screw reference',knob_ref(),(.79,.51,.16)),
        ('M4 pitch pivot metal',hx(82.0,Y,Z,2,15),(.68,.72,.77)),('M3 pitch lock metal',hx(83.0,Y,Z+R,1.5,14),(.80,.48,.15))]
 for a in [-15,-12,-9,-6,-3,0,3,6,9,12,15]:
    for n,o,c in moved[:7]:
        C(f'pitch {a} {n} / fixed clamp',pitch(o,a),E,hard=False)
    C(f'pitch {a} / fixed knob',pitch(M,a),knob_ref(),hard=False)
    C(f'pitch {a} / M3 lock pin free inside moving slot',pitch(M,a),hx(83.1,Y,Z+R,1.5,14),hard=False)
 for a in [-15,0,15]:
    for z in range(0,31,3):
        for n,w in [('head',H),('cover',F),('keeper',U)]:
            r=pitch(w.translate((0,0,z)),a)
            C(f'quick withdrawal {a} {z} {n} / C-clamp',r,E,hard=False)
            C(f'quick withdrawal {a} {z} {n} / receiver',r,pitch(M,a),hard=False)
 for k,w in (vendor().items() if os.environ.get("OL23_INCLUDE_VENDOR") == "1" else []):
    moved.append((f'vendor-{k:02}',w,(.38,.75,.77) if k in [9,10] else (.92,.53,.10) if k==19 else (.20,.27,.31)))
 for a,tag in [(0,'neutral'),(-15,'down15'),(15,'up15')]:
    assembly('R6-'+tag,fixed+[(n,pitch(w,a),c) for n,w,c in moved])
 for n,w,c in fixed[2:]+moved[4:5]+moved[7:10]:
    export_pose(n.replace(' ','_'),w)
