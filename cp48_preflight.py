"""Independent CPU vectorized ray audit against exact prepared mesh triangles."""
import json,hashlib
from pathlib import Path
import numpy as np
import cp48_nymphaeum as q
def run():
 meshes,audit=q.build();tris=[];names=[];digests={}
 for k,b in meshes.items():
  arr=np.asarray(b.v,np.float64);digests[k]=hashlib.sha256(arr.tobytes()+repr(b.f).encode()).hexdigest()
  for f in b.f:
   for i in range(1,len(f)-1):
    tris.append([b.v[f[0]],b.v[f[i]],b.v[f[i+1]]]);names.append(k)
 tri=np.array(tris,np.float64);names=np.array(names)
 e1=tri[:,1]-tri[:,0];e2=tri[:,2]-tri[:,0]
 area=np.linalg.norm(np.cross(e1,e2),axis=1)
 assert float(area.min())>1e-10
 results=[]
 for kind,o,d,dist,expected,tol,tag in q.planned_checks():
  o=np.array(o);d=np.array(d)
  pv=np.cross(d,e2);det=np.einsum('ij,ij->i',e1,pv);valid=np.abs(det)>1e-10
  inv=np.zeros_like(det);inv[valid]=1/det[valid];tv=o-tri[:,0]
  u=np.einsum('ij,ij->i',tv,pv)*inv;qv=np.cross(tv,e1)
  v=(qv@d)*inv;t=np.einsum('ij,ij->i',e2,qv)*inv
  valid &= (u>=-1e-8)&(v>=-1e-8)&(u+v<=1+1e-8)&(t>1e-7)&(t<=dist+1e-8)
  if valid.any():
   tt=np.where(valid,t,np.inf);j=int(tt.argmin());point=o+t[j]*d;actual=str(names[j])
  else:point=None;actual=None
  if expected is None:ok=actual is None;err=0. if ok else 100.
  else:
   ax=1 if kind in ('recess_depth','front_pier') else 2
   err=abs(float(point[ax])-expected) if point is not None else 100.
   ok=err<=tol and (actual.startswith(tag) if kind in ('recess_depth','vault_crown') else actual=='foundation' if kind=='niche_floor' else actual==tag)
  results.append(dict(kind=kind,origin=o.tolist(),direction=d.tolist(),expected=expected,expected_object=tag,actual=actual,hit=point.tolist() if point is not None else None,model_error_m=err,pass_=bool(ok)))
 audit.update(mesh_sha256=digests,triangle_count=len(tris),min_triangle_double_area_m2=float(area.min()),checks=results,passed=sum(r['pass_'] for r in results),total=len(results),geometry_mesh_not_blender=True)
 p=Path(__file__).parent/'proof/cp48-candidate/preflight.json';p.write_text(json.dumps(audit,indent=2));print('meshes',len(meshes),'triangles',len(tris),'checks',audit['passed'],audit['total']);print('failures',[x for x in results if not x['pass_']]);assert audit['passed']==audit['total']
if __name__=='__main__':run()
