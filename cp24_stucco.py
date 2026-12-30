"""Optional source-specific physical ornamental relief in north vault.
Original geometric reinterpretation of documented bead/reel, egg-and-dart,
rosettes and foliage from Met OA engravings after Giovanni da Udine.
Not a height reconstruction of etching strokes; figural scenes remain absent.
"""
from collections import defaultdict
import math
import geometry as g
import cp13_north as north
R=north.R-.045
TS=[math.pi*i/5 for i in range(6)]
DS=[-2.62,-1.78,-.90,-.08]
def build():
 m=defaultdict(g.Batch);count=defaultdict(int);probes=[]
 def surf(t,d,pro):
  return g.map_oval(north.S+(R-pro)*math.cos(t),d,north.SPR+(R-pro)*math.sin(t))
 # True shallow, closed, domed relief. Local longitudinal and arch
 # coordinates carry motif contours at physical scale rather than
 # using engraving image as a baked albedo or false height field.
 def dome(t,d,a,b,depth,base,mat,angle=0.,egg=0.):
  n=16;sz=(.30,.60,.83,1.)
  points=[surf(t,d,base+depth)]
  for r in sz:
   h=depth*math.sqrt(max(0.,1-r*r))
   for i in range(n):
    u=g.TAU*i/n;x=r*a*math.cos(u)*(1+egg*math.sin(u));y=r*b*math.sin(u)
    xx=x*math.cos(angle)-y*math.sin(angle);yy=x*math.sin(angle)+y*math.cos(angle)
    points.append(surf(t+xx/R,d+yy,base+h))
  f=[(0,1+i,1+(i+1)%n) for i in range(n)]
  for j in range(len(sz)-1):
   k=1+j*n;l=k+n
   for i in range(n):
    q=(i+1)%n;f.append((k+i,l+i,l+q,k+q))
  f.append(tuple(reversed(range(1+(len(sz)-1)*n,1+len(sz)*n))))
  m[mat].indexed(points,f)
 def jewel_row(t0,t1,d0,d1,step,axis):
  # Alternating bead and two small reel beads along each raised border.
  # Archival source image clearly shows elongated ovals flanked by pairs.
  length=math.hypot((t1-t0)*R,d1-d0);n=max(1,round(length/step))
  for i in range(n):
   u=(i+.5)/n;t=t0+(t1-t0)*u;d=d0+(d1-d0)*u
   angle=0. if axis==0 else math.pi/2
   dome(t,d,.021,.011,.012,.027,'cp24_stucco_ivory',angle);count['oval_beads']+=1
   for q in (-.031,.031):
    tt=t+q/R if axis==0 else t;dd=d if axis==0 else d+q
    dome(tt,dd,.009,.013,.009,.027,'cp24_stucco_ivory',angle);count['reel_beads']+=1
 def egg_row(t0,t1,d0,d1,axis):
  # The archival inner band has repeating egg-and-dart; the actual
  # count in each reconstructed coffer and relief height are inferred.
  length=math.hypot((t1-t0)*R,d1-d0);n=max(1,round(length/.105))
  for i in range(n):
   u=(i+.5)/n;t=t0+(t1-t0)*u;d=d0+(d1-d0)*u
   angle=0. if axis==0 else math.pi/2
   dome(t,d,.036,.028,.025,-.002,'cp24_stucco_ivory',angle,.18)
   # Smaller raised pointed leaf/dart between neighboring eggs.
   tt=t+.048/R if axis==0 else t;dd=d if axis==0 else d+.048
   dome(tt,dd,.008,.026,.019,-.001,'cp24_stucco_ivory',angle,.25)
   count['egg_motifs']+=1;count['dart_motifs']+=1
   if i==n//2:probes.append((t,d,.023))
 # Actual relief is added only to the source-documented northern
 # axial vault. Existing CP13 frame remains physically unchanged.
 for a,b in zip(TS,TS[1:]):
  for d0,d1 in zip(DS,DS[1:]):
   for d in (d0+.055,d1-.055):jewel_row(a+.08/R,b-.08/R,d,d,.077,0)
   for t in (a+.045/R,b-.045/R):jewel_row(t,t,d0+.11,d1-.11,.077,1)
   for d in (d0+.174,d1-.174):egg_row(a+.15/R,b-.15/R,d,d,0)
   for t in (a+.145/R,b-.145/R):egg_row(t,t,d0+.23,d1-.23,1)
   count['decorated_coffer_frames']+=1
 # Met source rosette: eight rounded petals and central boss in band
 # intersections. Existing simple CP13 corner bloom is a bedding.
 for t in TS[1:-1]:
  for d in DS[1:-1]:
   for j in range(8):
    u=j*g.TAU/8
    dome(t+.056*math.cos(u)/R,d+.056*math.sin(u),.035,.020,.023,.026,'cp24_stucco_ivory',u)
    count['rosette_petals']+=1
   dome(t,d,.026,.026,.022,.044,'cp24_stucco_ivory');count['rosette_bosses']+=1
   probes.append((t,d,.066))
 # Source's narrow curved botanical strips between coffers.
 # Original simplified foliage motifs; exact source leaves/figural
 # arrangement not reconstructed. On the wider cross-bands only.
 for d in [DS[1],DS[2]]:
  for a,b in zip(TS,TS[1:]):
   for i in range(9):
    u=(i+.5)/9;t=a+.14/R+(b-a-.28/R)*u
    for side in (-1,1):
     yy=d+side*.024
     dome(t,yy,.039,.015,.018,-.001,'cp24_stucco_leaf',side*.52,.23)
     count['botanical_leaf_reliefs']+=1
 # Source depicts architectural frieze panels above the adjoining
 # opening; not their precise colors or exact mapping into this arch.
 # Bounded jamb band in actual 3D, with red/white documented circulation
 # plaster and shallow relief. No invented figural scenes.
 def jamb_rect(side,d0,d1,z0,z1,pro0,pro1,mat):
  p=[]
  for pro in (pro0,pro1):
   p.extend([g.map_oval(north.S+side*(north.R-pro),d,z) for d,z in [(d0,z0),(d1,z0),(d1,z1),(d0,z1)]])
  m[mat].indexed(p,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
 def jamb_egg(side,d,z,a,b,depth,base):
  n=16;points=[g.map_oval(north.S+side*(north.R-base-depth),d,z)]
  for q in (.5,.82,1.):
   for j in range(n):
    u=g.TAU*j/n;yy=d+q*a*math.cos(u);zz=z+q*b*math.sin(u)
    points.append(g.map_oval(north.S+side*(north.R-base-depth*math.sqrt(1-q*q)),yy,zz))
  f=[(0,1+i,1+(i+1)%n) for i in range(n)]
  for j in range(2):
   k=1+j*n;l=k+n
   for i in range(n):
    h=(i+1)%n;f.append((k+i,l+i,l+h,k+h))
  f.append(tuple(reversed(range(1+2*n,1+3*n))))
  m['cp24_jamb_ivory'].indexed(points,f)
 for side in (-1,1):
  jamb_rect(side,-2.65,-.065,3.49,4.45,.100,.112,'cp24_jamb_red')
  for z0,z1 in ((3.49,3.55),(3.76,3.79),(4.32,4.36),(4.43,4.49)):
   jamb_rect(side,-2.65,-.065,z0,z1,.106,.14,'cp24_jamb_ivory')
  for i in range(26):
   d=-2.60+i*.098
   jamb_egg(side,d,4.395,.034,.025,.025,.112);count['jamb_egg_reliefs']+=1
  # Rectangular relief-bordered fields; exact interior scenes withheld.
  for j in range(3):
   lo=-2.60+j*.845;hi=lo+.78
   for d0,d1 in ((lo,lo+.035),(hi-.035,hi)):
    jamb_rect(side,d0,d1,3.79,4.32,.107,.14,'cp24_jamb_ivory')
   jamb_rect(side,lo+.045,hi-.045,3.82,4.29,.111,.120,'cp24_jamb_pale')
   count['unfigured_jamb_frieze_fields']+=1
 stats={k:v.stats() for k,v in m.items()}
 assert count['decorated_coffer_frames']==15 and len(probes)==68
 assert all(math.isfinite(v) for b in m.values() for p in b.v for v in p)
 return m,{'source_motifs_observed_from_archival_images_not_ancient_depth':True,'exact_ancient_ornament_locations_or_colors_claimed':False,'figurative_centers_left_blank':True,'counts':dict(count),'predeclared_actual_vault_probes':probes,'mesh_stats':stats}
def probe_positions():
 return build()[1]['predeclared_actual_vault_probes']
def cameras():
 return [{'name':'north-stucco-eye','position':g.map_oval(north.S+.22,.25,1.658),'look_at':g.map_oval(north.S,-1.50,5.65),'fov':76},
         {'name':'north-stucco-translated','position':g.map_oval(north.S-.62,-.73,1.656),'look_at':g.map_oval(north.S+.12,-2.05,5.85),'fov':77}]
def material(name,cp8_bundle,oldmarble):
 import cp13_material as n
 # Original CC0/procedural material analogues are already validated.
 # Color placement inferred; equal source-relative geometry across
 # all motifs and no pasted archival-looking surface image.
 k={'cp24_stucco_ivory':'north_stucco_trim','cp24_stucco_leaf':'north_stucco_inner','cp24_jamb_ivory':'north_stucco_trim','cp24_jamb_red':'north_plaster_red','cp24_jamb_pale':'north_stucco_base'}[name]
 return n.make(k,cp8_bundle,oldmarble)
if __name__=='__main__':
 import json
 print(json.dumps(build()[1],indent=2))
