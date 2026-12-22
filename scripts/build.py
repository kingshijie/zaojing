"""Build in a factory workspace, with no materials, fonts, images or file paths linked at runtime."""
import os,sys,time,math
from pathlib import Path
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from shells import *
from heavens import diagram
from views import *
import paint
start=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
paint.setup()
s=bpy.context.scene
s.name='隆福寺 · 天宫藻井'
s['项目']='北京古代建筑博物馆藏 · 明代隆福寺万善正觉殿明间藻井'
s['比例说明']='单位米。以公开文献与图像推定。未经现场测绘校核。'
s['坐标']='Z 向上，第一层卷云枋底面为零。仰视上方为 -Y，非实际朝向。'
s['编制']='研究性数字复建 · 现状外观'
def report(desc):
    print('ASSEMBLY',desc,len(bpy.data.objects),'objects',sum(len(a.vertices)for a in bpy.data.meshes if a.users),'vertices',round(time.time()-start,2),flush=True)
setup=col('00  展陈 ｜ 视点与照明')
production=os.getenv('LF_EDITIONS','1')=='1' and (DATA/'studio.json').exists()
if not production:
    studio(setup)
    cams=views(col('视点 ｜ 逐帧切换',setup))
    s.frame_start=1;s.frame_end=len(cams)
def wells():
    top=col('天宫 ｜ 六层井架')
    for i,(f,label)in enumerate([(ring1,'如意斗栱与平廊'),(ring2,'山廊与起伏云枋'),(ring3,'抱厦阁与方亭'),(ring4,'丹绿云枋'),(ring5,'四角方井'),(innerdome,'盖井与星图')],start=1):
        c=col('%02d  %s'%(i,label),top)
        f(c)
        if i in (1,2,3,5):inhabited(c,i)
        if i==3:backwall(c)
        if i==6:diagram(c)
        report(label)
    outerdome(col('外阳马 ｜ 随瓣二十幅诸天彩绘'))
    report('画板')
def finish():
    # Set an immediately navigable material-colour solid viewport and camera.
    if production:
        import editions
        editions.make(setup,s)
    else:
        set_view(s,1,4096)
        quality(s,int(os.getenv('LF_FILESPP',128)),.014,16)
        s.render.filepath='//renders/Longfu_'
    s.render.use_file_extension=True
    if Path('scripts/inside.txt').exists():
        note=bpy.data.texts.new('00  阅读说明 • 项目与机位');note.write(Path('scripts/inside.txt').read_text())
    s.render.image_settings.compression=35
    for scr in bpy.data.screens:
        for ar in scr.areas:
            if ar.type=='VIEW_3D':
                area=ar.spaces.active
                area.clip_start=.005;area.clip_end=130
                area.shading.type='SOLID';area.shading.color_type='MATERIAL'
                area.shading.show_cavity=True;area.shading.cavity_type='WORLD'
                area.shading.curvature_ridge_factor=1.12;area.shading.curvature_valley_factor=1.12
                area.overlay.show_overlays=False
                area.region_3d.view_location=(0,0,1.1)
                area.region_3d.view_distance=6
                area.region_3d.view_perspective='CAMERA'
                area.region_3d.view_camera_zoom=12.0
            elif ar.type=="TEXT_EDITOR" and "note" in locals():
                editor=ar.spaces.active
                editor.text=note;editor.show_line_numbers=False
                editor.show_word_wrap=True;editor.font_size=14
                note.cursor_set(0)
    bpy.context.view_layer.update()
    report('complete')
    if dest:=os.getenv('LF_BLEND'):
        dest=str(Path(dest).resolve())
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=dest,compress=True,relative_remap=True)
        print('SAVED',dest,'in',time.time()-start,flush=True)
    if paths:=os.getenv('LF_RENDER'):
        (editions.batch if production else batch)(paths)
if os.getenv('LF_ONLY')!='frame':wells()
if os.getenv('LF_OUTER','1')=='1':
    import surround
    surround.make(col('方井 ｜ 陈列外檐与承托'))
    report('方井')
if os.getenv('LF_GUARDS','1')=='1':
    import guardians
    guardians.place(col('木雕 ｜ 托井力士'))
    report('托井力士')
if os.getenv('LF_DRILL','1')=='1' and os.getenv('LF_ONLY')!='frame':
    import drill
    drill.work(show=bool(os.getenv('LF_RAY')))
    report('吊挂暗槽')
if os.getenv('LF_RETOPO','1')=='1':
    import clean
    clean.polish()
finish()
