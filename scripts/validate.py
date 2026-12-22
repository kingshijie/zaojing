"""Independent check of an already saved .blend in background Blender.
The counts below come from mesh datablocks and the active scene, not from construction loops.
"""
import bpy,numpy as np,sys,os,math,time,csv,json,collections,hashlib
from pathlib import Path
path=Path(bpy.data.filepath)
folder=Path(os.getenv('LF_REPORT','wip/audit'))
folder.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(Path(__file__).resolve().parent))
s=bpy.context.scene
s.frame_set(1)
bpy.context.view_layer.update()
log={'file':path.name, 'Blender':bpy.app.version_string}
def check(k,b):
    log.setdefault('checks',{})[k]=bool(b)
    if not b:print("CHECK_FAILED",k)
obs=list(s.objects)
geo=[o for o in obs if o.type=='MESH']
uni={o.data for o in geo}
def triangles(m):return len(m.loops)-2*len(m.polygons)
def stats(c):
    return {'mesh_objects_or_datablocks':len(c),'vertices':sum(len(o.vertices)for o in c),'faces':sum(len(o.polygons) for o in c),'triangles':sum(triangles(o)for o in c)}
log['scene_objects']=len(obs)
log['collections']=len(bpy.data.collections)
log['materials']=len(bpy.data.materials)
log['instances_expanded']=stats([o.data for o in geo])
log['unique_mesh']=stats(uni)
print('COUNTS',log['instances_expanded'],log['unique_mesh'],flush=True)
def coords(me):
    co=np.empty((len(me.vertices),3),np.float32);me.vertices.foreach_get('co',co.ravel())
    return co
def world(ob):
    a=np.float32(ob.matrix_world);return coords(ob.data)@a[:3,:3].T+a[:3,3][None,:]
def dump(v):return [round(float(q),6)for q in v]
def dim(arr):return {'min':dump(arr.min(0)),'max':dump(arr.max(0)),'span':dump(np.ptp(arr,axis=0))}
def bbox(g):
    return np.array([o.matrix_world @ __import__('mathutils').Vector(v)for o in g if o.type=='MESH'for v in o.bound_box],dtype='f')
def vertices(g):return np.concatenate([world(o)for o in g if o.type=='MESH'],axis=0)
def extreme(g):
    a=[];b=[]
    for k in g:
        if k.type!='MESH':continue
        v=world(k);a.append(v.min(0));b.append(v.max(0))
    return np.array((np.min(a,0),np.max(b,0)))
def cleankeys(c):return sorted(c.keys())
log['library_dependencies']=[l.filepath for l in bpy.data.libraries]
log['source_images']=[im.filepath for im in bpy.data.images if im.source in ('FILE','TILED','SEQUENCE','MOVIE')]
log['textures_via_images']=sum(sum(nd.type=='TEX_IMAGE' for nd in m.node_tree.nodes) for m in bpy.data.materials if m.node_tree is not None)
log['embedded_texts']=[d.name for d in bpy.data.texts]
log['renderer']=s.render.engine
log['pixels']=[s.render.resolution_x,s.render.resolution_y]
log['depth']=s.render.image_settings.color_depth
log['sample_limit']=s.cycles.samples;log['adaptive_threshold']=round(s.cycles.adaptive_threshold,5)
log['views']=sorted([dict(id=int(k.get('视点号',0)),label=k.name,ratio=round(k.get('比例',1),6),mm=round(k.data.lens,3),position=dump(k.matrix_world.translation))for k in obs if k.type=='CAMERA'],key=lambda d:d['id'])
check('camera_and_Cycles',bool(s.camera)and s.render.engine=='CYCLES' and log['pixels']==[4096,4096])
check('self_contained',not(log['library_dependencies'] or log['source_images']))
check('no_image_boards',log['textures_via_images']==0)
check('materialized_mesh',all(len(m.materials)for m in uni))
check('valid_coordinates',all(len(m.polygons)>0 and np.all(np.isfinite(coords(m))) for m in uni))
check('camera_frame_markers',len(s.timeline_markers)==len(log['views']) and all(m.camera for m in s.timeline_markers))
check('metres',s.unit_settings.system=='METRIC' and s.unit_settings.scale_length==1)
log['world_m']=dim(extreme(geo))
for group in s.collection.children:
    if group.name.startswith('00'):continue
    log.setdefault('envelopes_m',{})[group.name]=dim(extreme(group.all_objects))
    if group.name.startswith('天宫'):
        log['levels']={l.name:dim(extreme(l.all_objects))for l in group.children}
check('six_tiers',len(log.get('levels',{}))==6)
print('ENVELOPES',log.get('envelopes_m'),flush=True)
houses=sorted([ob for ob in obs if ob.get('type')=='阁亭'],key=lambda o:(o['层'],o['编号']))
log['pavilion_count']=len(houses)
rows=[]
for layer in (1,2,3,5):
    hs=[o for o in houses if o['层']==layer]
    counts=dict(collections.Counter(h['形制']for h in hs))
    bounds=[]
    for ob in hs:
        v=vertices(ob.children_recursive)
        a=np.float32(ob.matrix_world);b=v-a[:3,3]
        co=b@(a[:3,:3]/np.linalg.norm(a[:3,:3],axis=0))
        xy=np.linalg.norm(v[:,:2],axis=1)
        rows.append([ob.name,layer,ob['编号'],ob['形制'],ob['相角'],round(math.hypot(a[0,3],a[1,3]),5),round(float(a[2,3]),5),*dump(np.ptp(co,0)),round(float(v[:,2].max()),6),len(ob.children_recursive)])
        bounds.append([v[:,2].min(),v[:,2].max(),xy.min(),xy.max()])
    b=np.array(bounds)
    ts=[float(b[:,0].min()),float(b[:,1].max()),float(b[:,2].min()),float(b[:,3].max())] if len(b) else []
    log.setdefault('pavilions',{})[str(layer)]={'count':len(hs),'composition':counts,'zmin_zmax_rmin_rmax_m':dump(ts)}
    if len(b):print('PAVILIONS',layer,len(hs),counts,dump(ts),[round(float(a),4) for a in b[:,1]])
    check('unique_houses_L'+str(layer),len(set(m['编号'] for m in hs))==len(hs)=={1:32,2:16,3:16,5:4}[layer])
check('consistent_house_spans',all(r[7]<.616 and r[8]<.6 and r[9]<.69 for r in rows))
check('pavilions_68',len(houses)==68 and all(len(ob.children)>=3 for ob in houses))
with (folder/'pavilions.csv').open('w',encoding='utf-8-sig',newline='')as f:
    w=csv.writer(f);w.writerow(['Blender对象','层','序号','形制（按图推定）','环向角(度)','定位半径(m)','落脚标高(m)','开间方向包络(m)','进深方向包络(m)','构件总高(m)','最高点Z(m)','子对象数']);w.writerows(rows)
# Linear projection on each suspension's three local axes bounds entire faces too.
# This includes the circular pedestals. Positive values prove there is a gap.
# A zero/negative result would need a detailed surface intersection study.
from mathutils import Vector
from mathutils.bvhtree import BVHTree
supports=[k for k in geo if '连接' in k and '节点序号' in k]
lumber=sorted([k for k in geo if '卯口' in k],key=lambda k:k['节点序号'])
check('16_two_stage_straps',len(supports)==16 and len([k for k in supports if k['连接']=='三接二'])==8)
check('8_mortises',len(lumber)==8)
shaft_boxes=[]
for hanger in supports:
    xyz=world(hanger);centre=xyz.mean(0)
    angle=math.atan2(centre[0],-centre[1])
    co=math.cos(angle);si=math.sin(angle)
    axes=np.array([[si,-co,0.],[co,si,0.],[0.,0.,1.]])
    vr=xyz@axes.T
    shaft_boxes.append((vr.min(0),vr.max(0),axes))
    log.setdefault('suspensions',[]).append({'name':hanger.name,'centre':dump(centre),'dimensions_m':dump(np.ptp(vr,0)),'azimuth':round(math.degrees(angle)%360,3)})
if len(shaft_boxes):
    azimuths=np.sort([round(c['azimuth'],2)%360 for c in log['suspensions']])
    check('shaft_spacing_and_diameter',len(shaft_boxes)==16 and np.allclose(azimuths,np.arange(16)*22.5,atol=.01) and all(abs((l[0]+h[0])*.5-1.70)<.00025 for l,h,m in shaft_boxes))
# Upper shoulder, timber, and bottom fillet are distinct solids.
mouldings=[k for k in geo if k.name.startswith('算桯下口')]
for timber in lumber:
    import bmesh
    me=timber.data;bm=bmesh.new();bm.from_mesh(me)
    good=all(e.is_manifold for e in bm.edges)
    wind=all(e.is_contiguous for e in bm.edges)
    bv=BVHTree.FromBMesh(bm)
    def passes(dx,dy):
        pt=Vector((dx,-1.70-dy,1.691))
        return bv.ray_cast(pt,Vector((0,0,-1)),.37)[0] is None
    hole=all(passes(dx,dy)for dx in (-.00992,0,.00992)for dy in (-.02492,0,.02492))
    rim=all(not passes(dx,dy)for dx,dy in [(-.0101,0),(.0101,0),(0,-.0251),(0,.0251)])
    # Verify the outer moulding has not closed the hole.
    trim_open=True
    for dx,dy in [(0,0),(-.009,-.023),(-.009,.023),(.009,-.023),(.009,.023)]:
        pt=timber.matrix_world@Vector((dx,-1.70+dy,1.493))
        for mould in mouldings:
            inv=mould.matrix_world.inverted()
            res=mould.ray_cast(inv@pt,inv.to_3x3()@Vector((0,0,-1)),distance=.091)
            if res[0]:trim_open=False
    bm.free()
    node=timber['节点序号']
    test={'closed':good,'consistent_orientation':wind,'through':hole,'rim':rim,'trim_clear':trim_open}
    log.setdefault('mortises',{})[timber.name]=test
    check('mortise_%02d'%node,all(test.values()))
from check_channels import verify
log['strap_clearance']=verify(obs,full=True)
log['clearance_meshes']=sum(1 for ob in geo if '推定暗槽' in ob)
for item,res in log['strap_clearance'].items():
    check('unblocked_'+item, res['tests']>0 and not (res['collision'] or res['bore_occlusion']))
print('BORE_AUDIT',log['clearance_meshes'],sum(v['tests']for v in log['strap_clearance'].values()),{k:v for k,v in log['strap_clearance'].items()if v['collision']or v['bore_occlusion']},flush=True)
check('pigment_on_all_painted_meshes',all(('pigment'in me.color_attributes)for me in uni if any(any(n.type=='VERTEX_COLOR'for n in ma.node_tree.nodes)for ma in me.materials if ma.node_tree and ma.name.split(' · ')[0]in ('scan','scld','sgold','sky','cloudblue'))))
check('no_conjectural_extra_statues',not any('小像'in o.name for o in geo))
log['corner_colonnades']=len([o for o in geo if '方井转角廊 · 戗脊' in o.name])
check('paired_mitres',log['corner_colonnades']==8)
log['ruyi']=dict(collections.Counter(k['面'] for k in obs if '斗栱'in k and '面'in k))
check('80_80',log['ruyi']=={'内':80,'外':80})
panels=[k for k in geo if '取样索引'in k]
log['painted_bays']=len(panels)
log['painted_bay_samples']=len(set(k['取样索引']for k in panels))
check('panels_20',len(panels)==20 and all(len(k.data.vertices)>100 for k in panels))
coffers=[o for o in geo if '圆光井心' in o.name and '彩绘' in o.name]
if coffers:
    locs=np.array([v.matrix_world.translation for v in coffers])
    print('CELLS',len(coffers),dim(locs),np.abs(locs[:,0]).min())
    log['coffers']={'xy_centres':dim(locs),'count':len(coffers)}
    check('coffer_spacing',np.abs(locs[:,0]).min()>2.16 and len(np.unique(locs.round(2),axis=0))==28)
else:check('coffer_spacing',False)
statues=[o for o in obs if o.get('类型')=='力士']
check('guardians_4',len(statues)==4)
for guardian in sorted(statues,key=lambda o:o.name):
    parts=guardian.children_recursive
    hands=vertices([o for o in parts if '托掌' in o.name])
    underside=next(o for o in geo if '内圆外方蓝地衬木' in o.name)
    ceiling=float(extreme([underside])[0,2])
    ring=next(o for o in geo if o.name.startswith('内外圈梁 · 金线'))
    topwood=world(ring)
    rr=np.linalg.norm(topwood[:,:2],axis=1)
    lipz=float(topwood[rr>2.,2].min());lipr=float(rr.max())
    hi=hands[hands[:,2]>lipz-.0021];r=np.linalg.norm(hi[:,:2],axis=1)if len(hi)else [0]
    d=dim(extreme(parts));d['hand_z_max']=round(float(hands[:,2].max()),6);d['hand_above_ring_R_min']=round(float(min(r)),6)
    log.setdefault('guardians',{})[guardian.name]=d
    inv=np.float32(guardian.matrix_world.inverted())
    hv=hands@inv[:3,:3].T+inv[:3,3]
    check('paired_hands_'+guardian.name,float(hv[:,2].min())>.292 and float(hv[:,2].min())<.414 and np.any(hv[:,2]>.944) and d['span'][2]>1.071 and d['span'][2]<1.086)
    gauntlets=vertices([o for o in parts if '腕甲' in o.name])
    av=gauntlets@inv[:3,:3].T+inv[:3,3]
    for label,hh,aa in [('up',hv[hv[:,2]>.819],av[av[:,2]>.816]),('down',hv[hv[:,2]<.71],av[av[:,2]<.71])]:
        from mathutils.kdtree import KDTree
        kd=KDTree(len(aa))
        for j,p in enumerate(aa):kd.insert(p,j)
        kd.balance()
        dist=min(kd.find(p)[2] for p in hh)
        d[label+'_to_cuff_mm']=round(dist*1000.,3)
        check('wrist_'+label+'_'+guardian.name,dist<.02)

    print('STATUE',guardian.name,d)
    d['beam_outer_radius']=round(lipr,6);d['ceiling_z']=round(ceiling,6)
    d['clearance_at_ring_mm']=round(1000*(d['hand_above_ring_R_min']-lipr),3)
    check('hand_reaches_'+guardian.name, d['hand_above_ring_R_min']>lipr+.0002 and abs(d['hand_z_max']-ceiling)<.0029)
log['stars']=sum(k.get('星数',0)for k in obs)
log['segments']=sum(k.get('连线数',0)for k in obs)
print("GROUPS",log["ruyi"],log['painted_bays'],log['stars'],log['segments'])
check('star_count_1420',log['stars']==1420)
check('stars_mesh',all(len(o.data.vertices)>o.get('星数',0)*8 for o in geo if o.get('星数',0)>0))
print('CHECKS',sum(log['checks'].values()),'/',len(log['checks']))
log['validation_result']=all(log['checks'].values())
log['SHA256']=hashlib.file_digest(path.open('rb'),'sha256').hexdigest()
(folder/'scene-audit.json').write_text(json.dumps(log,ensure_ascii=False,indent=2)+'\n')
if os.getenv("LF_STRICT")=='1':
    assert log['validation_result'],[k for k,v in log['checks'].items()if not v]

