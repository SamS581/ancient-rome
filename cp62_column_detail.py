"""CP62 optional source-constrained physical column finish; no exact lost ornament.
Only CP61 repeated wing capital/flat pilaster cap and previously bare veneer top.
Geometry created in meters in CP61 local frame; native meshes validated separately.
"""
from cp61_rear_wing import *
from cp56_portico_continuity import mesh_prefix
from geometry import Batch,add,sub,mul,cross,unit
import math
CAPROOT=TOP-CAP
REARFACE=VREAR+.19
# Retain CP61 actual cap height 1.02 (within source Flavian <1.08 m).
# Two ranks of eight original representative blades; lobes and ridged
# sections are physical inferred carving, no claimed exact motif.
def shell(b,front,back,n,m,reverse=False):
 v=front+back; N=n*m; faces=[]
 for j in range(n-1):
  for k in range(m-1):
   i=j*m+k; f=(i,i+1,i+m+1,i+m)
   faces.extend((f,tuple(N+x for x in reversed(f))))
 edge=list(range(m))+[j*m+m-1 for j in range(1,n)]+[N-1-k for k in range(1,m)]+[j*m for j in range(n-2,0,-1)]
 faces.extend((a,N+a,N+c,c) for a,c in zip(edge,edge[1:]+edge[:1]))
 b.indexed(v,[tuple(reversed(f)) for f in faces] if reverse else faces)
def blade_round(w,axis,az,rk):
 n,m=19,9;F=[];B=[]
 for j in range(n):
  t=j/(n-1); lobes=0.8+0.2*math.cos(t*math.tau*3.)
  width=(.035+.23*math.sin(math.pi*t)**.73)*lobes
  z=CAPROOT+(.055 if rk==0 else .32)+(.49 if rk==0 else .52)*t
  rr=(.435 if rk==0 else .448)+(.18 if rk==0 else .19)*t**1.45
  for k in range(m):
   s=2*k/(m-1)-1
   rad=rr+.036*(1-abs(s))*(.35+.65*math.sin(math.pi*t))-.017*abs(s)
   a=az+s*width
   F.append((axis+rad*math.cos(a),rad*math.sin(a),z-.025*abs(s)*math.sin(math.pi*t)))
   b=rad-.018;B.append((axis+b*math.cos(a),b*math.sin(a),F[-1][2]))
 shell(w.mesh['white_capital_leaf'],F,B,n,m)
def sweep(b,points,radius=.018,sides=8):
 verts=[];faces=[]
 for i,q in enumerate(points):
  tangent=unit(sub(points[min(i+1,len(points)-1)],points[max(0,i-1)]))
  ref=(0.,0.,1.) if abs(tangent[2])<.85 else (1.,0.,0.)
  a=unit(cross(tangent,ref));c=unit(cross(tangent,a))
  for j in range(sides):
   t=math.tau*j/sides
   verts.append(add(q,add(mul(a,radius*math.cos(t)),mul(c,radius*math.sin(t)))))
 for i in range(len(points)-1):
  for j in range(sides):
   k=(j+1)%sides;faces.append((i*sides+j,i*sides+k,(i+1)*sides+k,(i+1)*sides+j))
 faces.extend([tuple(reversed(range(sides))),tuple(range(len(verts)-sides,len(verts)))])
 b.indexed(verts,faces)
def volute_round(w,axis,az,sign):
 # Generic Corinthian helices inside original abacus envelope. Closed
 # small stone relief sweeps with stem anchored radially in original core.
 def map_q(u,z,r):
  return (axis+r*math.cos(az)-u*math.sin(az),r*math.sin(az)+u*math.cos(az),CAPROOT+z)
 pts=[map_q(sign*u,z,r) for u,z,r in [(0,.49,.435),(.075,.61,.465),(.12,.67,.535),(.145,.71,.58)]]
 for i in range(1,27):
  t=i/26;ang=-math.pi/2+math.tau*1.02*t;rad=.11*(1-t)+.021*t
  pts.append(map_q(.145*sign+sign*rad*math.cos(ang),.82+rad*math.sin(ang),.58+.057*t))
 sweep(w.mesh['white_capital_helix'],pts,.020,9)
def flat_profiles(w,y):
 # Carved panel is a solid shallow stone mass, up to 1.22 m former
 # abacus envelope and .30 m former maximum projection; body .90 m unchanged.
 rows=[(0.,.45,.19),(.055,.48,.23),(.20,.48,.21),(.38,.48,.22),(.64,.51,.23),(.84,.55,.25),(.91,.59,.28),(CAP,.61,.30)]
 pts=[];fs=[]
 for z,x,d in rows:pts.extend([(y-x,VREAR-.12,CAPROOT+z),(y+x,VREAR-.12,CAPROOT+z),(y+x,VREAR+d,CAPROOT+z),(y-x,VREAR+d,CAPROOT+z)])
 for i in range(len(rows)-1):
  o=4*i;fs.extend(((o,o+1,o+5,o+4),(o+1,o+2,o+6,o+5),(o+2,o+3,o+7,o+6),(o+3,o,o+4,o+7)))
 fs.extend(((3,2,1,0),tuple(range(len(pts)-4,len(pts)))))
 w.mesh['flat_pilaster_cap'].indexed(pts,fs)
 # Independent relief with blades on stone face; decorative details inferred.
 n,m=19,9
 for center,rk in [(-.28,0),(0.,0),(.28,0),(-.15,1),(.15,1)]:
  F=[];B=[]
  for j in range(n):
   t=j/(n-1);z=(.035 if rk==0 else .31)+(.49 if rk==0 else .49)*t
   width=(.017+.105*math.sin(math.pi*t)**.70)*(.80+.20*math.cos(math.tau*3*t))
   base=.21+.025*t
   for k in range(m):
    s=2*k/(m-1)-1
    d=base+.035*math.sin(math.pi*t)*(1-abs(s)*.7)+.018*math.sin(math.pi*t)-.022*(1-t)
    q=(y+center+width*s,VREAR+d,CAPROOT+z-.017*abs(s)*math.sin(math.pi*t));F.append(q);B.append((q[0],q[1]-.025,q[2]))
  shell(w.mesh['white_flat_cap_leaf'],F,B,n,m,True)
 for sign in (-1,1):
  pts=[(y,VREAR+.175,CAPROOT+.44),(y+sign*.12,VREAR+.23,CAPROOT+.59),(y+sign*.27,VREAR+.25,CAPROOT+.68)]
  for i in range(25):
   t=i/24;ang=-math.pi/2+math.tau*1.05*t;rad=.13*(1-t)+.023*t
   pts.append((y+sign*(.27+rad*math.cos(ang)),VREAR+.24+.04*t,CAPROOT+.81+rad*math.sin(ang)))
  sweep(w.mesh['white_flat_cap_helix'],pts,.018,9)
def extend_detail(p):
 old={n:(len(b.v),len(b.f),mesh_prefix(b,len(b.v),len(b.f))) for n,b in p.mesh.items()}
 w=Pacis()
 for y in AXES61:
  for rk in (0,1):
   for k in range(8):blade_round(w,y,math.tau*(k+rk*.5)/8,rk)
  for k in range(4):
   for sign in (-1,1):volute_round(w,y,math.pi/4+math.pi/2*k,sign)
  flat_profiles(w,y)
 # Tucci attests complete marble veneer 10–15 cm; CP61 existing 12 cm.
 # Fill only unsheathed upper band/vertical reveals; retain true 2–4mm
 # seams, existing panels and source dimensions. No exact slab division claim.
 edges=[(A,AXES61[0]-.625)]+[(a+.625,b-.625) for a,b in zip(AXES61,AXES61[1:])]+[(AXES61[-1]+.625,B)]
 for a,b in edges:
  if b-a>.004:w.panel('white_upper_veneer',a+.002,b-.002,VREAR-.12,VREAR,PLATFORM+7.75,TOP-.002)
 for y in AXES61:
  for a,b in [(y-.528,y-.452),(y+.452,y+.528)]:
   w.panel('white_pilaster_reveal',a,b,VREAR-.12,VREAR-.003,PLATFORM+.255,CAPROOT-.002,bevel=.002)
 replace={'cp61_white_capital_leaf','cp61_flat_pilaster_cap'}
 for n,b in w.mesh.items():
  k='cp61_'+n if 'cp61_'+n in replace else 'cp62_'+n
  if k in replace:p.mesh[k]=Batch()
  p.mesh[k].indexed([transform(q) for q in b.v],b.f)
 unchanged={n:mesh_prefix(p.mesh[n],len(p.mesh[n].v),len(p.mesh[n].f))==v[2] and len(p.mesh[n].v)==v[0] and len(p.mesh[n].f)==v[1] for n,v in old.items() if n not in replace}
 assert all(unchanged.values()) and len(unchanged)==len(old)-2
 # All new carved details physically bounded below entablature; no
 # new protrusion into standing eye or original open aisle.
 for n,b in w.mesh.items():
  assert len(b.v)>0 and len(b.f)>0,n
  if n=='white_capital_helix':
   assert max(max(abs(q[0]-min(AXES61,key=lambda t:abs(q[0]-t))),abs(q[1])) for q in b.v)<=.61+1e-9
  if 'cap' in n:assert min(q[2] for q in b.v)>=CAPROOT-.001 and max(q[2] for q in b.v)<=TOP+.001,(n,min(q[2] for q in b.v),max(q[2] for q in b.v))
 p.audit['cp62_detail']={'source_cap_height_m':CAP,'source_flat_pilaster_width_m':.90,'source_veneer_thickness_m':.12,'modeled_axes':AXES61,'replaced_meshes':sorted(replace),'unchanged_meshes_exact':unchanged,'original_geometry_counts':{k:list(v[:2]) for k,v in old.items()},'new_geometry_counts':{n:b.stats() for n,b in p.mesh.items() if n in replace or n.startswith('cp62_')},'scope':'representative inferred Corinthian carving, no exact lost motifs or phase claim; existing cap envelope, existing source architectural geometry unchanged except leaf and flat cap; neutral exposed upper/reveal veneer only'}
 p.audit['mesh_stats']={n:b.stats() for n,b in p.mesh.items()}
 return p
if __name__=='__main__':
 from cp55_mature import replant
 from cp56_portico_continuity import extend
 from cp59_transverse_front import extend_front
 from cp60_axial_shrine import extend_shrine
 print(json.dumps(extend_detail(extend_rearwing(extend_shrine(extend_front(extend(replant(Pacis().build())))))).audit,indent=2))
