from studio import *
UP=(0,-1,0)
# Local camera coordinates in metres. The camera looks into the recess, in positive Z.
def views(c):
    cams=[]
    def shot(i,title,eye,target,lens,up=UP,ratio=1,focus=None):
        v=camera('%02d  %s'%(i,title),c,eye,target,lens,up,focus=focus)
        v['比例']=float(ratio)
        v['视点号']=int(i)
        cams.append(v)
        m=bpy.context.scene.timeline_markers.new(title,frame=i)
        m.camera=v
    shot(1,'正仰 · 万善正觉殿明间',(0,0,-4.08),(0,0,1),19.63,UP,1)
    shot(2,'斜仰 · 云中楼阁',(.698,-2.095,-2.01),(.0,.15,.48),22.75,(0,0,1),1.4)
    shot(3,'阁亭 · 木构近景',(.435,-3.043,-.012),(0,-1.667,.571),43,(0,0,1),1.45)
    shot(4,'方井 · 仰观星辰',(.025,.005,-1.714),(0,0,2.5),44,(-.695,-.719,0),1.25)
    shot(5,'甲士 · 托举',(1.24,-.58,-.26),(1.604,-1.692,.37),33,(0,0,1),.815)
    shot(6,'斗栱 · 飞檐',(-.61,-2.34,.027),(-.316,-1.688,.286),64,(0,0,1),1.48)
    shot(7,'盖井 · 八边星图',(0,0,2.475),(0,0,H_SKY),11.62,UP,1)
    shot(8,'同心 · 洞见重檐',(-.2,.025,-2.81),(.0,0,.80),23.7,UP,1)
    shot(9,'内观 · 山廊',(-.09,.47,.32),(0,-1.656,1.24),40,(0,0,1),1.45)
    shot(10,'内观 · 斗栱与云雕',(-.27,.016,-.17),(.363,-1.585,.352),66,(0,0,1),1.5)
    shot(11,'全貌 · 展陈方井',(0,0,-5.20),(0,0,.35),17.65,UP,1.257)
    shot(12,'内观 · 抱厦与彩云',(.243,.05,1.61),(0,-1.375,1.997),48,(0,0,1),1.4)
    return cams
H_SKY=3.09
def quality(s,spp,threshold,depth):
    s.render.image_settings.color_depth=str(depth)
    s.cycles.samples=int(spp);s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=float(threshold)
    s.cycles.adaptive_min_samples=max(2,min(12,int(spp)//4))
    s.cycles.max_bounces=6;s.cycles.diffuse_bounces=3
    s.render.threads_mode='FIXED'
    import os
    s.render.threads=int(os.getenv('LF_THREADS','10'))
    s.render.resolution_percentage=100
    s.render.use_persistent_data=True
def set_view(s,index,width=4096,ratio=None):
    s.frame_set(index)
    cam=next(ob for ob in bpy.data.objects if ob.type=='CAMERA' and ob.get('视点号',0)==index)
    s.camera=cam
    if not ratio:ratio=cam['比例']
    s.render.resolution_x=width;s.render.resolution_y=round(width/ratio)
    return cam
def batch(paths):
    import time,os
    s=bpy.context.scene
    quality(s,os.getenv('LF_SPP',7),os.getenv('LF_ERR','.038'),os.getenv('LF_DEPTH','8'))
    width=int(os.getenv('LF_WIDTH','1000'))
    for n in (int(q) for q in os.getenv('LF_VIEWS','1,2,3,4').split(',') if q):
        cam=set_view(s,n,width)
        name=paths+'%02d.png'%n
        if int(os.getenv('LF_SKIP','0')) and Path(name).is_file():continue
        now=time.time();print('VIEW',cam.name,s.render.resolution_x,s.render.resolution_y,flush=True)
        render(cam,name,s.render.resolution_x,s.render.resolution_y,s.cycles.samples)
        print('RENDERED',cam.name,round(time.time()-now,1),flush=True)
