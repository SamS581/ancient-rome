"""Bounded late-Flavian Claudianum substructure context from verified
retrospective plans and archaeological scale evidence. Upper temple excluded.
All exact local grade, opening profiles and roof finishes inferred.
"""
import json,math,random
from pathlib import Path
from collections import defaultdict
import geometry as g
A=json.loads((Path(__file__).resolve().parent/'proof/cp30-candidate/anchor.json').read_text())
C=A['approx_ne_corner_m'];U=A['toward_west_unit'];V=A['toward_south_unit']
W,D=A['literature_width_depth_m'];TOE=11.57;TOP=26.57
M=.592;SPAN=6*M;ORDER=12*M;PITCH=5.03
def point(s,t,z):return (C[0]+s*U[0]+t*V[0],C[1]+s*U[1]+t*V[1],z)
def local(xy):return ((xy[0]-C[0])*U[0]+(xy[1]-C[1])*U[1],(xy[0]-C[0])*V[0]+(xy[1]-C[1])*V[1])
def smooth(x):x=max(0,min(1,x));return x*x*(3-2*x)
def grade(s,t):
 dist=math.hypot(max(-s,0,s-W),max(-t,0,t-D));x,y,_=point(s,t,0)
 # Existing walking area is unchanged. The historical valley-to-hill
 # height is broadly constrained, not surveyed exact Flavian terrain.
 oval=math.hypot(x/(g.A+19),y/(g.B+19));clear=smooth((oval-1.04)/.25)
 up=smooth(1-dist/78)*clear
 relief=.27*math.sin(s*.082+t*.035)*math.sin(t*.11+s*.023)*smooth(dist/12)*smooth(1-dist/80)*clear
 return -.55+(TOE+.55-.03)*up+relief
class Build:
 def __init__(self):self.mesh=defaultdict(g.Batch);self.count=defaultdict(int);self.rng=random.Random(309618);self.probes=[]
 def solid(self,v,f,mat):self.mesh[mat].indexed(v,f)
 def box(self,s0,s1,t0,t1,z0,z1,mat):
  assert s0<s1 and t0<t1 and z0<z1
  pts=[point(s,t,z) for z in (z0,z1) for s,t in [(s0,t0),(s1,t0),(s1,t1),(s0,t1)]]
  self.solid(pts,[(3,2,1,0),(4,5,6,7),*((i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4))],mat)
 def prism(self,profile,a,b,axes,mat):
  # Profile coordinates u,z; extrusion depth on orthogonal horizontal axis.
  assert a<b
  mapf=(lambda u,t,z:point(u,t,z)) if axes=='north' else (lambda u,s,z:point(s,u,z))
  p=[mapf(u,a,z) for u,z in profile]+[mapf(u,b,z) for u,z in profile];n=len(profile)
  self.solid(p,[tuple(range(n-1,-1,-1)),tuple(range(n,2*n)),*((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))],mat)
 def arch_front(self,u0,u1,a,b,zbase,height,clear,spring,axes,mat):
  # Real closed solids fill the surrounding arch aperture profile, not
  # painted black. Pitch and upper opening inference explicit.
  c=(u0+u1)/2;r=clear/2;ring=r+.42
  self.prism([(u0,zbase),(c-r,zbase),(c-r,spring),(u0,spring)],a,b,axes,mat)
  self.prism([(c+r,zbase),(u1,zbase),(u1,spring),(c+r,spring)],a,b,axes,mat)
  top=zbase+height
  assert top>spring+ring
  for j in range(24):
   al=j*math.pi/24;be=(j+1)*math.pi/24
   p0=(c+r*math.cos(al),spring+r*math.sin(al));p1=(c+r*math.cos(be),spring+r*math.sin(be))
   q0=(c+ring*math.cos(al),spring+ring*math.sin(al));q1=(c+ring*math.cos(be),spring+ring*math.sin(be))
   self.prism([p0,q0,q1,p1],a,b,axes,mat)
   self.prism([q0,q1,(q1[0],top),(q0[0],top)],a,b,axes,mat)
  self.prism([(u0,spring),(c-ring,spring),(c-ring,top),(u0,top)],a,b,axes,mat)
  self.prism([(c+ring,spring),(u1,spring),(u1,top),(c+ring,top)],a,b,axes,mat)
 def terrain(self):
  # Bounded graded toe terrain; smooth fade into exact original flat
  # valley floor. Subsurface skirt and inferred hill, no ancient survey.
  x0,x1,y0,y1=-84.,W+84,-84.,D+84;step=4.
  nx=round((x1-x0)/step)+1;ny=round((y1-y0)/step)+1
  pts=[point(x0+i*(x1-x0)/(nx-1),y0+j*(y1-y0)/(ny-1),grade(x0+i*(x1-x0)/(nx-1),y0+j*(y1-y0)/(ny-1))) for j in range(ny) for i in range(nx)]
  n=len(pts);fs=[]
  for j in range(ny-1):
   for i in range(nx-1):
    a=j*nx+i;fs.append((a,a+1,a+nx+1,a+nx))
  edge=list(range(nx))+[j*nx+nx-1 for j in range(1,ny)]+list(range(n-nx,n-1))[::-1]+[j*nx for j in range(ny-2,0,-1)]
  q=[(pts[i][0],pts[i][1],-1.6) for i in edge];m=len(edge)
  for i,j in enumerate(edge):
   k=(i+1)%m;fs.append((j,edge[k],n+k,n+i))
  fs.append(tuple(reversed(range(n,n+m))))
  self.solid(pts+q,fs,'claudianum_terrain');self.count['terrain_grid_vertices']=n
 def northern(self):
  # Backing lies behind true chamber recesses. 18 approximate source
  # room centres on archaeologically documented north side; entrance
  # shapes and roof treatment inferred (not an access path).
  self.box(0,W,2.6,5.0,TOE-.3,TOP-.28,'claudianum_north_brick')
  self.box(0,W,-.12,2.63,TOP-.70,TOP-.28,'claudianum_stone')
  self.box(0,W,0,2.6,TOE-.3,TOE+.3,'claudianum_stone')
  centers=A['north_room_approx_width_axis_centres_m'];bounds=[centers[0]-3.6]+[(a+b)/2 for a,b in zip(centers,centers[1:])]+[centers[-1]+3.6]
  for j,(lo,hi) in enumerate(zip(bounds,bounds[1:])):
   c=(lo+hi)/2;h=6.1+(j%3)*.21
   # Source chamber walls as actual thick brick solids, not a row of
   # grand columns. Room opening is modest inferred arched recess.
   self.arch_front(lo,hi,-2.55,-1.82,TOE+.06,h,2.85,TOE+3.45,'north','claudianum_north_brick')
   self.box(lo,lo+.53,-1.82,2.60,TOE-.04,TOE+h,'claudianum_north_brick')
   self.box(hi-.53,hi,-1.82,2.60,TOE-.04,TOE+h,'claudianum_north_brick')
   self.box(lo,hi,-2.55,2.6,TOE+h,TOE+h+.36,'claudianum_north_brick')
   self.box(lo-.04,hi+.04,-2.65,2.65,TOE+h+.36,TOE+h+.49,'claudianum_stone')
   self.box(lo,hi,-2.55,2.60,TOE-.2,TOE+.06,'claudianum_stone')
   self.probes.append({'kind':'north_room_recess_back','start':point(c,-3.3,TOE+2.2),'end':point(c,3.3,TOE+2.2),'object':'claudianum_north_brick','expected_local_t':2.6,'tol_m':.08})
   self.count['source_relative_north_chamber_centres']+=1
  # Blank intervals are explicitly unresolved retaining wall, no
  # additional conjectural room repetition beyond source picks.
  for lo,hi in ((0,bounds[0]),(bounds[-1],W)):
   self.box(lo,hi,0,2.6,TOE-.25,TOP-.70,'claudianum_north_brick')
  self.box(bounds[0],bounds[-1],0,2.6,TOE+7.0,TOP-.70,'claudianum_north_brick')
  self.box(0,W,-.16,2.72,TOP-.28,TOP+.20,'claudianum_stone')
 def eastern(self):
  # Five source-relative alternating east-facing niches. No flowing
  # fountain assumed for 95–96 CE. Exact wall face/recess shape inferred.
  start=0.
  for j,r in enumerate(A['east_near_niche_picks']):
   t=r['center_depth_m'];width=6.0 if r['form']=='round' else 5.2;lo=t-width/2;hi=t+width/2
   self.box(0,2.80,start,lo,TOE-.30,TOP-.26,'claudianum_east_brick')
   self.box(0,2.80,lo,hi,TOE-.30,TOE+.78,'claudianum_east_brick')
   self.box(0,2.80,lo,hi,TOE+6.7,TOP-.26,'claudianum_east_brick')
   if r['form']=='rect':
    self.box(2.26,2.80,lo,hi,TOE+.78,TOE+6.70,'claudianum_east_brick')
   else:
    # True curved plan recess; fill from curved boundary to back
    # of wall in finite closed segments, never paper billboard.
    n=22
    for i in range(n):
     a=lo+(hi-lo)*i/n;b=lo+(hi-lo)*(i+1)/n
     f=lambda k:2.26*math.sqrt(max(0,1-((k-t)/(width/2))**2))
     poly=[(f(a),a),(2.80,a),(2.80,b),(f(b),b)]
     self.solid([point(s,t_,z) for z in (TOE+.78,TOE+6.7) for s,t_ in poly],[(3,2,1,0),(4,5,6,7),*((i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4))],'claudianum_east_brick')
   self.probes.append({'kind':'east_niche_recess_back','start':point(-1.,t,TOE+3),'end':point(3.2,t,TOE+3),'object':'claudianum_east_brick','expected_local_s':2.26,'tol_m':.10})
   self.count['source_relative_east_'+r['form']+'_niches']+=1;start=hi
  self.box(0,2.80,start,D,TOE-.3,TOP-.26,'claudianum_east_brick')
  self.box(-.16,2.90,0,D,TOP-.26,TOP+.20,'claudianum_stone')
 def western(self):
  # West double travertine arcade is physically evidenced, dimensions
  # lower order and span measured by Ippolito's study; exact location
  # on simplified west edge and upper height/complete lower repeat
  # inferred near later basilica, not precise preserved facade copy.
  begin=116.;end=begin+8*PITCH
  self.box(W-4,W-2.9,0,D,TOE-.3,TOP-.27,'claudianum_west_stone')
  for lo,hi in ((0,begin),(end,D)):self.box(W-2.9,W,lo,hi,TOE-.3,TOP-.27,'claudianum_west_stone')
  for j in range(8):
   lo=begin+j*PITCH;hi=lo+PITCH;c=(lo+hi)/2
   for lev,(z,h) in enumerate(((TOE,ORDER),(TOE+ORDER,6.76))):
    spring=z+3.40 if lev==0 else z+3.16
    self.arch_front(lo,hi,W-.88,W,z,h,SPAN,spring,'west','claudianum_west_stone')
    self.box(W-2.9,W-.88,lo,lo+.43,z-.02,z+h,'claudianum_west_stone')
    self.box(W-2.9,W-.88,hi-.43,hi,z-.02,z+h,'claudianum_west_stone')
    # Actual engaged pilaster and capital, measured module, simplified
    # stepped profile rather than unsupported precise ornament.
    self.box(W-.24,W+.22,lo-M/2,lo+M/2,z+.20,z+h-M,'claudianum_west_stone')
    self.box(W-.34,W+.36,lo-M*.68,lo+M*.68,z+h-M,z+h-.18,'claudianum_stone')
    self.box(W-3,W+.12,lo,hi,z+h-.16,z+h+.05,'claudianum_stone')
    self.probes.append({'kind':'west_double_arcade_recess','start':point(W+1.0,c,z+2.),'end':point(W-3.4,c,z+2.),'object':'claudianum_west_stone','expected_local_s':W-2.9,'tol_m':.10})
    self.count['west_arcade_lower_or_upper_openings']+=1
  self.box(W-2.9,W,begin,end,TOE+ORDER+6.76,TOP-.27,'claudianum_west_stone')
  self.box(W-2.95,W+.18,0,D,TOP-.27,TOP+.20,'claudianum_stone')
 def top(self):
  self.box(2.8,W-4.,5.,D-.8,TOE-.36,TOP-.28,'claudianum_core')
  self.box(0,W,0,D,TOP-.28,TOP,'claudianum_top')
  self.box(0,W,D-.8,D,TOE-.3,TOP-.28,'claudianum_core')
  # Low parapet/coping, top not a public navigation claim.
  for s0,s1,t0,t1 in ((0,W,0,.42),(0,W,D-.42,D),(0,.42,.42,D-.42),(W-.42,W,.42,D-.42)):
   self.box(s0,s1,t0,t1,TOP,TOP+.70,'claudianum_stone')
  # Historical FUR long bands interpreted as hedges. Only indicative
  # low irregular clusters away from edge, no exact species/garden map.
  for j in range(8):
   s=14.+j*21
   for i in range(18):
    t=10.+i*1.28
    for off in (-.42,.42):
     rr=.67+self.rng.uniform(-.13,.16);z=TOP+.64+self.rng.uniform(-.08,.11);x=s+off+self.rng.uniform(-.16,.16);y=t+self.rng.uniform(-.23,.23)
     vs=[point(x,y,z+rr*.82),point(x,y,z-rr*.82)]+[point(x+rr*math.cos(a*math.tau/8),y+rr*math.sin(a*math.tau/8),z+self.rng.uniform(-.1,.1)) for a in range(8)]
     fs=[(0,2+k,2+(k+1)%8) for k in range(8)]+[(1,2+(k+1)%8,2+k) for k in range(8)]
     self.solid(vs,fs,'claudianum_hedge_'+str(self.rng.randrange(3)));self.count['inferred_hedge_cluster_solids']+=1
  for s in (20.,65.,110.,155.,190.):
   for t in (45.,90.,135.):
    self.probes.append({'kind':'platform_top_support','start':point(s,t,TOP+2.),'end':point(s,t,TOP-.4),'object':'claudianum_top','expected_z':TOP,'tol_m':.025})
def cameras():
 # Supported unchanged southern Colosseum terrace, looking toward
 # source-relative Caelian context. No gameplay path onto platform.
 p=g.walk_point(52*g.PITCH,14.5);q=g.walk_point(52*g.PITCH+2.,14.5)
 ang=math.radians(-22.);target=(p[0]+55*math.cos(ang),p[1]+55*math.sin(ang),8.5)
 return [{'name':'caelian-context-eye','position':p,'look_at':target,'fov':94},
         {'name':'caelian-context-translated','position':q,'look_at':target,'fov':94}]
def build():
 b=Build();b.terrain();b.northern();b.eastern();b.western();b.top()
 stats={k:m.stats() for k,m in b.mesh.items()}
 assert b.count['source_relative_north_chamber_centres']==18
 assert b.count['source_relative_east_round_niches']==3 and b.count['source_relative_east_rect_niches']==2
 assert b.count['west_arcade_lower_or_upper_openings']==16
 assert len(b.probes)==54
 assert all(math.isfinite(x) for m in b.mesh.values() for p in m.v for x in p)
 for m in b.mesh.values():
  assert all(len(f)>=3 and all(0<=i<len(m.v) for i in f) for f in m.f)
 # Minimum actual model extent exclusion: check all new architecture
 # (not grade terrain) outside enlarged Colosseum terrace bounds.
 minr=min(math.hypot(x/(g.A+g.PAVING_WIDTH+2),y/(g.B+g.PAVING_WIDTH+2)) for k,m in b.mesh.items() if k!='claudianum_terrain' for x,y,z in m.v)
 assert minr>1.10,minr
 return b.mesh,{'model_scope':'ca.95–96 CE Claudianum substructure context only, no upper temple, exact elevations/room shape/hedges inferred',
 'platform_nominal_dimensions_m':[W,D],'model_top_m':TOP,'model_toe_m':TOE,
 'source_west_measured_module_m':M,'source_west_measured_clear_span_m':SPAN,'source_west_measured_lower_order_m':ORDER,
 'west_exact_location_inferred':True,'north_opening_shapes_inferred':True,'east_niche_width_and_elevation_inferred':True,'active_fountain_not_modeled':True,
 'minimum_architecture_ellipse_norm_expanded':minr,'counts':dict(b.count),'predeclared_probes':b.probes,'mesh_stats':stats,'camera_views':cameras()}
if __name__=='__main__':print(json.dumps(build()[1],indent=2))

def material(name,stone_bundle,road_bundle):
 import bpy
 import cp11_gatti_materials as gm
 if name in ('claudianum_north_brick','claudianum_east_brick'):
  m=gm.make('gatti_brick',stone_bundle,road_bundle,(U,V));m.name=name;return m
 if name in ('claudianum_stone','claudianum_west_stone','claudianum_core'):
  m=gm.make('gatti_travertine',stone_bundle,road_bundle,(U,V));m.name=name;return m
 m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;n.clear()
 p=n.new('ShaderNodeBsdfPrincipled');o=n.new('ShaderNodeOutputMaterial');l.new(p.outputs['BSDF'],o.inputs['Surface']);co=n.new('ShaderNodeTexCoord')
 coarse=n.new('ShaderNodeTexNoise');coarse.inputs['Scale'].default_value=.55 if name=='claudianum_terrain' else 8.;coarse.inputs['Detail'].default_value=3.;l.new(co.outputs['Object'],coarse.inputs['Vector'])
 r=n.new('ShaderNodeValToRGB')
 if name.startswith('claudianum_hedge'):
  i=int(name[-1]);lo=(.043+.008*i,.073+.009*i,.027+.003*i);hi=(.15+.014*i,.22+.012*i,.055+.005*i)
 elif name=='claudianum_top':lo=(.24,.18,.105);hi=(.44,.36,.225)
 else:lo=(.165,.13,.073);hi=(.29,.26,.12)
 r.color_ramp.elements[0].color=(*lo,1);r.color_ramp.elements[1].color=(*hi,1);l.new(coarse.outputs['Fac'],r.inputs['Fac']);l.new(r.outputs['Color'],p.inputs['Base Color'])
 p.inputs['Roughness'].default_value=.83
 grain=n.new('ShaderNodeTexNoise');grain.inputs['Scale'].default_value=58.;grain.inputs['Detail'].default_value=2.2;l.new(co.outputs['Object'],grain.inputs['Vector'])
 bump=n.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.012 if name=='claudianum_terrain' else .004;bump.inputs['Strength'].default_value=.35;l.new(grain.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs['Normal'],p.inputs['Normal'])
 return m
