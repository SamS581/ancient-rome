"""Small pure-Python exact-partition and source-relative checks."""
import hashlib,struct,collections,math,json
import geometry as g
import cp13_north as n
import cp15_annular as a
def digest(b):
 h=hashlib.sha256()
 for p in b.v:h.update(struct.pack('<3d',*p))
 for f in b.f:h.update(struct.pack('<I',len(f)));h.update(struct.pack('<'+'I'*len(f),*f))
 return h.hexdigest()
def faces(b):
 # Match original oriented tuples, including duplicated faces.
 h=collections.Counter()
 for f in b.f:
  h[tuple(b.v[i] for i in f)]+=1
 return h
baseline,old=n.build()
candidate,new=n.build(source_annular=True)
for k,b in baseline.items():
 actual=faces(candidate[k]) if k in candidate else collections.Counter()
 if 'survey_original_'+k in candidate:actual.update(faces(candidate['survey_original_'+k]))
 assert faces(b)==actual,k
del baseline,candidate
x=g.Scene('cp5');rng=x.rng.getstate();x.radial_vaults()
old_stats={k:b.stats() for k,b in x.mesh.items()};old_rng=x.rng.getstate()
del x
y=g.Scene('cp5');y.rng.setstate(rng);a.relocated_rings(y)
assert y.rng.getstate()==old_rng
assert y.audit['inner_arches']==480 and y.audit['inferred_annular_barrel_vaults']==6
assert all(all(math.isfinite(x) for x in p) for b in y.mesh.values() for p in b.v)
stats={k:b.stats() for k,b in y.mesh.items()};del y
m,details=a.details()
assert details['floor_block_count']==240 and details['interior_pilaster_profiles']==400
assert all(lo<hi for lo,hi in a.intervals())
out={'cp13_portal_exact_face_partition':True,'original_radial_stats':old_stats,'candidate_radial_stats':stats,'same_radial_rng_after_rebuild':True,'candidate_details':details,'detail_stats':{k:b.stats() for k,b in m.items()},'source_depths_are_relative_not_survey':True,'actual_blender_render_pending':True}
print(json.dumps(out,indent=2))
