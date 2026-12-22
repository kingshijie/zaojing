"""Painted face board below the display case and the turned corner of the refurbished surround."""
from foundations import *
def rims(g,half_long,half_short,z):
    # Full width at eaves, including painted vertical returns.
    panel=samples('edgeflowers')[0]
    w=panel.shape[1]
    # Images of the edge show a central run of diamonds and gammadion knots, end fields of paired flowers.
    # Long edge increases the diamonds by two matched pairs per half. Both have their own timber blank.
    for n,wid,dep in ((0,half_long,half_short),(1,half_short,half_long)):
        a=panel[:,:int(w*.9645)]
        if not n:
            q=panel[:,int(w*.6888):int(w*.9645)]
            a=np.concatenate((a,q),axis=1)
        h,l=a.shape[:2]
        u,v=field(l,h)
        x=-wid+.0184+u*(wid-.01816)
        # Surface of a single upright painted perimeter face with minute pigment thickness
        relief=.00053*np.mean(a,axis=2)+.00023*np.sin(u*47+v)*np.cos(v*3)
        y=-dep-.0019-relief
        k=z+.3987-v*.3687
        pts=np.stack(np.broadcast_arrays(x,y,k),axis=-1)
        board=model_relief('檐板 · 旋花团纹与方胜锦 %d'%(1+n),pts,a,['scan'],swap=True)
        b=B()
        b.box((0,-dep+.054,z+.214),(wid*2,.108,.373),P['blue'],.003)
        for h,d,t,dz,m in [(.029,.146,.026,-.014,'black'),(.013,.156,.047,-.018,'indigo'),(.012,.128,.396,-.007,'indigo'),(.009,.105,.407,-.004,'ochre'),(.315,.166,.566,.012,'tan'),(.016,.182,.729,.011,'dark')]:
            b.box((0,-dep+dz+.5*d,z+t),(wid*2+.004,d,h),P[m],.0019)
        b.box((0,-dep+.186,z+.832),(wid*2-.176,.127,.216),P['dark'],.0023)
        for s in (-1,1):
            b.box(((wid-.017)*s,-dep-.005,z+.211),(.036,.025,.380),P['indigo'],.0025)
            b.box(((wid-.021)*s,-dep-.015,z+.211),(.012,.008,.378),P['white'],.001)
        wood=b.mesh('外檐板 · 板身和收边 %d'%(1+n))
        for j in range(2):
            a=n*pi/2+j*pi
            inst(wood,g,frame((0,0,.0004*n),a))
            for sx in [-1,1]:
                inst(board,g,frame((0,0,0),a,(sx,1,1)),name='外檐锦纹 · %d%s'%(1+n+2*j,'左' if sx>0 else '右'))
def emblazon(c):
    # Radial painted blocks at the foot of each of the twenty groins.
    from surround import RAISE,GROW
    rgb=samples('knots')[0]
    h,w=rgb.shape[:2]
    rgb=rgb[:,int(w*.027):int(w*.98)]
    u,v=field(rgb.shape[1],len(rgb))
    m=.7985+RAISE
    rr=(1.943+.117*u)*GROW
    a=(v-.5)*.04513
    pts=radial(a,rr,m-.00136-.00017*np.mean(rgb,axis=2))
    me=model_relief('菊心卡子 · 双向彩云',pts,rgb*.788,['scan'],swap=True)
    b=B()
    r=2.004*GROW
    p=xyz(0.,r,m-.0029)
    # Rolled rim, 24 individually fluted petals and the painted dot on blue ground.
    b.rod(p+Z*.0024,p-Z*.0018,.0326,P['gilt'],48)
    for i in range(24):
        a=i*tau/24.
        n=xyz(a,1.)
        d=V((cos(a),sin(a),0))
        paths=[]
        for v in seq(10):
            w=.00273+.00318*sin(v*pi)**.638
            mid=p+n*(.015+.0211*v)
            paths.append([mid+d*(s*w)-Z*(.00199+.00361*sin(v*pi)**.633*(1-s*s*.82))for s in [-1,-.58,0,.58,1]])
        b.surface(paths,P['gilt' if i%3 else 'brass'])
        b.tube([q[2]for q in paths],.00064,P['brass'],6)
        b.tube([q[0]for q in paths],.00071,P['bronze'],6)
        b.ball(paths[-1][2],(.00266,.00314,.00161),P['brass'],9,5,(n,d,Z))
    b.rod(p-Z*.0003,p-Z*.0057,.019,P['brass'],38)
    b.rod(p-Z*.0051,p-Z*.0063,.0152,P['blue'],40)
    b.ball(p-Z*.0062,(.0029,.0029,.00113),P['white'],12,6)
    ro=b.mesh('二十肋 · 沥粉贴金菊花与团青')
    # A second painted tongue rises over the turned-down rib
    u,v=field(rgb.shape[1],len(rgb))
    R=.0
    l=rgb[:,int(.59*rgb.shape[1]):]
    u,v=field(l.shape[1],len(l))
    # arc around the narrow, upright lip of the circular band
    tongue=model_relief('金边下垂卡子',radial((v-.5)*.0425,1.9415*GROW-.00086-.00013*np.mean(l,axis=2),m+.003+u*.078),l*.862,['scan'],swap=True)
    for i in range(20):
        for data in (me,ro,tongue):
            inst(data,c,frame(a=(i+.5)*pi/10))

