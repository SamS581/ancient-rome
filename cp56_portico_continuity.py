"""Optional CP56 source-documented full southwest colonnade axial span.
Original seven-column section is exact preserved mesh prefix; placement within
26 axial columns is explicitly relative/inferred. Not whole temple/georegister.
"""
from cp54_pacis import *
from cp55_mature import nonrose_hash
import hashlib,struct
NEW_AXES=tuple(float(i*4) for i in range(-9,17))
OLD_AXES=COLS
ADDED_AXES=tuple(x for x in NEW_AXES if x not in OLD_AXES)
EXT_LEFT=(-37.,XMIN);EXT_RIGHT=(XMAX,65.)
def mesh_prefix(b,nv,nf):
 h=hashlib.sha256()
 for q in b.v[:nv]:h.update(struct.pack('<3d',*q))
 for f in b.f[:nf]:h.update(struct.pack('<I',len(f)));h.update(struct.pack('<'+'I'*len(f),*f))
 return h.hexdigest()
def tiles(p,name,x0,x1,y0,y1,z0,z1,dx=1.15,dy=1.15):
 for i in range(math.ceil((x1-x0)/dx)):
  a=x0+i*dx;b=min(x1,a+dx)
  for j in range(math.ceil((y1-y0)/dy)):
   c=y0+j*dy;d=min(y1,c+dy)
   if b-a>.006 and d-c>.006:p.box(name,a+.003,b-.003,c+.003,d-.003,z0,z1)
def add_ceiling(p,x0,x1):
 n=28
 for k in range(n):
  u0=k/n;u1=(k+1)/n
  y0=REAR+u0*(-REAR);y1=REAR+u1*(-REAR)
  z0=TOP+1.12+1.48*math.sin(math.pi*u0);z1=TOP+1.12+1.48*math.sin(math.pi*u1)
  p.mesh['wood_ceiling'].indexed([(x0,y0,z0),(x1,y0,z0),(x1,y1,z1),(x0,y1,z1),(x0,y0,z0+.12),(x1,y0,z0+.12),(x1,y1,z1+.12),(x0,y1,z1+.12)],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def extend_span(p,x0,x1,axes,left):
 # Extension surfaces abut exactly existing parent section edges; no overlay.
 p.box('podium_bedding',x0,x1,REAR-1,STEP_EDGE,-.02,PLATFORM-.055)
 tiles(p,'portico_marble_floor',x0,x1,REAR,STEP_EDGE,PLATFORM-.055,PLATFORM)
 p.box('cipollino_axis_strip',x0,x1,-6.13,-5.93,PLATFORM,PLATFORM+.002)
 for i in range(5):
  y1=STEP_EDGE+(5-i)*RUN;y0=y1-RUN;z=(i+1)*RISER
  p.box('white_stair_backing',x0,x1,y0,y1,-.02,z-.04)
  for j in range(math.ceil((x1-x0)/1.4)):
   a=x0+j*1.4;b=min(x1,a+1.4)
   if b-a>.004:p.box('white_stair_treads',a+.002,b-.002,y0,y1,z-.04,z)
 for x in axes:p.column(x)
 p.box('rear_tuff_wall',x0,x1,REAR-.7,REAR-.12,PLATFORM,TOP+2.15)
 # New complete and terminal clipped bays, based on same axial order.
 allaxes=tuple(sorted((*axes,0. if left else 24.)))
 for a,b in zip(allaxes,allaxes[1:]):
  pa=max(x0,a+.53);pb=min(x1,b-.53)
  if pb-pa<.05:continue
  for k in range(3):
   z0=PLATFORM+.25+k*2.5;z1=min(TOP-.12,z0+2.48)
   p.panel('rear_panel_yellow' if k==1 else 'rear_panel_white',pa,pb,REAR-.12,REAR,z0,z1)
  p.box('wall_plinth',max(x0,pa-.06),min(x1,pb+.06),REAR-.12,REAR+.04,PLATFORM,PLATFORM+.25)
 for x in axes:
  p.box('pilaster_base',x-.62,x+.62,REAR-.12,REAR+.25,PLATFORM,PLATFORM+BASE)
  p.box('flat_pilaster_white',x-.45,x+.45,REAR-.12,REAR+.19,PLATFORM+BASE,TOP-CAP)
  p.box('flat_pilaster_cap',x-.61,x+.61,REAR-.12,REAR+.30,TOP-CAP,TOP)
 for y in (0,REAR+.14):
  for d0,d1,h0,h1,n in [(-.60,.60,0,.20,'architrave'),(-.63,.63,.20,.47,'architrave'),(-.69,.69,.47,.72,'architrave'),(-.60,.60,.72,1.24,'frieze'),(-.72,.72,1.24,1.32,'cornice'),(-.80,.80,1.32,1.44,'cornice'),(-.96,.96,1.44,1.61,'cornice')]:
   p.box('white_'+n,x0,x1,y+d0,y+d1,TOP+h0,TOP+h1)
  # Match exact selected source pilot's global dentil rhythm and clipping.
  i0=math.ceil((x0-XMIN-.12)/.245)
  for i in range(i0,i0+math.ceil((x1-x0)/.245)+1):
   x=XMIN+.12+i*.245
   if x>=x0 and x+.11<=x1:p.box('white_dentils',x,x+.11,y+.57,y+.79,TOP+1.31,TOP+1.45)
 # Segmented vault closes exactly across old portion; no duplicate slab.
 xs=sorted(set((x0,x1,*[x for x in axes if x0<x<x1])))
 for a,b in zip(xs,xs[1:]):
  xa=a+.1 if a in axes else a;xb=b-.1 if b in axes else b
  if xb>xa:add_ceiling(p,xa,xb)
 for x in axes:p.box('wood_tie_beams',x-.1,x+.1,REAR+.2,-.2,TOP+1.05,TOP+1.30)
 p.box('attic_plain',x0,x1,-.56,.56,TOP+1.61,TOP+2.34)
 xa=x0-.06 if left else x0+.06;xb=x1-.06 if left else x1+.06
 p.box('attic_coping',xa,xb,-.72,.72,TOP+2.34,TOP+2.48)
 xa=x0-.10 if left else x0+.10;xb=x1-.10 if left else x1+.10
 for ii in range(2):
  ya,yb=(-13.02,-6.075) if ii==0 else (-6.075,.96)
  za,zb=(TOP+2.44,TOP+4.1) if ii==0 else (TOP+4.1,TOP+2.44)
  p.mesh['roof_tile_underlay'].indexed([(xa,ya,za),(xb,ya,za),(xb,yb,zb),(xa,yb,zb),(xa,ya,za+.17),(xb,ya,za+.17),(xb,yb,zb+.17),(xa,yb,zb+.17)],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def extend(p):
 baseline={n:(len(b.v),len(b.f),mesh_prefix(b,len(b.v),len(b.f))) for n,b in p.mesh.items()}
 # Original ground pad [-13,40] augmented at precise two ends, aligned z=0.
 p.box('packed_earth',-45,-13,-17,35,-.36,0)
 p.box('packed_earth',40,73,-17,35,-.36,0)
 extend_span(p,*EXT_LEFT,tuple(x for x in ADDED_AXES if x<0),True)
 extend_span(p,*EXT_RIGHT,tuple(x for x in ADDED_AXES if x>24),False)
 prefixes={n:mesh_prefix(p.mesh[n],*v[:2])==v[2] for n,v in baseline.items()}
 assert all(prefixes.values())
 assert len(NEW_AXES)==26 and NEW_AXES[-1]-NEW_AXES[0]==100
 p.audit.update({'cp56_continuity':True,'relative_column_axes_m':NEW_AXES,'added_axes_m':ADDED_AXES,'preserved_cp55_mesh_prefixes':prefixes,'baseline_prefix_hashes':{k:v[2] for k,v in baseline.items()},'source_total_column_count':26,'source_axis_interval_m':4.0,'axis_span_m':100.0,'bounded_section_ground_extent_m':[-45,73,-17,35],'mesh_stats':{n:b.stats() for n,b in p.mesh.items()}})
 return p
if __name__=='__main__':
 from cp55_mature import replant
 p=extend(replant(Pacis().build()));print(json.dumps(p.audit,indent=2))
