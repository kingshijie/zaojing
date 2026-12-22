"""Inspect the saved file in a fresh Blender session. Never run construction code or alter the file."""
from pathlib import Path
import bpy,os,sys,json,math
from mathutils import Vector
output=Path(os.getenv('LF_REPORT','wip/audit'))
output.mkdir(exist_ok=True,parents=True)
primary=bpy.context.scene
report=dict(file=Path(bpy.data.filepath).name,version=bpy.app.version_string,
            objects=len(bpy.data.objects),materials=len(bpy.data.materials),worlds=len(bpy.data.worlds),
            texts=[t.name for t in bpy.data.texts],cameras=len(bpy.data.cameras),scenes=[],tests={})
def check(k,q):
    report['tests'][k]=bool(q)
    if not q:print('EDITION FAILURE',k,flush=True)
def objects(sc):
    return {o.as_pointer()for o in sc.objects if o.type=='MESH'}
def keys(sc):
    out=[]
    for ob in sc.objects:
        if ob.instance_type=='COLLECTION' and ob.instance_collection:
            out+=list(ob.instance_collection.all_objects)
    return {o.as_pointer()for o in out if o.type=='MESH'}
def vec(v):return [round(i,8)for i in v]
all_objs=objects(primary)
scenes=sorted(bpy.data.scenes,key=lambda k:k['图版号'])
check('Thirty scenes',len(scenes)==30)
check('Startup view',primary==scenes[0] and primary.frame_current==1 and primary.name.startswith('01'))
check('One camera per scene',len({s.camera for s in scenes})==len(scenes)==len(bpy.data.cameras))
check('No external data',not bpy.data.libraries and not any(im.source in ('FILE','TILED','MOVIE','SEQUENCE') for im in bpy.data.images))
check('Internal notes',len(bpy.data.texts)>=2 and any('修复与陈列'in t.as_string() for t in bpy.data.texts))
check('Timeline',len(primary.timeline_markers)==26)
for j,scene in enumerate(scenes,1):
    # Plate cameras are local to their scenes. Matrices cached on load for a scene that
    # has never been evaluated can be the identity, even though location and rotation
    # channels hold the correct transform. Resolve the view layer before reading it.
    if j>=27:
        if bpy.context.window:bpy.context.window.scene=scene
        scene.frame_set(1)
        scene.view_layers[0].update()
    cam=scene.camera; r=scene.render;ct=scene.cycles
    prefix='%02d '%j
    check(prefix+'Index',scene['图版号']==j and scene.name.startswith(prefix) and cam['视点号']==j and cam in list(scene.objects))
    check(prefix+'Evaluated camera',cam.parent is None and cam.location.length>.01
          and (cam.matrix_world.translation-cam.location).length<.000001
          and max(abs(u-v)for a,b in zip(cam.matrix_world,cam.matrix_basis) for u,v in zip(a,b))<.000001
          and abs(cam.matrix_world.to_3x3().determinant()-1)<.000001)
    check(prefix+'Output',r.filepath=='//renders/Longfu_%02d'%j and r.image_settings.file_format=='PNG' and r.image_settings.color_mode=='RGB' and int(r.image_settings.color_depth)==16 and r.resolution_percentage==100)
    check(prefix+'Dimensions',r.resolution_x>=4096 and r.resolution_y>=2160 and abs(r.resolution_x/cam['比例']-r.resolution_y)<.51)
    check(prefix+'Renderer',r.engine=='CYCLES' and ct.samples>=96 and ct.use_adaptive_sampling and ct.use_denoising and ct.denoiser=='OPENIMAGEDENOISE' and ct.denoising_prefilter=='ACCURATE')
    check(prefix+'Metric',scene.unit_settings.system=='METRIC' and scene.unit_settings.scale_length==1.)
    geometry=objects(scene);instances=keys(scene)
    nlights=sum(o.type=='LIGHT' for o in scene.objects)
    check(prefix+'Lights',nlights>1 and not r.film_transparent)
    if j<=26:
        check(prefix+'Original shared meshes',geometry==all_objs and nlights>=83 and cam.data.type=='PERSP')
        check(prefix+'Marker',any(m.frame==j and m.camera==cam for m in primary.timeline_markers))
    else:
        check(prefix+'Plate',bool(geometry or instances) and not (geometry|instances)-all_objs and cam.data.type=='ORTHO')
        if j==27:check(prefix+'Stars',sum(o.get('星数',0)for o in scene.objects)==1420)
        if j in (28,29):check(prefix+'Instances',sum(o.instance_type=='COLLECTION' for o in scene.objects)==(4 if j==28 else 6))
        if j==30:check(prefix+'Near plane',abs(cam.data.clip_start-7.515)<.0001 and len(geometry)>1500)
    q=dict(id=j,title=scene.name,section=scene['组别'],mode=scene['模式'],cue=scene.get('范围',''),source=cam.name,filepath=r.filepath+'.png',
        width=r.resolution_x,height=r.resolution_y,depth=int(r.image_settings.color_depth),format=r.image_settings.file_format,
        engine=r.engine,limit=ct.samples,minimum=ct.adaptive_min_samples,threshold=round(ct.adaptive_threshold,6),denoiser=ct.denoiser,bounces=ct.max_bounces,
        exposure=round(scene.view_settings.exposure,4),look=scene.view_settings.look,color_transform=scene.view_settings.view_transform,lights=nlights,
        camera_type=cam.data.type,location_m=vec(cam.matrix_world.translation),direction=vec(cam.matrix_world.to_3x3()@Vector((0.,0.,-1.))),
        camera_matrix=[vec(row)for row in cam.matrix_world],shift=[cam.data.shift_x,cam.data.shift_y],near=cam.data.clip_start,
        mesh_objects=len(geometry|instances))
    if cam.data.type=='PERSP':q.update(lens_mm=round(cam.data.lens,5),sensor_width=cam.data.sensor_width)
    else:q['orthographic_scale_m']=round(cam.data.ortho_scale,5)
    if cam.data.dof.use_dof:q.update(focus_m=round(cam.data.dof.focus_distance,6),f_stop=cam.data.dof.aperture_fstop)
    report['scenes'].append(q)
if bpy.context.window:bpy.context.window.scene=primary
for k,scene in enumerate(scenes[:26],1):
    primary.frame_set(k)
    check('Frame %02d'%k,primary.camera==scene.camera and primary.camera.get('视点号')==k)
primary.frame_set(1)
n=sum(report['tests'].values());N=len(report['tests'])
report['total']=N;report['passed']=n
(output/'editions.json').write_text(json.dumps(report,ensure_ascii=False,indent=1)+'\n')
print('EDITION AUDIT',n,'/',N,flush=True)
if n<N and os.getenv('LF_STRICT'):raise ValueError('Failed scene checks')

