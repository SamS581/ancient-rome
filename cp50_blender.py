"""Optional static source-licensed CP50 visitors. Actual floor grounding before composition."""
import math
import numpy as np
import bpy,bmesh
import cp50_people as p

def material(kind,i):
 mat=bpy.data.materials.new(f'cp50_{i}_{kind}');mat.use_nodes=True;n=mat.node_tree.nodes;l=mat.node_tree.links;bs=n.get('Principled BSDF');co=n.new('ShaderNodeTexCoord').outputs['Object']
 if kind=='skin':
  col=((.38,.23,.155),(.26,.145,.090),(.46,.29,.19))[i];bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Roughness'].default_value=.55;bs.inputs['Subsurface Weight'].default_value=.05
  tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=90;tex.inputs['Detail'].default_value=2;l.new(co,tex.inputs['Vector']);b=n.new('ShaderNodeBump');b.inputs['Distance'].default_value=.00045;b.inputs['Strength'].default_value=.22;l.new(tex.outputs['Fac'],b.inputs['Height']);l.new(b.outputs[0],bs.inputs['Normal'])
 elif kind=='cloth':
  lo,hi=[((.36,.31,.21),(.64,.57,.42)),((.25,.21,.15),(.43,.38,.28)),((.24,.27,.21),(.42,.46,.35))][i];tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=58;tex.inputs['Detail'].default_value=2.;l.new(co,tex.inputs['Vector']);r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(*lo,1);r.color_ramp.elements[1].color=(*hi,1);l.new(tex.outputs['Fac'],r.inputs[0]);l.new(r.outputs[0],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.86;bs.inputs['Sheen Weight'].default_value=.28
  fine=n.new('ShaderNodeTexNoise');fine.inputs['Scale'].default_value=550;fine.inputs['Detail'].default_value=2.;l.new(co,fine.inputs['Vector']);b=n.new('ShaderNodeBump');b.inputs['Distance'].default_value=.00045;b.inputs['Strength'].default_value=.4;l.new(fine.outputs['Fac'],b.inputs['Height']);l.new(b.outputs[0],bs.inputs['Normal'])
 else:
  col={'belt':(.105,.063,.029),'leather':(.11,.073,.044),'hair':(.037,.021,.014),'eye':(.28,.235,.18)}[kind];bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Roughness'].default_value=.68 if kind!='eye' else .27
 return mat

def add(scene,old_ray):
 result=[]
 for i,(x,y,h,yaw) in enumerate(p.PEOPLE):
  meshes,body=p.model(i,h);physical=p.coverage(meshes,body,h);assert physical['not_enclosed']==0,physical
  rot=np.array([[math.cos(yaw),-math.sin(yaw)],[math.sin(yaw),math.cos(yaw)]])
  def xy(a):return a@rot.T+np.array([x,y])
  sv=np.asarray(meshes['leather'].v);sole=sv[abs(sv[:,2])<1e-9];world=xy(sole[:,:2]);ground=[];inset=[];assert len(world)==72
  for f in (world[:36],world[36:]):
   center=f.mean(0);inset.append(center);inset.extend(center+(f[::9]-center)*.72)
  for xx,yy in world:
   hit,point=old_ray((xx,yy,1.5),(0,0,-1),4);assert hit in ('dol40_earth','dol40_cp42_earth','dol40_cp46_earth','dol40_cp46_ground_wings'),('visitor sole support',i,hit,point);ground.append(float(point[2]))
  dz=max(ground);res=dz-min(ground);assert res<.025,('two feet support variation',i,res)
  import cp42_context as ctx
  import cp46_arcade_extension as ext
  cx=ctx.center(y) if y<=ctx.END else ext.center(y);bounds=[]
  for name,b in meshes.items():
   v=np.asarray(b.v);pts=np.c_[xy(v[:,:2]),v[:,2]+dz];bounds.extend(pts);mesh=bpy.data.meshes.new(f'cp50_{i}_{name}');mesh.from_pydata(pts.tolist(),[],b.f);mesh.validate(clean_customdata=False);bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free();mesh.update();obj=bpy.data.objects.new(f'dol40_cp50_{i}_{name}',mesh);bpy.context.collection.objects.link(obj);obj.data.materials.append(material(name,i))
   for f in mesh.polygons:f.use_smooth=True
  bp=np.asarray(bounds);assert np.min(abs(bp[:,0]-cx))>2.55,('visitor outside road',i,float(np.min(abs(bp[:,0]-cx))))
  result.append(dict(index=i,base_xy=[x,y],height_m=h,yaw=yaw,ground_z_m=dz,sole_probes=len(ground),max_sole_gap_m=res,mesh_counts={k:dict(vertices=len(b.v),faces=len(b.f)) for k,b in meshes.items()},garment_central_coverage=physical,road_center_m=cx,road_clearance_m=float(np.min(abs(bp[:,0]-cx))-2.47),bounds_min=bp.min(0).tolist(),bounds_max=bp.max(0).tolist(),sole_points=np.asarray(inset).tolist()))
 return result
