from geom import *
from pathlib import Path
def camera(name,c,eye,target,lens,up=(0,0,1),shift=0,focus=None):
    d=bpy.data.cameras.new(name)
    d.lens=lens;d.sensor_width=36;d.clip_start=.015;d.clip_end=130
    if focus:
        d.dof.use_dof=True;d.dof.focus_distance=focus[0];d.dof.aperture_fstop=focus[1];d.dof.aperture_blades=9
    d.shift_y=shift
    v=unit(V(eye)-V(target));right=unit(V(up).cross(v));vert=v.cross(right)
    ob=obj(name,d,c,align(eye,right,vert,v))
    d.display_size=.1
    return ob
def area(c,name,eye,target,color,power,size,size_y=None):
    d=bpy.data.lights.new(name,'AREA');d.energy=power;d.color=color;d.shape='DISK' if not size_y else 'RECTANGLE';d.size=size
    if size_y:d.size_y=size_y
    ob=obj(name,d,c);ob.location=eye;ob.rotation_euler=(V(target)-V(eye)).to_track_quat('-Z','Y').to_euler()
    return ob
def studio(top=None):
    sc=bpy.context.scene
    world=bpy.data.worlds.new('展厅环境');sc.world=world;world.use_nodes=True
    w=world.node_tree.nodes.get('Background');w.inputs[0].default_value=(.051,.045,.038,1);w.inputs[1].default_value=.15
    c=col('照明 ｜ 展厅与反光',top)
    area(c,'01 | 主光 · 西南高窗',(-3.20,-3.35,-2.95),(0,0,.8),(1,.818,.632),491,2.32,1.52)
    area(c,'02 | 东侧漫射',(3.9,1.35,-2.60),(.25,0,1.2),(.77,.88,1),267,3.3,2.1)
    area(c,'03 | 金色反射',(.55,3.12,-2.39),(-.75,1,1.58),(1,.79,.56),188,1.64,1.13)
    area(c,'04 | 地面回光',(.1,-.15,-3.6),(0,0,1.7),(1,.96,.90),159,4.6)
    area(c,'05 | 盖井照明',(.16,.22,-1.41),(0,0,3.1),(.96,.97,1),63,.66)
    area(c,'06 | 柔光 · 檐下',(-.77,-4.73,-1.72),(0,-1.05,.92),(1,.87,.71),91,2.09,1.33)
    area(c,'07 | 井内补光',(-.56,.21,1.02),(.17,-.63,2.45),(1,.95,.88),8.8,.93)
    area(c,'08 | 井内回光',(.60,-.21,1.24),(-.4,.71,2.14),(.88,.965,1),5.0,.97)
    sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=24;sc.cycles.max_bounces=5;sc.cycles.diffuse_bounces=3;sc.cycles.glossy_bounces=2
    sc.cycles.use_denoising=True;sc.cycles.denoiser='OPENIMAGEDENOISE';sc.cycles.adaptive_threshold=.035
    sc.cycles.sample_clamp_indirect=4.0
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_depth='8'
    sc.render.image_settings.color_mode='RGB'
    sc.render.resolution_percentage=100
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.view_settings.exposure=.05
    sc.render.film_transparent=False;sc.render.use_persistent_data=True
    sc.unit_settings.system='METRIC'
    return c
def render(cam,path,width=1050,height=700,samples=8):
    s=bpy.context.scene;s.camera=cam
    s.render.resolution_x=width;s.render.resolution_y=height
    s.cycles.samples=samples
    s.render.filepath=str(Path(path).absolute())
    bpy.ops.render.render(write_still=True)
