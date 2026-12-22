"""Hand-sized eaves. Swept rafters, drip tiles, hips, gable timbers, ridge finials."""
from joinery import *
def turned_knob(b,p,s,mat,cap,variant=0):
    k=b.mark()
    b.lathe((0,0,0),[(0,.018),(.004,.019),(.006,.014),(.008,.014),(.012,.011),(.019,.010),(.023,.008),(.025,.009)],mat,16)
    b.lathe((0,0,.024),[(0,.0085),(.004,.012),(.009,.013),(.017,.011),(.022,.006),(.024,.0028)],cap,16)
    if variant==1:b.lathe((0,0,.034),[(0,.006),(.012,.0045),(.024,.002)],cap,12)
    if variant==2:
        b.box((0,0,.055),(.013,.009,.036),mat,.0009)
        b.rod((0,-.005,.058),(0,.005,.058),.0031,P['umber'],8)
    b.move(k,frame(p,s=(s,s,s)))
def chi(b,p,s,rot,m,d):
    # hook-shaped ridge terminals, as on the small pieces, with an incised curl
    pts=[(-.016,0),(-.015,.009),(-.019,.016),(-.012,.015),(-.011,.022),(-.005,.019),(-.006,.027),(.002,.022),(.004,.029),(.009,.021),(.009,.014),(.012,.009),(.011,.004),(.007,0)]
    k=b.mark()
    b.prism(pts,-.005,.005,m)
    for side in [-1,1]:
        b.tube(curve((-.017,side*.005,.005),(-.003,side*.005,.011),(.003,side*.005,.016),(-.003,side*.005,.017),(-.004,side*.005,.013),n=3),.0013,d,6)
        b.ball((.005,side*.005,.009),(.0024,.0019,.0023),d,7,5)
    b.move(k,frame(p,rot,(s,s,s)))
def roof_rect(b,w,l,z,h,mats,kind='hip',top=(0,0),rise=None,quality=1,seed=2,centre=(0,0),rot=0):
    # kind = hip (lower storey with flat collar), xie (gable & hip), point, cross, barrel (corridor)
    mark=b.mark()
    tile,timber,ridge,tip,end=mats
    g=random.Random(seed)
    q=min(w,l)
    size=(w/.288)**.76
    scale=max(.62,min(1.52,size))
    if kind=='barrel':scale=max(.52,min(.93,l/.142))
    R=.00413*scale
    tilePitch=(.01554 if tip==P['brass'] else .01411)*scale
    lift=rise if rise is not None else (.019 if kind!='barrel' else .003)*scale
    e=R*1.14
    basew,basel=w*.5,l*.5
    def pano(A,B,a0,b0,Z0,Z1,corner0,corner1,sides,full=False,rafter=True,extra=False):
        # trapezoidal section with a convex fall and flared corners
        for side in sides:
            a,bh,at,bt=(A,B,a0,b0) if side%2==0 else (B,A,b0,a0)
            if abs(bh-bt)<.0001:continue
            angle=side*pi/2;c=cos(angle);s=sin(angle)
            def point(t,x,off=0,pad=0):
                f=t*(.54+.46*t)
                y=-blend(bh,bt,t)-pad
                flare=blend(corner0,corner1,t)
                u=min(1,abs(x)/max(.000001,blend(a,at,t)))
                return V((c*x-s*y,s*x+c*y,Z0+(Z1-Z0)*f+flare*(u**3.8)+off))
            def panel(u,t,off):
                return point(t,(2*u-1)*max(.00001,blend(a,at,t)),off)
            nn=max(10,round(a*2/tilePitch));nn=nn+int(nn%2==0)
            ts=seq(7);us=seq(nn)
            start=b.mark()
            b.surface([[panel(u,t,0)for u in us] for t in ts],tile)
            b.surface([[panel(u,t,-e*1.64)for u in us] for t in ts],timber,rev=True)
            # One solid per tapered facet, with shared edges at the cut and the ridge.
            nu=len(us);nt=len(ts);nv=nu*nt
            rim=list(range(nu))+[j*nu-1 for j in range(2,nt+1)]+list(range(nv-2,nv-nu-1,-1))+list(range(nv-2*nu,0,-nu))
            for k,(i,j)in enumerate(zip(rim,rim[1:]+rim[:1])):
                b.face((start+j,start+i,start+i+nv,start+j+nv),timber if k<nu-1 else ridge)
            # real eave-end timbers
            if rafter:
                for off,rad,mm in [(-e*1.3,.0025*scale,end),(-e*2.55,.003*scale,timber)]:
                    b.tube([point(.005 if off>-2*e else .048,(2*u-1)*a,off) for u in us],rad,mm,6,axis=Z,aspect=.80)
            for i in range(nn):
                x=((i+.5)*2/nn-1)*a
                t1=1. if a-at<=1e-6 else min(1,(a-abs(x))/(a-at))
                if t1<.020:continue
                # ridged semicylindrical tile courses
                v0=-min(.10,.0028*scale/max(.01,bh-bt)) if rafter else 0
                steps=max(2,round((6 if quality else 4)*t1))
                rr=R*g.uniform(.92,1.07)
                pth=[point(blend(v0,t1,q),x,.00035*scale) for q in seq(steps)]
                b.tube(pth,rr,tile if g.random()>.066 else ridge,9 if quality else 7)
                if rafter:
                    v=unit(pth[0]-pth[1])
                    b.rod(pth[0]-v*.0008,pth[0]+v*.001,rr*1.018,(end if g.random()<.37 else ridge) if tip!=P['brass'] else (P['charred']if g.random()<.688 else P['fadedmall']),10)
                    if quality:
                        b.rod(pth[0]+v*.001,pth[0]+v*.00142,rr*.36,tip if g.random()<.21 else tile,8)
                        # broad half-pan and a shaped droplet between two rolls
                        xx=x-a/nn
                        b.ball(point(.002,xx,-.0011*scale,.0022*scale),(.00304*scale,.00282*scale,.00347*scale),end if tip!=P['brass'] else P['fadedmall'],8,5)
                    ttail=min(.52,t1)
                    p0=point(0,x,-e*2.04);p1=point(ttail,x,-e*2.1)
                    b.beam(p0,p1,.0064*scale,.0061*scale,timber)
                    b.beam(p0,p0+unit(p0-p1)*.0019*scale,.0066*scale,.0062*scale,end if tip!=P['brass'] else P['charred'])
            if rafter:
                # recessed square fascia and brackets sit behind the open tails
                b.beam(point(.255,-blend(a,at,.255),-e*3.45),point(.255,blend(a,at,.255),-e*3.45),.0095*scale,.010*scale,timber,.00065*scale)
            if extra:
                for k in [-1,1]:
                    path=[panel(k*.5+.5,t,.004*scale) for t in ts]
                    b.tube(path,.0057*scale,ridge,7)
    def hipridges(a,bh,at,bt,z,z1,co,ci,tiporn=True):
        for i in [-1,1]:
            for j in [-1,1]:
                path=[V((i*blend(a,at,t),j*blend(bh,bt,t),z+(z1-z)*t*(.54+.46*t)+blend(co,ci,t)+.0048*scale)) for t in seq(10)]
                b.tube(path,.0062*scale,ridge,8,axis=Z,aspect=1.07)
                b.tube([v+Z*.0053*scale for v in path],.0025*scale,tip if tip!=P['brass'] else P['fadedmall'],6)
                root=path[0]
                axis=unit(V((i,j,0)))
                b.beam(path[4]-Z*.016*scale,root-Z*.013*scale+axis*.004*scale,.011*scale,.012*scale,timber,.0009)
                if tiporn:
                    b.tube(bez(root-axis*.016*scale-Z*.001*scale,root+axis*.003*scale-Z*.004*scale,root+axis*.006*scale,root+axis*.011*scale+Z*.011*scale,6),lambda t:(.0052-.0037*t)*scale,ridge,7)
                    b.ball(root+axis*.008*scale+Z*.007*scale,.0026*scale,tip,7,4)
    def ridgeline(t,z0,axis=0):
        k=b.mark()
        b.box((0,0,z0+.008*scale),(t*2,.012*scale,.015*scale),ridge,.00165)
        b.tube([((2*u-1)*t,0,z0+(.014+.003*(2*u-1)**2)*scale) for u in seq(12)],.0041*scale,tip,8)
        for j in [-1,1]:
            chi(b,(j*t*.96,0,z0+.009*scale),scale*.87,0 if j>0 else pi,ridge,tip)
        if axis:b.move(k,frame(a=axis))
    if kind=='hip':
        aw,al=top[0]*.5,top[1]*.5
        pano(basew,basel,aw,al,z,z+h,lift,.0015*scale,range(4))
        hipridges(basew,basel,aw,al,z,z+h,lift,.0015*scale)
        b.box((0,0,z+h-.008*scale),(aw*2,al*2,.015*scale),timber,.0007)
    elif kind=='point':
        pano(basew,basel,.00025,.00025,z,z+h,lift,0,range(4))
        hipridges(basew,basel,.00025,.00025,z,z+h,lift,0)
        turned_knob(b,(0,0,z+h),.87*scale,ridge,tip,0)
    elif kind in ('xie','cross'):
        k=0.46
        A=basew-(1-k)*basel*.89
        D=basel*k
        mid=z+h*.396
        height=lift*.38
        pano(basew,basel,A,D,z,mid,lift,height,range(4))
        hipridges(basew,basel,A,D,z,mid,lift,height)
        for axis in range(2 if kind=='cross' else 1):
            s0=b.mark()
            # A cross gable is two intersecting roof structures above a shared hipped base
            aa,dd=(A,D) if axis==0 else (D,A)
            if kind=='cross':
                if axis==1:aa,dd=D+.026*scale,min(A*.961,D*1.23)
                else:aa,dd=A,D
            bb=aa+.012*scale
            for side in [-1,1]:
                poly=[(-dd,mid-.002*scale),(dd,mid-.002*scale),(0,z+h-.001)]
                b.prism(poly,side*(aa-.011*scale),side*aa,timber,'yz')
                inset=[(-dd*.68,mid+.003*scale),(dd*.68,mid+.003*scale),(0,blend(mid,z+h,.74))]
                b.prism(inset,side*aa,side*(aa+.0015*scale),P['clay'] if kind=='cross' else ridge,'yz')
                # The reddish tympanum of the cruciform gable is bordered by very narrow bargeboards.
                if kind=='cross':
                    for h0,wd in ((.243,.47),(.383,.31)):
                        b.beam((side*(aa+.0019*scale),-wd*dd,blend(mid,z+h,h0)),(side*(aa+.0019*scale),wd*dd,blend(mid,z+h,h0)),.0018*scale,.0012*scale,P['red'])
                    b.beam((side*(aa+.002*scale),0,mid+.0002*scale),(side*(aa+.002*scale),0,z+h),.0016*scale,.0016*scale,P['red'])
                for q in [-1,1]:
                    b.beam((side*(aa+.0015*scale),q*dd*.91,mid+.002*scale),(side*(aa+.0015*scale),0,z+h),.007*scale,.008*scale,tip,.0007)
                b.beam((side*aa,-dd,mid),(side*aa,dd,mid),.011*scale,.009*scale,tip,.0006)
            pano(bb,dd+.001,bb,.00008,mid+.001,z+h,.002*scale,.001*scale,(0,2),rafter=False,extra=True)
            ridgeline(bb,z+h)
            if axis:b.move(s0,frame(a=pi/2))
        if kind=='cross':turned_knob(b,(0,0,z+h+.01*scale),scale*.76,ridge,tip,1)
    else:
        pano(basew,basel,basew,.00001,z,z+h,lift,0,(0,2))
        b.box((0,0,z+h+.004*scale),(w,.009*scale,.011*scale),ridge,.0012)
        b.tube([(-w*.5,0,z+h+.009*scale),(w*.5,0,z+h+.009*scale)],.003*scale,tip,6)
        for s in (-1,1):
            b.prism([(-basel,z-.006),(basel,z-.006),(0,z+h)],s*(basew-.006),s*basew,timber,'yz')
    if centre!=(0,0) or rot:b.move(mark,frame((*centre,0),rot))
def round_roof(b,r,z,h,mats,rt=0,seed=30,top=False):
    tile,timber,ridge,tip,end=mats;scale=r/.114;g=random.Random(seed)
    n=round(tau*r/(.0117*scale));R=.00391*scale
    def p(a,t,d=0):
        return xyz(a,blend(r,rt,t),z+h*(.38*t+.62*t*t)+d)
    prof=[(z-.011*scale,r-.005*scale),(z-.006*scale,r)]
    prof+=[(z+h*(.38*t+.62*t*t),blend(r,rt,t))for t in seq(12)]
    prof+=[(z+h*(.38*t+.62*t*t)-.0097*scale,blend(r-.004*scale,rt,t))for t in seq(12)[::-1][:-1]]
    b.ring([(x,y) for y,x in prof],lambda j,i:tile if 2<=j<14 else timber,n)
    b.band(r*.766,r*.86,z-.015*scale,z-.003*scale,timber,n,b=.001)
    b.band(r*.819,r*.88,z-.014*scale,z-.010*scale,tip,n)
    for i in range(n):
        a=tau*i/n;front=p(a,-.025)
        b.tube([p(a,t) for t in np.linspace(-.025,1,9)],lambda t:(1-t*(1-rt/r)*.86)*R,tile if g.random()>.06 else ridge,7)
        finish=ridge if not top else (end if g.random()<.76 else ridge)
        if end==P['brass']:
            finish=P['charred'] if g.random()<(.42 if not top else .71) else P['fadedmall']
        b.rod(front,front+xyz(a,.002,0),R*1.079,finish,10)
        b.ball(front+xyz(a,.00219,0),(.00149*scale,.00149*scale,.00122*scale),finish if top else tile,8,5)
        edge=p(a+pi/n,-.017,-.00267*scale)
        b.ball(edge,(.00284*scale,.00273*scale,.00324*scale),finish,8,5)
        b.beam(p(a,.48,-.015*scale),p(a,.005,-.010*scale),.006*scale,.0063*scale,timber)
        b.beam(p(a,0,-.010*scale),p(a,-.016,-.010*scale),.0063*scale,.0064*scale,end if end!=P['brass'] else P['charred'])
    if top:
        b.band(r-.0042,r+.00221,z-.00122,z+.00118,end if end==P['brass'] else ridge,n,b=.00084)
        b.lathe((0,0,z+h-.01*scale),[(0,.025*scale),(.007*scale,.022*scale),(.010*scale,.017*scale),(.014*scale,.016*scale)],ridge,16)
        turned_knob(b,(0,0,z+h+.002),scale*1.11,P['charred']if end==P['brass']else ridge,P['dark']if end==P['brass']else tip)
