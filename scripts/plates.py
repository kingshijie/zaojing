"""Technical views reference the same objects as the assembled ceiling.
An instance transform is always applied to the collection, never to the original timber."""
from studio import *
import json,os,math
UP=(0,-1,0)
def group(name,scene):
    c=bpy.data.collections.new(name)
    scene.collection.children.link(c)
    return c
def reuse(parent,name,item,matrix):
    ob=obj(name,None,parent,matrix)
    ob.instance_type='COLLECTION'
    ob.instance_collection=item
    ob.empty_display_type='PLAIN_AXES';ob.empty_display_size=.085
    return ob
def slate(scene,t=.014):
    world=bpy.data.worlds.new('图版环境 · '+scene.name[:2])
    scene.world=world;world.use_nodes=True
    tree=world.node_tree
    bg=tree.nodes.get('Background')
    bg.inputs[0].default_value=(.15,.149,.139,1)
    bg.inputs[1].default_value=.102
    ray=tree.nodes.new('ShaderNodeLightPath');ray.location=(-725,353)
    mix=tree.nodes.new('ShaderNodeMixShader');mix.location=(481,50)
    b2=tree.nodes.new('ShaderNodeBackground');b2.location=(212,-176);b2.inputs[0].default_value=(t,t*.923,t*.823,1)
    tree.links.new(ray.outputs[0],mix.inputs[0]);tree.links.new(bg.outputs[0],mix.inputs[1]);tree.links.new(b2.outputs[0],mix.inputs[2])
    tree.links.new(mix.outputs[0],tree.nodes.get('World Output').inputs[0])
    tree.nodes.get('World Output').location=(707,42)
def ortho(c,sc,eye,aim,width,aspect,up=(0,0,1)):
    cam=camera(sc.name,c,eye,aim,46.,up)
    cam.data.type='ORTHO';cam.data.ortho_scale=width*max(1.,1./aspect)
    cam['比例']=aspect
    cam['视点号']=int(sc.name[:2])
    sc.camera=cam
    return cam
def find(prefix):
    return next(c for c in bpy.data.collections if c.name.startswith(prefix))
def astronomy(c,sc):
    plate=find('06B ｜')
    sc.collection.children.link(plate)
    area(c,'星图 · 侧光',(-1.034,-.317,1.553),(0,0,3.12),(1.,.902,.714),24.8,1.13,.693)
    area(c,'星图 · 补光',(.902,.556,1.889),(0,0,3.08),(.798,.877,1.),16.4,.849,.952)
    area(c,'星图 · 扫光',(.03,-1.542,2.563),(.045,-.107,3.09),(1.,.852,.69),6.341,.813,.142)
    sc['范围']='只显示盖井八边天文图。去除实装状态下遮住四边的素木圆框和方井。'
    sc.view_settings.look='AgX - High Contrast'
    sc.view_settings.exposure=.388
    return ortho(c,sc,(0,0,.045),(0,0,3.1),2.002,1.,UP)
def statuary(c,sc):
    pos=group('图版 ｜ 四角力士分列 · 集合实例',sc)
    pieces=sorted(find('木雕 ｜ 托井').children,key=lambda g:next(o.get('展板顺序（从左至右）')for o in g.objects if o.get('类型')=='力士'))
    for j,thing in enumerate(pieces):
        ob=next(o for o in thing.objects if o.get('类型')=='力士')
        pos0,rot,scale=ob.matrix_world.decompose()
        loc=V(((j-1.5)*.571,0.,0.))
        # Remove only the museum orientation. Retain all measured relative axis scales.
        mat=M.Translation(loc)@rot.inverted().to_matrix().to_4x4()@M.Translation(-pos0)
        inst0=reuse(pos,'展板 %d · '%(j+1)+ob.name,thing,mat)
        inst0['展板次序']=j+1
    area(c,'力士 · 主光',(-1.354,-1.29,1.762),(0.,0.,.584),(1.,.901,.793),33.2,1.57,1.02)
    area(c,'力士 · 漫射',(1.19,-1.712,.597),(0.,0.,.593),(.842,.903,1.),22.6,1.608,1.182)
    area(c,'力士 · 轮廓',(.81,.67,1.346),(0.,0.,.736),(1.,.874,.652),31.02,1.545,.349)
    area(c,'力士 · 反射',(-.57,-.81,-.119),(0.,0.,.316),(1.,.792,.632),3.21,1.481,.478)
    sc['范围']='按2026年馆方展板由左到右排列。移出四个角位便于比较，站位见正仰。'
    sc.view_settings.look='AgX - High Contrast'
    sc.view_settings.exposure=1.223
    return ortho(c,sc,(0.,-7.163,.543),(0.,0.,.539),2.418,1.939)
def disassembly(c,sc):
    pos=group('图版 ｜ 六层分解 · 集合实例',sc)
    tiers=sorted(find('天宫 ｜ 六层').children,key=lambda i:i.name)
    # Display order and native Z coordinates remain recoverable in the metadata.
    spans=[(0.,.653),(.046,1.69),(1.43,2.355),(2.249,2.405),(2.237,3.056),(2.368,3.13)]
    newZ=(.314,2.329,4.49,6.066,7.568,9.245)
    for j,(base,top) in enumerate(spans):
        gap=newZ[j]-(base+top)/2.
        ob=reuse(pos,'第%d层 · '%(1+j)+tiers[j].name[4:],tiers[j],M.Translation((0,0,gap)))
        ob['图版垂直位移_m']=gap
        area(c,'分层 · 侧主光 %d'%(1+j),(-2.792,-3.461,newZ[j]-.426),(-.58,.094,newZ[j]),(1.,.843,.696),86.,2.54,.661)
        area(c,'分层 · 内反光 %d'%(1+j),(-.038,.194,newZ[j]-.683),(0,.58,newZ[j]+.014),(.912,.939,1.),10.92,1.193,.873)
        area(c,'分层 · 侧缘光 %d'%(1+j),(2.751,1.362,newZ[j]+.442),(.074,-.354,newZ[j]),(1.,.909,.807),35.47,1.504,.73)
    area(c,'分层 · 补光',(3.851,-3.131,3.85),(.011,0.,4.069),(.83,.93,1.),255.,2.37,8.448)
    area(c,'分层 · 下缘回光',(-1.19,-1.541,-1.716),(.013,0.,.032),(1.,.894,.699),83.,1.46)
    sc['范围']='六层竖向拉开示意。第二层同时显示两段吊铁。外阳马和独立展架暂隐。'
    sc.view_settings.look='AgX - High Contrast'
    sc.view_settings.exposure=.607
    return ortho(c,sc,(5.615,-15.911,.804),(0,0,4.804),4.419,.406)
def section(c,sc):
    # The near plane of this camera hides the half of the caisson facing the visitor.
    # The actual objects are shared. Switching to any of the ordinary views restores both halves.
    sc.collection.children.link(find('天宫 ｜ 六层'))
    sc.collection.children.link(find('外阳马 ｜ 随瓣'))
    tilt=float(os.getenv('LF_PLANE','0.'))
    def turn(v):return M.Rotation(tilt,3,'Z')@V(v)
    for j,(z,r,p)in enumerate(((.293,1.493,15.97),(1.041,1.489,17.91),(1.921,1.30,11.832),(2.67,.611,4.61))):
        area(c,'剖视 · 层间反射 %d'%(j+1),turn((-.383,.042,z+.11)),turn((.02,r,z)),(1.,.898,.713),p,1.396,.212)
        area(c,'剖视 · 侧影 %d'%(j+1),turn((.706 if j<3 else .375,.162,z-.103)),turn((.097,r,z)),(.803,.928,1.),p*.393,.361,.193)
    area(c,'剖视 · 画板反射',turn((-.07,.053,1.959)),turn((.14,.574,3.069)),(1.,.919,.823),7.153,1.532,.803)
    for j in (-1,1):
        area(c,'剖视 · 外缘 %s'%j,turn((j*2.957,-.223,1.496)),turn((j*1.331,.036,1.007)),(1.,.821,.656),26.18,.94,1.434)
        area(c,'剖视 · 回光 %s'%j,turn((j*.73,.572,-.986)),turn((j*1.869,.302,1.098)),(.962,.957,1.),23.154,1.10,.438)
    sc.view_settings.look='AgX - High Contrast'
    # The positive half-volume still receives shadows from the depth-clipped half.
    # A very diffuse, shadow-free fill brings out the silhouettes at either extremity.
    for j in (-1,1):
        ob=area(c,'剖视 · 断面漫射 %s'%j,turn((j*1.413,-1.054,1.632)),turn((j*1.642,.032,1.53)),(.903,.924,1.),18.37,1.214,3.331)
        ob.data.use_shadow=False
    sc.view_settings.exposure=.868
    sc['范围']='六层主件、外阳马及吊铁。近裁面在中心线前约 1 mm，剪去前半边。仅视觉剖视，未生成截面封口。'
    cam=ortho(c,sc,turn((.0,-7.516,1.556)),(.0,0,1.556),5.061,1.471)
    cam.data.clip_start=7.515
    return cam
def generate(name,kind):
    scene=bpy.data.scenes.new(name)
    c=group('图版 ｜ '+name,scene)
    scene.unit_settings.system='METRIC'
    scene.unit_settings.scale_length=1.
    slate(scene,.016)
    scene.view_settings.view_transform='AgX'
    cam=dict(stars=astronomy,guardians=statuary,assembly=disassembly,section=section)[kind](c,scene)
    scene.frame_start=1;scene.frame_end=1
    scene['图版号']=int(name[:2])
    scene['模式']=kind
    return scene

