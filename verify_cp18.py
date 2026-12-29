"""Independent closure and profile/ray identity preflight; no Blender."""
import cp18_seats as s, cp17_cavea as c, geometry as g
import math,json,hashlib,pathlib
original=s.prism
check={'new_closed_positive_volume_prisms':0}
def audited(batch,t0,t1,q0,profile):
    ix,fi=len(batch.v),len(batch.f)
    original(batch,t0,t1,q0,profile)
    edges={};vol=0.;o=batch.v[ix]
    for f in batch.f[fi:]:
        for a,b in zip(f,f[1:]+f[:1]):
            e=tuple(sorted((a,b)));edges[e]=edges.get(e,0)+1
        for i in range(1,len(f)-1):
            p,q,r=(g.sub(batch.v[k],o) for k in (f[0],f[i],f[i+1]))
            vol+=sum(x*y for x,y in zip(p,g.cross(q,r)))/6
    assert all(n==2 for n in edges.values()) and vol>0
    check['new_closed_positive_volume_prisms']+=1
s.prism=audited
m,q=s.build()
old,base=c.build()
assert q['predicted_joint_midpoints_from_original_stone_layout']==base['predicted_joint_midpoints_from_original_stone_layout']
for name in ('arena_sand','arena_deck','cavea_joint'):
    assert m[name].v==old[name].v and m[name].f==old[name].f
assert q['count']['aisle_treads']==base['count']['aisle_treads']==1376
assert q['count']['source_relative_wedge_seats']==12352
assert check['new_closed_positive_volume_prisms']==24704
q.update(check,unchanged_seat_layout_joint_identities=20,unchanged_arena_sand_deck_joint_meshes=True,actual_blender_pending=True)
print(json.dumps(q,indent=2))
