"""The two domes. Curved boards, groins, repaired planking, rear wall and painted rafters."""
from foundations import *
def rosette(b,p,rad,normal=V((0,0,-1)),style=0):
    u,v,n=normbasis(normal)
    p=V(p)
    for i in range(16 if style==0 else 12):
        a=i*tau/(16 if style==0 else 12)
        d=cos(a)*u+sin(a)*v
        mid=p+d*(rad*.695)
        b.ball(mid,(rad*.30,rad*.161,rad*.050),P['gilt' if i%3 else 'ochre'],8,4,(d,n.cross(d),n))
    b.rod(p-n*.002,p+n*.002,rad*.65,P['gilt'],24)
    b.rod(p+n*.001,p+n*.003,rad*.54,P['blue'],24)
    b.ball(p+n*.003,(rad*.15,rad*.15,.0011),P['white'],9,5,(u,v,n))
def belt(b,r,d,z,h,ma,trim=None):
    b.band(r-d/2,r+d/2,z-h/2,z+h/2,P[ma],320,b=.002)
    if trim:
        for rr in (r-d*.5,r+d*.5):
            b.band(rr-.0033,rr+.0033,z-h/2-.0024,z-h/2+.004,P[trim],320,b=.001)
def outerdome(c):
    wood=col('外阳马 ｜ 二十段曲面彩绘与青绿木肋',c)
    with np.load(DATA/'bays3.npz') as f:
        plates=np.float32(f['rgb'])/255
    b=B()
    from surround import GROW,RAISE
    belt(b,2.001*GROW,.119*GROW,.844+RAISE,.091,'turq','ochre')
    from fascia import emblazon
    emblazon(wood)
    belt(b,1.729,.062,1.506,.086,'tan','dark')
    b.put('内外圈梁 · 金线与地仗',wood)
    pitch=pi*.1
    def axis(q):
        return 1.741+(2.001*GROW-1.741)*q+.046*np.sin(np.pi*q),1.529-(.67-RAISE)*q+.0708*q*(1-q)
    # polyptych of surviving heavenly officials. Measured samples replace no 3D woodwork.
    # The blank board is retained, a sequence in visit07 rather than a whole intact ring.
    # The sequence of hidden sections is an estimate. Zero angle is on the -Y axis, CCW viewed from above.
    layout=[8,3,9,13,12,11,14,15,7,4,5,23,24,25,26,2,27,10,28,6]
    for i,idx in enumerate(layout):
        rgb=plates[idx]
        if idx==10:rgb=rgb[14:-16,9:-9]
        elif idx==14:rgb=rgb[12:-9,11:-22]
        elif idx==15:rgb=rgb[13:-9,18:-23]
        else:rgb=rgb[4:-4,9:-8]
        rgb=rgb[::LOD,::-LOD]
        h,w=rgb.shape[:2];u,v=field(w,h)
        angle=i*pitch
        a=angle+(u-.5)*(pitch-.023)
        R,Z=axis(v)
        Z=Z+.0012*np.cos((u*5.2+.36*i)*pi)+.0006*np.cos(u*43+v*1.05)
        pts=radial(a,R,Z)
        me=model_relief('诸天彩绘 · %02d'%(i+1),pts,np.clip(rgb*(.855+.035*(i%4)),.0,1),['scan'])
        ob=inst(me,wood)
        ob['取样索引']=int(idx)
        ob['表面']=('据实物近照，遮挡处和次序待核。' if idx>=10 else '展陈屏幕采色，校正曲率及色调。同组推配，其板序待考。')
        ob['摄影底本']=('北京旅游网 · 图一' if idx>=23 else '北京旅游网 · 图七' if idx>10 else '北京旅游网 · 图六' if idx==10 else '藻饰华章 · 展示屏')
        if i in (14,16):ob['表面']='实物仅可辨局部，下缘以旧底色衔接。'
        if i==6:ob['表面']='保留实物照片中的素板痕迹。'
    # rib geometry carries painted white fillets and a gilded rosette below the foot
    b=B()
    angles=np.linspace(-pitch*.5,pitch*.5,18)
    for j,spec in enumerate([(.006,.009,'woodD'),(.023,.05,'dark')]):
        dr,dz,m=spec
        b.surface([[xyz(t,r+dr,z+dz) for t in angles] for r,z in [axis(t) for t in seq(23)]],P[m],sm=True,rev=bool(j))
    for side in [-1,1]:
        b.surface([[xyz(t,r+dr,z+dz) for dr,dz in ((.006,.009),(.023,.05))] for r,z in [axis(t) for t in seq(23)] for t in [side*pitch*.5]],P['dark'],sm=True)
    bg=b.mesh('外圈阳马 · 背板木胎')
    b=B()
    rows=[]
    for v in seq(28):
        r,z=axis(v)
        rows.append([(x,-r+.068-d,z-.022+.45*d) for x,d in [(-.041,.006),(-.035,0),(.035,0),(.041,.006),(.041,.132),(-.041,.132)]])
    b.surface(rows,lambda j,i:P['turq' if i==1 else 'gilt' if i in (0,2) else 'greenB'],True,sm=False,caps=True,rev=True)
    for side in (-1,1):
        b.tube([(side*.035,-axis(q)[0]+.069,axis(q)[1]-.021) for q in seq(24)],.0025,P['ochre'],7)
        b.tube([(side*.03,-axis(q)[0]+.071,axis(q)[1]-.021) for q in seq(24)],.001,P['white'],6)
    r,z=axis(.97)
    foot=(0,-r+.07,z-.023)
    b.box((0,-1.983*GROW,.853+RAISE),(.084,.123,.071),P['turq'],.004)
    rib=b.mesh('外阳马 · 金边石绿与菊心')
    for i in range(20):
        inst(bg,wood,frame(a=i*pitch))
        inst(rib,wood,frame(a=(i+.5)*pitch),name='阳马 %02d · 青地'%(i+1))
def backwall(c):
    wood=col('背板 ｜ 井三彩云与壁龛背木',c)
    b=B()
    b.band(1.613,1.654,1.625,2.355,P['green'],n=256)
    for z in (1.717,2.230):
        b.band(1.597,1.635,z-.021,z+.021,P['red'],256,b=.002)
    for i in range(32):
        t=tau*(i+.5)/32
        b.box(xyz(t,1.639,1.975),(.039,.072,.633),P['tan'],.002,t)
    b.put('井三 · 壁板背衬与楞木',wood)
    # fine painted cloud scrolls on the back of the third well
    rgb,h=samples('underside4',max(2,LOD))
    rgb=np.vstack((rgb,rgb[:,::-1],rgb))
    u,v=field(len(rgb[0]),len(rgb))
    pts=radial(tau*u,1.608+.0014*np.sin(tau*64*u),2.27-v*.586)
    inst(model_relief('井三 · 彩云壁板',pts,rgb*.76,['scan']),wood)
def innerdome(c):
    wood=col('内阳马 ｜ 星宿背板与缺失处木板',c)
    rgb=samples('starbays')[0]
    h,w=rgb.shape[:2];wid=w//4
    samplewood=samples('plainrim')[0]
    num=len(samplewood[0])//4
    def axis(q):
        return 1.034+.402*q-.139*(1-q)**2,3.066-.698*q+.077*np.sin(q*pi)
    b=B()
    for i in range(8):
        ang=i*pi/4
        a0=ang-pi/8;a1=ang+pi/8
        n=6 if i%2 else 5
        for j in range(n):
            a=a0+(a1-a0)*j/n+.00065; e=a0+(a1-a0)*(j+1)/n-.00065
            ma=P[('woodD','cloudD','woodD','woodD','woodD','cloudD')[j] if (i==7 and j<3) or (i==1 and j in [1,4]) else ('ash1','ash1','ash2','ash3','ash1','ash2')[(i*7+j)%6]] if i%2==1 or i==6 else P['tan']
            m=.0022*(j%3)
            rows=[]
            for v in seq(20):
                r,z=axis(v)
                rows.append([xyz(t,r+d+.012,z+d*.38+m+.003)for t,d in ((a,0),((a+e)/2,0),(e,0),(e,.033),(a,.033))])
            b.surface(rows,ma,True,sm=False,caps=True)
        # original coloured panels are only visible in some sectors; keep the repairs visible
        if i in (0,2,4,6):
            idx=(i//2)%4
            colr=rgb[:,idx*wid:(idx+1)*wid]
            u,v=field(len(colr[0]),len(colr))
            a=ang+(u-.5)*(pi/4-.054)
            R,Z=axis(.242+.47*v)
            R=R-.007
            label='内阳马 · 星宿图残幅 %d'%(idx+1) if i!=6 else '内阳马 · 缺绘木板'
            ob=inst(model_relief(label,radial(a,R,Z),colr*.90 if i!=6 else colr*.88,['scan']),wood)
        rows=[]
        for q in seq(20):
            r,z=axis(q)
            rows.append([xyz(a1+t,r+d,z+d*.44)for t,d in ((-.039,-.031),(.039,-.031),(.039,.069),(-.039,.069))])
        b.surface(rows,P['dark' if i%3==0 else 'woodD'],True,sm=False,caps=True)
    b.put('内圈阳马 · 拼板、八肋及缺绘部位',wood)
    b=B()
    for j in range(8):
        a=pi*j/4-pi/8
        b.sector(.985,.248,3.025,3.122,a+.001,a+pi/4-.001,P['tan' if j%3 else 'raw'],32)
    b.band(.851,.882,3.039,3.102,P['dark'],256,b=.003)
    for j in range(8):
        idx=(j//2+j%2)%4
        sr=samplewood[:,idx*num:(idx+1)*num, :]
        if j%2:sr=sr[:,::-1]
        u,v=field(len(sr[0]),len(sr))
        rr=.866+.237*v
        angle=(j+u-.5)*pi/4+.0013*(1-2*u)
        mesh=model_relief('素框 · 松木纹 %02d'%(j+1),radial(angle,rr,3.0244+.0002*np.sin(160*u+v)),sr*.956,['scan'])
        inst(mesh,wood)
    b.band(.858,.869,3.027,3.041,P['tan'],256,b=.002)
    b.put('盖井 · 后配素圆框（留素无雕）',wood)
