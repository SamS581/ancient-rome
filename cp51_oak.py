"""Optional inferred Mediterranean oak-like landscape. Original physical geometry.
Botanical dimensions are contemporary analogue, exact late-Flavian site plants unknown.
All leaves are individually attached to modeled shoots; no billboard foliage.
"""
from dataclasses import dataclass,field
from collections import Counter
from pathlib import Path
import math,random,json,hashlib
import numpy as np
TREES=[(-9.6,1.8,5.9,51051),(-10.9,21.4,6.8,51052)]
@dataclass
class Mesh:
 v:list=field(default_factory=list);f:list=field(default_factory=list);uv:list=field(default_factory=list)
 def add(self,v,f,uv):
  n=len(self.v);self.v.extend(tuple(float(c) for c in p) for p in v);self.f.extend(tuple(n+j for j in p) for p in f);self.uv.extend(tuple(float(c) for c in p) for p in uv)

def vec(a):return np.asarray(a,dtype=float)
def unit(v):return v/max(np.linalg.norm(v),1e-15)
def radial(a):return vec((math.cos(a),math.sin(a),0.))
def at(path,t):
 s=t*(len(path)-1);i=min(len(path)-2,int(s));f=s-i;return path[i]*(1-f)+path[i+1]*f

def tube(m,path,r0,r1,rng,n=8,irreg=.06):
 # Continuous physical taper, circular section with organic mild variation.
 path=np.array(path);N=len(path);vs=[];fs=[];uv=[];dist=0.
 for j,p in enumerate(path):
  d=unit(path[min(N-1,j+1)]-path[max(0,j-1)]);ref=vec((0,0,1)) if abs(d[2])<.94 else vec((1,0,0));u=unit(np.cross(d,ref));v=unit(np.cross(d,u));r=r0+(r1-r0)*j/(N-1)
  if j:dist+=float(np.linalg.norm(p-path[j-1]))
  for a in range(n+1):
   th=2*math.pi*(a%n)/n;rr=r*(1+irreg*math.sin(th*3+.31*j)+.5*irreg*math.cos(th*5+.18*j));vs.append(p+rr*(math.cos(th)*u+math.sin(th)*v));uv.append((a/n*2*math.pi*r,dist))
 for j in range(N-1):
  for a in range(n):k=j*(n+1)+a;fs.append((k,k+1,k+n+2,k+n+1))
 # Physical ends (UV seam duplicated by design, closed caps overlap.
 fs.extend([tuple(range(n-1,-1,-1)),tuple((N-1)*(n+1)+i for i in range(n))]);m.add(vs,fs,uv)

def leaf(m,base,d,side,length,width,rng):
 # Real leaf size, approximate leathery ovate/lanceolate shape; curved
 # raised central vein, seven vertices and six actual triangles, not alpha card.
 d=unit(d);u=unit(side-d*np.dot(side,d));w=unit(np.cross(d,u));roll=rng.uniform(-.80,.80);u=unit(math.cos(roll)*u+math.sin(roll)*w);w=unit(np.cross(d,u));curl=rng.uniform(.001,.004)
 v=[base,base+.28*length*d+.40*width*u+curl*.15*w,base+.64*length*d+.49*width*u-curl*.4*w,base+length*d-curl*w,base+.64*length*d-.49*width*u-curl*.4*w,base+.28*length*d-.40*width*u+curl*.15*w,base+.5*length*d+curl*.40*w]
 uv=[(.5,0),(.9,.28),(1,.64),(.5,1),(0,.64),(.1,.28),(.5,.5)];f=[(i,(i+1)%6,6) for i in range(6)];m.add(v,f,uv)

def build(h,seed):
 rng=random.Random(seed);s=h/6.5;wood=Mesh();leaves=Mesh();count=Counter();lengths=[];widths=[];leaf_area=0.;max_attachment=0.;crown_paths=[]
 # Trunk/root geometry. Base extends into ground, never levitating.
 trunk=np.array([(0.,0.,-.18),(.005,0,.02),(.04,-.015,.42),(.05,.02,1.1),(.03,.10,1.8),(-.07,.13,2.6),(-.06,.06,3.4),(.10,.03,4.25),(.14,-.08,5.25)])*s
 tube(wood,trunk,.265*s,.020*s,rng,14,.10);count['trunk']=1
 for j in range(7):
  a=(j+rng.uniform(-.2,.2))*2*math.pi/7;D=radial(a);q=trunk[1];end=D*rng.uniform(.54,.85)*s;end[2]=-.12*s;mid=q+.40*(end-q);mid[2]=.06*s;tube(wood,[q,mid,end],.12*s,.025*s,rng,8,.10);count['root']=count['root']+1
 # Crown structure is not a simple sphere: broad ascending arms, staggered
 # unequal forks with secondaries, terminals, and physical shoots.
 for j in range(12):
  t=.42+.46*j/11;a=j*2.399963+rng.uniform(-.34,.34);D=radial(a);origin=at(trunk,t);out=rng.uniform(1.48,2.22)*s*(1-.29*j/11);rise=rng.uniform(.80,1.48)*s;end=origin+D*out+vec((0,0,rise));mid=origin+D*out*.53+vec((0,0,rise*.60));P=np.array([origin,mid,end]);rr=.11*s*(1-.35*j/11);tube(wood,P,rr,.014*s,rng,9);count['primary']+=1
  for k in range(5):
   t2=.30+.68*k/4;a2=a+(-1 if k%2 else 1)*rng.uniform(.55,1.28);D2=radial(a2);o=at(P,t2);L=rng.uniform(.56,1.02)*s;rr2=.045*s*(1-.38*k/4);e=o+D2*L+vec((0,0,rng.uniform(.22,.54)*s));Q=np.array([o,o+(e-o)*.46+vec((0,0,.10*s)),e]);tube(wood,Q,rr2,.007*s,rng,7);count['secondary']+=1
   for l in range(5):
    t3=.35+.64*l/4;oa=at(Q,t3);az=a2+(-1 if l%2 else 1)*rng.uniform(.38,1.42);D3=radial(az);Le=rng.uniform(.23,.53)*s;ea=oa+D3*Le+vec((0,0,rng.uniform(.05,.25)*s));R=np.array([oa,ea]);tube(wood,R,.014*s,.0025*s,rng,5);count['terminal']+=1
    for sh in range(10):
     # Each leaf origin exactly on a real attached lateral shoot.
     d0=at(R,.10+.87*sh/9);sa=az+(-1 if sh%2 else 1)*rng.uniform(.62,2.0);D4=radial(sa);V=unit(D4+vec((0,0,rng.uniform(-.15,.63))));ll=rng.uniform(.16,.32)*s;d1=d0+V*ll;tube(wood,[d0,d1],.0026*s,.0007*s,rng,4,0);count['shoot']+=1
     for n in range(12):
      t4=.08+.90*n/11;base=d0+(d1-d0)*t4;angle=sa+(-1 if n%2 else 1)*rng.uniform(.7,1.4);side=radial(angle+math.pi/2);D5=unit(radial(angle)+.34*V+vec((0,0,rng.uniform(-.28,.36))));L5=rng.uniform(.032,.069);W5=rng.uniform(.012,.026);leaf(leaves,base,D5,side,L5,W5,rng);lengths.append(L5);widths.append(W5);leaf_area+=.67*L5*W5;count['leaf']+=1
     # Independently re-read each generated leaf base and project onto
     # actual modeled shoot line rather than accepting construction by name.
     bases=np.asarray(leaves.v[-84::7]);delta=bases-d0;direction=d1-d0;ts=delta@direction/np.dot(direction,direction);res=delta-ts[:,None]*direction;assert ts.min()>=0 and ts.max()<=1;max_attachment=max(max_attachment,float(np.max(np.linalg.norm(res,axis=1))))
 a=np.asarray(wood.v);b=np.asarray(leaves.v);allv=np.vstack((a,b));bounds=[allv.min(0).tolist(),allv.max(0).tolist()];assert len(leaves.v)==7*count['leaf'] and len(leaves.f)==6*count['leaf'] and max_attachment<1e-10;assert .03<=min(lengths)<=max(lengths)<=.07;assert len(wood.v)==len(wood.uv) and len(leaves.v)==len(leaves.uv)
 # Actual leaf base coincides with sampled shoot centre (construction invariant).
 root_extent=float(np.max(np.linalg.norm(a[a[:,2]<.12,:2],axis=1)));bbox=[b.min(0).tolist(),b.max(0).tolist()];audit={'counts':dict(count),'geometry_bounds_m':bounds,'leaf_bounds_m':bbox,'root_extent_m':root_extent,'leaf_length_range_m':[min(lengths),max(lengths)],'leaf_width_range_m':[min(widths),max(widths)],'approx_unoccluded_leaf_area_m2':leaf_area,'wood_vertices':len(wood.v),'leaf_vertices':len(leaves.v),'wood_faces':len(wood.f),'leaf_triangles':len(leaves.f),'all_individual_leaves_attached_to_physical_shoot':True,'max_parametric_attachment_residual_m':max_attachment,'exact_historical_tree_position_claim':False}
 return wood,leaves,audit

def preflight():
 import cp42_context as ctx
 result=[]
 for x,y,h,seed in TREES:
  w,l,a=build(h,seed);lo,hi=np.asarray(a['geometry_bounds_m']);a.update(staging_xy_m=[x,y],nominal_height_m=h,seed=seed,world_bounds_xy=[[float(lo[0]+x),float(lo[1]+y)],[float(hi[0]+x),float(hi[1]+y)]]);a['trunk_to_modeled_road_center_m']=abs(x-ctx.center(y));a['min_horizontal_canopy_to_modeled_road_center_m']=min(abs(x+lo[0]-ctx.center(y)),abs(x+hi[0]-ctx.center(y)));assert a['trunk_to_modeled_road_center_m']-a['root_extent_m']>2.7;assert hi[2]<h+1.25;assert x+hi[0]<-6.28 if y<5 else True;result.append(a)
 p=Path('proof/cp51-candidate');p.mkdir(parents=True,exist_ok=True);(p/'preflight.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if __name__=='__main__':preflight()
