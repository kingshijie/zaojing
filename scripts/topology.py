"""Check independent mesh islands. Orient closed solids outwards, retaining open polychromy surfaces."""
import os,bpy,time,json
import numpy as np
from pathlib import Path
def array(c,name,k=1,d='i'):
    a=np.empty(len(c)*k,d)
    c.foreach_get(name,a)
    return a if k==1 else a.reshape(-1,k)
def components(n,edges):
    # Hook one root below the other and compress all paths. Never merge coincident islands.
    lab=np.arange(n,dtype='i')
    p,q=edges.T
    while len(p):
        u,v=lab[p],lab[q]
        use=u!=v
        if not use.any():break
        lo=np.minimum(u[use],v[use]);hi=np.maximum(u[use],v[use])
        np.minimum.at(lab,hi,lo)
        while True:
            k=lab[lab]
            if np.array_equal(lab,k):break
            lab=k
        p=p[use];q=q[use]
    return np.unique(lab,return_inverse=True)
def analyze(m,orient=False):
    n=len(m.vertices)
    e=array(m.edges,'vertices',2)
    ids=array(m.loops,'edge_index')
    count=np.bincount(ids,minlength=len(e))
    free=(count==0)
    open_edge=(count==1)
    extra=count>2
    vert=array(m.loops,'vertex_index')
    direct=e[ids,0]==vert
    reverse=np.bincount(ids[direct],minlength=len(e))
    wrong=(count==2)&(reverse!=1)
    co=array(m.vertices,'co',3,'f')
    lengths=np.linalg.norm(co[e[:,0]]-co[e[:,1]],axis=1)
    areas=array(m.polygons,'area',d='f')
    output=dict(mesh=m.name,vertices=n,faces=len(m.polygons),open_edges=int(open_edge.sum()),
                multi_face_edges=int(extra.sum()),loose_edges=int(free.sum()),wrong_orientation=int(wrong.sum()),
                zero_length=int(np.sum(lengths<1.e-8)),zero_area=int(np.sum(areas<1.e-14)),negative=0,closed=0,components=0)
    # Isolated surface meshes cannot have negative closed volumes. They still get the boundary checks above.
    if (len(m.color_attributes) and len(m.vertices)>40000 and open_edge.any()) or (n>80000 and open_edge.sum()>300):
        output['surface']=True
        return output
    comp,lab=components(n,e)
    opened=np.zeros(len(comp),bool)
    opened[lab[e[(count!=2)|wrong,0]]]=True
    output['components']=len(comp);output['closed']=int(np.sum(~opened))
    if opened.all():return output
    tri=array(m.loop_triangles,'vertices',3)
    island=lab[tri[:,0]]
    # Double precision to avoid instability for small carved and individually rotated details.
    o=co[comp[island]]
    a,b,c=(co[tri[:,j]].astype('f8')-o for j in range(3))
    signed=np.einsum('ij,ij->i',a,np.cross(b,c))
    volume=np.bincount(island,weights=signed,minlength=len(comp))/6.
    neg=(~opened)&(volume< -1.e-15)
    output['negative']=int(neg.sum())
    if neg.any():
        output['negative_litres']=round(float(-volume[neg].sum()*1000),9)
        if orient:
            import bmesh
            mirror=neg[lab[vert[array(m.polygons,'loop_start')]]]
            bm=bmesh.new();bm.from_mesh(m)
            bm.faces.ensure_lookup_table()
            bmesh.ops.reverse_faces(bm,faces=[bm.faces[int(k)] for k in np.where(mirror)[0]])
            bm.to_mesh(m);bm.free()
            m.update()
    return output
def work(orient=False,report=None):
    t=time.time()
    results=[]
    unique={o.data for o in bpy.context.scene.objects if o.type=='MESH'}
    for me in sorted(unique,key=lambda m:len(m.vertices)):
        results.append(analyze(me,orient=orient))
    keys=['open_edges','multi_face_edges','loose_edges','wrong_orientation','zero_length','zero_area','negative','closed','components']
    for key in keys:
        sel=sorted([r for r in results if r[key]],key=lambda d:d[key],reverse=True)
        if sel:print('Topology',key,len(sel),sum(r[key] for r in sel),[(r['mesh'],r[key]) for r in sel[:7]],flush=True)
    if report:Path(report).write_text(json.dumps(results,ensure_ascii=False,indent=1))
    print('Topology checked',len(results),'meshes',round(time.time()-t,2),flush=True)
    return results
if __name__=='__main__':
    work(orient=bool(os.getenv('LF_CLEAN')),report=os.getenv('LF_TOPO','wip/topology.json'))

