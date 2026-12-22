"""Mill the inferred clearance around the suspension straps. The cutters exist only during build."""
from pathlib import Path
import bpy,math,time,sys,os
import numpy as np
from mathutils import Matrix,Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bore
from geom import *
def can_drill(o):
    return o.name.startswith(('内外圈梁','1 · 分段云枋木胎','第一层 · 承斗通枋','1 · 望板地栿','2 · 望板地栿','二层 · 卷云枋木心','外攒 · 如意 ','02 · 连雕云枋')) or (o.parent and o.parent.get('type')=='阁亭'and o.parent['层']in (1,2) and '小像'not in o.name)
def binfo(me):
    import bmesh
    bm=bmesh.new();bm.from_mesh(me)
    em=0;ew=0
    for e in bm.edges:
        if not e.is_manifold:em+=1
        elif not e.is_contiguous:ew+=1
    val=(em,ew,bm.calc_volume(signed=True))
    bm.free()
    return val
def work(retain=False,show=False):
    scene=bpy.context.scene
    bpy.context.view_layer.update()
    obs=list(scene.objects)
    select=[o for o in obs if can_drill(o)]
    mapping={}
    t0=time.time()
    for hanger,inv,mi,ma in bore.supports(obs):
        for o,to_hanger in bore.crossing(select,inv,mi,ma):
            mapping.setdefault(o,[]).append(hanger)
    def status(*arg):print('BORES',*arg,round(time.time()-t0,2),flush=True)
    status('initial',len(mapping),sum(map(len,mapping.values())))
    proto={}
    for o,links in mapping.items():
        if o.parent:tag='L'+str(o.parent['层'])+' '+o.parent['形制']+' '+o.name.split(' · ')[-1].split('.')[0]
        else:tag=o.name.rsplit(' ',1)[0] if o.name.startswith('外攒') else o.name
        if tag not in proto:proto[tag]=o
    if show:
        for o0 in proto.values():status(o0.name,*binfo(o0.data))
    if os.getenv('LF_INFO'):return
    if os.getenv('LF_REPS'):mapping={o:mapping[o]for o in proto.values()}
    tmp=col('切孔工具')
    tools={}
    mods={}
    for o,hangers in mapping.items():
        hinges=tuple(sorted((h.name for h in hangers)))
        if hinges not in tools:
            b=B()
            for h in hangers:
                v0,v1=min(v[2]for v in h.bound_box),max(v[2]for v in h.bound_box)
                mid=(v0+v1)/2
                mark=b.mark()
                b.box((0,0,mid),(.01988,.04988,v1-v0+.00168),o.data.materials[0])
                b.move(mark,h.matrix_world)
            tool=b.put('贯通切口',tmp)
            tools[hinges]=tool
        mod=o.modifiers.new('暗槽','BOOLEAN');mod.object=tools[hinges];mod.operation='DIFFERENCE'
        mod.solver=os.getenv('LF_SOLVER','MANIFOLD')
        mods[o]=mod
    graph=bpy.context.evaluated_depsgraph_get()
    status('evaluate',len(tools))
    results={}
    for o in mapping:
        result=bpy.data.meshes.new_from_object(o.evaluated_get(graph),preserve_all_data_layers=True,depsgraph=graph)
        results[o]=result
        if show and o in proto.values():status(o.name,'faces',len(o.data.polygons),len(result.polygons),'after',*binfo(result))
    for o,mod in mods.items():
        o.modifiers.remove(mod)
        old=o.data;new=results[o]
        if len(new.polygons)<.83*len(old.polygons) or len(new.polygons)>2.75*len(old.polygons):
            status('inconsistent result',o.name,len(old.polygons),len(new.polygons))
            bpy.data.meshes.remove(new);continue
        if o.parent and ('上檐脊饰'in o.name or '檐瓦与椽头'in o.name):
            # Preserve the re-entrant notch in projections of the cut onto a sloping roof.
            # A fan across such an n-gon can spuriously cover the inner corner of the opening.
            import bmesh
            bm=bmesh.new();bm.from_mesh(new)
            from mathutils.bvhtree import BVHTree
            # Only split the re-entrant cut faces implicated in a real shaft intersection.
            # Triangulating unrelated caps of pierced ridge ornaments can duplicate internal edges.
            bm.faces.ensure_lookup_table()
            bm.transform(o.matrix_world)
            tree=BVHTree.FromBMesh(bm); ids=set()
            for strap in mapping[o]:
                bm2=bmesh.new();bm2.from_mesh(strap.data);bm2.transform(strap.matrix_world)
                ids.update(j for j,k in tree.overlap(BVHTree.FromBMesh(bm2)))
                bm2.free()
            if ids:
                bm.free();bm=bmesh.new();bm.from_mesh(new);bm.faces.ensure_lookup_table()
                ngons=[bm.faces[j]for j in ids if len(bm.faces[j].verts)>4]
                if ngons:bmesh.ops.triangulate(bm,faces=ngons,ngon_method='BEAUTY')
                status('notch',o.name,len(ngons))
                bm.to_mesh(new);new.update()
            bm.free()
        o.data=new
        new.name=old.name.split('.')[0]+' · 避铁'
        o['推定暗槽']='为吊铁让位，隐藏连接推定'
        if not old.users:bpy.data.meshes.remove(old)
    for ob in tools.values():
        old=ob.data;bpy.data.objects.remove(ob,do_unlink=True);bpy.data.meshes.remove(old)
    bpy.data.collections.remove(tmp)
    bpy.context.view_layer.update()
    status('drilled',len(results))
    if show:
        for hanger,inv,mi,ma in bore.supports(obs):
            bad=bore.crossing(list(mapping),inv,mi,ma)
            res=[o.name for o,t in bad]
            if res:status('REMAIN',hanger.name,res)
        status('done')
if __name__=='__main__':
    work(show=True)

