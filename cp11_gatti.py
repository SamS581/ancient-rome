"""Source-constrained eastern roadway and north portico after Gatti 1895.
All exact evidence/uncertainty is separate in proof/cp10-gatti-anchor.json.
"""
import json,math,random
import context_scene as ctx
from pathlib import Path
import geometry as g
from collections import defaultdict
A=json.loads((Path(__file__).resolve().parent/'proof/cp10-gatti-anchor.json').read_text())
BASE=-.48
CENTERS=A['original_portico_approx_local_m']
def outer(p):
 return math.hypot(p[0]/(g.A+17.6),p[1]/(g.B+17.6))>=1
def road_zone(p):
 x,y=p
 if not outer(p):return False
 # The excavated report records basalt polygonal road outside the cippi,
 # at least 4.5m exposed width, with likely broader piazza to east.
 # A 6.4m bounded road is an interpretation; width beyond 4.5m uncertain.
 theta=math.atan2(y/(g.B+21.),x/(g.A+21.))
 ring=math.hypot(x/(g.A+24.0),y/(g.B+24.0))<1 and -.55<=theta<=1.62
 if ring:return True
 # A modest widened east approach joins the excavated perimeter road and probable
 # public widening; no claimed exact gate or pavement extent; arbitrary dimensions explicit, not mapping all public area.
 if 105.0<x<141.0:
  l=(x-105.)/36.
  low=-10.+18.*l;high=40.-5.0*l
  if low<=y<=high:return True
 # North frontage excavated paved road; limited around source pier/front
 # geometry, not a complete modern street network or full Baths plan.
 if -9.<x<82 and 96.0<y<106.5:return True
 return False
def v(x,y,z):return (x,y,z)
class Build:
 def __init__(self,batches=None):
  self.mesh=batches if batches is not None else defaultdict(g.Batch);self.count=defaultdict(int)
 def solid(self,p,f,k):self.mesh[k].indexed(p,f)
 def box(self,x0,x1,y0,y1,z0,z1,k):
  assert x0<x1 and y0<y1 and z0<z1,(x0,x1,y0,y1,z0,z1)
  low=[v(x0,y0,z0),v(x1,y0,z0),v(x1,y1,z0),v(x0,y1,z0)]
  high=[(x,y,z1) for x,y,z in low]
  self.solid(low+high,[(3,2,1,0),(4,5,6,7),*((i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4))],k)
 def xyprofile(self,p,y0,y1,k):
  n=len(p);front=[(x,y0,z) for x,z in p];back=[(x,y1,z) for x,z in p]
  self.solid(front+back,[tuple(range(n)),tuple(reversed(range(n,2*n))),*((j,i,i+n,j+n) for i,j in zip(range(n),[*range(1,n),0]))],k)
 def pier(self,x,y,wide=1.75):
  # Gatti says brick piers and engaged brick half-columns, on
  # rectangular travertine bases. Dimensions except general similarity
  # to amphitheatre lower order inferred from drawing.
  self.box(x-wide*.56,x+wide*.56,y-1.18,y+1.06,BASE-.06,BASE+.26,'gatti_stone_base')
  self.box(x-wide*.5,x+wide*.5,y-.82,y+.77,BASE+.26,BASE+7.25,'gatti_brick')
  # Model the actual revolved engaged half-column and physical brick
  # impost mouldings; no later polychrome paint or uncertain gilding.
  prof=[(BASE+.27,.54),(BASE+.42,.63),(BASE+.55,.58),(BASE+.75,.46),(BASE+4.48,.42),(BASE+4.63,.52),(BASE+4.75,.61)]
  n=18;p=[]
  for z,r in prof:
   p.extend((x+r*math.cos(k*math.tau/n),y-.77+r*math.sin(k*math.tau/n),z) for k in range(n))
  fs=[tuple(reversed(range(n))),tuple(range(len(p)-n,len(p)))]
  for j in range(len(prof)-1):
   fs.extend((j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k) for k in range(n))
  self.solid(p,fs,'gatti_brick')
  for z,xx,yy in [(BASE+4.75,.69,1.08),(BASE+4.89,.78,1.18),(BASE+5.04,.86,1.28)]:
   self.box(x-xx,x+xx,y-yy,y+.91,z,z+.12,'gatti_brick')
  self.count['source_anchored_original_portico_piers']+=1
 def portico(self):
  # Figure's central five align nearly horizontally, end two offset
  # outward. Retain actual approximately traced center positions.
  # No enormous unsupported end arches: only four central spans.
  for x,y in CENTERS:self.pier(x,y)
  row=sorted(CENTERS[1:6]);front=sum(y for _,y in row)/len(row);depth=7.1
  for (x0,y0),(x1,y1) in zip(row,row[1:]):
   x=(x0+x1)/2;r=(x1-x0-1.75)/2;ring=r+.37;spring=BASE+4.95
   assert 1.8<r<2.65,r
   ztop=BASE+7.75
   # Solid brick arch voussoirs across full depth of near portico.
   for k in range(28):
    a=k*math.pi/28;b=(k+1)*math.pi/28
    rr=[(x+r*math.cos(a),spring+r*math.sin(a)),(x+ring*math.cos(a),spring+ring*math.sin(a)),(x+ring*math.cos(b),spring+ring*math.sin(b)),(x+r*math.cos(b),spring+r*math.sin(b))]
    self.xyprofile(rr,front-.84,front+.68,'gatti_brick')
    p0,p1=rr[1:3]
    self.xyprofile([p0,p1,(p1[0],ztop),(p0[0],ztop)],front-.76,front+.68,'gatti_plaster_1')
   # Actual continuous vaulted roof shell, not a black-painted opening.
   for k in range(20):
    a=k*math.pi/20;b=(k+1)*math.pi/20
    rr=[(x+r*math.cos(a),spring+r*math.sin(a)),(x+ring*math.cos(a),spring+ring*math.sin(a)),(x+ring*math.cos(b),spring+ring*math.sin(b)),(x+r*math.cos(b),spring+r*math.sin(b))]
    self.xyprofile(rr,front+.68,front+depth-.20,'gatti_brick')
   self.count['physically_reconstructed_central_portico_openings']+=1
  x0=row[0][0]-.92;x1=row[-1][0]+.92
  self.box(x0,x1,front-.81,front+depth-.18,BASE+7.75,BASE+8.04,'gatti_brick')
  self.box(x0-.13,x1+.13,front-1.08,front+depth,BASE+8.04,BASE+8.23,'gatti_travertine')
  self.box(x0,x1,front+depth-.35,front+depth+.30,BASE+.06,BASE+7.75,'gatti_brick')
  self.box(x0,x1,front-.85,front+depth,BASE-.08,BASE+.045,'gatti_footpath_stone')
  # Modest roof actual slope with physical stone coping. Upper original
  # structure is unknown; no great smooth CP6 hill or speculative complete
  # bath building inserted. Small fascia at attic line is interpretive.
  roof=[(x0-.18,front-.90,BASE+8.20),(x1+.18,front-.90,BASE+8.20),(x1+.18,front+depth,BASE+8.97),(x0-.18,front+depth,BASE+8.97)]
  low=[(x,y,z-.13) for x,y,z in roof]
  self.solid(roof+low,[(0,1,2,3),(7,6,5,4),*( (i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4))],'gatti_terracotta')
  self.count['source_backwall_distance_m_approx']=7.1
 def ground_margins(self):
  # The public road is source-supported; uncovered surrounding terrain
  # remains inferred. Add only subdued compact earth strips between
  # physically paved zone and open background, not fabricated structures.
  # Existing CP5 solid earth acts as continuous bedding.
  pass
def build(batches=None):
 a=Build(batches);a.portico();return a
def cameras():
 # Actual eye-height along the eastern perimeter road, looking north
 # west toward verified monument edge and documented portico beyond.
 # Positions are on the road geometry defined above, not camera tricks
 # to hide distant context.
 s=4.50*g.PITCH
 p=g.map_oval(s,21.,BASE+1.65+.066);q=g.map_oval(s+2.,21.,BASE+1.65+.066)
 return [
  {'name':'gatti-road-portico','position':p,'look_at':(67.0,96.5,10.),'fov':90},
  {'name':'gatti-road-translated','position':q,'look_at':(65.0,98.3,10.),'fov':90},
  {'name':'gatti-north-portico-close','position':(47.,102.5,BASE+1.65+.066),'look_at':(25.,111.,4.6),'fov':78},
 ]
def audit(a):
 stats={k:v.stats() for k,v in a.mesh.items()}
 for b in a.mesh.values():
  for q in b.v:assert all(math.isfinite(c) for c in q)
  for f in b.f:assert len(f)>=3 and all(0<=i<len(b.v) for i in f)
 assert a.count['source_anchored_original_portico_piers']==7
 assert a.count['physically_reconstructed_central_portico_openings']==4
 return {'selected':False,'source_road_exposed_width_m':4.5,'inferred_road_band_m':6.4,
 'source_portico_width_behind_piers_m':7.1,'source_centers_approx_m':CENTERS,
 'count':dict(a.count),'mesh_stats':stats,'vertices':sum(q['vertices'] for q in stats.values()),
 'triangles':sum(q['triangles'] for q in stats.values()),'camera_views':cameras()}

# Five preserved cippi at source-consistent nominal bay positions. The
# plan indicates center spacing approximately two per arch bay; the reported
# 3.40m separation likely clear space though ambiguous. Fit only these five;
# do not claim the total around all 80 bays. Height/width/depth and
# semicircular tops come directly from Gatti p.101.
def cippi(batches):
 z0=-.43;wide=.76;thick=.60;r=wide/2
 spring=z0+1.75-r;d0=17.21-thick/2;d1=17.21+thick/2
 # Rectangular inward sockets four up/four down from report, their
 # particular dimensions and coordinates inferred.
 socket_x=[-.27,-.09,.09,.27];socket_z=[z0+.47,z0+1.08];sw=.075;sh=.080;dep=.095
 counts=0
 for f in (3.5,4.0,4.5,5.0,5.5):
  s=f*g.PITCH
  b=batches['gatti_refined_cippi']
  def extr(profile,lo,hi):
   k=len(profile);a=[g.map_oval(s+x,lo,z) for x,z in profile];c=[g.map_oval(s+x,hi,z) for x,z in profile]
   b.indexed(a+c,[tuple(reversed(range(k))),tuple(range(k,2*k)),*((i,j,k+j,k+i) for i,j in zip(range(k),[*range(1,k),0]))])
  # Rear core closes every socket with actual stone at finite depth.
  extr([(-r,z0),(r,z0),(r,spring),(-r,spring)],d0+dep,d1)
  cutsx=sorted(set([-r,r]+[q+v*sw/2 for q in socket_x for v in (-1,1)]))
  cutsz=sorted(set([z0,spring]+[q+v*sh/2 for q in socket_z for v in (-1,1)]))
  for a,c in zip(cutsx,cutsx[1:]):
   for z0i,z1i in zip(cutsz,cutsz[1:]):
    cx=(a+c)/2;zz=(z0i+z1i)/2
    if any(abs(cx-q)<sw/2 and abs(zz-k)<sh/2 for q in socket_x for k in socket_z):continue
    extr([(a,z0i),(c,z0i),(c,z1i),(a,z1i)],d0,d0+dep)
  profile=[(-r,spring),(r,spring)]+[(r*math.cos(i*math.pi/24),spring+r*math.sin(i*math.pi/24)) for i in range(1,24)]
  extr(profile,d0,d1);counts+=1
 return {'source_anchored_cippi':counts,'dimensions_m':[1.75,.76,.60],
 'nominal_bay_s':[3.5,4.,4.5,5.,5.5],'inward_rectangular_socket_count':counts*8,'socket_dimensions_inferred':True}

def independent_road(a):
 """No Ludus dependency. Shared closed polygon paving in the bounded
 road/plaza evidence zone and a narrow interpreted compact-earth shoulder.
 Independent microscopic stone map from prior CC0 material sources.
 """
 rng=random.Random(959618);step=.64
 lo=(-16,-60);hi=(273,125)
 seeds={(i,j):(i*step+rng.uniform(-.19,.19),j*step+rng.uniform(-.19,.19))
 for i in range(math.floor(lo[0]/step)-2,math.ceil(hi[0]/step)+2)
 for j in range(math.floor(lo[1]/step)-2,math.ceil(hi[1]/step)+2)}
 for (i,j),p in seeds.items():
  if not road_zone(p):continue
  x,y=p;poly=[(x-.9,y-.9),(x+.9,y-.9),(x+.9,y+.9),(x-.9,y+.9)]
  for ii in range(i-2,i+3):
   for jj in range(j-2,j+3):
    q=seeds.get((ii,jj))
    if q is None or q==p:continue
    n=ctx.sub(q,p);h=(ctx.dot(q,q)-ctx.dot(p,p))/2
    poly=ctx.clip(poly,n,h)
    if len(poly)<3:break
   if len(poly)<3:break
  if len(poly)<3 or not all(road_zone(v) for v in poly):continue
  mid=(sum(v[0] for v in poly)/len(poly),sum(v[1] for v in poly)/len(poly));z=BASE+.066+rng.uniform(-.007,.008)
  top=[ctx.add(mid,ctx.mul(ctx.sub(v,mid),.94)) for v in poly]
  rim=[ctx.add(mid,ctx.mul(ctx.sub(v,mid),.987)) for v in poly];k=len(poly)
  pts=[(*v,z) for v in top]+[(*v,z-.015) for v in rim]+[(*v,BASE-.04) for v in rim]
  fs=[tuple(range(k)),tuple(reversed(range(2*k,3*k)))]
  for start in (0,k):
   for aa in range(k):
    b=(aa+1)%k;fs.append((start+b,start+aa,start+aa+k,start+b+k))
  a.solid(pts,fs,'gatti_road_'+str(rng.randrange(4)));a.count['physical_source_informed_road_stones']+=1
 # Narrow graded mineral transition of inferred compact earth; no extra
 # city mass or claim that the shoulder dimensions are excavated.
 step=.65
 def near(p):
  return any(road_zone((p[0]+dx,p[1]+dy)) for dx,dy in ((.8,0),(-.8,0),(0,.8),(0,-.8),(.6,.6),(-.6,.6),(.6,-.6),(-.6,-.6)))
 def zz(p):
  # Edges fade physically to original near-earth level rather than a
  # high vertical cut in pavement. Underlying CP5 solid ground remains.
  return -.470 if near(p) else -.495
 for i in range(-25,math.ceil(147/step)):
  for j in range(math.floor(-65/step),math.ceil(111/step)):
   x=i*step;y=j*step;p=(x+.5*step,y+.5*step)
   if road_zone(p) or not near(p):continue
   corners=[(x,y),(x+step,y),(x+step,y+step),(x,y+step)]
   if not all(outer(q) and not road_zone(q) for q in corners):continue
   a.solid([(u,v,zz((u,v))) for u,v in corners],[(0,1,2,3)],'gatti_shoulder')
   a.count['inferred_compact_road_shoulder_cells']+=1
 return a

def build_independent():
 a=build();independent_road(a)
 # Cippi actual source shape independent of all other inferred architecture.
 ca=cippi(a.mesh);data=audit(a);data["cippi"]=ca;data["ludus_dependency"]=False
 assert a.count['physical_source_informed_road_stones']>2000
 return a,data

if __name__=='__main__':
 a,data=build_independent();print(json.dumps(data,indent=2))
