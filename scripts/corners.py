"""The last tier turns through four right angles. Both roof planes end on a true mitre.
A half side starts under the paired gate eave. Each corner post belongs to one side only."""
from roofs import *
from functools import lru_cache
@lru_cache(None)
def passage(hand,code):
    from palaces import colors,timberpost
    beam,post,fas,arm,cap,wall,tile,ridge,end=colors(code)
    b=B();r=B()
    start=.1715
    span=.60
    width=.051
    gain=1.23
    h=.124
    # Joggled beams are terminated at their own 45-degree cuts, not at the ridge centre.
    def tie(builder,left,dy,w,z,depth,m):
        rows=[]
        for zz,k in [(z-depth*.5,.00064),(z-depth*.5+.00076,.0),(z+depth*.5-.00076,.0),(z+depth*.5,.00064)]:
            a=dy-w*.5+k;d=dy+w*.5-k
            rows.append([(left,a,zz),(span-a*gain-.0002,a,zz),(span-d*gain-.0002,d,zz),(left,d,zz)])
        builder.surface(rows,m,True,sm=False,caps=True)
    for j in (-1,1):
        y=j*width
        xmax=span-gain*y
        step=(xmax-start)/3
        for k in range(3):
            s=b.mark()
            apron(b,step-.0058,.032,h-.003,0.,.006,beam,fas,2)
            b.move(s,frame((start+(k+.5)*step,y,0),pi if j==1 else 0))
        for k in range(3+int(hand>0)):
            x=start+k*step
            timberpost(b,x,y,h,.00685 if k==3 else .0063,post,beam,cap)
            if k==3:
                smallset(b,(x,y,h-.002),arm,cap,.62,pi*.25+(pi if j==1 else 0),1)
            else:
                smallset(b,(x,y,h-.001),arm,cap,.63,pi if j==1 else 0,1)
        for dw,w,z,d,m in [(0,.014,h+.003,.0105,fas),(0,.013,h-.003,.005,beam),(.006,.012,h+.022,.009,fas)]:
            tie(b,start-.002,y+dw*j,w,z,d,m)
    # The transverse joists meet the inside and outside posts at a progressive angle.
    for k in range(3+int(hand>0)):
        x=start+(span-start)*k/3.
        y=width+.013
        b.beam((x+y*gain*k/3.,-y,h+.010),(x-y*gain*k/3.,y,h+.010),.008,.009,beam,.00067)
    tie(b,start,0,.109,h+.021,.012,beam)
    # Homogeneous change in slope on each side. Trim only the tile bands which meet the corner.
    eave=.0815; z=h+.038; top=z+.031
    left=start-.014
    def pos(y,x=None,d=0.):
        x=span-gain*y if x is None else x
        t=1.-abs(y)/eave
        return V((x,y,z+.031*t*(.54+.46*t)+.003*(1-t)*(abs(x-.384)/.316)**4+d))
    rnd=random.Random(103+44*hand)
    for side in (-1,1):
        rows=[]
        for t in seq(16):
            y=side*t*eave
            rows.append([pos(y,left,0),pos(y,span-gain*y-.00015,0),
                         pos(y,span-gain*y-.00015,-.00669),pos(y,left,-.00669)])
        r.surface(rows,lambda j,i:tile if i==0 else beam if i==2 else ridge,True,caps=True,rev=side<0,sm=False)
        if hand>0:
            # The outward diagonal has a raised capping roll. The inward one has a lead-in valley.
            line=[pos(eave*side*t,None,.003*float(side==-1)) for t in seq(21)]
            r.tube(line,.00614 if side<0 else .00406,ridge if side<0 else tile,10)
            if side==-1:
                for k in range(1,8):
                    q=pos(-eave*k/8.,None,.0034)
                    r.rod(q,q+V((.00145*gain,-.00145,-.0009)),.0065,cap if k==7 else ridge,10)
                r.ball(line[-1],(.0071,.0062,.0069),end,12,7)
        for delta,zz,rr,m in [(.0,-.00529,.00232,end),(.0031,-.0105,.00267,beam)]:
            y=side*(eave-delta)
            r.tube([pos(y,x,zz) for x in np.linspace(left,span-gain*y,31)],rr,m,7,Z,aspect=.81)
        y=side*eave*.742
        tie(r,left,y,.0088,z-.00975,.0092,beam)
        xend=span if side>0 else span+gain*eave
        nc=round((xend-left)/.01333)
        for k in range(nc):
            x=left+(xend-left)*(k+.5)/nc
            # At the internal corner the tile run starts at the valley and ends at the ridge.
            # On the exterior the tile run ends at the hip.
            t0=max(0.,(x-span)/gain) if side==-1 else .0
            t1=min(eave,(span-x)/gain) if side==1 else eave
            if t1-t0<.003:continue
            visible=t1>eave-.00012
            if visible:t1+=.00266
            rr=.00357*rnd.uniform(.92,1.074)
            path=[pos(side*q,x,.00036) for q in np.linspace(t0,t1,8)]
            r.tube(path,rr,tile if rnd.random()<.938 else ridge,8)
            if visible:
                p=path[-1]
                out=(path[-1]-path[-2]).normalized()
                r.rod(p-.00084*out,p+.00091*out,rr*1.076,end if rnd.random()<.39 else ridge,11)
                r.rod(p+.00091*out,p+.00146*out,rr*.463,tile,8)
                r.ball(pos(eave*side,x-.00637,-.00174)+Y*side*.002,(.00241,.00233,.00292),end,8,5)
            if t1-t0>.008:
                a=pos(side*t1,x,-.0084);q=pos(side*max(t0,t1-.052),x,-.0087)
                r.beam(a,q,.00585,.0057,beam,.00038)
                if visible:r.beam(a,a+unit(a-q)*.002,.006,.0061,end)
    tie(r,left,.0,.009,top+.0036,.0104,ridge)
    r.tube([(left,0.,top+.0086),(span,0.,top+.0086)],.00285,end,8)
    if hand>0:
        r.ball((span,0.,top+.0064),(.0093,.0071,.0066),ridge,12,8)
    for j,builder in enumerate([b,r]):
        # Bring opposing mitres into register. Keep the surfacing variation away from the corner joint.
        vs=np.float32(builder.v)
        carved(builder,186+code*5+j+int(hand>0),.721)
        a=np.float32(builder.v)
        w=np.clip(((span-gain*vs[:,1])-vs[:,0]-.016)*18.,0,1)[:,None]
        builder.v=(vs+(a-vs)*w).tolist()
        if hand<0:
            builder.edit(0,lambda x,y,z:(-x,y,z))
            builder.f=[tuple(f[::-1])for f in builder.f]
    return b.mesh('方井转角廊 · 共用角柱与花楣'),r.mesh('方井转角廊 · 戗脊与交角瓦垄')
