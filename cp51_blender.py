"""CP51 optional landscape integration, real source-textured branch and leaf meshes."""
import json,hashlib,math
from pathlib import Path
import numpy as np
import bpy,bmesh
import cp51_oak as oak
ROOT=Path(__file__).resolve().parent/'assets/cp51-oak'

def load():
 bark=json.loads((ROOT/'bark-source.json').read_text());leaf=json.loads((ROOT/'leaf-source.json').read_text());assert bark['license']==leaf['license']=='CC0-1.0';images={}
 for k,q in bark['maps'].items():
  p=ROOT/q['path'];assert hashlib.sha256(p.read_bytes()).hexdigest()==q['derived_sha256'];im=bpy.data.images.load(str(p));assert list(im.size)==q['derived_size'];im.colorspace_settings.name='sRGB' if k=='Diffuse' else 'Non-Color';images[k]=im
 path=ROOT/'leaf-interior.png';assert hashlib.sha256(path.read_bytes()).hexdigest()==leaf['derived_sha256'];images['leaf']=bpy.data.images.load(str(path));images['leaf'].colorspace_settings.name='sRGB';return images

def base(name):
 m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;n.clear();bs=n.new('ShaderNodeBsdfPrincipled');o=n.new('ShaderNodeOutputMaterial');return m,n,l,bs,o

def barkmat(images):
 m,n,l,p,o=base('cp51 real CC0 oak-bark analogue');p.inputs['IOR'].default_value=1.47;l.new(p.outputs[0],o.inputs[0]);co=n.new('ShaderNodeTexCoord');m1=n.new('ShaderNodeVectorMath');m1.operation='MULTIPLY';m1.inputs[1].default_value=(1,.5,1);l.new(co.outputs['UV'],m1.inputs[0])
 def tex(k):
  t=n.new('ShaderNodeTexImage');t.image=images[k];l.new(m1.outputs[0],t.inputs[0]);return t.outputs['Color']
 # Subtle source texture, no transplanted tree exact species/soil claim.
 l.new(tex('Diffuse'),p.inputs['Base Color']);l.new(tex('Rough'),p.inputs['Roughness']);b=n.new('ShaderNodeBump');b.inputs['Distance'].default_value=.006;b.inputs['Strength'].default_value=.55;l.new(tex('Displacement'),b.inputs['Height']);l.new(b.outputs[0],p.inputs['Normal']);return m

def leafmat(images):
 m,n,l,p,o=base('cp51 holm oak source-derived leaf analogue');co=n.new('ShaderNodeTexCoord');t=n.new('ShaderNodeTexImage');t.image=images['leaf'];l.new(co.outputs['UV'],t.inputs[0]);geom=n.new('ShaderNodeNewGeometry');mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1.;mix.inputs[2].default_value=(.58,.55,.52,1);l.new(t.outputs[0],mix.inputs[1]);chosen=n.new('ShaderNodeMixRGB');chosen.blend_type='MIX';l.new(geom.outputs['Backfacing'],chosen.inputs[0]);l.new(mix.outputs[0],chosen.inputs[1]);chosen.inputs[2].default_value=(.115,.157,.075,1);l.new(chosen.outputs[0],p.inputs['Base Color']);p.inputs['IOR'].default_value=1.44;p.inputs['Roughness'].default_value=.48
 # Thin leaf transmission via actual physical translucent shader.
 trans=n.new('ShaderNodeBsdfTranslucent');l.new(chosen.outputs[0],trans.inputs[0]);blend=n.new('ShaderNodeMixShader');blend.inputs[0].default_value=.28;l.new(p.outputs[0],blend.inputs[1]);l.new(trans.outputs[0],blend.inputs[2]);l.new(blend.outputs[0],o.inputs[0]);return m

def create(name,raw,offset,mat,smooth):
 xyz=np.asarray(raw.v)+np.asarray(offset);m=bpy.data.meshes.new(name);m.from_pydata(xyz.tolist(),[],raw.f);m.validate(clean_customdata=False);m.update();assert len(m.vertices)==len(raw.uv);layer=m.uv_layers.new(name='physical_meters_or_leaf_local');idx=np.empty(len(m.loops),np.int32);m.loops.foreach_get('vertex_index',idx);u=np.asarray(raw.uv,np.float32)[idx];layer.data.foreach_set('uv',u.ravel());
 if smooth:m.polygons.foreach_set('use_smooth',np.ones(len(m.polygons),dtype=np.bool_))
 ob=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(ob);ob.data.materials.append(mat);return ob

def add(scene,old_ray):
 # Independently reproduce exact preparation; all existing scene objects
 # untouched and no optional CP50 visitors included.
 refs=json.loads((Path(__file__).parent/'proof/cp51-candidate/preflight.json').read_text());images=load();bmat=barkmat(images);lmat=leafmat(images);result=[]
 for i,(x,y,h,seed) in enumerate(oak.TREES):
  w,l,a=oak.build(h,seed)
  for k in ('counts','geometry_bounds_m','leaf_bounds_m','wood_vertices','leaf_vertices','leaf_triangles'):assert a[k]==refs[i][k],k
  # Independent model source gate was <1e-10m; exact float diagnostic value
  # varies with interpreter/BLAS arithmetic, not tree geometry. Both tested
  # against original unchanged bound, record exact two residuals separately.
  a['preflight_reference_residual_m']=refs[i]['max_parametric_attachment_residual_m'];assert a['max_parametric_attachment_residual_m']<1e-10 and a['preflight_reference_residual_m']<1e-10
  roots=[];radius=a['root_extent_m'];points=[(x,y)]+[(x+.85*radius*math.cos(j*math.pi/4),y+.85*radius*math.sin(j*math.pi/4)) for j in range(8)]
  for xx,yy in points:
   hit,p=old_ray((xx,yy,1.7),(0,0,-1),4);assert hit in ('dol40_earth','dol40_cp42_earth','dol40_cp46_earth','dol40_cp46_ground_wings'),('root actual soil',i,hit,p);roots.append(dict(x=xx,y=yy,z=p[2],object=hit))
  dz=roots[0]['z'];gap=max(abs(p['z']-dz) for p in roots);assert gap<.075,('root terrain variation',i,gap);assert min(v[2] for v in w.v)+dz<min(p['z'] for p in roots)-.05
  create(f'dol40_cp51_{i}_wood',w,(x,y,dz),bmat,True);create(f'dol40_cp51_{i}_leaves',l,(x,y,dz),lmat,True)
  a.update(index=i,base_xy_m=[x,y],ground_z_m=dz,root_support=roots,root_grade_variation_m=gap,root_buried_depth_m=-(min(v[2] for v in w.v)),mesh_bounds_world=[[a['geometry_bounds_m'][0][0]+x,a['geometry_bounds_m'][0][1]+y,a['geometry_bounds_m'][0][2]+dz],[a['geometry_bounds_m'][1][0]+x,a['geometry_bounds_m'][1][1]+y,a['geometry_bounds_m'][1][2]+dz]])
  result.append(a);del w,l
 return result
