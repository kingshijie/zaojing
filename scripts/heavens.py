"""Upper star board. Real size in m. All lines and foil dots stand proud of the ground."""
from foundations import *
import json
H=3.090
def diagram(c):
    info=json.loads((DATA/'stars.json').read_text())
    p=np.asarray(info['stars'])
    c=col('06B ｜ 星图 · 八角板、沥粉与金星',c)
    radius=.755/(2*sin(pi/8))
    b=B()
    b.prism(circle(8,radius,pi/8),H+.00029,H+.040,P['umber'],'xy',False)
    ob=b.put('明镜木胎 · 八边各 755 mm',c)
    ob['厚度_m']=.04;ob['边长_m']=.755
    rgb=samples('skybackground')[0]
    n=len(rgb)
    axis=np.linspace(-.914,.914,n)
    y,x=np.meshgrid(axis,axis,indexing='ij')
    # The surviving delamination breaks up the otherwise horizontal surface.
    z=H-.000055*(np.sin(x*185+y*54)+np.sin(x*355-y*47))-.00023*rgb.mean(axis=2)
    vs=np.stack((x,y,z),axis=-1).reshape(-1,3)
    fs=grid_faces(n,n,reverse=True)
    bound=(np.maximum(abs(x),abs(y))<.9115)&(abs(x)+abs(y)<1.289)
    fs=fs[np.all(bound.ravel()[fs],1)]
    used,idx=np.unique(fs,return_inverse=True)
    mesh=mesh_np('深蓝漆地 · 剥落与渗痕',vs[used],idx.reshape(fs.shape),[P['sky']],colors=rgb.reshape(-1,3)[used])
    inst(mesh,c)
    b=B()
    for i,r in enumerate(info['radii']):
        th=.00142 if i in (5,0,2,1) else .00114
        n=round(320+454*r)
        # relief in a worn ground, a hair below the gilding
        b.tube([xyz(tau*j/n,r+.00015*sin(j*.13),H-.00019) for j in range(n)],th,P['skyr'],7,Z,aspect=.56,closed=True)
    reg=b.put('内规 · 赤道 · 外规与外缘三环',c)
    reg['圆规半径_m']=info['radii']
    b=B()
    for name,ang in info['ascensions']:
        a=radians(ang)
        b.rod(xyz(a,.158,H-.000055),xyz(a,.829,H-.000055),.00064,P['skyr'],7)
    reg=b.put('二十八宿 · 赤经线',c)
    reg['顺序']=' '.join(n for n,a in info['ascensions'])
    reg['相角_deg']=[a for n,a in info['ascensions']]
    # Local lettering from line contours in the published colour tracing, never reset with a modern font.
    with np.load(DATA/'glyphs.npz')as g:
        a=g['A'][None,:];r=g['R'][:,None]
        z=g['depth']
    cut=26
    for i,part in enumerate([slice(None,cut),slice(cut,None)]):
        d=z[part]
        fs=grid_faces(d.shape[1],d.shape[0],True)
        fs=fs[d.ravel()[fs].max(1)>.001]
        vs=radial(a,r[part],H+.00015-.00149*d).reshape(-1,3)
        used,idx=np.unique(fs,return_inverse=True)
        me=mesh_np(['二十八宿 · 残字','十二宫次及分野 · 残字'][i],vs[used],idx.reshape(fs.shape),[P['starp']])
        inst(me,c)
    rnd=random.Random(539)
    b=B()
    for (i,j),score in zip(info['links'],info['score']):
        u,v=p[[i,j],:2]
        b.rod((*u,H-.00012),(*v,H-.00012),rnd.uniform(.00053,.00093),P['skyr'],7)
    lines=b.put('星官 · 暗金连线（摹本拟合）',c)
    lines['连线数']=len(info['links'])
    stars=col('金星 ｜ 联结松散块可按 L 选取单星',c)
    for i in range(0,len(p),100):
        b=B()
        for (x,y,r,score) in p[i:i+100]:
            # a short, flattened and slightly irregular mound of gilded raised paste
            m=rnd.choices(['brass','gilt','starp','palegold'],[.38,.17,.12,.33])[0]
            f=rnd.uniform(.82,1.17)
            ir=[rnd.uniform(.87,1.12) for k in range(11)]
            prof=[(-.43,.17),(-.35,.59),(-.19,.936),(-.053,1),(.08,.89)]
            rows=[[(x+dx*k*r*ir[j],y+dy*k*r*f*ir[j],H-.00028+h*r)for j,(dx,dy)in enumerate(circle(11))]for h,k in prof]
            b.surface(rows,P[m],closed=True,caps=True)
        ob=b.put('星点 %04d–%04d'%(i+1,min(i+100,len(p))),stars)
        ob['起始点号']=i+1
        ob['星数']=min(len(p)-i,100)
    c['来源']='《中国古星图》彩图版 7-1、7-2、出版摹本及馆藏现状照片。点位和连线均为图像估计。'
    c['金星合计']=len(p)

