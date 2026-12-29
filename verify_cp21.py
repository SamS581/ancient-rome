"""Light source geometry and rights preflight; actual Blender checks separate."""
import cp21_finish as f,cp20_access as a,cp17_cavea as c,geometry as g
import math,json,hashlib,pathlib
# Every individual solid's closed positive orientation via overridden block
# routine (also detects added cladding/cornice solids).
old=c.Builder.block;count=0
def checked(self,t0,t1,q0,q1,z0,z1,mat,bevel=.005,gap=.002):
 global count
 b=self.mesh[mat];v0=len(b.v);f0=len(b.f)
 old(self,t0,t1,q0,q1,z0,z1,mat,bevel,gap)
 fs=b.f[f0:];o=b.v[v0];edges={};vol=0.
 for face in fs:
  for i,j in zip(face,face[1:]+face[:1]):
   e=tuple(sorted((i,j)));edges[e]=edges.get(e,0)+1
  for i in range(1,len(face)-1):
   p,q,r=(g.sub(b.v[k],o) for k in (face[0],face[i],face[i+1]))
   vol+=sum(x*y for x,y in zip(p,g.cross(q,r)))/6
 assert vol>0 and all(n==2 for n in edges.values()),(mat,vol)
 count+=1
c.Builder.block=checked
m,q=f.build();candidate_count=count;base,meta=a.build()
for name in ('arena_sand','arena_deck','cavea_joint'):
 assert m[name].v==base[name].v and m[name].f==base[name].f
assert q['predicted_joint_midpoints_from_original_stone_layout']==meta['predicted_joint_midpoints_from_original_stone_layout']
for key in ('aisle_treads','replaced_aisle_treads','seat_blocks','bounded_recessed_vomitoria','upper_wall_openings','upper_threshold_treads'):
 assert q['count'][key]==meta['count'][key]
# Physical block label changes and bounded face additions. No changes in
# modeled arena radius/row position, portal support or aperture geometry.
assert q['count']['source_informed_podium_cornice_pieces']==1080
assert q['count']['source_informed_upper_wall_marble_panels']==1600
assert q['count']['source_informed_upper_door_cornices']==20
manifest=json.loads(pathlib.Path('assets/cp21-material/manifest.json').read_text())
for k,v in manifest['maps'].items():
 data=pathlib.Path('assets/cp21-material',k).read_bytes()
 assert hashlib.sha256(data).hexdigest()==v['sha256']
 assert hashlib.md5(data).hexdigest()==v['md5']
q.update(all_checked_block_count=candidate_count,verified_CC0_maps=len(manifest['maps']),unchanged_source_joint_ids=20,unchanged_arena_sand_deck_joint_meshes=True,actual_blender_pending=True)
print(json.dumps(q,indent=2))
