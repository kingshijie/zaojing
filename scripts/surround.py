"""The independent, polychromed caisson display. Original wells remain separately editable."""
from shells import *
# Plan separations using the centre survey and the angular extent of the 20 groins
A=2.046
TALL=3.069
# Joint registration of the exhibition soffit. The plan in the repair report is a check
# on the lateral proportions, not a metric drawing of the new frame.
GROW=1.112  # inner coffer and outer hoop from the axial ornaments and the oblique rib feet
RAISE=.485
ARM_X=1.405
ARM_Y=2.542
ARM_RISE=.988
ARM_LENGTH=1.471
ANCHOR=(.557*ARM_LENGTH,.009,.20145)
LOW_Z=.047
# Perimeter frieze pitch and transverse distance are fitted separately from the inner ring.
# Keep the hanging grid, all temple positions and the guardians' arm anchors fixed.
XFACE=3.625814
YFACE=2.592780
def outline(b,w,h,depth,border,z,ma,thick=.023,bevel=.0016):
    for s in (-1,1):
        b.box((0,s*(h-border)*.5,z),(w,border,thick),ma,bevel)
        b.box((s*(w-border)*.5,0,z),(border,h-border*2+.001,thick),ma,bevel)
def painting(name,w,h,z,rgb,depth=.00023,mat='scan'):
    y,x=rgb.shape[:2]
    u,v=field(x,y)
    xyz=np.stack(np.broadcast_arrays((u-.5)*w,(.5-v)*h,z-depth*np.mean(rgb,axis=2)),axis=-1)
    return model_relief(name,xyz,np.clip(rgb,0.,1.),[mat])
def spandrel(c):
    from brocade import painted_spandrels
    painted_spandrels(c,A)
def coffer(name,kind,w,d):
    b=B()
    if kind==0:
        m=samples('lotus2')[0]
        inset=1
    else:
        m=samples('emblem3' if w<.70 else 'emblem4')[0][::-1,::-1]
        inset=0
    thick=.087 if kind==0 else .075
    gap=.022 if kind==0 else .036
    b.box((0,0,.097),(w-.018,d-.018,.041),P['turq'],.002)
    outline(b,w-.045,d-.045,0,.051,.055,P['greenB'],.052,.0022)
    b.box((0,0,.077),(w-.101,d-.119,.028),P['turq'],.002)
    pw=w-.213 if kind==0 else w-.213
    ph=d-.195 if kind==0 else d-.289
    b.box((0,0,.074),(pw+.035,ph+.035,.022),P['turq'],.0022)
    outline(b,pw+.012,ph+.012,0,.009,.062,P['ochre'],.0054,.0012)
    outline(b,pw-.002,ph-.002,0,.0025,.062,P['white'],.003,.0006)
    img=painting(name+' · 彩绘',pw-.006,ph-.006,.0624,m*(.92 if inset else .815))
    if kind==0:
        for r,rad in ((.392,.0023),(.312,.0017)):
            b.tube([(x,y,.061)for x,y in circle(64,pw*r)],rad,P['gilt'],6,Z,closed=True)
        for i in range(8):
            a=i*pi/4+pi/8
            b.ball(xyz(a,pw*.336,.0614),(.005,.005,.002),P['brass'],8,4)
    return [b.mesh(name+' · 台明退晕及木底'),img]
def tieplate(w):
    # Inlaid knot panels on two intersecting timbers, with a proud gilded boss.
    rgb=samples('knots')[0]
    a=painting('井口 · 卡子彩画',w*2.68,w,-.0004,rgb*.982,.00018)
    b=B()
    rosette(b,(.002,0,-.0009),w*.45)
    return a,b.mesh('卡子 · 金菊')
def placeknot(c,p,parts,a=0,plus=True):
    inst(parts[0],c,frame(p,a))
    if plus:inst(parts[0],c,frame(V(p)+Z*.00034,a+pi/2))
    inst(parts[1],c,frame(p,a))
def saffron(b,p,length,width,depth,ma='turq',angle=0):
    k=b.mark()
    b.box((0,0,depth/2),(length,width,depth),P[ma],.0027)
    for s in (-1,1):
        b.box((0,s*(width*.5-.0043),.00046),(length-.001,.006,.0044),P['brass'],.00072)
        b.box((0,s*(width*.5-.0084),.00036),(length-.003,.0018,.0025),P['ochre'],.0006)
    b.move(k,frame(p,angle))
def upper(c):
    cell=col('方井上层 ｜ 斗八井口与两列井心',c)
    spandrel(cell)
    b=B()
    dx=(TALL-A)/2;dy=2*A/7
    cap=coffer('圆光井心',0,dx,dy)
    z=.794
    knot=tieplate(.102)
    for sign in (-1,1):
        for coln in range(2):
            for j in range(-3,4):
                multi(cap,cell,frame((sign*(A+dx*(coln+.5)),dy*j,z),pi/2*sign),prefix='藻饰 %d '%(7*coln+4+j))
        for k in range(3):
            x=sign*(A+dx*k)
            saffron(b,(x,0,z-.003),2*A+.109,.108,.108,angle=pi/2)
            for j in range(8):placeknot(cell,(x,dy*(j-3.5),z-.0063),knot)
        for j in range(1,7):
            saffron(b,(sign*(A+dx),dy*(j-3.5),z-.002),dx*2-.105,.106,.097)
        for k in range(-3,4):
            placeknot(cell,(k*dy,sign*A,z-.0061),knot,plus=False)
        saffron(b,(0,sign*A,z-.0038),TALL*2+.106,.111,.108)
        # Continuous lower trim to the blue inner edge
        for m,r,h,w,t in [('indigo',.058,.078,.037,-.033),('cobalt',.082,.073,.090,-.065),('white',.123,.006,.009,-.096),('brass',.128,.018,.012,-.097)]:
            b.box((0,sign*(A+r),z+t),(TALL*2+.208,w,h),P[m],.001)
            b.box((sign*(TALL+r),0,z+t),(w,A*2+.23,h),P[m],.001)
    b.put('井字木 · 绿枋与金边、重线脚',cell)
    # transform the cap as a set; all corners remain concentric
    for child in list(cell.objects):child.matrix_basis=frame((0,0,RAISE),0,(GROW,GROW,1.))@child.matrix_basis

def stripebox(b,p,whd,ma,width=.004):
    x,y,z=p;w,d,h=whd
    b.box(p,whd,ma,width*.45)
    for s in (-1,1):
        for t in (-1,1):
            b.box((x+s*(w/2-width*.43),y,z+t*(h/2-width*.43)),(width*1.16,d,width*1.22),P['white'],.0008)
            b.box((x+s*(w/2-width*.48),y+t*(d/2-width*.48),z),(width*1.19,width*1.16,h),P['white'],.0006)
            b.box((x,y+s*(d/2-width*.48),z+t*(h/2-width*.48)),(w,width*1.19,width*1.16),P['white'],.0006)
def brightarm(b,p,w,d,h,ma,rot=0,layer=0):
    # Close profile of a Qing-style painted bracket behind the caisson's lower cloud board
    k=b.mark()
    poly=[(-.5,.99),(-.5,.62),(-.495,.525),(-.472,.342),(-.45,.244),(-.417,.136),(-.387,.09),(-.345,.07),(-.30,.026),(-.281,-.008),(-.242,-.035),(0,-.035)]
    poly.extend([(-x,z) for x,z in poly[-2::-1]])
    points=[(w*x,h*z)for x,z in poly]
    b.prism(points,-d/2,d/2,P[ma])
    for s in (-1,1):
        y=s*d*.505
        b.tube([(x,y,z)for x,z in points],.00255,P['white'],7,Y,closed=True)
        b.tube([(x*.97,y,z*.849+.008)for x,z in points],.00137,P['indigo'],6,Y,closed=True)
        b.tube([(x*.92,y*1.003,z*.63+.018)for x,z in points[1:-1]],.00191,P['white'],6,Y)
        # Painted rolled leaf at the end of the arm
        for sd in (-1,1):
            x=sd*w*.384
            a=np.linspace(0,2*pi*1.3,21)
            b.tube([(x+.039*(1-t/9)*cos(t)*sd,y*s*s,h*.564+.017*(1-t/9)*sin(t)) for t in a],.0017,P['white'],5,Y)
    if layer>0:
        for s in (-1,1):
            pos=(w*.388*s,0,h*1.099)
            stripebox(b,pos,(w*.158,d+.011,h*.356),P['blue' if ma=='greenB' else 'greenB'],.0043)
    b.move(k,frame(p,rot))
def bracket(idx):
    b=B()
    m='greenB' if idx==1 else 'blue'
    nb='blue' if idx==1 else 'greenB'
    stripebox(b,(0,.011,.017),(.148,.134,.108),P[m],.006)
    brightarm(b,(0,.01,.068),.617,.068,.096,m,layer=1)
    brightarm(b,(0,.045,.066),.353,.066,.101,m,pi/2)
    stripebox(b,(0,.149,.203),(.111,.094,.083),P[nb])
    brightarm(b,(0,.137,.242),.437,.056,.082,m,layer=1)
    brightarm(b,(0,.139,.244),.321,.061,.088,m,pi/2)
    # incised lobes at the ends of the second turn
    for s in (-1,1):
        px=[(-.016,.333),(.015,.318),(.071,.335),(.079,.313),(.114,.314),(.152,.287),(.179,.29),(.206,.273),(.22,.28),(.208,.309),(.234,.314),(.222,.322),(.248,.339),(.141,.357),(.007,.37)]
        pts=[(i*s,j-.058)for i,j in px]
        b.prism(pts,.148,.205,P[m])
        b.tube([(u,.2052,v)for u,v in pts],.0022,P['white'],6,Y,closed=True)
    stripebox(b,(0,.235,.37),(.102,.089,.093),P[nb],.0047)
    # prominent through arm aligned with the rising stack
    brightarm(b,(0,.239,.416),.357,.065,.116,m,pi/2)
    brightarm(b,(0,.252,.423),.511,.067,.101,m,layer=1)
    stripebox(b,(0,.318,.568),(.097,.084,.089),P[m],.004)
    brightarm(b,(0,.346,.611),.504,.068,.097,m,layer=1)
    stripebox(b,(0,.356,.641),(.067,.284,.086),P[m],.0044)
    stripebox(b,(0,.355,.744),(.082,.136,.066),P[nb],.0041)
    for t in (0,.022):
        b.box((0,.473-t,.603),(.061,.012,.009),P['white'],.0012)
    # backing timber and cross ties
    b.box((0,.016,.317),(.17,.098,.567),P['ver'],.0046)
    return b.mesh('外檐 · %s地斗栱'%('绿' if idx else '蓝'))
def walls(c):
    g=col('外檐 ｜ 朱壁与彩绘斗栱',c)
    parts=[bracket(i)for i in (0,1)]
    for side in range(4):
        long=side%2==0;theta=side*pi/2
        length=2*(XFACE if long else YFACE)
        edge=YFACE if long else XFACE
        base=polar(theta,edge,0)
        b=B()
        b.box((0,-.049,.375),(length+.136,.092,1.182),P['ver'],.0044)
        b.box((0,.143,.924),(length+.128,.363,.115),P['ver'],.0024)
        b.box((0,.067,.794),(length,.119,.144),P['dark'],.0035)
        b.box((0,.124,.004),(length,.095,.111),P['turq'],.004)
        b.box((0,.13,.069),(length,.096,.078),P['blue'],.005)
        b.box((0,.221,.526),(length,.11,.081),P['blue'],.004)
        b.box((0,.245,.568),(length,.132,.037),P['turq'],.003)
        b.box((0,.186,.569),(length,.012,.014),P['white'],.001)
        b.box((0,.312,.57),(length,.01,.014),P['white'],.0016)
        b.box((0,.313,.619),(length,.134,.066),P['ver'],.0016)
        b.box((0,.374,.713),(length,.099,.074),P['greenB'],.0025)
        for x in (-1,1):
            stripebox(b,(x*(length*.5-.131),.128,.32),(.128,.142,.82),P['greenB'],.005)
        b.put('披檐朱壁与穿枋 %d'%(side+1),g,base@frame((0,0,.042),0,(1,.84,1.22)))
        n=8 if long else 6
        spacing=(length-.381)/n
        for i in range(n):
            dx=(i+.5-.5*n)*spacing
            # The short return sits 10 cm further in beneath its paired coffer
            matrix=base@frame((dx,.063 if long else .003,-.172),(0), (1,.798 if long else .666,1.49))
            inst(parts[(i//2+side)%2],g,matrix,name='方井%d · 补间 %d'%(side+1,i+1))
        for end in (-1,1):
            matrix=base@frame((end*(length*.5-.082),.080,-.162),end*pi/4,(.77,.65,1.47))
            inst(parts[1],g,matrix,name='转角斗栱 %d'%side)
    # The return is independent from the height of the historical well.
    stretch=(RAISE+.794-LOW_Z)/(1.01+.395)
    for child in list(g.objects):
        child.matrix_basis=frame((0,0,LOW_Z),0,(1.,1.,stretch))@frame((0,0,.395))@child.matrix_basis
def returnrim(c):
    g=col('下檐 ｜ 蓝边金线与方格彩画',c)
    a=XFACE+.205;d=YFACE+.205
    b=B()
    for s in (-1,1):
        # lower soffit trim, from inner reveal out to the row of panels
        for x,w,h,bottom,m in [(0,.04,.139,-.018,'brass'),(.012,.018,.089,-.021,'white'),(.073,.126,.117,-.015,'cobalt'),(.146,.038,.126,-.014,'indigo'),(.173,.018,.152,-.015,'black'),(.191,.021,.138,-.01,'greenB')]:
            y1=YFACE+x;x1=XFACE+x
            for axis in (0,1):
                wid,dep=((2*x1+w),w) if not axis else (w,2*y1+w)
                px,py=(0,s*y1) if not axis else (s*x1,0)
                b.box((px,py,LOW_Z+bottom+h/2+axis*.0008),(wid,dep,h),P[m],.0018)
    b.put('方口 · 金线、青地与墨线',g)
    z=LOW_Z-.012
    knot=tieplate(.079)
    outer=.60
    from fascia import rims
    rims(g,a+outer+.3435,d+outer+.3435,z)
    for j in range(4):
        long=j%2==0
        w=a if long else d
        dep=d if long else a
        side=j*pi/2
        b=B()
        n=11 if long else 7
        ww=2*w/n
        elements=coffer('宝瓶井心',1,ww,outer)
        for k in range(n):
            x=(k+.5-n*.5)*ww
            multi(elements,g,frame(a=side)@frame((x,-dep-outer*.5,z)),prefix='檐下%02d'%(k+1))
        for pos in (-dep,-dep-outer):
            saffron(b,(0,pos,z+.00028*j),2*w+2*outer+.066 if abs(pos)>dep+.106 else 2*w+.011,.086,.121)
            b.box((0,pos,z+.123),(2*w+2*outer+.066,.208,.063),P['turq'])
        for k in range(n+1):
            x=(k-n/2)*ww
            saffron(b,(x,-dep-outer*.5,z+.00028*j+.0004),outer-.044,.079,.116,angle=pi/2)
            if k in (0,n):
                b.box((x,-dep-.5*outer,z+.147),(.191,outer+.08,.107),P['turq'],.0022)
            for f in (0,1):
                if (k==n or k==0) and f==0 and not long:continue
                placeknot(g,frame(a=side)@V((x,-dep-outer*f,z-.0024)),knot,side)
        for m,y,h,dz,t in [('indigo',.043,.016,.002,.108),('blueL',.130,.167,.006,.122),('black',.212,.036,.008,.13),('indigo',.267,.092,.029,.109),('dark',.308,.034,.042,.34)]:
            b.box((0,-dep-outer-y,z+dz+.5*t+j*.0006),(2*(w+outer+y+h*.5),h,t),P[m],.0023)
        b.box((0,-dep-outer*.5,z+.116),(2*(w+outer+.104),outer+.163,.036),P['turq'])
        b.box((0,-dep-outer*.596,z+.236),(2*(w+outer+.224),outer+.471,.219),P['woodD'],.003)
        b.box((0,-dep-outer*.571,z+.573),(2*(w+outer+.158),outer+.413,.488),P['bg'],.0038)
        b.box((0,-dep-outer*.539,z+.829),(2*(w+outer+.162),outer+.443,.194),P['red'],.004)
        b.put('檐下 · 木框与退晕 %d'%(j+1),g,frame(a=side))
        # Tapered continuous counter-scroll painted on the external edge
        b=B()
        size=2*(w+outer+.036);count=round(size/.223);step=size/count
        y0=-dep-outer-.13
        for which in range(3):
            line=[]
            for i in range(count):
                for q in seq(26)[1 if i else 0:]:
                    t=(i+q)*pi
                    h=.0721-.0107*which
                    x=-size/2+(i+q)*step
                    y=y0+h*sin(t)
                    line.append((x,y,z+.00489+j*.0006+which*.00012))
            b.tube(line,[.00667,.00435,.00273][which],P[['cobalt','white','powder'][which]],7,Z,aspect=.193)
        # A returning volute shares its tangent with every arch. Two painted tones with a tapered tip.
        for k in range(count):
            s=-1 if k%2 else 1
            base=(k+.5)*step-size/2
            for m in (0,1,2):
                pts=[]
                for f in seq(64):
                    t=f*pi*2.54-.14
                    r=(1.-f*.918)
                    x=base-.0136+(.0796-.0116*m)*r*sin(t)
                    y=y0+s*((.0651-.0098*m)*r*cos(t)+.0021-.0253*f)
                    pts.append((x,y,z+.00469+j*.0006-m*.000096))
                b.tube(pts,lambda q:[.0073,.00399,.00294][m]*min(1.,1.171-q*.913),P[['cobalt','white','powder'][m]],8,Z,aspect=.189)
            b.ball(pts[-1],(.0051,.0053,.00109),P['indigo'],8,5)
        b.put('外圈 · 旋子卷草 %d'%(j+1),g,frame(a=side))
    corner=coffer('转角井心',1,outer,outer)
    for i in range(4):
        rot=i*pi/2
        multi(corner,g,frame(a=rot)@frame((a if i%2==0 else d, -d if i%2==0 else -a,z))@frame((outer*.5,-outer*.5,0)),prefix='转角')
        placeknot(g,frame(a=rot)@V(((a if i%2==0 else d)+outer,-(d if i%2==0 else a)-outer,z-.003)),knot,rot)

def cloud_depth(rgb):
    # Separate the narrow white ridges from the side walls of the hollowed-out blue ground.
    g=rgb[...,0]*.59+rgb[...,1]*.34+rgb[...,2]*.07
    strength=np.clip((g-.21)*1.39,0,1)
    L=np.clip((g-.46)*1.9,0,1)**1.14
    # two scales of curvature: the split gouge and the broader hollow
    def blur(a,r):
        for _ in range(r):
            k=np.pad(a,1,mode='edge')
            a=.46*a+.135*(k[2:,1:-1]+k[:-2,1:-1]+k[1:-1,:-2]+k[1:-1,2:])
        return a
    h=.598*blur(strength,5)+.22*strength+.182*blur(strength,19)
    alb=np.array([.074,.116,.465])+np.array([.872,.810,.502])*L[...,None]
    alb=alb*.85+rgb*.11
    return h,alb
def bluecell(length,i):
    # The side and bottom of each carved wood member are separate reliefs that close back into the timber.
    rgb=samples('faceblue')[0]
    half=rgb.shape[1]//2
    rgb=rgb[:int(.922*len(rgb)),i*half:(i+1)*half]
    h,rgb=cloud_depth(rgb)
    u,v=field(rgb.shape[1],len(rgb))
    def edge(u):return .268+.053*np.cos(pi*u)**8+.0032*np.sin(21*u)+.003*np.cos(45*u)
    x=(u-.5)*length;d=edge(u)
    w=np.minimum(1,np.minimum(v,1-v)*15)
    z=.026-.029*h*(.5+.5*w)
    side=np.stack(np.broadcast_arrays(x,d+.012*h-.002,.025+v*.139),2)
    loc=np.stack(np.broadcast_arrays(x,v*(d+.0045*h),z),2)
    foot=model_relief('白粉卷云 · 仰面深雕',loc,rgb,['cloudblue'],swap=True)
    inner=model_relief('白粉卷云 · 回纹侧口',side,rgb*.91,['cloudblue'],swap=True)
    b=B()
    b.surface([[(xx,r,z) for r,z in ((0,.026),(.17,.026),(dd,.026),(dd-.0001,.173),(.0,.173))] for xx,dd in zip(x[0,:-1:2].tolist()+[float(x[0,-1])],d[0,:-1:2].tolist()+[float(d[0,-1])])],P['blue'],closed=True,caps=True,sm=False)
    return [foot,inner,b.mesh('连云板 · 木胎')]
def frieze_corner(w):
    # A single corner block turned into the return. Both ends continue the same rebate.
    rgb=samples('faceblue')[0]
    rgb=rgb[:int(.938*len(rgb)),int(.666*len(rgb[0])):int(.953*len(rgb[0]))]
    h,rgb=cloud_depth(rgb)
    u,v=field(rgb.shape[1],len(rgb))
    x=-w*(1-u);y=w*v
    foot=model_relief('转角 · 抹角卷云仰雕',np.stack(np.broadcast_arrays(x,y,.0245-.029*h),2),rgb,['cloudblue'],swap=True)
    q=field(rgb.shape[1],len(rgb))
    y=w+.011*h-.0007
    z=.022+v*.152
    sides=[]
    for mat in [
        np.stack(np.broadcast_arrays(-w*(1-u),y,z),2),
        np.stack(np.broadcast_arrays(-y,w*(1-u),z),2)]:
        sides.append(model_relief('转角 · 侧口',mat,rgb*.94,['cloudblue'],swap=True))
    b=B()
    b.box((-.5*w,.5*w,.10),(w,w,.150),P['blue'],.0035)
    return [foot,*sides,b.mesh('转角 · 蓝地木胎')]
def arm():
    """Lateral relief continues around the convex nose of each support."""
    rgb=samples('armblue')[0]
    rgb=rgb[:int(.90*len(rgb)),:int(.948*len(rgb[0]))]
    h,rgb=cloud_depth(rgb)
    u,v=field(rgb.shape[1],len(rgb))
    L=.840;shoulder=.676
    def stroke(x):return .019*np.sin(x/L*pi)
    def width(x):
        a=np.minimum(x/shoulder,1.)
        v=np.clip((x-shoulder)/(L-shoulder),0.,.99999)
        return (.1585+.0076*np.cos(a*13+.72)-.0068*a+.0047*np.sin(a*36.93-.341))*np.sqrt(1-v*v)
    R=width(shoulder)
    x=L*u;w=width(x)
    y=(2*v-1)*(w+.0059*h)+stroke(x)
    pts=np.stack(np.broadcast_arrays(x,y,.024-.0309*h),2)
    pieces=[model_relief('斜撑 · 卷云仰雕',pts,rgb,['cloudblue'],swap=True)]
    for s in (-1,1):
        x=shoulder*u
        y=s*(width(x)+.015*h-.0002)+stroke(x)
        z=.018+.153*v
        pts=np.stack(np.broadcast_arrays(x,y,z),2)
        pieces.append(model_relief('斜撑 · 侧面云气',pts,rgb*.94,['cloudblue'],swap=s>0))
    a=(u-.5)*pi
    d=.0016+.014*h
    x=shoulder+(L-shoulder+d)*np.cos(a)
    y=(R+d)*np.sin(a)+stroke(x)
    pts=np.stack(np.broadcast_arrays(x,y,.019+.152*v),2)
    pieces.append(model_relief('斜撑 · 圆头回雕卷云',pts,rgb*.98,['cloudblue']))
    b=B()
    b.surface([[(L*t,stroke(L*t)+width(L*t)*s,z)for s,z in [(-.995,.024),(.995,.024),(.997,.154),(.916,.172),(-.916,.172),(-.997,.154)]]for t in seq(128)],P['blue'],True,sm=False,caps=True)
    # timber shoe is narrower than its carrier. A pair of pegs locates the statue base on the support.
    b.box((.576,.009,.17),(.366,.248,.039),P['blue'],.0049,a=.028)
    b.box((.579,.009,.19),(.292,.214,.024),P['woodD'],.0038)
    for s in (-1,1):
        b.rod((.49,.103*s,.178),(.49,.103*s,.195),.011,P['woodD'],12)
    pieces.append(b.mesh('斜撑 · 蓝漆木胎与承座'))
    return pieces

def cloudfrieze(c):
    g=col('云板 ｜ 白粉青地、四隅斜撑',c)
    b=B()
    for j in range(2):
        w=(YFACE if j else XFACE)-.321
        dist=XFACE if j else YFACE
        n=6 if j else 8
        parts=[bluecell(2*w/n+.0006,k)for k in range(2)]
        for s in (0,1):
            angle=pi/2*j+pi*s
            for i in range(n):
                x0=2*w*((i+.5)/n-.5)
                matrix=polar(angle,dist,LOW_Z)@frame((x0,.0,.0))
                multi(parts[(i+s)%2],g,matrix,prefix='下口 %d-%d  '%(j+1+s*2,i+1))
            b.box(xyz(angle,dist-.123,LOW_Z+.167),(w*2+.55,.245,.164),P['blue'],.005,angle)
    b.put('方井 · 蓝地枋芯',g)
    unit=frieze_corner(.321)
    for i in range(4):
        a=i*pi/2
        x=XFACE if i%2==0 else YFACE
        y=YFACE if i%2==0 else XFACE
        multi(unit,g,frame(a=a)@frame((x,-y,LOW_Z)),prefix='转角  ')
    arms=arm()
    for sx in (-1,1):
        for sy in (-1,1):
            p=(sx*ARM_X,sy*ARM_Y,LOW_Z+.001)
            angle=atan2(-sy*.731,sx*.419)
            ob=link_group(arms,'斜托 · %s%s'%('右' if sx==1 else '左','上' if sy==-1 else '下'),g,matrix=frame(p,angle,(ARM_LENGTH,1.,ARM_RISE)))
            ob['承托']='木雕力士基座'
def make(c):
    upper(c)
    walls(c)
    cloudfrieze(c)
    returnrim(c)

