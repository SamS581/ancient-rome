#!/usr/bin/env python3
"""Deterministic bounded vertex-cluster reduction of CC0 SMK KAS644 cast.
Original source is not distributed here; fetch and verify published SHA1.
No smoothing/restoration/reconstruction; metric scale uses collection height.
"""
import hashlib,json,pathlib,struct,sys
import numpy as np
SHA1='42fac68374d4f76dd805418d14e74b1a44543263'
SIZE=75277584
CELL=.55  # STL internal unit, approximately 8.13 mm at catalogue scale
DT=np.dtype([('n','<f4',(3,)),('v','<f4',(3,3)),('a','<u2')])

def reduce(path,out):
    sha=hashlib.sha1();sha256=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):
            sha.update(chunk);sha256.update(chunk)
    assert sha.hexdigest()==SHA1 and path.stat().st_size==SIZE
    with path.open('rb') as f:f.seek(80);nt=struct.unpack('<I',f.read(4))[0]
    a=np.memmap(path,dtype=DT,offset=84,mode='r',shape=(nt,))
    lo=a['v'].min(axis=(0,1)).astype('d');hi=a['v'].max(axis=(0,1)).astype('d')
    extent=hi-lo;shape=tuple(np.floor(extent/CELL).astype(int)+1);n=int(np.prod(shape));scale=1.92/extent[2]
    s=np.zeros((n,3),dtype='d');count=np.zeros(n,dtype=np.int32)
    def ids(v):
        q=np.floor((v-lo)/CELL).astype('int64')
        return (q[:,0]*shape[1]+q[:,1])*shape[2]+q[:,2]
    for i in range(0,nt,50000):
        v=a['v'][i:i+50000].reshape(-1,3);k=ids(v);np.add.at(count,k,1);np.add.at(s,k,v)
    used=np.flatnonzero(count);means=s[used]/count[used,None];remap=np.full(n,-1,dtype=np.int32);remap[used]=np.arange(len(used));del s,count
    maxe=0.;sum2=0.;sumabs=0.;parts=[];hist=np.zeros(100,dtype=np.int64)
    for i in range(0,nt,50000):
        v=a['v'][i:i+50000].reshape(-1,3);k=remap[ids(v)];err=np.linalg.norm(v-means[k],axis=1)*scale
        maxe=max(maxe,float(err.max()));sum2+=float(np.dot(err,err));sumabs+=float(err.sum());np.add.at(hist,np.minimum((err*10000).astype(int),99),1)
        f=k.reshape(-1,3);good=(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2]);parts.append(f[good])
    faces=np.concatenate(parts);keys=np.sort(faces,axis=1);_,idx=np.unique(keys,axis=0,return_index=True);faces=faces[np.sort(idx)]
    origin=np.array([(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2]])
    vertices=((means-origin)*scale).astype('<f4')
    # align measured base min to zero after clustering (submillimetre translation recorded)
    dz=float(vertices[:,2].min());vertices[:,2]-=dz
    # Do not fabricate holes/fix restoration; remove zero-area triangles only
    p,q,r=vertices[faces[:,0]],vertices[faces[:,1]],vertices[faces[:,2]];area=np.linalg.norm(np.cross(q-p,r-p),axis=1)
    faces=faces[area>1e-12].astype('<i4')
    assert maxe<=np.sqrt(3)*CELL*scale+1e-10
    # Error above measures every original triangle corner against its own cluster representative, not a bidirectional surface metric.
    meta={'source_file':path.name,'source_sha1':SHA1,'source_sha256':sha256.hexdigest(),'source_bytes':SIZE,'source_triangles':nt,'source_bounds':[lo.tolist(),hi.tolist()],'catalogue_height_m':1.92,'catalogue_width_m':.805,'catalogue_depth_m':.54,'scale_m_per_stl_unit':scale,'voxel_size_m':CELL*scale,'base_shift_m':dz,'vertices':len(vertices),'triangles':len(faces),'bounds_m':[vertices.min(0).tolist(),vertices.max(0).tolist()],'all_source_triangle_corner_count':nt*3,'cluster_corner_error_rms_m':(sum2/(nt*3))**.5,'cluster_corner_error_mean_m':sumabs/(nt*3),'cluster_corner_error_max_m':maxe,'cluster_corner_error_p95_upper_m':(np.searchsorted(np.cumsum(hist),.95*nt*3)+1)/10000,'quantization_bound_m':np.sqrt(3)*CELL*scale,'source_license':'CC0 1.0; Statens Museum for Kunst digitization of historical plaster cast','source_front':'negative Y (geometry projection), source Z-up','source_error_scope':'corresponding nearest cluster representative of every source triangle corner, before documented tiny base translation; not independent surface Hausdorff'}
    np.savez_compressed(out,vertices=vertices,faces=faces)
    out.with_suffix('.json').write_text(json.dumps(meta,indent=2)+'\n');print(json.dumps(meta,indent=2))
if __name__=='__main__':reduce(pathlib.Path(sys.argv[1]),pathlib.Path(sys.argv[2]))
