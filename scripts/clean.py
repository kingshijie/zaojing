"""Repair degenerate construction corners, without welding unrelated tenons or closed rings."""
from topology import *
import bmesh
def fix_small(me):
    # Automated cleanup is limited to measured zero-length edges or truly zero-area faces.
    # No merge by distance over unrelated parts.
    edges=array(me.edges,'vertices',2)
    co=array(me.vertices,'co',3,'f')
    ls=np.linalg.norm(co[edges[:,0]]-co[edges[:,1]],axis=1)
    bad=np.where(ls<1.e-8)[0]
    small=np.where(array(me.polygons,'area',d='f')<1.e-14)[0]
    if not (len(bad) or len(small) or me.name.startswith('小木作 · 云牙')):return False
    bm=bmesh.new();bm.from_mesh(me)
    if len(bad):
        bm.edges.ensure_lookup_table()
        bmesh.ops.dissolve_degenerate(bm,dist=1.e-8,edges=[bm.edges[int(i)]for i in bad])
    if len(small):
        # A triangle along a straight run of a plank merely divides its end cap.
        # Dissolve only the diagonal into a valid, coplanar neighbouring triangle.
        tiny=[f for f in bm.faces if f.calc_area()<1.e-14]
        for f in tiny:
            if not f.is_valid:continue
            for e in sorted(f.edges,key=lambda e:e.calc_length(),reverse=True):
                if e.is_manifold and len(f.verts)==3:
                    other=next(q for q in e.link_faces if q!=f)
                    if other.material_index==f.material_index and other.calc_area()>1.e-14:
                        bmesh.ops.dissolve_edges(bm,edges=[e],use_verts=False,use_face_split=False)
                        break
    if me.name.startswith('小木作 · 云牙'):
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(me);bm.free();me.update()
    return True
def polish(verbose=False):
    start=time.time()
    meshes={o.data for o in bpy.context.scene.objects if o.type=='MESH'}
    corrected=0
    for me in meshes:
        if fix_small(me):corrected+=1
        # Mirrored sculptures or a surface of revolution with a reversed section.
        if me.name.startswith(('手 · ','外阳马 · 金边','小木作 · 云牙')):
            analyze(me,orient=True)
    print('CLEAN',len(meshes),corrected,'edge and winding repairs',round(time.time()-start,2),flush=True)
    if verbose:work(False,os.getenv('LF_TOPO','wip/clean.json'))
if __name__=='__main__':polish(True)

