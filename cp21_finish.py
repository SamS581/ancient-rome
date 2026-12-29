"""Source-informed material articulation, separate optional CP21.
Actual marble/plaster material analogues CC0; not ancient color or wear.
"""
import cp20_access as access
import cp17_cavea as c
import geometry as g
import math,json,hashlib
from pathlib import Path

class FinishBuilder(access.AccessBuilder):
    active_label=''
    podium=False
    def split(self,*args,**kwargs):
        self.active_label=kwargs.get('label','')
        try:return super().split(*args,**kwargs)
        finally:self.active_label=''
    def block(self,t0,t1,q0,q1,z0,z1,mat,bevel=.005,gap=.002):
        label=self.active_label
        if mat.startswith('cavea_marble_') and mat[-1].isdigit():
            n=mat[-1]
            if self.podium:mat='cavea_marble_podium_'+n
            elif label=='seat_blocks':mat='cavea_marble_seat_'+n
            elif t1-t0<=access.SIDE+.0001 and any(
                    abs(z0-(access.portal(row)[1]-.1))<.0001 for row in access.LEVELS):
                # Recessed public circulation side cheek/wall only.
                row=min(access.LEVELS,key=lambda j:abs(z0-(access.portal(j)[1]-.1)))
                mat='cavea_plaster_'+str(row)
            elif q0>=c.TOP_Q-.05 and z0>c.TOP_Z+2.5:mat='cavea_marble_trim_'+n
            else:mat='cavea_marble_step_'+n
        if mat=='cavea_core' and not self.podium:
            if t1-t0<=access.SIDE+.0001 and any(
                    abs(z0-(access.portal(row)[1]-.1))<.0001 for row in access.LEVELS):
                row=min(access.LEVELS,key=lambda j:abs(z0-(access.portal(j)[1]-.1)))
                mat='cavea_plaster_'+str(row)
        return super().block(t0,t1,q0,q1,z0,z1,mat,bevel,gap)
    def gates_and_podium(self):
        self.podium=True
        try:super().gates_and_podium()
        finally:self.podium=False
        # Surviving fragments confirm marble cornices/cladding. Exact
        # profile not demonstrated; plain shallow physical boundary bands.
        for lo,hi in ((c.GATE_HALF,math.pi-c.GATE_HALF),(math.pi+c.GATE_HALF,g.TAU-c.GATE_HALF)):
            top=c.ARENA_Z+c.PODIUM_HEIGHT
            for z0,z1,front in [(c.ARENA_Z+.04,c.ARENA_Z+.15,-.08),
                               (top-.24,top-.12,-.075),(top-.12,top-.055,-.115)]:
                # Individual arc blocks, bounded projection from wall.
                n=180
                for i in range(n):
                    a=lo+(hi-lo)*i/n;b=lo+(hi-lo)*(i+1)/n
                    super().block(a,b,front,.025,z0,z1,'cavea_marble_trim_2',.003,.001)
                    self.count['source_informed_podium_cornice_pieces']+=1
    def cavea(self):
        super().cavea()
        # Taylor/Cresy observed former marble front on brick/tile wall.
        # Physical cladding attached to existing wall, preserving all
        # doorway gaps. Panel course heights/joints inferred.
        q=c.TOP_Q;z=c.TOP_Z
        for i in range(access.UPPER_OPENINGS):
            center=g.TAU*i/access.UPPER_OPENINGS;a=center+access.UPPER_HALF;b=center+g.TAU/access.UPPER_OPENINGS-access.UPPER_HALF
            for j in range(5):
                lo=z+.035+j*.91;hi=lo+.91
                n=15 if j%2 else 16
                for k in range(n):
                    t0=a+(b-a)*k/n;t1=a+(b-a)*(k+1)/n
                    super().block(t0,t1,q-.035,q+.008,lo,hi,'cavea_marble_wall_'+str((i+j+k)%5),.003,.002)
                    self.count['source_informed_upper_wall_marble_panels']+=1
            # Over aperture itself only above source-supported lintel.
            a=center-access.UPPER_HALF;b=center+access.UPPER_HALF
            for j in range(2):
                lo=z+2.755+j*.90
                super().block(a,b,q-.035,q+.008,lo,lo+.90,'cavea_marble_wall_'+str((i+j)%5),.003,.002)
                self.count['source_informed_upper_wall_marble_panels']+=1
            # Plain shallow cornice above door; no guessed sculpture.
            super().block(a-.002,b+.002,q-.078,q+.012,z+2.755,z+2.875,'cavea_marble_trim_1',.003,.001)
            self.count['source_informed_upper_door_cornices']+=1

def build():
    old=access.AccessBuilder;access.AccessBuilder=FinishBuilder
    try:m,q=access.build()
    finally:access.AccessBuilder=old
    q['source_finish_hypothesis']=True
    q['exact_ancient_appearance_claim']=False
    return m,q

def load_materials():
    import bpy
    root=Path(__file__).parent/'assets/cp21-material'
    manifest=json.loads((root/'manifest.json').read_text());out={}
    for f,s in manifest['maps'].items():
        p=root/f;data=p.read_bytes()
        assert hashlib.sha256(data).hexdigest()==s['sha256'] and hashlib.md5(data).hexdigest()==s['md5']
        im=bpy.data.images.load(str(p),check_existing=True);im.colorspace_settings.name=s['colorspace'];out[f]=im
    return out

def make_material(name,imgs,oldmarble):
    import bpy
    mat=bpy.data.materials.new(name);mat.use_nodes=True;n=mat.node_tree.nodes;l=mat.node_tree.links;n.clear()
    def N(k):return n.new(k)
    p=N('ShaderNodeBsdfPrincipled');o=N('ShaderNodeOutputMaterial');l.new(p.outputs['BSDF'],o.inputs['Surface'])
    coords=N('ShaderNodeTexCoord')
    def tex(im,scale,phase=0.):
        sc=N('ShaderNodeVectorMath');sc.operation='SCALE';sc.inputs['Scale'].default_value=scale;l.new(coords.outputs['Object'],sc.inputs[0])
        shift=N('ShaderNodeVectorMath');shift.operation='ADD';shift.inputs[1].default_value=(phase,phase*.71,phase*1.11);l.new(sc.outputs[0],shift.inputs[0])
        t=N('ShaderNodeTexImage');t.image=im;t.projection='BOX';t.projection_blend=.12;l.new(shift.outputs[0],t.inputs['Vector']);return t
    def mix(a,b,f,mode='MIX'):
        v=N('ShaderNodeMixRGB');v.blend_type=mode
        if isinstance(f,(float,int)):v.inputs[0].default_value=f
        else:l.new(f,v.inputs[0])
        for x,sock in ((a,v.inputs[1]),(b,v.inputs[2])):
            if isinstance(x,tuple):sock.default_value=x
            else:l.new(x,sock)
        return v.outputs[0]
    def remap(x,a,b):
        m=N('ShaderNodeMapRange');m.inputs['From Min'].default_value=0;m.inputs['From Max'].default_value=1;m.inputs['To Min'].default_value=a;m.inputs['To Max'].default_value=b;l.new(x,m.inputs['Value']);return m.outputs['Result']
    def bump(h,scale,strength):
        b=N('ShaderNodeBump');b.inputs['Distance'].default_value=scale;b.inputs['Strength'].default_value=strength;l.new(h,b.inputs['Height']);l.new(b.outputs['Normal'],p.inputs['Normal'])
    if name.startswith('cavea_plaster_'):
        row=int(name.rsplit('_',1)[1]);z=access.portal(row)[1]
        diff=tex(imgs['plaster-diff.jpg'],1/3);h=tex(imgs['plaster-disp.jpg'],1/3);r=tex(imgs['plaster-rough.jpg'],1/3)
        pos=N('ShaderNodeSeparateXYZ');l.new(coords.outputs['Object'],pos.inputs[0])
        # Documentary white/red circulation plaster, not measured hue or
        # boundary. Inferred low terracotta pigment dado at 0.82m.
        mask=N('ShaderNodeMath');mask.operation='LESS_THAN';mask.inputs[1].default_value=z+.82;l.new(pos.outputs['Z'],mask.inputs[0])
        white=mix((.67,.61,.49,1),diff.outputs['Color'],.30)
        red=mix((.31,.085,.045,1),diff.outputs['Color'],.23)
        l.new(mix(white,red,mask.outputs[0]),p.inputs['Base Color'])
        l.new(remap(r.outputs['Color'],.67,.91),p.inputs['Roughness']);bump(h.outputs['Color'],.004,.48)
    else:
        ix=int(name[-1]);shade=(.79,.91,1.,1.06,1.15)[ix]
        # Actual geological mineral color and porosity, not geological
        # crags. Relief attenuated to sub-mm suitable for cut seat faces.
        d=tex(imgs['marble-diff.jpg'],.5,.239*ix);h=tex(imgs['marble-disp.jpg'],.5,.239*ix);r=tex(imgs['marble-rough.jpg'],.5,.239*ix)
        v=tex(oldmarble,.83,.173*ix)
        base=(.58*shade,.52*shade,.43*shade,1)
        mineral=mix(base,d.outputs['Color'],.48)
        col=mix(mineral,v.outputs['Color'],.17)
        # Distinct physical face finish: horizontal walking/seat faces
        # smoothed by use versus less polished vertical risers. Broad
        # contrast inferred, never claimed measured Roman appearance.
        if any(x in name for x in ('_seat_','_step_')):
            geom=N('ShaderNodeNewGeometry');sep=N('ShaderNodeSeparateXYZ');l.new(geom.outputs['True Normal'],sep.inputs[0])
            absz=N('ShaderNodeMath');absz.operation='ABSOLUTE';l.new(sep.outputs['Z'],absz.inputs[0])
            darker=mix(col,(.68,.65,.60,1),1.,'MULTIPLY')
            col=mix(darker,col,absz.outputs[0])
        if '_podium_' in name or '_trim_' in name:
            col=mix(col,v.outputs['Color'],.25)
        l.new(col,p.inputs['Base Color'])
        l.new(remap(r.outputs['Color'],.42,.67),p.inputs['Roughness'])
        bump(h.outputs['Color'],.0008,.35)
    mat.diffuse_color=(.58,.51,.44,1)
    return mat
