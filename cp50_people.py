"""CC0 MakeHuman physical mesh; independently authored pose and tunic.
Anonymous static visitors; no claim of ancient individual or demographic reconstruction.
"""
from pathlib import Path
from collections import defaultdict
import hashlib,json,gzip,math
import numpy as np
from geometry import Batch
ROOT=Path(__file__).resolve().parent/'assets/cp50-human'
PEOPLE=[(-3.72,-7.4,1.69,.37),(-4.20,8.9,1.63,2.25),(-6.8,20.8,1.75,-.65)]

def read(f):
 pp=ROOT/(f+'.gz');b=gzip.decompress(pp.read_bytes()) if pp.exists() else (ROOT/f).read_bytes();m=json.loads((ROOT/'manifest.json').read_text());assert hashlib.sha256(b).hexdigest()==m['source_sha256'][f],f;return b

def source():
 v=[];faces=defaultdict(list);g=None
 for l in read('base.obj').decode().splitlines():
  if l.startswith('v '):v.append([float(i) for i in l.split()[1:]])
  elif l.startswith('g '):g=l.split()[1]
  elif l.startswith('f '):faces[g].append(tuple(int(i.split('/')[0])-1 for i in l.split()[1:]))
 v=np.array(v);sk=json.loads(read('default.mhskel'));w=json.loads(read('default_weights.mhw'));assert sk['license']==w['license']=='CC0';return v,faces,sk,w['weights']

def axisrot(axis,deg):
 t=math.radians(deg);c,s=math.cos(t),math.sin(t);x,y,z=axis;K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]]);return np.eye(3)*c+(1-c)*np.outer(axis,axis)+s*K

def pose(v,sk,weights,i):
 joints={k:v[idx].mean(0) for k,idx in sk['joints'].items()};bones=sk['bones'];T={}
 def motion(k):
  side=1 if k.endswith('.L') else -1
  if k.startswith('upperarm01.'):return axisrot((0,0,1),-side*(31+((-1)**i)*2))
  if k.startswith('lowerarm01.'):return axisrot((1,0,0),(-1)**(i+(side<0))*7)
  if k.startswith('upperleg01.'):return axisrot((0,0,1),-side*7)
  if k=='head':return axisrot((0,1,0),(-1)**i*6)
  return np.eye(3)
 def go(k):
  if k in T:return T[k]
  b=bones[k];h=joints[b['head']];r=motion(k);d=h-r@h
  if b['parent'] in bones:
   p,t=go(b['parent']);r,d=p@r,p@d+t
  T[k]=(r,d);return T[k]
 for k in bones:go(k)
 result=np.zeros_like(v);den=np.zeros(len(v))
 for k,items in weights.items():
  if k not in T:continue
  a=np.asarray(items);idx=a[:,0].astype(int);wf=a[:,1];r,d=T[k];result[idx]+=((v[idx]@r.T+d)*wf[:,None]);den[idx]+=wf
 good=den>1e-6;result[good]/=den[good,None];result[~good]=v[~good];return result,joints,T

def submesh(v,faces,choose):
 selected=[f for f in faces if choose(np.asarray(f),v[list(f)])];ids=sorted(set(i for f in selected for i in f));mp={i:j for j,i in enumerate(ids)};b=Batch();b.indexed(v[ids].tolist(),[tuple(mp[i] for i in f) for f in selected]);return b

def ringmesh(rings,b,closed=False):
 N=len(rings[0]);assert all(len(r)==N for r in rings);v=[tuple(p) for r in rings for p in r];f=[]
 for k in range(len(rings)-1):
  for j in range(N):a=k*N+j;c=k*N+(j+1)%N;f.append((a,c,c+N,a+N))
 if closed:f.extend([tuple(range(N-1,-1,-1)),tuple(range((len(rings)-1)*N,len(rings)*N))])
 b.indexed(v,f)
# original independently authored panels, physical folds and hem; source shape
# references two-panel wool/linen construction, not exact historical draping.
LEVELS=[(.32,.265,.145),(.34,.272,.151),(.41,.263,.149),(.50,.246,.175),(.56,.228,.185),(.59,.190,.154),(.615,.194,.157),(.65,.206,.173),(.73,.228,.173),(.80,.228,.160),(.84,.220,.145),(.87,.175,.098),(.89,.088,.073)]
def tunic(height,variant):
 N=96;rings=[];sx=height/1.69
 for row,(z,wx,wy) in enumerate(LEVELS):
  r=[]
  for j in range(N):
   t=2*math.pi*j/N; amp=.008+(.014 if z<.57 else .002);phase=variant*.8;fac=amp*(math.sin(9*t+phase+z*3)+.3*math.sin(17*t-phase));x=(wx*math.cos(t)+fac*math.cos(t))*sx;y=(.036+wy*math.sin(t)+fac*math.sin(t))*sx;zz=z*height+(.008*math.sin(5*t+phase) if row<2 else .003*math.sin(4*t+phase))*sx;r.append((x,y,zz))
  rings.append(r)
 b=Batch();ringmesh(rings,b)
 for r,sign in ((rings[0],1),(rings[-1],-1)):
  rr=[(x*.986,.036*sx+(y-.036*sx)*.986,z+sign*.004*sx) for x,y,z in r];ringmesh([r,rr],b)
 belt=Batch();ringmesh([[(.199*sx*math.cos(t),.036*sx+.164*sx*math.sin(t),z*height) for t in np.arange(N)*2*math.pi/N] for z in (.584,.600,.604)],belt);return b,belt

def sleeve(center,axis,height,variant):
 u=axis/np.linalg.norm(axis);v=np.cross(u,[0,1.,0]);v/=np.linalg.norm(v);w=np.cross(u,v);rings=[];N=48
 for t,rr in ((-.025,.096),(.015,.100),(.060,.090),(.105,.078),(.125,.073)):
  rings.append([tuple(center+t*u+(rr+.004*math.sin(5*a+variant))*(height/1.69)*(math.cos(a)*v+math.sin(a)*w)) for a in np.arange(N)*2*math.pi/N])
 b=Batch();ringmesh(rings,b);return b

def shoe(v,side):
 cand=v[(v[:,2]<.12)&(v[:,0]*side>.03)];x0,x1=np.quantile(cand[:,0],[.01,.99]);y0,y1=np.quantile(cand[:,1],[.01,.99]);cx,cy=(x0+x1)/2,(y0+y1)/2;wx=(x1-x0)/2+.007;wy=(y1-y0)/2+.012;b=Batch();N=36;p=[(cx+wx*math.cos(t),cy+wy*math.sin(t)) for t in np.arange(N)*2*math.pi/N];ringmesh([[(x,y,z) for x,y in p] for z in (0,.012)],b,True)
 for t in (.34,.71):
  yy=y0+t*(y1-y0);rings=[[(cx+wx*math.cos(a),y,.018+.055*math.sin(a)) for a in np.linspace(0,math.pi,18)] for y in (yy-.011,yy+.011)];b.indexed(rings[0]+rings[1],[(j,j+1,j+19,j+18) for j in range(17)])
 return b

def model(i,height):
 v,f,sk,w=source();vp,j,T=pose(v,sk,w,i);body_idx=sorted(set(k for face in f['body'] for k in face));body=vp[body_idx];bottom=body[:,1].min();span=body[:,1].max()-bottom;k=(height-.012)/span
 def cv(x):return np.column_stack((x[:,0]*k,x[:,2]*k,(x[:,1]-bottom)*k+.012))
 v=cv(vp);arm=np.zeros(len(v))
 for bone,items in w.items():
  if bone.startswith(('lowerarm','upperarm02','wrist','finger','hand')):
   a=np.asarray(items);arm[a[:,0].astype(int)]+=a[:,1]
 # only exposed skin, covered torso/private polygons are omitted.
 cut=lambda idx,a:bool(np.all((a[:,2]>height*.878)|(a[:,2]<height*.313)|((arm[idx]>.48)&(a[:,2]>height*.45)&(a[:,2]<height*.79))))
 skin=submesh(v,f['body'],cut);eyes=Batch()
 for g in ('helper-l-eye','helper-r-eye'):
  b=submesh(v,f[g],lambda i,a:True);eyes.indexed(b.v,b.f)
 cloth,belt=tunic(height,i)
 for side in ('L','R'):
  bone='upperarm01.'+side;r,d=T[bone];h=j[sk['bones'][bone]['head']];t=j[sk['bones'][bone]['tail']];hp,tp=cv(np.array([r@h+d,r@t+d]));sl=sleeve(hp,tp-hp,height,i);cloth.indexed(sl.v,sl.f)
 hair=submesh(v,f['body'],lambda idx,a:bool(np.all(a[:,2]>height*.948+(a[:,1]>.06)*height*.018)));hv=np.asarray(hair.v);center=np.array([0.,.035,height*.96]);hair.v=(center+(hv-center)*1.034).tolist();leather=Batch();bodyv=v[body_idx]
 for side in (-1,1):
  b=shoe(bodyv,side);leather.indexed(b.v,b.f)
 return {'skin':skin,'eye':eyes,'cloth':cloth,'belt':belt,'hair':hair,'leather':leather},bodyv

def coverage(meshes,body,height):
 # Independent point-in-section test, central modeled anatomy. Approximate
 # section due to drape undulation; not a cloth simulation or entire-body gate.
 rs=np.asarray(meshes['cloth'].v)[:len(LEVELS)*96].reshape(len(LEVELS),96,3);zz=rs[:,:,2].mean(1);pts=body[(body[:,2]>.52*height)&(body[:,2]<.82*height)&(abs(body[:,0])<.16)&(body[:,1]<.18)];miss=[]
 for x,y,z in pts:
  j=np.searchsorted(zz,z)-1;f=(z-zz[j])/(zz[j+1]-zz[j]);poly=rs[j,:,:2]*(1-f)+rs[j+1,:,:2]*f;q=np.roll(poly,-1,axis=0);hit=np.count_nonzero(((poly[:,1]>y)!=(q[:,1]>y))&(x<(q[:,0]-poly[:,0])*(y-poly[:,1])/(q[:,1]-poly[:,1]+1e-20)+poly[:,0]))%2
  if not hit:miss.append([x,y,z])
 return {'central_anatomical_probes':len(pts),'not_enclosed':len(miss),'misses':miss}
if __name__=='__main__':
 result=[]
 for i,(_,_,h,_) in enumerate(PEOPLE):
  m,v=model(i,h);r=coverage(m,v,h);result.append(dict(i=i,coverage=r,mesh_counts={k:{'vertices':len(b.v),'faces':len(b.f)} for k,b in m.items()}));print(i,r,flush=True)
 Path('proof/cp50-candidate').mkdir(parents=True,exist_ok=True);Path('proof/cp50-candidate/garment-preflight.json').write_text(json.dumps(result,indent=2));assert all(r['coverage']['not_enclosed']==0 for r in result)
