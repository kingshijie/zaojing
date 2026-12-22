"""Four individually posed carved attendants. Sculpture recipes in millimetres. Their final vertices are metres."""
from geom import *
from paint import P
from math import asin,exp
from surround import LOW_Z,ARM_X,ARM_Y,ARM_RISE,ANCHOR,RAISE
def geo(b,name):
    b.v=[(p[0]*.001,p[1]*.001,p[2]*.001)for p in b.v]
    me=b.mesh(name)
    for j,ma in enumerate(me.materials):
        if ma==P["gilt"]:me.materials[j]=P["figold"]
    return me
def scurve(x):
    return x*x*(3-2*x)
def clamp(x,a=0,b=1):return min(b,max(a,x))
def interpolate(profile,steps=3):
    # Cubic interpolation on rings and other property tracks
    v=np.asarray(profile,dtype='f')
    pts=[v[0]]
    for j in range(len(v)-1):
        a,b,c,d=v[max(0,j-1)],v[j],v[j+1],v[min(len(v)-1,j+2)]
        for q in range(steps):
            t=(q+1)/steps
            pts.append(b+(c-a)*(.5*t)+(2*a-5*b+4*c-d)*(.5*t*t)+(3*b-a-3*c+d)*(.5*t*t*t))
    return np.float32(pts).tolist()
def taper(w,ex=.56,a=.1):return lambda t:w*(a+(1-a)*sin(pi*t)**ex)
def shape(b,prof,m,n=42,s=3,warp=None):
    rows=[]
    for z,x,y,wx,wy in interpolate(prof,s):
        row=[]
        for i in range(n):
            a=tau*i/n
            pt=x+sin(a)*wx,y-cos(a)*wy,z
            row.append(warp(a,*pt) if warp else pt)
        rows.append(row)
    b.surface(rows,m,True,caps=True)
def slash(b,pts,rad,mat,n=8):
    b.tube(curve(*pts,n=5),taper(rad,.65,.09),P[mat] if type(mat)==str else mat,n)
def bead(b,p,r,m,az=0):
    d=xyz(az,1,0)
    u=V((cos(az),sin(az),0))
    b.ball(p,(r,r,r*.54),P[m],10,5,(u,Z,d))
def curl(b,p,r,d,m='gilt',ang=0,sign=1,elev=0,rad=1.9,n=21):
    u,v,w=normbasis(d)
    pts=[]
    for t in seq(n):
        a=ang+sign*t*2.87*pi
        pts.append(V(p)+(u*cos(a)+v*sin(a))*r*(.99-t*.92)+w*t*elev)
    b.tube(pts,lambda t:rad*(1.-t*.64),P[m],7,w,aspect=.77)
def wear(b,salt,mag=1):
    q=np.array(b.v,dtype='f')
    rng=np.random.default_rng(salt)
    # Sculptural tool facets and local nicks. No fabricated large-scale gaps.
    delta=np.zeros_like(q)
    for amp,rate,size in [(.51,.083,3),(.33,.277,4),(.072,.81,3)]:
        f=rng.normal(0,rate,(3,size)).astype('f')
        g=rng.normal(0,1,(size,3)).astype('f')
        delta+=np.float32(amp/size)*np.sin(q@f+np.float32(salt*.39))@g
    b.v=(q+mag*delta).tolist()
def face(idx):
    import regalia
    skin=P[buff(idx)]
    b=B();c=B()
    # dimensions of the cheeks, chin, ears and temples of a carved, square-jawed face
    shape_profile=[
        (-90,20,29,-17),(-86,39,49,-18),(-80,52,62,-17),(-67,65,73,-10),(-48,74,79,-4),
        (-28,80,81,-1),(-10,82,81,1),(10,81,79,2),(30,81,78,4),(50,77,74,5),(65,60,58,8),(77,28,36,8)]
    faceprofile=np.array(interpolate(shape_profile,9))
    pz=faceprofile[:,0]
    def surface(x,z):
        x0=abs(x)
        wx,ry,y=[float(np.interp(z,pz,col))for col in faceprofile.T[1:]]
        g=lambda a,b:exp(-a*a-b*b)
        t=(x0/wx)
        y-=ry*max(.001,1.-min(.998,t)**2.44)**.464
        y-=(8.06 if idx==0 else 9.87)*g((x0-42)/25.,(z+25)/20.5)  # raised cheek
        y+=(8.35 if idx==0 else 10.39)*g((x0-33)/21.,(z-3)/13.9)
        lid=5.2+[11.8,17.,12.5,15.2][idx]*min(1,x0/61.)+2.7*sin(x0/73*pi)
        y-=12.7*g((x0-29)/36,(z-lid)/7.95)
        y-=10.7*g(x0/10.9,(z+.85)/22.)
        y-=9.81*g((x0-3)/36.,(z+45.)/15.52)
        y-=7.77*g(x0/32.,(z+72.)/10.1)
        y-=3.2*g((x0-5.5)/3.8,(z+37)/8.3)
        y+=2.75*g((x0-25-8*sin((z+39)*.066))/3.2,(z+26)/9)
        y-=6*g((x0-53)/13,(z+49)/24)
        y+=3.8*g((x0-8)/19.,(z+58.)/3.9)
        return y
    rows=[]
    for z,r,d,offset in faceprofile:
        row=[]
        for i in range(132):
            t=tau*i/132;s=sin(t);q=cos(t)
            x=r*s
            y=offset-d*q
            if q>0:
                y=blend(y,surface(x,z),scurve(clamp(q*4.3)))
            row.append((x,y,z))
        rows.append(row)
    b.surface(rows,skin,True,caps=True)
    eyespace=[34.9,32.6,33.1,35.1][idx]
    def pt(x,z,dep):return V((x,surface(x,z)-dep,z))
    # Eyes, curled lids and traces of painted eyebrow. The eyes are fitted to carved sockets.
    for side in (-1,1):
        w=[13.76,14.15,13.59,13.88][idx];ht=[6.13,7.22,6.32,7.02][idx]
        def eyelid(t,s):
            u=2*t-1
            zc=1.54*u+side*.38+.18*idx-(1.12 if idx==0 else .71)
            dh=ht*max(0,1-u*u)**.824
            x=side*(eyespace+w*u)
            # A continuous convex eyeball. A simple offset along the surface of the socket
            # would leave the centre depressed and create a gap below the lid in low views.
            a=surface(x,zc-dh);d=surface(x,zc+dh)
            depth=.377+2.66*max(0.,1.-u*u)**.677+(1.-s*s)*3.74*(1.-u*u)
            return V((x,blend(a,d,.5+.5*s)-depth,zc+s*dh))
        rows=[[eyelid(.003+.994*t,2*v-1) for t in seq(36)]for v in seq(16)]
        b.surface(rows,P['shell'],rev=side<0)
        # Small iris and contracting pupil conforming to the surface of the eyeball
        for rr,ma,delta in [(5.29,'lid',.17),(4.82,'iris',.25),(3.03,'black',.31)]:
            rows=[]
            for ri in [.07,.43,.74,1.]:
                row=[]
                for j in range(23):
                    a=j*tau/23
                    t=.5+(-1.33+rr*ri*cos(a))/(2*w)
                    s=((-.728 if idx==0 else -.32)+rr*ri*sin(a))/ht
                    p=eyelid(t,s)
                    row.append(p-Y*delta)
                rows.append(row)
            b.surface(rows,P[ma],True,sm=True,rev=side>0)
        for top in (1,-1):
            path=[eyelid(t,top)for t in seq(36)]
            rows=[]
            for v in seq(9):
                row=[]
                for t,q in zip(seq(36),path):
                    shoulder=.19+.81*max(0.,sin(pi*t))**.55
                    tx=q.x+side*v*(t-.5)*3.4
                    tz=q.z+top*(6.62 if top>0 else 7.3)*shoulder*v
                    dep=surface(q.x,q.z)-q.y
                    ty=surface(tx,tz)-blend(dep,-1.28,v)+.39*v-1.61*sin(pi*v)*shoulder
                    row.append((tx,ty,tz))
                rows.append(row)
            b.surface(rows,skin,rev=side*top<0)
            b.tube(path,taper(2.17 if top==1 else 1.64,.58,.21),skin,9,Y,aspect=1.16)
            if top==1:b.tube([p-Y*1.95-Z*.41 for p in path],taper(1.2),P['lid'],7,Y)
            start=1 if top==1 else -1
        for j in range(2):
            pts=[pt(side*(21.+t*36),-9.-j*3.61-2.21*sin(t*pi)+7.9*t**2,.06)for t in seq(21)]
            b.tube(pts,taper(.9 if j==0 else .61),P['skinD'],7,Y)
        pts=[(side*x,z)for x,z in [(3,6),(11,[10,9.,8.5,9.6][idx]),(23,12+idx*.77),(40,[16.,19.8,17.6,18.1][idx]),(57,[18.7,23.,21.,22.7][idx]),(70,19.5)]]
        for j in range(3):
            arc=[pt(x,z-j*2.06,1.79-j*.22) for x,z in interpolate(pts,6)]
            b.tube(arc,taper(2.56 if j==0 else .93,.61,.07),P['skinD' if idx in [0,2] and j!=1 else 'lid'],9,Y,aspect=.70)
        slash(b,[pt(side*r,h,.35)for r,h in [(6,10),(4,19),(5,26),(11,31)]],1.24,skin)
        # Inlaid earlobes and undercut ear, shaped to the head, not a separate sphere.
        def ear(a,t):
            x=side*(82+t*(16.2*sin(a)+3.2*cos(a)))
            y=-11+8.8*t*sin(a)+6*cos(a)-4*t*t
            z=31.7*cos(a)*t-10.4
            return V((x,y,z))
        b.surface([[ear(k*tau/32,t)for k in range(32)]for t in (.021,.30,.57,.78,.95,1.)],skin,closed=True,rev=side<0)
        b.tube([ear(j*tau/42,.863)-Y*2.39 for j in range(42)],5.21,skin,11,Y,closed=True)
        b.tube([ear(a,.60)-Y*2 for a in np.linspace(-.9,2.87,25)],taper(2.92),P['skinD'],9,Y)
        b.ball((80*side,-7.,-17),(12,14.2,25.6),skin,17,13)
        b.ball((side*86,-16,-32),(8.3,9.21,10.6),skin,15,10)
        slash(b,[ear(a,.53)-Y*5.18 for a in [1.7,1.1,.4,-.4,-1.63]],3.38,skin)
        if idx!=2:
            b.tube([(side*(85+7.0*cos(j*tau/22)),-20.6,-40.7+10.*sin(j*tau/22))for j in range(22)],2.8,P['bronze'],8,Y,closed=True)
            b.ball((side*86,-25.,-34),(3.9,3.0,4.1),P['pfoil'],10,6)
    # Long central bridge, broad downturned nose and nostrils.
    shape(b,[(-34,0,-85,3,5),(-29,0,-91,10,8),(-24,.65,-92,14,15.6),(-19,.43,-92,15,17.2),(-13,0,-91,11,12),(-4,0,-85,8.6,11.2),(8,0,-78,8.8,10.2),(15,0,-76,4,7)],skin,35,4)
    for side in (-1,1):
        b.ball((side*13.6,-90.6,-24),(8.66,10.8,7.62),skin,21,11)
        b.ball((side*11.6,-99.5,-27.4),(4.11,1.64,2.56),P['lid'],16,6)
        slash(b,[(side*6,-101.5,-27),(side*11,-102.4,-24),(side*16,-99.21,-25),(side*16,-97.2,-28)],1.47,skin)
        slash(b,[pt(side*x,z,-.039)for x,z in [(19,-20),(22.4,-25),(26,-31),(31,-43.4),(36,-50.1)]],.81,'skinD')
        slash(b,[pt(side*x,z,.41)for x,z in [(21,-20),(27,-26),(29,-31),(34,-43.4),(40,-49)]],2.,skin)
    # Lips in relief, traces of red under the dark separation
    for s in (1,-1):
        rows=[]
        for v in seq(11):
            row=[]
            for t in seq(36):
                x=(t-.5)*(59.-idx)
                d=max(0,sin(t*pi))
                z=-45.1+.41*idx-1.3*cos(t*tau)-.65*cos(t*tau*2)-.029*x
                if s==1:z+=v*(4.91+2.6*exp(-((abs(x)-7)/4.5)**2))*d**.63
                else:z-=v*6.3*d**.73+1.1
                row.append(pt(x,z,.53+(3.36+2.01*sin(pi*v)-2.89*v)*d**.68))
            rows.append(row)
        b.surface(rows,P['lip' if s==1 else ('skin' if idx==0 else 'skinB')],rev=s<0)
    b.tube([pt((t-.5)*(59-idx),-45.65+.41*idx-1.3*cos(t*tau)-.65*cos(t*tau*2)-.029*(t-.5)*(59-idx),.81+3.36*sin(pi*t)**.7)for t in seq(35)],taper(1.04),P['lid'],8,Y)
    for side in (-1,1):
        slash(b,[pt(side*r,z,.27) for r,z in [(2,-59),(11,-59),(23,-57),(28,-54)]],.71,'skinD')
    regalia.brows(b,idx,pt)
    # hairline, fluted on either side of the brow
    for s in (-1,1):
        for j in range(5):
            pts=[]
            for a in np.linspace(-.016,1.95,32):
                p=V((s*83.6*sin(a),2.-80*cos(a),44+j*2.-11.*sin(2*a)**2-20*(a/2)**4))
                pts.append(p)
            c.tube(pts,3.9,P['lid' if j%2==0 else 'sable'],9)
        c.tube(curve((s*63,-43,28),(s*73,-35,20),(s*73,-30,4),(s*72,-28,-8),n=5),taper(6.72,.57,.33),P['lid'],10)
    shape(c,[(5,0,35,65,50),(28,0,16,79,73),(55,0,11,80,74),(71,0,12,73,65),(94,0,19,31,34)],P['lid'],40,4)
    # Rolled boss or topknot, and the gilt coronet
    shape(c,[(61,0,15,64,53),(83,0,17,49,43),(97,0,18,35,37)],P['lid'],32,4)
    c.ball((.1,20,92),(32,33,25),P['sable'],26,17)
    for k in range(18):
        a=k*tau/18
        c.tube([V((0,20,92))+xyz(a,32.*sin(f),25.*cos(f)) for f in np.linspace(.22,2.1,17)],2.3,P['lid'],7)
    for iz,r,w,m in [(84,35,5,'bronze'),(90,35,3,'gilt'),(46,84,5.1,'bronze'),(51,84,3.4,'pfoil'),(71,76,4.,'bronze')]:
        c.tube([(r*sin(a), (17 if r==35 else 4)-r*cos(a),iz-(7.19 if r!=35 else 0)*(sin(a)**2))for a in np.arange(56)*tau/56],w,P[m],8,Z,closed=True)
    for i in range(12):
        a=i*tau/12+idx*.013
        mid=V((0,5,0))
        base=46-5.91*sin(a)**2
        # fluted gilt lotus leaf from the alternating roundels and side lobes of the crown
        hh=35+11*(i==0)+4*cos(a*2)
        rows=[]
        for v in seq(14):
            row=[]
            for t in seq(14):
                az=a+(t-.5)*.594*(.09+.93*sin(v*pi)**.54)
                r=84+5.1*sin(v*pi)+1.48*cos(t*10*pi)-19.*v**2
                row.append(mid+xyz(az,r,base+hh*v-2.84*(t-.5)**2))
            rows.append(row)
        c.surface(rows,P['gilt' if i%3 else 'bronze'])
        for j in (0,3,5,7,9,11,14):c.tube([r[j]for r in rows],taper(1.79,.55,.22),P['pfoil' if j%2 else 'bronze'],6)
        for h in (-.105,.105):bead(c,mid+xyz(a+h,86.4,base+4.9),3.,'pfoil',a+h)
        p=mid+xyz(a,88,base+hh*.43)
        bead(c,p,7.9,'bronze',a)
        curl(c,p+xyz(a,3),10.3,xyz(a,1),'pfoil',sign=1 if i%2 else -1,elev=3.1,rad=2.1)
    for s in (-1,1):
        for j in range(4):
            a=s*(1.46+j*.123)
            pts=curve(xyz(a,83.,43),xyz(a,93.,57),xyz(a+.11*s,92.,73),xyz(a+.02*s,83.,87),n=6)
            c.tube(pts,taper(7.85,.53,.17),P['gilt'],9)
    regalia.headdress(c,idx)
    wear(b,idx+21,.915);wear(c,idx+71,1.52)
    return geo(b,'面部 · 圆睛与耳珰'),geo(c,'冠髻 · 莲瓣与发辫')


def rib(b,center,vec0,vec1,r1,r2,m,thick,ac=0):
    pts=[V(center)+vec0*(r1*i)+vec1*(r2*j) for i,j in circle(48,1,ac)]
    b.tube(pts,thick,P[m],8,closed=True)
def link_armor(b,fn,cols,rows,idx,cross=False,margin=(.08,.10)):
    # Chainmail, leaf plates, and small field rivets follow an arbitrary curved panel.
    rnd=random.Random(4005+idx+rows)
    for j in range(rows):
        for i in range(cols+(j%2==1)):
            y=(j+.5)/rows
            x=(i+.5-.5*(j%2))/cols
            u=blend(margin[0],1-margin[0],x);v=blend(margin[1],1-margin[1],y)
            p=fn(u,v)
            d0=fn(u+.5/cols,v)-fn(u-.5/cols,v)
            d1=fn(u,v+.5/rows)-fn(u,v-.5/rows)
            n=unit(d0.cross(d1))
            if n.dot(unit(p-V((0,0,p.z))))<0:n=-n
            u0=unit(d0);u1=unit(d1)
            w=d0.length*(1-2*margin[0]);h=d1.length*(1-2*margin[1])
            ma=rnd.choices(['gilt','bronze','pfoil','woodD'],weights=[3.5,1.4,3,.6])[0]
            center=p+n*1.9
            if idx%2==1:
                # alternately tilted rings, each made with a carved relief rim and raised middle
                tu=u0+n*(.29 if i%2 else -.31)
                tv=u1+n*(.13 if j%2 else -.25)
                pts=[center+tu*(a*w*.526)+tv*(d*h*.548) for a,d in circle(11)]
                b.tube(pts,min(w,h)*.106,P[ma],5,n,closed=True)
                if (i+j)%2==0:
                    b.tube([center+tu*(a*w*.38)+tv*(d*h*.346)+n*1.72 for a,d in circle(9)],1.1,P['gilt'],5,n,closed=True)
            else:
                # Scalloped armour leaf. Carved edge slightly above its neighbour.
                uv=[]
                for t in seq(5):
                    row=[]
                    for f in seq(6):
                        xx=(f-.5);k=sin(t*pi)**.681
                        p1=center+u0*(w*xx*(.47+.63*k))+u1*((t-.471)*h*1.11+.15*h*xx*xx)
                        p1+=n*(3.8*k*(1.-3.5*xx*xx)+2.48*(1.-t)-.65)
                        row.append(p1)
                    uv.append(row)
                b.surface(uv,P[ma],rev=(n.dot(d0.cross(d1))<0))
                b.tube([r[3]for r in uv],taper(1.48,.54,.312),P['pfoil' if ma!='woodD' else 'bronze'],5,n)
                if not cross:
                    edge=uv[-2]+[v[-1]for v in uv[-3::-1]]
                    b.tube(edge,1.07,P['bronze'],5,n)
def patch(b,fn,mat,nu,nv,border=None,fillet=0.,th=0,extra=False):
    rows=[[fn(u,v)for u in seq(nu)]for v in seq(nv)]
    b.surface(rows,P[mat])
    if border:
        outline=rows[0][:-1]+[r[-1]for r in rows[:-1]]+rows[-1][:0:-1]+[r[0]for r in rows[:0:-1]]
        b.tube(outline,fillet,P[border],8,closed=True)
    if th>0:
        for border in [rows[0],rows[-1],[p[0]for p in rows],[p[-1]for p in rows]]:
            b.surface([border,[p-unit(V((p.x,p.y,0)))*th for p in border]],P[mat],sm=False)
    if extra:
        for j in (.05,.95):
            b.tube([fn(j,v) for v in seq(nv)],fillet*.59,P['gilt'],6)
def roundpanel(b,pt,u,v,n,m,scale,style=0):
    p=V(pt)
    b.ball(p,(scale*1.01,scale,scale*.287),P[m],24,8,(u,v,n))
    for frac,ma in [(.98,'bronze'),(.80,'pfoil')]:
        pr=p+n*(scale*.184)
        b.tube([pr+(u*x+v*y)*scale*frac for x,y in circle(34)],scale*.052,P[ma],7,n,closed=True)
    for i in range(8):
        t=tau*i/8
        d=u*cos(t)+v*sin(t)
        e=n.cross(d)
        ctr=p+d*(scale*.582)+n*(scale*.252)
        b.ball(ctr,(scale*.278,scale*.169,scale*.159),P['gilt' if (i+style)%3 else 'bronze'],9,6,(d,e,n))
    b.ball(p+n*(scale*.34),(scale*.322,scale*.319,scale*.191),P['pfoil'],14,7,(u,v,n))
    curl(b,p+n*(scale*.52),scale*.33,n,'bronze',elev=1,rad=1.19)
def foundation(idx,s):
    # stance, greaves and turned-up soles below a long apron
    import regalia
    b=B();coat=B()
    m=['skirt','ash2','gown','skirt'][idx]
    for side in (-1,1):
        x=side*([94,99,94,96][idx])
        k=b.mark();shift=14*side*s
        shape(b,[(0,0,-20,37,51),(6,0,-24,44,77),(29,0,-26,45,76),(40,0,-20,41,65),(57,0,0,39,45),(85,0,0,43,43)],P[m],36,3)
        shape(b,[(2,0,-26,42,76),(6,0,-27,45,78),(13,0,-27,46,77)],P['dark'],34,2)
        for z,r,mm in [(16,46,'bronze'),(53,44,'gilt'),(57,45,'fadedred'),(65,43,'bronze')]:
            rib(b,(0,-27 if z==16 else 0,z),X,Y,r,r*1.661 if z==16 else r,mm,2.5)
        b.ball((0,-85,32),(33,23,20),P[m],17,9)
        for sd in (-1,1):
            cut=[(sd*42,-25,50),(sd*39,-45,39),(sd*30,-78,30),(sd*11,-97,33)]
            b.tube(curve(*cut,n=4),2.3,P['bronze'],7)
        roundpanel(b,(0,-53,49),X,Z,-Y,'bronze',13.)
        shape(b,[(62,0,2,36,42),(80,1,2,39,42),(158,side*7,1,51,49),(186,side*10,-4,54,55),(205,side*10,-9,57,62),(245,side*10,-10,58,65),(285,side*7,-4,60,61),(350,side*3,0,65,65),(437,-side*8,0,73,66)],P[m],42,4)
        def shin(u,v):
            a=(u-.5)*2.13;r=41+17*v
            return V((side*8*v+r*sin(a),2-7*v-r*1.023*cos(a),70+123*v+11*v*cos(a)))
        patch(b,shin,'woodD',20,18,'bronze',2.3)
        for u in [.14,.44,.56,.86]:
            b.tube([shin(u,v)for v in seq(12)],2.39,P['fadedred' if .3<u<.6 else 'gilt'],7)
        # spiralled knee flaps with visible worn pale paint
        for j in range(3):
            pts=[]
            for a in np.linspace(-1.85,1.85,28):
                p0=xyz(a,58.+3*j,184+j*15.6+9*cos(a*2+j*.27))
                p0.x+=side*8;p0.y-=9
                pts.append(p0)
            b.tube(pts,taper(8.4,.48,.55),P[['gown','vellum','cloudD'][j]],10,Z,aspect=.95)
        for sd in (-1,1):
            pt=curve((10*side,-65,218),(side*10+sd*27,-66,189),(side*9+sd*41,-61,183),(side*9+sd*56,-36,170),n=5)
            b.tube(pt,taper(7.13,.61,.16),P['vellum'],10,Y,aspect=.69)
        # The long turned-out toe survives in one boot of the dark-faced figure.
        # The shorter, pale ends of the other boots have lost some of the front edge.
        width=([1.023,.879,.914,1.044] if side<0 else [.912,1.127,.906,1.116])[idx]
        length=([.841,.536,.608,1.267] if side<0 else [.782,1.358,.603,1.412])[idx]
        def stance(x0,y0,z0):
            v=clamp(1.-z0/105.)
            v=v*v*(3-2*v)
            y0*=1.+(length-1.)*v
            edge=clamp(-y0/56.)*v
            y0+=edge*(3.9*sin(x0*.21+idx)+2.17*sin(z0*.23-x0*.17))
            if idx==2 and side==1:
                z0+=16.44*exp(-((x0-6.1+y0*.052)*.195)**2)*edge
                y0+=12.41*exp(-((x0-6.1+z0*.102)*.135)**2)*edge
            if idx==0 and side<0:
                fold=exp(-((z0-203.)*.0079)**2)*clamp(z0/88.)
                x0-=26*fold
                y0-=63*fold
                z0+=5.*fold
            return (x0*(1.+(width-1.)*v),y0,z0)
        b.edit(k,stance)
        b.move(k,frame((x,shift,0),side*([.175,.034,.297,1.214][idx] if side<0 else [.139,1.232,.043,1.244][idx])))
    # Cloth folded in successive ridges wrapping the two legs.
    def skirt(a,t):
        low=148+71*cos(a)+23*cos(2*a)-29*cos(a*3.0)-13*sin(7*a+idx*.489)
        radius=146.+13*t+9*cos(a*14+t)+6*cos(a*21-3*t)*(.76-t*.43)
        return V((sin(a)*radius,27.-cos(a)*(radius*.615),blend(max(103,low+54*abs(sin(a))**1.22),492.,t)))
    coat.surface([[skirt(a,t) for a in np.arange(116)*tau/116] for t in seq(16)],P[m],True,caps=True)
    for r in (0,.028):
        coat.tube([skirt(tau*i/128,r) for i in range(128)],3.1,P['bronze' if r else 'fadedred'],7,Z,closed=True)
    # front hanging cloth narrows between the greaves
    def sash(u,v):
        x=(u*2-1)*((66+26*v) if idx==0 else (55+19*v))-12*s*(1-v)+4*sin(4*v)
        z=blend(87+74*abs(u*2-1)**1.8+6*cos(5*u)+5*sin(9*u)+6*idx,490.,v)
        y=-123.-15*v+14*cos(5*u+v)+7*cos(16*u+1.6*v)-9*(2*u-1)**2
        if idx==0:
            y-=31.*(1.-v)**.75;x-=10.5*(1.-v)
        return V((x,y,z))
    patch(coat,sash,['skirt','mail','vellum','textile'][idx],36,28,'woodD',3.,12,True)
    regalia.longcloth(coat,sash,idx)
    # Gilded thigh guards. Their lower margins reveal folded leather and knee bands.
    for s0 in (-1,1):
        def panel(u,v):
            a=s0*(.29+1.35*u)
            z=238.+223*v-(32*(1.-v) if idx==0 else 0.)+36*cos((u-.38)*5.6)*(1.-v)+8*sin(a*3)
            x=(187.-24*v+9*sin(3.52*u))*sin(a)
            y=-((177 if idx==0 else 168)-40*v+5*sin(u*4))*cos(a)
            if idx==0 and s0<0:y-=22.*(1.-v)**2
            return V((x,y,z))
        patch(coat,panel,'gown' if idx%2 else 'woodD',24,25,'bronze',6.1,11,True)
        # red lining, narrow gold braids
        for t1,m1,r1 in [(.113,'fadedred',7),(.155,'bronze',2.8),(.217,'gilt',3.21),(.911,'gilt',3.6)]:
            coat.tube([panel(u,t1)+xyz(s0*(.29+1.35*u),3)for u in seq(25)],r1,P[m1],8)
        for u in (.109,.906):
            coat.tube([panel(u,v)+xyz((.29+1.35*u)*s0,2.9)for v in seq(15)],7.1,P['fadedred'],8)
        for i in range(12):
            u=.141+i*.064;pt=panel(u,.052)
            a=(.29+1.35*u)*s0
            coat.box(pt+xyz(a,3),(9.51,5.,16.),P['bronze' if i%2 else 'gilt'],1.06,a)
        def unit_uv(u,v):
            a=blend(.152,.868,u)
            pos=panel(a,blend(.209,.91,v))
            return pos+xyz((.29+1.35*a)*s0,2.6)
        link_armor(coat,unit_uv,10,8 if idx!=0 else 6,idx)
        for j in range(3):
            a=s0*(1.79+j*.43)
            coat.tube([skirt(a,t)for t in seq(18)],taper(5.5,.52,.63),P['bronze' if j==0 else 'skirt'],8)
    wear(b,44+idx,1.31);wear(coat,70+idx,1.03)
    return geo(b,'靴履与护胫'),geo(coat,'甲裙 · 甲叶与裳褶')

def buff(idx):
    return ['skin','skinA','skinC','skinG'][idx]
def torso(idx,s):
    import regalia
    b=B();sw=B()
    # Torso: distinct arms and neck, fitted plate over a red padded robe.
    shape(b,[(668,0,0,77,70),(703,0,2,75,68),(727,0,2,69,63),(778,0,1,69,65),(799,0,-17,66,61)],P[buff(idx)],52,3)
    shape(b,[(428,0,-1,155,114),(462,0,-6,163,117),(513,0,-9,144,117),(556,0,-11,139,111),(610,0,0,155,119),(654,0,4,168,123),(677,0,4,163,114),(704,0,6,124,92),(719,0,4,79,72)],P['fadedred' if idx!=1 else 'gown'],80,3)
    # wide ornamental gorget
    for r,w,z,ma in [(89,14,707,'gown'),(79,6.,712,'gilt'),(100,3.3,699,'pfoil')]:
        b.tube([(r*sin(a),-(r-3)*cos(a)+1,z-11*cos(a))for a in np.arange(55)*tau/55],w,P[ma],10,Z,closed=True)
    for side in (-1,1):
        def wrap(u,v):
            a=side*(.021+1.171*u)
            r=168+7*sin(u*3.7)+6*sin(v*2.88)-46*v**3.2
            z=574+126*v+27*sin(u*3.14)*(.6+v*.38)-21*u*u
            return V((r*sin(a),(4.-(r*.815)*cos(a)),z))
        patch(b,wrap,'bronze' if idx in (1,2) else 'mail',25,18,'bronze',4.7,11,True)
        for t in (.102,.92):
            b.tube([wrap(u,t)for u in seq(26)],3.64,P['gown'],8)
        def upperplates(u,v):
            p=wrap(u,v)
            return p+unit((p.x,p.y,0))*1.7
        if idx in (1,2):link_armor(b,upperplates,10,6,2,True,(.044,.116))
        mid=wrap(.322 if idx==0 else .307,.545)
        d=unit((mid.x,mid.y,.17));x=unit(Z.cross(d))
        if idx in (0,3):
            roundpanel(b,mid+d*(3.7 if idx==0 else 7.),x,d.cross(x),d,'bronze',34.1 if idx==0 else 44,idx)
            if idx==0:
                for i in range(3):
                    a=side*(.59+i*.121)
                    p=wrap(.577+i*.097,.456)
                    bead(b,p+xyz(a,5.6),7.4,'gilt',a)
        # waist and sides. Pale inlays survive above and below the brass belt
        def inlay(u,v):
            a=side*((.492 if idx==0 else .62)+1.067*u)
            x=(165-6*sin(v*pi)+18*(1.-v))*sin(a)
            y=-(149-3*sin(v*pi))*cos(a)-5
            z=408+174*v+15*u+4*sin(tau*v+u)
            return V((x,y,z))
        patch(sw,inlay,'vellum',28,23,'gilt',4.8,10.,True)
        for t in [.072,.45,.94]:
            sw.tube([inlay(u,t) for u in seq(19)],1.66,P['skirt'],7)
        for i in range(4):
            t=.31+i*.169;a=side*(.62+1.02*t)
            for j in [0,1]:
                pt=inlay(t,.799 if j else .16)
                curl(sw,pt,9.41,xyz(a,1),'woodD',i*3,side,1.43,1.18,17)
        for uv in ([.242,.83] if idx in [0,1] else [.188]):
            regalia.peony(sw,inlay,.413,uv,side*.981,idx)
        # arched knots over top of the vambrace
        for j,(x,w,m) in enumerate([(20,6.,'bronze'),(23,15.,'gown'),(36,4.6,'gilt')]):
            pts=curve((side*78,-48,712+j),(side*(111+x),-72,694),(side*(120+x),-76,655),(side*(129+x),-56,554),(side*(148+x),-50,482),(side*(172+x),-33,467),(side*(167+x),-9,501),n=6)
            sw.tube(pts,w,P[m],10,axis=Y,aspect=1.08 if j!=1 else .53)
    regalia.skirtband(sw,idx)
    regalia.scarf(b,idx)
    for side in (-1,1):
        sw.beam((side*13,-153,581),(side*68,-113,683),15,8,P['fadedred'],1.6,up=-Y)
        sw.beam((side*9,-151,586),(side*61,-117,690),3,5,P['gilt'],.9,up=-Y)
        # falling textile strip at the back
        a=side*1.467
        pts=curve((side*142,32,632),(side*165,74,544),(side*134,117,439),(side*174,78,307),(side*191,49,229),(side*185,-3,176),(side*157,-15,185),n=5)
        sw.tube(pts,13.5,P['fadedred'],10,X,aspect=.35)
        sw.tube([p+Y*9 for p in pts],2.7,P['gilt'],7)
    wear(b,101+idx,1.44);wear(sw,114+idx,1.68)
    ls=[geo(b,'胸甲 · 护领与金饰'),geo(sw,'腰甲 · 间色革带与绦环')]
    animal=regalia.beltmask(idx)
    if animal:ls.append(animal)
    return tuple(ls)
def cuff(b,p,q,span,r,m,rad=None,d=0):
    axis=unit(q-p)
    b.lathe(p+axis*d,[(0,r*.92),(span*.11,r),(span*.93,r),(span,r*.92)],P[m],26,axis)
    for x in (.33*span,.95*span):
        u,v,ax=normbasis(axis)
        rib(b,p+axis*(x+d),u,v,r,r,'gilt' if m!='bronze' else 'pfoil',rad or 2.6)
def gauntlet(b,p,q,idx):
    vec=q-p;ux,vx,n=normbasis(vec)
    p0=p+vec*.06
    p1=p+vec*.90
    b.lathe(p0,[(i*(p1-p0).length,r)for i,r in [(0,44),(.13,55),(.31,52),(.67,46),(.94,37),(1.,36)]],P['gown'],28,n)
    def wrap(a,t):
        return p+vec*t+(ux*cos(a)+vx*sin(a))*(59.-19.8*t+4.7*sin(pi*t))
    for i in range(5):
        a=i*tau/5
        def plate(u,v):
            return wrap((u-.5)*1.126+a,v*.621+.206)
        patch(b,plate,'gilt' if i%2 else 'bronze',7,12,'bronze',2,4)
        if idx==0:
            # A slightly cambered, nearly plain field remains between two raised mouldings.
            for du in (.057,.934):
                b.tube([plate(du,t) for t in seq(13)],1.61,P['gilt'],7)
            for t in (.106,.741):
                b.tube([plate(u,t)for u in seq(11)],1.85,P['gown'],7)
        else:
            for j in range(5):
                t=(j+1)/6
                b.tube([plate(u,t)for u in seq(6)],1.85,P['pfoil'],6)
    cuff(b,p,q,22.,62.,'fadedred',3.,vec.length*.09)
    cuff(b,q,p,24.,40.,'bronze',3.4)
    cuff(b,q,p,8.,42.,'fadedred',1.37,20)
def upperhand(b,p,s,mat,idx):
    # Carved upward hand in an open brace, heel and fingers contact the soffit.
    # fingertips curl gently at their terminal phalanges. Thumb abducts towards the head.
    finger_end=[80.,95.,88.,66.]
    shape(b,[(p.z-22,p.x,p.y,31,32),(p.z-5,p.x,p.y,37,36),(p.z+12,p.x,p.y-4,39,39),(996,p.x-s*4,p.y-16,45,46),(1013,p.x-s*4,p.y-28,46,47),(1026,p.x-s*4,p.y-33,42,39),(1032,p.x-s*4,p.y-35,35,31)],mat,32,3)
    for j in range(4):
        x0=p.x+s*(-31+20*j);y=p.y-50
        x1=x0+s*(-8+5*j)
        l=finger_end[j]
        a0=V((x0,y,1012))
        a1=V((x1,y-l*.30,1015+j*.67))
        a2=V((x1+s*(j-2)*3,y-l*.63,1020+j*.43))
        a3=V((x1+s*(j-2)*4,y-l*.77,1022-j*.36))
        path=curve(a0,a1,a2,a3,n=5)
        r=11.4-j*.50
        b.tube(path,lambda t:r*(1.089-.209*t)+1.06*sin(2*t*pi),mat,13)
        b.ball(a3,(r*.865,r*.87,r*.865),mat,12,9)
        b.ball(a3+Y*3-Z*(r*.741),(6.1,8.4,2.79),P['skin' if idx==0 else 'woodD'],12,6)
        for q in (.37,.67):
            t=path[round(q*(len(path)-1))]
            slash(b,[t+X*(r*cos(a))-Z*(r*sin(a)) for a in (.4,1.08,2.08,2.51)],.66,P['skinD'])
    base=V((p.x-s*22,p.y-16,993))
    tip=V((p.x-s*(45 if idx==0 else 70),p.y-65,1015))
    b.tube(curve(base,base+V((-s*24,-4,7)),tip+V((s*6,17,-3)),tip,n=7),lambda t:20.-8*t,mat,15)
    b.ball(tip,12.3,mat,13,8)
    b.ball(tip-Z*9,(7.51,8.11,3.31),P['skinD'],11,6)
def lowerhand(b,p,s,mat,idx,closed):
    # The held objects are lost. Two of the hands remain closed around a void.
    k=b.mark()
    if closed:
        # A round hollow with the four fingers curved around it. Shoulder and base continue
        # into the wrist. Creases and pinched nail beds follow the arc of each knuckle.
        pts=[(-30,28,-6,9,31),(-21,27,-7,14,37),(-9,26,-7,15,39),(2,22,-7,19,41),(12,9,-6,28,40),(31,1,-4,36,37),(48,0,0,28,31)]
        shape(b,pts,mat,32,4)
        contrast='ash1' if idx==0 else 'skinD'
        shadow='woodD' if idx==0 else 'lid'
        for i in range(4):
            y=17.41-19.3*i
            # Rings are not parallel. Taper from knuckle to fingertip.
            extent=(.91,.979,1.027,1.013)[i]
            yy=(2.4,1.3,-.3,-1.7)[i]
            def bend(u):
                a=.766-4.69*u
                r=extent*((23.8 if idx==0 else 26.6)+1.3*cos(a*4+.44)-2.67*max(0.,u-.79))
                return V((r*cos(a)+2.45*u,y+yy*sin(pi*u)-2.8*(1.-u),-9.85+1.06*r*sin(a)))
            tr=[bend(t)for t in seq(37)]
            def diameter(t):
                return (12.98+.254*i)*(1.024-.17*t+.057*cos(6*pi*t+.2))*(.933 if i==0 else 1.)
            b.tube(tr,diameter,mat,16,Y,aspect=(.895 if idx==0 else .947))
            for arc in (-.35,.35):
                pts=[]
                for t in seq(21):
                    u=.115+.608*t
                    a=.766-4.69*u
                    pts.append(bend(u)+V((cos(a)*.901,arc+.051*sin(7*t),sin(a)*.901))*diameter(u))
                b.tube(pts,taper(1.33,.67,.23),P[contrast] if arc<0 else mat,7)
            tip=tr[-1]
            b.ball(tip,(10.4,10.1,11.),mat,13,9)
            b.ball(tip+V((-7.81,0.,4.83)),(3.23,6.36,6.37),P[contrast],12,8)
            if i!=3:
                for off,r,ma in [(.542,1.42,shadow),(.706,1.17,contrast)]:
                    pts=[]
                    for t in seq(29):
                        u=.066+.811*t
                        a=.766-4.69*u
                        pts.append(bend(u)+V((cos(a)*off,-.768,sin(a)*off))*diameter(u))
                    b.tube(pts,taper(r,.62,.13),P[ma],7)
            for u in (.221,.262,.616):
                a=.766-4.69*u
                path=[bend(u+.0081*cos(f*1.72))+V((cos(a)*cos(f),sin(f),sin(a)*cos(f)))*diameter(u)*.951 for f in np.linspace(-.837,.891,12)]
                b.tube(path,taper(.87),P[shadow],6)
        thumb=curve((7,-24,21),(-7,-36,18),(-23,-43,11),(-28,-42,-7),(-26,-38,-18),(-20,-36,-23),n=6)
        b.tube(thumb,lambda t:19.42-6.47*t,mat,15)
        b.ball(thumb[-1],13.2,mat,15,9)
        b.ball(thumb[-1]+V((-8,-7.6,-2.3)),(4.44,6.87,7.9),P[contrast],13,8)
        slash(b,[(-8,-52,19),(-16,-57,17),(-31,-50,13),(-39,-45,5)],1.83,contrast)
        slash(b,[(-12,-43,2),(-16,-44,-8),(-11,-42,-16)],1.57,shadow)
    else:
        shape(b,[(-31,0,-4,19,32),(-20,5,-1,25,38),(6,4,1,28,43),(28,1,0,31,36),(48,0,0,29,28)],mat,24,3)
        for j in range(4):
            y=29-18.1*j
            z=-81+7*abs(j-2)
            pt=curve((15,y,-16),(14,y,-35),(10-j,y-2,-54),(-.5-2*j,y-2,z),(-8-j,y,z-1.8),n=4)
            b.tube(pt,lambda t:10.911-2.19*t,mat,12);b.ball(pt[-1],9.,mat,11,7)
            b.ball(pt[-3]+X*6-Z*3,(3.,6.23,7.6),P['skinD'],9,6)
        thumb=curve((2,-21,10),(-18,-31,-4),(-24,-37,-30),(-26,-32,-38),n=6)
        b.tube(thumb,lambda t:17.-6.*t,mat,12);b.ball(thumb[-1],10.,mat)
    b.edit(k,lambda x,y,z:(x*s,y,z))
    if closed:b.move(k,frame(p,[-.698,-.117,.0,.0][idx],(.972,.989,1.038))@M.Rotation(.595 if idx==0 else .356,4,'X')@frame((0.,11.,-1.)))
    else:b.move(k,frame(p,-.119*s))

def sleeves(idx,s):
    b=B();arm=B();hand=B()
    skin=P[buff(idx)]
    for handup in (False,True):
        side=s if handup else -s
        p=V((side*135,1,658 if not handup else 680))
        if handup:
            elbow=V((side*([193.,213.,199.,198.][idx]),[-57.,-21.,-16.,-21.][idx],[833.,834.,819.,818.][idx]))
            wrist=V((side*([194.,153.,184.,168.][idx]),[-99.,-66.,-69.,-28.][idx],963))
            k=hand.mark()
            upperhand(hand,wrist,side,P['palm' if idx==0 else buff(idx)],idx)
            # The newly fitted palm rests with the fingers directed away from the head.
            # Seen in profile only a small silhouette projects beyond the cuff.
            if idx==0:
                hand.edit(k,lambda x,y,z:(wrist.x+(x-wrist.x)*(1.-.394*clamp((wrist.y-42.-y)/58.)),y,z))
                hand.move(k,frame(wrist,-1.343,(.779,.864,1.))@frame(-wrist))
            elif idx==3:
                # The green face has the most upright palm. Lower the gauntlet to keep
                # the very top of the fingers on the same plane as the other three.
                hand.move(k,frame(wrist,.642,(.887,.849,1.))@M.Rotation(-.416,4,'X')@frame(-wrist))
                d=1031.9-max(v[2]for v in hand.v[k:])
                hand.move(k,frame((0,0,d)));wrist.z+=d
            else:
                hand.move(k,frame(wrist,[-1.37,-1.364,-1.177,-.66][idx],(.882,.837,1.))@frame(-wrist))
        else:
            elbow=V((side*([241,226,217,223][idx]),[-18.,-8.,-23.,-32.][idx],554. if idx==0 else 544.))
            wrist=V((side*([282,225,165,193][idx]),[-59,-68,26,32.][idx],[473.,458.,456.,469.][idx]))
            lowerhand(hand,wrist-Z*34,side,(P['palmold'] if idx==0 else skin),idx,idx in (0,1))
        span=elbow-p;dist=span.length;axis=unit(span)
        # sleeve lining
        b.lathe(p,[(t*dist,r) for t,r in [(0,85),(.15,86),(.35,84),(.67,74),(.90,62),(.99,52)]],P['fadedred'],27,axis)
        b.ball(p,(79,77,83),P['gown'],21,13)
        b.ball(elbow,(54,49,49),P['gilt' if idx==3 else 'woodD'],19,11)
        b.rod(elbow,wrist,42.,skin,22,r2=30.)
        u,v,n=normbasis(span)
        for i in range(6):
            a=tau*i/6
            def panel(x,y):
                t=.10+y*.59
                r=87.-t*14.+3*sin(pi*y)
                return p+span*t+(u*cos(a+x*.918)+v*sin(a+x*.918))*r
            if idx==0 and handup:
                patch(b,panel,'fadedred' if i%2 else 'gown',9,11,'bronze',2.6,5.)
                continue
            patch(b,panel,'bronze' if i%2 else 'gown',7,9,'gilt',3.3,4.)
            if i%2:
                for k in range(4):
                    b.tube([panel(x,(k+.5)/4)for x in seq(9)],6.77,P['pfoil' if k%2 else 'gilt'],8)
            else:
                for k in range(2):
                    b.tube([panel(.30+.5*k,x)for x in seq(9)],7.1,P['fadedred'],8)
        cuff(b,elbow,p,32,75.,'fadedred',4.25,10)
        gauntlet(arm,elbow,wrist,idx)
        if not handup:
            # large lotiform shoulder defence on the down-turned arm
            def pauldron(u,v):
                a=(u-.5)*pi*1.06
                z=601+(149 if idx==0 else 129)*v-27*abs(sin(a))
                r=93+7.4*sin(v*pi)-32*v**3
                return V((side*(157.-12*v+r*cos(a)),r*sin(a),z))
            patch(b,pauldron,'gown',28,17,'bronze',6.4,7.)
            for t,m,r in [(.06,'fadedred',7.),(.139,'gilt',3.4),(.81,'bronze',4.3),(.936,'pfoil',3.4)]:
                b.tube([pauldron(u,t)for u in seq(32)],r,P[m],9)
            link_armor(b,pauldron,10,4,idx,True,(.105,.241))
            # Flared edge turns back over the shoulder
            for i in range(9):
                t=i/8
                pt=pauldron(.14+t*.72,.93)
                b.tube(curve(pt,pt+X*(side*14)+Z*11,pt+X*(side*3)+Z*33,pt-X*(side*15)+Z*27,n=4),taper(15.64,.66,.2),P['bronze' if i%2 else 'fadedred'],9)
            if idx in (0,3):
                roundpanel(b,(side*180,-102,661),X,Z,-Y,'gilt',37. if idx==3 else 28.,idx)
            if idx==0:
                for u in (.233,.411):
                    at=pauldron(u,.72)
                    curl(b,at+V((9,-5.,3)),18,unit((at.x-137.,at.y,14.)),'bronze',.84,-1,2.4,6.62,33)
                b.tube(curve((165,-81,693),(185,-79,722),(196,-63,741),(208,-65,765),(214,-53,782),(205,-46,775),n=6),taper(17.8,.43,.265),P['gilt'],13)
            pt=curve((side*176,7,689),(side*214,21,730),(side*222,0,772 if idx in (0,2) else 742),(side*207,-15,757 if idx in (0,2) else 731),n=7)
            b.tube(pt,taper(20.61,.69,.26),P['fadedred'],12,Y)
            b.tube([q+X*(13*side) for q in pt],taper(7.32),P['bronze'],8)
        elif idx in (1,2):
            # Facing above the elbow of the two figures with a raised left arm
            for j in range(3):
                offs=j*3.2
                start=elbow+V((side*(11+offs),-19,-63))
                path=curve(start,elbow+V((side*(34+offs),-36,-33)),elbow+V((side*(41+offs),-40,11)),elbow+V((side*(23+offs),-49,63)),n=5)
                b.tube(path,taper(11.88,.49,.32),P['bronze' if j else 'robes'],9)
        elif idx==0:
            # The outside face of this turned sleeve is shown edge-on in the gallery.
            # Start inside the shoulder and join the whole lower fold to the upper arm.
            pts=curve((-167,-11,695),(-208,-25,716),(-234,-34,744),(-248,-54,787),(-255,-68,841),
                      (-256,-78,901),(-256,-91,925),(-269,-96,942),(-290,-91,946),(-303,-84,935),
                      (-302,-78,921),(-292,-70,918),(-284,-75,925),n=6)
            widths=[(.0,37),(.16,42),(.34,34),(.43,25),(.5,21),(.629,17.4),(.84,11.15),(1.,9.04)]
            def band(t):return float(np.interp(t,*np.array(widths).T))
            b.tube(pts,band,P['fadedred'],21,Y,aspect=.731)
            for sign in [-1,1]:
                def rail(u,v):
                    w=v*(len(pts)-1);i=int(w);j=min(i+1,len(pts)-1)
                    pos=pts[i].lerp(pts[j],w-i)
                    tangent=unit(pts[j]-pts[max(0,i-1)])
                    n=unit(Y.cross(tangent))
                    v2=unit(tangent.cross(n))
                    return pos+n*(band(v)*cos(u*pi))+v2*(band(v)*.727*sin(u*pi)*sign)
                for t,w in [(.074,5.23),(.939,3.94)]:
                    b.tube([rail(t,v)for v in seq(72)],taper(w,.49,.82),P['bronze' if t>.5 else 'gilt'],9)
                b.tube([rail(.575,v) for v in seq(72)],taper(2.83,.41,.22),P['robes'],8)
            b.ball(pts[-1],(9.63,8.88,9.58),P['bronze'],17,11)
            b.tube(curve((-133,-3,686),(-207,2,698),(-237,-22,758),(-237,-39,795),(-250,-61,880),n=7),
                   taper(24.,.59,.77),P['gown'],14)
        else:
            # Reverse scroll along the flying end of the raised sleeve
            start=elbow+V((side*13,-10,-47))
            pts=curve(start,elbow+V((side*58,-21,-41)),elbow+V((side*73,-41,13)),elbow+V((side*68,-55,73)),elbow+V((side*63,-77,116)),elbow+V((side*39,-84,121)),elbow+V((side*21,-91,103)),elbow+V((side*28,-89,83)),n=6)
            b.tube(pts,lambda t:30.-12.51*t+4*sin(pi*t),P['fadedred'],16,Y,aspect=.818)
            b.tube([r-Y*(23.-10*i/len(pts)) for i,r in enumerate(pts)],taper(14.51,.51,.58),P['gown'],10,Y,aspect=.63)
            for k in (-1,1):
                line=[]
                for i,r in enumerate(pts):
                    e=unit(pts[min(len(pts)-1,i+1)]-pts[max(0,i-1)])
                    line.append(r-Y*(22-8*i/len(pts))+Y.cross(e)*k*11.)
                b.tube(line,taper(3.92,.52,.47),P['bronze'],7)
            curl(b,pts[-1]-Y*20,17,-Y,'gilt',sign=side,rad=4.9)
    wear(b,idx+179,1.07);wear(arm,idx+217,1.22);wear(hand,idx+151,.67)
    return geo(b,'肩吞 · 霞帔与翻卷袖缘'),geo(arm,'腕甲 · 描金护臂'),geo(hand,'手 · 指节与托掌')
def make_statue(idx,c,matrix):
    s=-1 if idx in [0,3] else 1
    # Main pose, patina and hand type vary between the four extant display figures
    c=col('托井力士 %02d ｜ %s'%(idx+1,'柳叶甲' if idx%2==0 else '锁子甲'),c)
    main=obj('力士 %02d · %s'%(idx+1,'右擎' if s==-1 else '左擎'),None,c,matrix)
    main['类型']='力士'
    main['甲衣']='柳叶甲' if idx%2==0 else '锁子甲'
    main['姿态']=('右手托举' if s==-1 else '左手托举')+(' · 下手握空' if idx in [0,1] else ' · 下手垂展')
    main['腹饰与彩绘']=['朱色软甲，褐裳','卷角兽面，黑垂带','长鼻兽面，浅色涡纹带','卷腮兽面，浅领与青蓝垂带'][idx]
    main['展板顺序（从左至右）']=[3,1,4,2][idx]
    main['文保说明']='按多张馆藏实景与构件近照造形。角位按正仰照片比对，背面和失彩部分推定。'
    angle=[-.226,.077,-.145,.111][idx]
    F=frame((-.002*s,(-.084 if idx==0 else -.048),(.844 if idx==0 else .819)+idx*.001),angle,([.891,.902,.856,.864][idx],.938,[1.038,1.068,1.059,1.02][idx]))
    F=F@M.Rotation([.484,.148,.176,.175][idx],4,'X')@M.Rotation(-s*.066,4,'Y')
    body=frame((0,0,0),0,([.909,.885,.879,.889][idx],.977,1.))
    legs=frame((0,0,0),0,([.937,.931,.903,.91][idx],.987,1.))
    arms=frame((0,0,0),0,([.886,.871,.889,.881][idx],.978,1.))
    for kind,ps,mat in [('首',face(idx),F),('裳',foundation(idx,s),legs),('甲',torso(idx,s),body),('臂',sleeves(idx,s),arms)]:
        for me in ps:
            inst(me,c,mat,main,name='力士%d · '%(idx+1)+me.name)
    return main
def place(c):
    # Registered to the top square of visit08. TL dark holding hand, TR blue sash, BL red double cuirass, BR pale sash.
    for i,(sx,sy) in enumerate(((-1,1),(-1,-1),(1,1),(1,-1))):
        a=atan2(-sy*.731,sx*.419)
        orig=frame((sx*ARM_X,sy*ARM_Y,LOW_Z+.001),a,(1,1,ARM_RISE))@V(ANCHOR)
        angle=atan2(-orig.x,orig.y)+[.09,-.06,.124,-.063][i]
        make_statue(i,c,frame(orig,angle,(1.013,1.083,(.83888+RAISE-orig.z)/1.032)))

