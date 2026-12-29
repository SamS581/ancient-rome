"""Independent lightweight source/geometry checks for bounded access."""
import cp20_access as a,cp17_cavea as c,cp15_annular as survey,geometry as g
import math,json
original=a.AccessBuilder.block
count=0
def checked(self,*args,**kw):
 global count
 mat=args[6];b=self.mesh[mat];v0=len(b.v);f0=len(b.f)
 original(self,*args,**kw)
 fs=b.f[f0:];edges={};o=b.v[v0];vol=0.
 for f in fs:
  for i,j in zip(f,f[1:]+f[:1]):
   e=tuple(sorted((i,j)));edges[e]=edges.get(e,0)+1
  for i in range(1,len(f)-1):
   p,q,r=(g.sub(b.v[k],o) for k in (f[0],f[i],f[i+1]))
   vol+=sum(x*y for x,y in zip(p,g.cross(q,r)))/6
 assert vol>0 and all(n==2 for n in edges.values()),(mat,vol)
 count+=1
a.AccessBuilder.block=checked
m,q=a.build();old,base=c.build()
for name in ('arena_sand','arena_deck','cavea_joint'):
 # arena deck includes original 2 gate paths; no portal edits to arena.
 assert m[name].v==old[name].v and m[name].f==old[name].f
assert q['predicted_joint_midpoints_from_original_stone_layout']==base['predicted_joint_midpoints_from_original_stone_layout']
assert q['count']['aisle_treads']==992 and q['count']['replaced_aisle_treads']==384
assert q['count']['bounded_recessed_vomitoria']==32 and q['count']['upper_wall_openings']==20
assert q['count']['upper_threshold_treads']==40
# Last upper step stays inside estimated annular clearance. Not survey.
margin=[g.A-survey.R2-survey.THICK-(c.A+c.TOP_Q+.28),g.B-survey.R2-survey.THICK-(c.B+c.TOP_Q+.28)]
assert min(margin)>.17
minimum_width=1e9
for row,i,t,d,z in a.test_probes():
 # chord across actual open passage minus each cheek.
 p=c.point(t-c.AISLE_HALF+a.SIDE,d,z);r=c.point(t+c.AISLE_HALF-a.SIDE,d,z)
 minimum_width=min(minimum_width,math.dist(p,r))
assert minimum_width>.95
q.update(closed_positive_volume_block_count=count,unchanged_source_joint_identities=20,minimum_approx_clear_width_m=minimum_width,upper_step_annular_approx_margins=margin,planned_actual_floor_body_probes=sum(1 for _ in a.test_probes()),actual_blender_pending=True)
print(json.dumps(q,indent=2))
