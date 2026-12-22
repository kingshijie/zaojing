"""Test that no wood, clay, paint or relief surface cuts across either run of straps."""
import bpy,numpy as np,math
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from collections import defaultdict
def bounds(o):
    inv=np.array(o.matrix_world)
    corners=np.array(o.bound_box)
    p=corners@inv[:3,:3].T+inv[:3,3]
    return p.min(0),p.max(0)
def verify(obs,full=True):
    group=[o for o in obs if o.type=='MESH' and '连接'in o]
    targets=[o for o in obs if o.type=='MESH'and '连接'not in o and not o.name.startswith('隐蔽承肩')]
    ss={o.name:{'tests':0,'collision':[],'bore_occlusion':[]}for o in group}
    bv={}
    # BVH reports intersection of the exact faces. Supplement with axial rays to detect a solid enveloping a strap.
    def world_bvh(o):
        import bmesh
        bm=bmesh.new();bm.from_mesh(o.data);bm.transform(o.matrix_world)
        tree=BVHTree.FromBMesh(bm);bm.free()
        return tree
    graph=bpy.context.evaluated_depsgraph_get()
    for o in group:
        t=world_bvh(o)
        mi,ma=bounds(o)
        mat=o.matrix_world
        z=np.array(o.bound_box)[:,2]
        rays=[mat@Vector((x,y,float(max(z))-.00005))for x in [.0,.00893,-.00893]for y in [.0,.02291,-.02291]]
        dist=float(z.max()-z.min())-.00010
        bv[o.name]=t,mi,ma,rays,dist
    for target in targets:
        tmin,tmax=bounds(target)
        candidate=[]
        for name,(tree,mi,ma,rays,d)in bv.items():
            if np.all(tmin<ma)and np.all(tmax>mi):candidate.append(name)
        if not candidate:continue
        inv=target.matrix_world.inverted()
        corners=np.array(target.bound_box)
        mivec,mavec=corners.min(0),corners.max(0)
        test=[]
        for name in candidate:
            mat=inv@groupobj(group,name).matrix_world
            co=np.array([mat@Vector(p) for p in groupobj(group,name).bound_box])
            if np.all(mivec<co.max(0)) and np.all(mavec>co.min(0)):test.append(name)
        if not test:continue
        tree=world_bvh(target) if full else None
        for name in test:
            t,mi,ma,rays,d=bv[name]
            ss[name]['tests']+=1
            if tree and tree.overlap(t):ss[name]['collision'].append(target.name)
            axis=inv.to_3x3()@Vector((0.,0.,-1.))
            if any(target.ray_cast(inv@p,axis,distance=d*axis.length)[0] for p in rays):ss[name]['bore_occlusion'].append(target.name)
        del tree
    return ss
def groupobj(g,n):
    return next(o for o in g if o.name==n)
if __name__=='__main__':
    out=verify(list(bpy.context.scene.objects))
    print('HANGING',out,flush=True)

