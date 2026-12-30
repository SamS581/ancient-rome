"""Bounded source-qualifed Claudianum retaining hill/backing, not ancient DEM.
Ancient exact side profile unknown; outer ground is explicitly a visibility
proxy within known approximate platform envelope, no added historic facade.
"""
from collections import defaultdict
import math
import geometry as g
import cp31_portico as c
U0=-c.P/2;U1=(c.FULL_N-.5)*c.P
FRONT=8.0;REAR=34.0;TOP=14.78;LEFT=U0-20;RIGHT=U1+27;BASE=-.045
def sm(x):x=max(0.,min(1.,x));return x*x*(3-2*x)
def side_factor(u):
    if u<U0:return sm((u-LEFT)/(U0-LEFT))
    if u>U1:return sm((RIGHT-u)/(RIGHT-U1))
    return 1.
def top(u,d):
    # Relative plateau within +/-0.2m; source scale not survey.
    ridge=.10*math.sin(u*.12)+.08*math.cos(d*.22)+.045*math.sin(u*.49+d*.39)
    rise=1. if d>=FRONT else sm(d/FRONT)
    f=side_factor(u)*rise
    # Physical low-amplitude roughness where exposed, damped at joins.
    small=.11*math.sin(u*1.37+d*.77)*math.cos(d*.63-u*.28)
    return BASE+f*(TOP-BASE+ridge+small)
def grid(a,u0,u1,d0,d1,name,step=.60):
    nx=math.ceil((u1-u0)/step);ny=math.ceil((d1-d0)/step)
    coords=[(u0+(u1-u0)*i/nx,d0+(d1-d0)*j/ny) for j in range(ny+1) for i in range(nx+1)]
    v=[c.xyz(u,d,top(u,d)) for u,d in coords]
    f=[]
    for j in range(ny):
        for i in range(nx):
            k=j*(nx+1)+i;f.extend(((k,k+1,k+nx+2),(k,k+nx+2,k+nx+1)))
    # Closed ground-bearing volumes: only outer side strips and underside.
    boundary=list(range(nx+1))+[j*(nx+1)+nx for j in range(1,ny+1)]+[ny*(nx+1)+i for i in range(nx-1,-1,-1)]+[j*(nx+1) for j in range(ny-1,0,-1)]
    start=len(v);v.extend(c.xyz(*coords[k],-12) for k in boundary)
    for i,k in enumerate(boundary):
        j=(i+1)%len(boundary);f.append((boundary[j],k,start+i,start+j))
    bottom_center=len(v);v.append(c.xyz((u0+u1)/2,(d0+d1)/2,-12))
    f.extend((start+i,start+(i-1)%len(boundary),bottom_center) for i in range(len(boundary)))
    a[name].indexed(v,f)
    return dict(bounds=[u0,u1,d0,d1],grid=[nx,ny],vertices=len(v),triangles=sum(len(i)-2 for i in f))
def build():
    a=defaultdict(g.Batch)
    q=[grid(a,U0,U1,FRONT,REAR,'claud39_core')]
    for lo,hi,name in [(LEFT,U0,'claud39_west_wing'),(U1,RIGHT,'claud39_east_wing')]:
        q.extend((grid(a,lo,hi,0.,FRONT,name),grid(a,lo,hi,FRONT,REAR,name)))
    # All entered chambers remain free from overlapping ground. Contacts
    # behind approximate rear wall thickness deliberately overlap <=.61m.
    return a,dict(terrain_approx=True,plateau_local_height_m=TOP,front_contact_depth_m=FRONT,sides_local_m=[LEFT,RIGHT],rear_m=REAR,grids=q,material='generic earth / weathered tuff analogue; no measured local ancient surface',source='Piranesi LIV section rock/rubble behind rooms; approximate prior platform upper elevation; Brocchi1820 and Platner1911 qualitative hill hachures, no ancient DEM',visibility_proxy='outer wing profiles approximate solely in absence of source-documented continuation; no inferred new facade or access route')
def material(name,cp8):
    import bpy
    mat=bpy.data.materials.new(name);mat.use_nodes=True;n=mat.node_tree.nodes;l=mat.node_tree.links;n.clear()
    p=n.new('ShaderNodeBsdfPrincipled');o=n.new('ShaderNodeOutputMaterial');l.new(p.outputs[0],o.inputs[0]);p.inputs['Roughness'].default_value=.87
    co=n.new('ShaderNodeTexCoord')
    def noise(scale,detail):
        x=n.new('ShaderNodeTexNoise');x.inputs['Scale'].default_value=scale;x.inputs['Detail'].default_value=detail;l.new(co.outputs['Object'],x.inputs['Vector']);return x.outputs['Fac']
    # Bounded mineral contrast with actual physical relief, not
    # painted rocks/vegetation or exact volcanic stratigraphic layer claim.
    q=n.new('ShaderNodeValToRGB');q.color_ramp.elements[0].color=(.13,.10,.065,1);q.color_ramp.elements[1].color=(.34,.27,.176,1);l.new(noise(1.7,4),q.inputs[0])
    l.new(q.outputs[0],p.inputs['Base Color'])
    b=n.new('ShaderNodeBump');b.inputs['Distance'].default_value=.009;b.inputs['Strength'].default_value=.55;l.new(noise(42.,3),b.inputs['Height']);l.new(b.outputs[0],p.inputs['Normal'])
    return mat
def gates():
    # New support probes behind each known chamber, two bounded wings,
    # exact modeled height tolerance (not archaeology measurement).
    for u in [k*c.P for k in range(c.FULL_N)]:
        for d in (8.5,16.0):
            yield dict(u=u,d=d,expected=top(u,d),prefix='claud39_core')
    for u,label in [(U0-5,'claud39_west_wing'),(U0-12,'claud39_west_wing'),(U1+6,'claud39_east_wing'),(U1+16,'claud39_east_wing')]:
        for d in (3.,8.5,18.):
            yield dict(u=u,d=d,expected=top(u,d),prefix=label)
