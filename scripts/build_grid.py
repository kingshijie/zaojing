"""Generate two auxiliary, standalone study scenes from Longfu_Tiangong.blend.
Run this file from a fresh background process. It reads the original and never saves into that path.
LF_INPUT: existing full edition. LF_GRID: path for the new .blend. LF_SHEET: optional PNG.
"""
import bpy,os,math,json
from mathutils import Matrix as M,Vector as V
from pathlib import Path
from math import sin,cos,pi
import numpy as np
folder=Path(__file__).resolve().parent
master=Path(os.getenv('LF_INPUT',str(folder.parent/'Longfu_Tiangong.blend'))).resolve()
dest=Path(os.getenv('LF_GRID',str(folder/'Longfu_Pavilions.blend'))).resolve()
if not master.is_file():raise FileNotFoundError(master)
if master==dest or (dest.exists() and not os.getenv('LF_REPLACE_GRID')):raise FileExistsError(dest)
dest.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sheet=bpy.context.scene
sheet.name='A　六十八座 · 等比例分列'
site=bpy.data.scenes.new('B　六十八座 · 实装位置')
def sub(c,name):
    x=bpy.data.collections.new(name);c.children.link(x);return x
def ob(c,name,data):
    o=bpy.data.objects.new(name,data);c.objects.link(o);return o
def key(o):return (o['层'],o['编号'])
def create_camera(scene,c,eye,aim,width,height):
    cam=bpy.data.cameras.new(scene.name);cam.type='ORTHO';cam.ortho_scale=max(width,height);cam.clip_start=.025;cam.clip_end=100;cam.display_size=.2
    a=V(eye);v=(a-V(aim)).normalized();h=V((0,0,1)).cross(v).normalized();u=v.cross(h)
    x=ob(c,scene.name,cam)
    x.matrix_world=M(([*h,0],[*u,0],[*v,0],[*a,1])).transposed()
    scene.camera=x;return x,h,u
def light(c,label,src,power,color,angle):
    d=bpy.data.lights.new(label,'SUN');d.angle=math.radians(angle);d.energy=power;d.color=color
    lamp=ob(c,label,d);lamp.location=src
    lamp.rotation_euler=(-V(src)).to_track_quat('-Z','Y').to_euler()
def env(sc):
    t=sc.world=bpy.data.worlds.new(sc.name+' · 环境');t.use_nodes=True
    nt=t.node_tree
    bg=nt.nodes.get('Background');bg.inputs[0].default_value=(.65,.69,.77,1);bg.inputs[1].default_value=.455
    bg.location=(7,135)
    nx=nt.nodes.new('ShaderNodeBackground');nx.inputs[0].default_value=(.012,.012,.0108,1);nx.location=(2,-76)
    path=nt.nodes.new('ShaderNodeLightPath');path.location=(-247,369)
    mix=nt.nodes.new('ShaderNodeMixShader');mix.location=(254,88)
    nt.links.new(path.outputs[0],mix.inputs[0]);nt.links.new(bg.outputs[0],mix.inputs[1]);nt.links.new(nx.outputs[0],mix.inputs[2])
    dest=nt.nodes.get('World Output');dest.location=(552,97);nt.links.new(mix.outputs[0],dest.inputs[0])
def config(sc,w,h,filepath):
    sc.unit_settings.system='METRIC';sc.unit_settings.length_unit='METERS';sc.unit_settings.scale_length=1
    r=sc.render;r.engine='CYCLES';r.resolution_x=w;r.resolution_y=h;r.resolution_percentage=100
    r.film_transparent=False;r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='16'
    r.image_settings.compression=34;r.filepath='//'+filepath;r.use_file_extension=True
    sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - High Contrast';sc.view_settings.exposure=float(os.getenv('LF_GRID_EV','1.035'))
    cc=sc.cycles;cc.device='CPU';cc.samples=int(os.getenv('LF_GRID_MAIN_SPP','64'));cc.preview_samples=16
    cc.use_adaptive_sampling=True;cc.adaptive_threshold=.018;cc.adaptive_min_samples=10
    cc.use_denoising=True;cc.denoiser='OPENIMAGEDENOISE';cc.denoising_prefilter='ACCURATE';cc.denoising_input_passes='RGB_ALBEDO_NORMAL'
    cc.max_bounces=5;cc.glossy_bounces=2;cc.diffuse_bounces=3;cc.sample_clamp_indirect=4.
    cc.use_light_tree=True
    if hasattr(cc,'use_auto_tile'):cc.use_auto_tile=bool(h>7800)
    if hasattr(cc,'tile_size'):cc.tile_size=4096
    r.use_persistent_data=False;env(sc)
# Only append the four collections containing the 68 numbered buildings, without links.
with bpy.data.libraries.load(str(master),link=False)as (src,selection):
    selection.collections=sorted(n for n in src.collections if '｜ 阁亭 'in n and n.startswith('井 '))
assert len(selection.collections)==4,[c.name for c in selection.collections]
live=sorted(selection.collections,key=lambda c:c.name)
for layer in live:site.collection.children.link(layer)
bpy.context.window.scene=site
bpy.context.view_layer.update()
houses=sorted([o for o in site.objects if o.get('type')=='阁亭'],key=key)
assert len(houses)==68
original={h:h.matrix_world.copy()for h in houses}
allitems={h:[h,*list(h.children_recursive)]for h in houses}
assert sum(len(g)for g in allitems.values())==len(site.objects)
print('LOAD',len(site.objects),len(houses),len(bpy.data.meshes),'mesh data blocks',len(bpy.data.materials),flush=True)
config(sheet,5120,7200,'Longfu_68.png');config(site,4096,3352,'Longfu_locations.png')
studio=sub(sheet.collection,'图版 ｜ 相机与光')
study=sub(site.collection,'原位 ｜ 相机与光')
# A distant three-quarter eye. All 68 models share a scale. None uses a per-item fitting transform.
incl=math.radians(6.8)
width=5.;height=width*7200/5120
cam,right,up=create_camera(sheet,studio,(0,-12*cos(incl),-12*sin(incl)),(0,0,0),width,height)
create_camera(site,study,(2.57,-7.1,-2.67),(0,0,1.3),5.55,5.55*3352/4096)
for c in (studio,study):
    light(c,'侧主光',(-2.2,-2.4,3.4),4.32,(1.,.886,.775),16.)
    light(c,'暗面回光',(1.25,-2.4,-1.03),1.51,(.795,.885,1.),23.5)
    light(c,'脊线后光',(2.2,.91,2.88),3.62,(1.,.914,.779),19.)
    light(c,'下侧反光',(-1.32,.64,-1.51),.97,(.92,.852,.75),31)
newlayers={l:sub(sheet.collection,'第 %d 层 ｜ 逐座对照'%l)for l in [1,2,3,5]}
cwidth=width/8;cheight=height/9
bounds=[]
for i,head in enumerate(houses):
    lev,seq=key(head)
    group=next(o for o in head.users_collection if o in live)
    unit=sub(group,'原位 · '+head.name)
    for item in allitems[head]:
        unit.objects.link(item);group.objects.unlink(item)
    r=i//8;col=i%8+(2 if lev==5 else 0)
    placement=ob(newlayers[lev],'列阵 · '+head.name,None)
    placement.instance_type='COLLECTION';placement.instance_collection=unit
    placement.empty_display_type='PLAIN_AXES';placement.empty_display_size=.015
    loc,rot,scale=original[head].decompose()
    turn=M.Rotation(math.radians(-16.),4,'Z')@rot.inverted().to_matrix().to_4x4()@M.Translation(-loc)
    xy=[]
    for goal in allitems[head]:
        if goal.type!='MESH':continue
        vs=np.empty((len(goal.data.vertices),3),np.float32);goal.data.vertices.foreach_get('co',vs.ravel())
        m=np.float32(turn@goal.matrix_world)
        camplane=np.stack([right,up]).astype('f')
        xy.append((vs@(camplane@m[:3,:3]).T)+(camplane@m[:3,3]))
    xy=np.concatenate(xy)
    mn=xy.min(0);mx=xy.max(0)
    # Common baseline within each row for visual comparison. Local height units are unscaled.
    cx=(col-3.5)*cwidth-(mn[0]+mx[0])/2.
    cz=(4-r)*cheight-cheight*.369
    mat=M.Translation((float(cx),0.,float(cz/up.z)))@turn
    placement.matrix_world=mat
    placement['实装父对象']=head.name;placement['行']=int(r+1);placement['列']=int(col+1)
    placement['说明']='在场景 B 的对应原位集合里编辑。实装网格随集合实例自动更新。'
    head['展列行']=int(r+1);head['展列列']=int(col+1)
    dx=float(cwidth-(mx[0]-mn[0]))*.5
    dy=float(min(cheight*.131+mn[1],cheight*.869-mx[1]))
    assert min(dx,dy)>.002,(head.name,mn,mx,dx,dy)
    bounds.append(dict(object=head.name,row=r+1,column=col+1,margin_px=[round(dx*5120/width,2),round(dy*5120/width,2)],span_px=np.round((mx-mn)*5120/width,2).tolist()))
print('FRAME',len(bounds),'minimum margin in native pixels',min(min(t['margin_px'])for t in bounds),flush=True)
msg="""隆福寺天宫藻井　｜　六十八座楼阁对照

A　等比例分列
　按第一层 32、第二层 16、第三层 16、第五层 4 座排列。每行八座，最后一行居中。
　从本地正面偏转 16°，相机由下向上仰 6.8°。每座均按工程尺寸展示，未缩放归一。
　第一行 L1-01 至 L1-08，第五行 L2-01 至 L2-08，第七行 L3-01 至 L3-08。
　每格按 640 × 800 像素设置，5,120 × 7,200 像素原图中每米 1,024 像素。
　场景 A 使用 B 的集合实例。在这里移动对象，只改变对照图排布。

B　实装位置
　单独保留六十八座阁亭和它们在主工程中的坐标、朝向、材质、吊铁让口等。
　已移去连廊、托架、井枋与其他文物构件，便于查看和选取。未按真实展厅布光。
　从大纲中按 L1-01 等编号找到父级。对每座楼阁的子对象编辑，图版 A 会同步更新。
　有共享的网格和材质。只改动一座时，请先复制为独立数据。
　这是主工程的独立副本，在本文件中所作编辑不会自动写回原工程。
　形制、尺寸、残彩分界等依据现状照片和文献推定，未经过实物扫描与逐件测量。
"""
note=bpy.data.texts.new('00　使用说明');note.write(msg);note.cursor_set(0);note.use_fake_user=True
sheet['阅读']=msg;site['阅读']=msg
bpy.context.window.scene=sheet;bpy.context.view_layer.update()
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active;space.overlay.show_overlays=False;space.shading.type='SOLID';space.shading.color_type='MATERIAL'
            space.shading.show_cavity=True;space.shading.cavity_type='WORLD'
            space.region_3d.view_location=(0,0,0);space.region_3d.view_distance=7.7
            space.region_3d.view_perspective='CAMERA';space.region_3d.view_camera_zoom=7
        if area.type=='TEXT_EDITOR':
            ed=area.spaces.active;ed.text=note;ed.show_word_wrap=True;ed.show_line_numbers=False
for c in live:assert not len(c.objects)
assert not any(m.library for m in bpy.data.meshes)
if os.getenv('LF_GRID_REPORT'):Path(os.environ['LF_GRID_REPORT']).write_text(json.dumps(bounds,ensure_ascii=False,indent=2))
if not os.getenv('LF_TEST_ONLY'):
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),relative_remap=True,compress=True)
    print('SAVED AUX',dest,flush=True)
if os.getenv('LF_SHEET'):
    r=sheet.render
    r.resolution_percentage=int(os.getenv('LF_TEST_PCT','100'))
    r.threads_mode='FIXED';r.threads=int(os.getenv('LF_THREADS','11'))
    sheet.cycles.samples=int(os.getenv('LF_SPP',str(sheet.cycles.samples)))
    sheet.cycles.adaptive_min_samples=min(sheet.cycles.samples,10)
    r.filepath=str(Path(os.environ['LF_SHEET']).resolve())
    if r.resolution_percentage<100:r.image_settings.color_depth='8'
    bpy.ops.render.render(write_still=True,scene=sheet.name)

