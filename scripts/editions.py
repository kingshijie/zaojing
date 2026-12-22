"""Editable scene index and deterministic Cycles rendering of the saved document.
One physical model, one set of shared object pointers. Only local lights and camera vary.
Run from the directory containing research/ and scripts/. Rendering an existing .blend
does not read any data files, render settings are part of the document.
"""
import os,sys,time,json,math,struct
from pathlib import Path
from studio import *
from views import quality
import plates

DATA=Path(__file__).resolve().parents[1]/'research'/'data'
INDEX=[
('A','正仰 · 天宫藻井','总览',144),
('B','斜仰 · 层阁与云枋','总览',144),
('f','逆向斜仰 · 补木与漆层','总览',136),
('Z','方井 · 展陈全貌','总览',120),
('V','斜侧 · 方圆关系','总览',120),
('o','侧看两重楼阁','首层',128),
('5','五踩如意斗栱','首层',120),
('ⅹ','卷云枋 · 内外出跳','首层',116),
('㊌','三阁 · 新旧木色','首层',120),
('θ','攒尖与歇山','首层',112),
('㊎','圆亭 · 重檐宝顶','首层',136),
('4','高低云枋与连廊','二层',120),
('κ','转角 · 爬廊与彩画','二层',120),
('H','补木 · 仰望殿阁','二层',120),
('J','抱厦阁 · 廊庑与方亭','三四层',120),
('㊊','角拱木与丹绿云枋','三四层',120),
('Ⅷ','方井 · 门楼与栏牙','五六层',120),
('④','檐下仰望星图','五六层',120),
('μ','内井 · 环层仰观','五六层',136),
('K','方井 · 四角斜托','五六层',136),
('P','托井力士 · 甲','力士',112),
('ε','托井力士 · 乙','力士',112),
('㊔','托井力士 · 丙','力士',120),
('δ','托井力士 · 丁','力士',112),
('ψ','力士 · 腹甲兽面','力士',120),
('㊆','展架 · 平棊与彩绘边框','展架',112),
]
PLATES=[
('stars','图版 · 八边星图','分件图',96),
('guardians','图版 · 四尊力士','分件图',112),
('assembly','图版 · 六层分解','分件图',96),
('section','图版 · 纵剖','分件图',112)]
def create_light(c,q,label):
    d=bpy.data.lights.new(label,'AREA')
    d.shape=q['shape'];d.color=q['rgb'];d.size=q['size'];d.size_y=q['depth']
    d.spread=q['spread'];d.energy=q['power']
    light=obj(label,d,c,M(q['matrix']))
    light['功率_W']=round(q['power'],6)
    return light
def set_camera(c,name,number,q):
    d=bpy.data.cameras.new(name)
    d.lens=q['mm'];d.shift_x=q['shift'][0];d.shift_y=q['shift'][1]
    d.sensor_width=36;d.clip_start=q['near'];d.clip_end=130;d.display_size=.073
    if q.get('dof',[False])[0]:
        on,ap,num,dist=q['dof']
        d.dof.use_dof=on;d.dof.aperture_fstop=ap;d.dof.aperture_blades=num;d.dof.focus_distance=dist
    ob=obj(name,d,c,M(q['matrix']))
    ob['视点号']=number
    ob['比例']=float(q['ratio']);ob['曝光_EV']=float(q['exposure'])
    ob['提示']='从场景下拉菜单选同号场景，自动使用对应照明、曝光和比例。'
    return ob
def config(s,spp,width=4096,err=.014,depth=16,production=True):
    s.unit_settings.system='METRIC';s.unit_settings.scale_length=1.;s.unit_settings.length_unit='METERS'
    r=s.render;r.engine='CYCLES';r.resolution_percentage=100
    r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.compression=31
    r.film_transparent=False;r.use_file_extension=True
    r.resolution_x=width;r.resolution_y=round(width/s.camera['比例'])
    c=s.cycles;c.device='CPU'
    c.glossy_bounces=2;c.transmission_bounces=2;c.transparent_max_bounces=3
    c.sample_clamp_indirect=4.
    c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_prefilter='ACCURATE'
    c.denoising_input_passes='RGB_ALBEDO_NORMAL';c.use_adaptive_sampling=True
    quality(s,spp,err,depth)
    c.adaptive_min_samples=max(2,min(16,int(spp)//5))
    c.max_bounces=6;c.diffuse_bounces=3
    c.use_light_tree=True
    if hasattr(c,'use_auto_tile'):c.use_auto_tile=bool(r.resolution_y>7800)
    if hasattr(c,'tile_size'):c.tile_size=4096
    c.preview_samples=24
    r.use_persistent_data=False
    if production:r.threads_mode='AUTO'
    return s
def common(s,k,info):
    code,title,section,spp=info
    s['图版号']=k;s['组别']=section
    s['模型']='万善正觉殿明间藻井 · 研究性数字复建'
    s.render.filepath='//renders/Longfu_%02d'%k
    config(s,int(os.getenv('LF_FILESPP',spp)),width=(4240 if code=='guardians' else 4096))
def make(setup,master):
    specs=json.loads((DATA/'studio.json').read_text())
    world=bpy.data.worlds.new('展厅 · 间接照明');world.use_nodes=True
    w=world.node_tree.nodes.get('Background')
    w.inputs[0].default_value=(.051,.045,.038,1.);w.inputs[1].default_value=.114
    lampgroup=col('展厅 ｜ 面光源',setup)
    cameras=col('视点 ｜ 按图号切换',setup)
    for i,q in enumerate(specs['lights']):
        create_light(lampgroup,q,'%02d %s'%(i+1,q['name']))
    master.frame_start=1;master.frame_end=len(INDEX)
    roots=list(master.collection.children)
    for k,info in enumerate(INDEX,1):
        code,title,section,spp=info
        q=specs['shots'][code]
        name='%02d  '%k+title
        cam=set_camera(cameras,name,k,q)
        master.timeline_markers.new(name,frame=k).camera=cam
        if k==1:
            assert not q['lights']
            master.name=name;s=master
        else:
            s=bpy.data.scenes.new(name)
            for root in roots:s.collection.children.link(root)
            s.frame_start=1;s.frame_end=1
        s['模式']='实装';s['视图索引']=code
        s.camera=cam;s.world=world
        s.view_settings.view_transform='AgX';s.view_settings.look=q['look']
        s.view_settings.exposure=q['exposure']
        if q['lights']:
            local=plates.group('补光 ｜ '+name,s)
            for j,p in enumerate(q['lights']):
                create_light(local,p,'补光 %02d-%d · %s'%(k,j+1,p['name']))
        common(s,k,info)
    master.frame_set(1)
    bpy.context.view_layer.update()
    for k,info in enumerate(PLATES,len(INDEX)+1):
        code,title,section,spp=info
        s=plates.generate('%02d  '%k+title,code)
        common(s,k,info)
    idx=bpy.data.texts.new('01  图版目录')
    idx.write('场景选择器可直接切换图号。所有场景共用同一套文物网格。\n\n')
    for s in sorted(bpy.data.scenes,key=lambda sc:sc.name):
        idx.write('%-22s   %d × %d  |  %d spp\n'%(s.name,s.render.resolution_x,s.render.resolution_y,s.cycles.samples))
    master.frame_set(1)
    bpy.context.view_layer.update()
    print('EDITIONS',len(INDEX),len(PLATES),len(bpy.data.scenes),len(lampgroup.objects),flush=True)
def header(path):
    try:
        with path.open('rb') as f:
            head=f.read(29)
            f.seek(-12,2);tail=f.read()
            if head[:8]==b'\x89PNG\r\n\x1a\n' and tail[4:8]==b'IEND':return struct.unpack('>IIB',head[16:25])
    except (IOError,OSError,ValueError):pass
    return None
def batch(prefix):
    prefix=str(Path(prefix).resolve())
    Path(prefix).parent.mkdir(parents=True,exist_ok=True)
    scenes={int(s['图版号']):s for s in bpy.data.scenes if s.get('图版号')}
    if not scenes:raise RuntimeError('No editions in file')
    keys=os.getenv('LF_VIEWS','')
    numbers=[int(k) for k in keys.split(',') if k] if keys else sorted(scenes)
    assert set(numbers)<=set(scenes)
    for k in numbers:
        s=scenes[k]
        if bpy.context.window:bpy.context.window.scene=s
        s.frame_set(1)
        native=s.render.resolution_x
        spp=int(os.getenv('LF_SPP',s.cycles.samples))
        depth=int(os.getenv('LF_DEPTH',s.render.image_settings.color_depth))
        size=int(os.getenv('LF_WIDTH',native))
        threshold=float(os.getenv('LF_ERR',s.cycles.adaptive_threshold))
        config(s,spp,size,threshold,depth,production=False)
        s.cycles.adaptive_min_samples=int(os.getenv('LF_MIN',s.cycles.adaptive_min_samples))
        im=Path(prefix+'%02d.png'%k)
        target=(s.render.resolution_x,s.render.resolution_y,depth)
        if int(os.getenv('LF_SKIP','0')) and header(im)==target:
            print('ALREADY MADE',s.name,target,flush=True);continue
        out=im.parent/('.'+im.stem+'_writing.png')
        now=time.time()
        print('VIEW',s.name,target,spp,threshold,s.render.threads,time.strftime('%Y-%m-%d %X'),flush=True)
        s.render.filepath=str(out)
        status=bpy.ops.render.render(write_still=True,scene=s.name)
        if 'FINISHED' not in status or header(out)!=target:raise RuntimeError('PNG write failed: '+str(out))
        elapsed=time.time()-now
        out.replace(im)
        record=dict(number=k,name=s.name,filename=im.name,source=Path(bpy.data.filepath).name,engine=s.render.engine,
                    version=bpy.app.version_string,resolution=list(target[:2]),bits=depth,limit=spp,minimum=s.cycles.adaptive_min_samples,
                    threshold=threshold,elapsed=round(elapsed,3),at=time.time(),threads=s.render.threads,
                    exposure=s.view_settings.exposure,look=s.view_settings.look,camera=s.camera.name)
        with open(prefix+'timing.jsonl','a')as f:f.write(json.dumps(record,ensure_ascii=False)+'\n')
        print('RENDERED',s.name,round(elapsed,1),'s',im.stat().st_size,flush=True)

