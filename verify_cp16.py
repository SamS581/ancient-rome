"""Pure Python per-component closed-edge and positive-volume checks."""
import cp16_stone as s,geometry as g,json,hashlib,pathlib
def solidcheck(m,vertex_count,face_count):
 assert len(m.v)%vertex_count==0 and len(m.f)==len(m.v)//vertex_count*face_count
 for j in range(0,len(m.v),vertex_count):
  pts=m.v[j:j+vertex_count];fs=m.f[int(j/vertex_count)*face_count:int(j/vertex_count+1)*face_count]
  edges={};vol=0;o=pts[0]
  for f in fs:
   for x,y in zip(f,f[1:]+f[:1]):
    edge=tuple(sorted((x,y)));edges[edge]=edges.get(edge,0)+1
   for i in range(1,len(f)-1):
    a=g.sub(m.v[f[0]],o);b=g.sub(m.v[f[i]],o);c=g.sub(m.v[f[i+1]],o);vol+=sum(x*y for x,y in zip(a,g.cross(b,c)))/6
  assert all(v==2 for v in edges.values()) and vol>0,(j,vol)
b=s.Builder();b.ribs()
for m in b.mesh.values():solidcheck(m,8,6)
b=s.Builder();b.ring_faces()
for k,m in b.mesh.items():solidcheck(m,8,6) if k.endswith('joint') else solidcheck(m,12,10)
m,q=s.build();data=json.load(open('assets/cp7-materials.json'))
for i in range(4):
 for suffix in ('color.jpg','height.png'):
  name=f'dressed{i}-{suffix}';assert hashlib.sha256(pathlib.Path('assets/cp7-material',name).read_bytes()).hexdigest()==data['derived'][name]['sha256']
q['verified_CC0_texture_hashes']=8;q['closed_positive_volume_all_new_solids']=True;q['actual_render_pending']=True
print(json.dumps(q,indent=2))
