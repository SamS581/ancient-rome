"""CP52 one representative source-scan statue, not an original identification.
Only a bounded single upper bay; no ancient decorative program reconstruction.
"""
import hashlib,json,math
from pathlib import Path
import numpy as np
import geometry as g

SOURCE=Path(__file__).resolve().parent/'assets/cp52-statues/KAS644-reduced.npz'
SHA='668cf26ceada7254b96459f7701e061df6c26890a69295276420cf68312a9197'
BAY=47
LEVEL=1
D=-.23
S=BAY*g.PITCH
Z=g.LEVELS[LEVEL]['z']
BASE=Z+.72
NAME='cp52_representative_cast_statue'
PEDESTAL='cp52_inferred_pedestal'

def frame():
    t=g.param(S);p=np.array(g.map_oval(S,D,0.))
    tangent=np.array(g.unit((-g.A*math.sin(t),g.B*math.cos(t),0.)))
    inward=-np.array(g.unit((math.cos(t)/g.A,math.sin(t)/g.B,0.)))
    mat=np.stack((tangent,inward,np.array((0.,0.,1.))),axis=1)
    assert abs(np.linalg.det(mat)-1.)<1e-10
    return p,mat

def world(pt):
    p,m=frame();return tuple(p+m@np.asarray(pt,dtype=float))

def load_mesh():
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==SHA
    with np.load(SOURCE,allow_pickle=False) as a:
        v=np.array(a['vertices'],dtype=float);f=np.array(a['faces'],dtype='int32')
    assert v.shape==(72703,3) and f.shape==(148196,3) and np.all(np.isfinite(v))
    assert abs(v[:,2].min())<1e-6 and abs(v[:,2].max()-1.92)<.001
    assert v[:,0].min()>-.42 and v[:,0].max()<.42 and v[:,1].min()>-.28 and v[:,1].max()<.28
    assert np.min(f)>=0 and np.max(f)<len(v)
    return v,f

def projected_hits(v,f,x,z):
    """Independent analytic intersections along local +Y, from source triangles.
    On a fixed X/Z ray, valid barycentric coordinates are determined on XZ plane.
    """
    a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]]
    ux,uz=b[:,0]-a[:,0],b[:,2]-a[:,2]
    vx,vz=c[:,0]-a[:,0],c[:,2]-a[:,2]
    det=ux*vz-uz*vx
    valid=np.abs(det)>1e-14
    i=np.flatnonzero(valid);dx=x-a[i,0];dz=z-a[i,2]
    u=(dx*vz[i]-dz*vx[i])/det[i];w=(ux[i]*dz-uz[i]*dx)/det[i]
    j=(u>=-1e-9)&(w>=-1e-9)&(u+w<=1+1e-9)
    i=i[j];u=u[j];w=w[j]
    if not len(i):return None
    return float(np.min(a[i,1]+u*(b[i,1]-a[i,1])+w*(c[i,1]-a[i,1])))

def preflight():
    v,f=load_mesh()
    # Extent remains within the straight portion of the 4.2 m aperture.
    top=BASE+v[:,2].max()
    spring=Z+g.LEVELS[LEVEL]['opening']-g.ARCH_R
    assert top<spring-.5
    assert max(abs(v[:,0].min()),abs(v[:,0].max()))<g.ARCH_R-.5
    assert D-v[:,1].max()>-.52 and D-v[:,1].min()<.06
    probes=[]
    for x in (-.34,-.17,0.,.17,.34):
        for z in (.20,.55,.90,1.25,1.60):
            y=projected_hits(v,f,x,z)
            probes.append(dict(local_x=x,local_z=z,expected_source_first_y=y))
    assert 6<=sum(q['expected_source_first_y'] is not None for q in probes)<25
    return v,f,probes

def upward_camera():
    return {'name':'cp52-upward-eye','position':g.walk_point(S,10.),
            'look_at':g.map_oval(S,0,Z+1.70),'fov':60}

def camera_support(old_ray):
    """Actual physical ground and local standing-space checks, both A and B."""
    q=upward_camera();p=q['position'];checks=[]
    for x,y in ((0.,0.),(-.20,0.),(.20,0.),(0.,-.20),(0.,.20)):
        h,loc,_,_,ob,_=old_ray((p[0]+x,p[1]+y,p[2]),(p[0]+x,p[1]+y,-1.))
        gap=p[2]-loc.z if h else None
        checks.append(dict(kind='support',local=[x,y],hit=ob.name if h else None,eye_clearance_m=gap,pass_=bool(h and 1.62<=gap<=1.76)))
    for x,y in ((-.25,0.),(.25,0.),(0.,-.25),(0.,.25)):
        for zz in (p[2]-.45,p[2]):
            h,*_=old_ray((p[0],p[1],zz),(p[0]+x,p[1]+y,zz))
            checks.append(dict(kind='standing_body_clearance',local=[x,y,zz],pass_=not h))
    assert all(v['pass_'] for v in checks), checks
    return checks

def install(scene,coll,stone_material,old_ray,out):
    import bpy
    from mathutils import Vector
    v,f,probes=preflight()
    init=[]
    # The original upper opening includes a 0.54m deep sill. The new
    # inferred thin pedestal seats onto that original sill, no changes to it.
    for x in (-.34,0.,.34):
        for y in (-.19,0.,.19):
            h,loc,_,_,ob,_=old_ray(world((x,y,Z+.69)),world((x,y,Z+.50)))
            ok=bool(h and ob.name.startswith('travertine') and Z+.555<=loc.z<=Z+.575)
            init.append(dict(x=x,y=y,hit=ob.name if h else None,z=loc.z if h else None,pass_=ok))
    result=dict(source_sha256=SHA,bay=BAY,level=LEVEL,source_cast_height_m=1.92,
                candidate_inferred_pedestal_m=[.92,.60,.165],original_sill_contact=init,
                placement_scope='One representative figure; identity, placement and neutral marble interpretation inferred.')
    def save(): (out/'cp52-physical-audit.json').write_text(json.dumps(result,indent=2)+'\n')
    # Keep original failed support evidence before any new object is added.
    save()
    assert all(q['pass_'] for q in init),init
    p,m=frame();points=[]
    for z,x,y in [(Z+.555,.44,.24),(Z+.68,.44,.24),(BASE,.46,.30)]:
        points.extend(world((u,w,z)) for u,w in ((-x,-y),(x,-y),(x,y),(-x,y)))
    faces=[(3,2,1,0),(8,9,10,11)]
    for ii in (0,4):
        for j,k in ((0,1),(1,2),(2,3),(3,0)):faces.append((ii+j,ii+k,ii+4+k,ii+4+j))
    def make(name,vs,fs,material,smooth=False):
        me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs)
        assert not me.validate(),name
        me.update()
        if smooth:
            for q in me.polygons:q.use_smooth=True
        ob=bpy.data.objects.new(name,me);coll.objects.link(ob)
        ob.data.materials.append(material);return ob
    make(PEDESTAL,points,faces,stone_material('arch_marble'))
    # Metric rigid placement; no bend, independent source frame orientation.
    vv=v.copy();vv[:,2]+=BASE;wv=vv@m.T+p
    make(NAME,wv.tolist(),f.tolist(),stone_material('arch_marble'),True)
    bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get()
    def ray(a,b):
        a,b=Vector(a),Vector(b);d=b-a
        return scene.ray_cast(deps,a,d.normalized(),distance=d.length)
    checks=[]
    for q in probes:
        x,z=q['local_x'],q['local_z'];y=q['expected_source_first_y']
        a,b=world((x,-.55,BASE+z)),world((x,.55,BASE+z))
        h,loc,_,_,ob,_=ray(a,b)
        yy=float((np.asarray(loc)-p)@m[:,1]) if h else None
        ok=(not h) if y is None else bool(h and ob.name==NAME and abs(yy-y)<.002)
        checks.append(dict(q,actual_object=ob.name if h else None,actual_y=yy,pass_=ok))
    result['actual_source_rays']=checks;save()
    assert all(q['pass_'] for q in checks),checks
    # All original exterior ground, lower entrances and level-2 opening
    # probes are re-executed *after* adding the bounded level-1 sculpture.
    new=[]
    for i in range(g.BAYS):
        ss=i*g.PITCH
        p0=g.walk_point(ss,10.);h,loc,*_=ray(p0,(p0[0],p0[1],-1.))
        ground=bool(h and -.54<=loc.z<=-.40)
        low=not ray(g.map_oval(ss,1.4,1.8),g.map_oval(ss,-3.4,1.8))[0]
        zz=g.LEVELS[2]['z']+1.8
        upper=not ray(g.map_oval(ss,1.4,zz),g.map_oval(ss,-3.4,zz))[0]
        new.append(dict(bay=i,ground=ground,lower_open=low,upper2_open=upper))
    result['post_add_original_walk_and_opening_rays']=new
    save()
    assert all(q['ground'] and q['lower_open'] and q['upper2_open'] for q in new),new
    return result
