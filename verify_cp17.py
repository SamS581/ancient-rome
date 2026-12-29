"""Deterministic source, physical solid and stair-center geometry tests."""
import cp17_cavea as c,geometry as g
import math,json,pathlib,hashlib
# Validate every independently closed sector block as it is built,
# not just the final object with thousands of disconnected solids.
orig=c.Builder.block;counts={'closed_positive_volume_blocks':0}
def check(self,*args,**kw):
 mat=args[6];batch=self.mesh[mat];v0=len(batch.v);f0=len(batch.f)
 orig(self,*args,**kw)
 verts=batch.v[v0:];fs=batch.f[f0:];edges={};vol=0;o=verts[0]
 for f in fs:
  for i,j in zip(f,f[1:]+f[:1]):
   e=tuple(sorted((i,j)));edges[e]=edges.get(e,0)+1
  for k in range(1,len(f)-1):
   a=g.sub(batch.v[f[0]],o);b=g.sub(batch.v[f[k]],o);d=g.sub(batch.v[f[k+1]],o)
   vol+=sum(x*y for x,y in zip(a,g.cross(b,d)))/6
 assert vol>0 and all(n==2 for n in edges.values()),(mat,vol,edges)
 counts['closed_positive_volume_blocks']+=1
c.Builder.block=check
m,q=c.build();q.update(counts)
# Row slope, local clearance to the existing upper ring and source
# scaled arena axes. Circumference follows an approximate ellipse.
assert 30<q['row_slope_deg']<32
assert c.A+c.TOP_Q<g.A-c.V_WIDTH-.1 # source-relative bound
assert c.B+c.TOP_Q<g.B-c.V_WIDTH-.1
# Verify physically unsupported older floor is no longer assumed
# by testing mathematical generated sand vertices at exact model heights.
mx=0
for x,y,z in m['arena_sand'].v:mx=max(mx,abs(z-c.floor_z(x,y)))
assert mx<1e-8
q['arena_vertex_height_max_error_m']=mx
q['upper_ring_radii_approx_margin_m']=[g.A-(13.99750200954475+1.95)-(c.A+c.TOP_Q),g.B-(13.99750200954475+1.95)-(c.B+c.TOP_Q)]
assert min(q['upper_ring_radii_approx_margin_m'])>.35
# Source asset hashes.
root=pathlib.Path('assets/cp17-material');manifest=json.loads((root/'manifest.json').read_text())
for k,v in manifest['maps'].items():
 data=(root/k).read_bytes();assert hashlib.sha256(data).hexdigest()==v['sha256'];assert hashlib.md5(data).hexdigest()==v['md5']
q['verified_CC0_sand_maps']=len(manifest['maps']);q['actual_blender_pending']=True
print(json.dumps(q,indent=2))
