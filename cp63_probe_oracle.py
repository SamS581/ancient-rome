"""Independent CPU source-triangle ray first-hit predictions for CP63."""
from cp63_ceiling import *
import json
def probes():
 rows=[]
 def add(label,v,y,name,z):
  rows.append({'label':label,'origin':[FRONT-v,y,TOP-.25],'direction':[0,0,1],'expected_name':name,'expected_z':z,'tolerance_m':.008,'dist':5.})
 for a,b in zip(AXES61,AXES61[1:]):
  ys=ys_for(a,b)
  for j,k in ((2,4),(5,10),(7,17)):
   v=(VS[k]+VS[k+1])/2;y=ys[j]
   add(f'CP63 cross rail {a}/{j}/{k}',v,y,'cp63_wood_crossgrain',source_top(v)-DEPTH)
   v=VS[k];y=(ys[j]+ys[j+1])/2
   add(f'CP63 long rail {a}/{j}/{k}',v,y,'cp63_wood_longgrain',source_top(v)-DEPTH)
   v=(VS[k]+VS[k+1])/2
   add(f'CP63 open recessed field {a}/{j}/{k}',v,y,'cp61_wood_ceiling',source_top(v))
  for s,y in ((1,ys[4]+WIDTH/2+.002),(-1,ys[5]-WIDTH/2-.002)):
   v=VS[12]
   add(f'CP63 exact butt seam support {a}/{s}',v,y,'cp63_wood_longgrain',source_top(v)-DEPTH)
 return rows
def run():
 import numpy as np
 meshes,static=geometry63()
 old=wing_geometry()
 for n in ('wood_ceiling','wood_tie_beams','white_architrave','white_frieze','white_cornice'):
  b=Batch();o=old.mesh[n];b.indexed([transform(q) for q in o.v],o.f);meshes['cp61_'+n]=b
 sets={}
 for n,b in meshes.items():
  tri=np.asarray([[b.v[f[0]],b.v[f[i]],b.v[f[i+1]]] for f in b.f for i in range(1,len(f)-1)],dtype=float)
  sets[n]=tri
 results=[]
 for q in probes():
  o=np.array(q['origin']);d=np.array(q['direction']);best=(float('inf'),None)
  for n,tri in sets.items():
   e1=tri[:,1]-tri[:,0];e2=tri[:,2]-tri[:,0];h=np.cross(d,e2);a=np.einsum('ij,ij->i',e1,h);good=np.abs(a)>1e-11;inv=np.zeros(a.shape);inv[good]=1/a[good]
   s=o-tri[:,0];u=inv*np.einsum('ij,ij->i',s,h);vvec=np.cross(s,e1);v=inv*np.dot(vvec,d);t=inv*np.einsum('ij,ij->i',e2,vvec)
   mask=good&(u>=-1e-9)&(v>=-1e-9)&(u+v<=1+1e-9)&(t>1e-8)&(t<=q['dist'])
   if np.any(mask):
    tt=float(np.min(t[mask]))
    if tt<best[0]:best=(tt,n)
  got=best[1];point=(o+best[0]*d).tolist() if got else None
  passed=got==q['expected_name'] and point is not None and abs(point[2]-q['expected_z'])<1e-8
  results.append(dict(q,predicted_name=got,predicted_point=point,passed=passed))
 x={'source':'Exact source-triangle first hit on old physical vault/beam/masonry + independent new closed rails, intended recess and butt joints frozen before native','passed':sum(r['passed'] for r in results),'total':len(results),'records':results}
 print(json.dumps(x,indent=2))
 assert x['passed']==x['total'],[(r['label'],r['expected_name'],r['predicted_name'],r['predicted_point']) for r in results if not r['passed']]
if __name__=='__main__':run()
