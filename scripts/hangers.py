"""The two suspended stages of the caisson. Intervals and mortise dimensions from the
literature. The concealed bearing detail and the section of the iron are approximate."""
from foundations import *
def hangers(c):
    lower=col('吊挂 ｜ 一层至二层 · 八条',c)
    upper=col('吊挂 ｜ 二层至井枋 · 八条',c)
    for j,target in enumerate((lower,upper)):
        b=B()
        z0,z1=(.046,.839) if j==0 else (.746,1.69)
        b.box((0,0,(z0+z1)*.5),(.018,.046,z1-z0),P['iron'],.0011)
        # Short transverse shoulders entirely above or below their seating surface.
        # They indicate support without pretending to reconstruct the inaccessible fasteners.
        strip=b.mesh(('上' if j else '下')+'层 · 铁条')
        b=B()
        b.box((0,0,z1-.001),(.049,.057,.011),P['iron'],.00145)
        b.box((0,0,z0+.009),(.046,.053 if j==0 else .063,.008),P['iron'],.0013)
        seats=b.mesh('铁条承肩 · 示意')
        for i in range(8):
            a=i*pi/4+j*pi/8
            tr=polar(a,1.70,0)
            ob=inst(strip,target,tr,name=('上' if j else '下')+'段吊铁 %02d'%(i+1))
            ob['连接']='三接二' if j else '二接一'
            ob['节点序号']=i+1
            ob['证据']='文献记上下各八个连接点，井三卯口 50 × 20 mm。条宽、条厚和端部承肩推定。'
            inst(seats,target,tr,name='隐蔽承肩 · %d-%02d'%(j+1,i+1))
def beams(c):
    inner=1.499;outer=1.739
    b=B()
    for i in range(8):
        a=(i+.5)*pi/4
        bb=B()
        # A single closed solid with a rectangular 20 x 50 mm through mortise.
        # Cut in a tangent frame for parallel cheeks, rather than a taper in polar coordinates.
        tilt=np.linspace(.018,pi/8-.00031,42)
        ang=[(q,None)for q in (-tilt[::-1])]+[(None,-.010),(None,.010)]+[(q,None)for q in tilt]
        nx=len(ang);slice0=nx//2-1
        rad=[inner,1.675,1.725,outer]
        coords={}
        for u,(phi,x) in enumerate(ang):
            for v,r in enumerate(rad):
                for k,z in enumerate((1.469,1.675)):
                    p=(x,-r,z)if x is not None else xyz(phi,r,z)
                    coords[u,v,k]=len(bb.v);bb.v.append(p)
        for u in range(nx-1):
            for v in range(3):
                if u==slice0 and v==1:continue
                ids=[(u,v),(u+1,v),(u+1,v+1),(u,v+1)]
                lo=[coords[(*p,0)]for p in ids];hi=[coords[(*p,1)]for p in ids]
                m=P['tan' if i in (0,7) else 'cloudD']
                bb.face(tuple(lo),m);bb.face(tuple(hi[::-1]),m)
                for j,(du,dv) in enumerate(((0,-1),(1,0),(0,1),(-1,0))):
                    a0=u+du;b0=v+dv
                    jamb=a0==slice0 and b0==1
                    if jamb or a0<0 or a0>=nx-1 or b0<0 or b0>=3:
                        nxt=(j+1)%4
                        bb.face((lo[nxt],lo[j],hi[j],hi[nxt]),P['woodD'] if jamb else m)
        ob=bb.put('井枋 · 贯通卯 %02d'%(i+1),c,frame(a=a))
        ob['卯口']='20 × 50 mm';ob['卯口中心半径_m']=1.7;ob['节点序号']=i+1
        ob['证据']='文献载直径 3.4 m 位置均布八卯，口宽、高，及吊挂关系。分材位置与隐蔽截面推定。'
def cove_mesh(name,points,rgb,i):
    """Open the same rectangular slot in the shaped lower moulding. Welded inner returns."""
    ny,nx=points.shape[:2]
    faces=grid_faces(nx,ny)
    a0=i*pi/5
    dif=(a0%(pi/4))-pi/8
    if abs(dif)>=pi/10-.002:
        return model_relief(name,points,rgb,['scld','sgold'] if i else ['scan'],metal=bool(i))
    angle=a0-dif
    co=cos(angle);si=sin(angle)
    xx=points[:,:,0]*co+points[:,:,1]*si
    rr=points[:,:,0]*si-points[:,:,1]*co
    j=int(np.argmin(abs(rr[1:-1,nx//2]-1.70)))+1
    u0,u1=[int(np.argmin(np.abs(xx[j,1:-1]-k)))+1 for k in (-.010,.010)]
    ii=(u0+u1)//2
    v0,v1=[int(np.argmin(abs(rr[1:-1,ii]-k)))+1 for k in (1.675,1.725)]
    assert u0<u1 and v0<v1
    keep=np.ones((ny-1,nx-1),dtype=bool)
    keep[v0:v1,u0:u1]=False
    col=rgb.reshape(-1,3)
    mask=keep.ravel()
    faces=faces[mask]
    matidx=(rgb[:-1,:-1,0]-rgb[:-1,:-1,2]>.204).astype('i').ravel()[mask]
    ring=[(v0,u)for u in range(u0,u1)]+[(v,u1)for v in range(v0,v1)]+[(v1,u)for u in range(u1,u0,-1)]+[(v,u0)for v in range(v1,v0,-1)]
    ids=np.array([v*nx+u for v,u in ring],dtype='i')
    co3=points.reshape((-1,3)).copy()
    for p,(v,u) in zip(ids,ring):
        x=-.010+.020*(u-u0)/(u1-u0);r=1.675+.05*(v-v0)/(v1-v0)
        co3[p,:2]=co*x+si*r,si*x-co*r
    new=np.arange(len(ids))+len(co3)
    top=co3[ids].copy();top[:,2]=1.472
    co3=np.vstack([co3,top])
    col=np.vstack([col,col[ids]*.51])
    slot=np.stack((ids,np.roll(ids,-1),np.roll(new,-1),new),axis=-1)
    f=np.vstack((faces,slot))
    mi=np.r_[matidx,np.zeros(len(ids),dtype='i')]
    used,inv=np.unique(f.ravel(),return_inverse=True)
    return mesh_np(name,co3[used],inv.reshape(-1,4),[P['scld'],P['sgold']],mi,True,col[used])

