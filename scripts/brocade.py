"""The renewed spandrel polychromy. Hand-traced stems and buds following the corner details in the 2026 photographs.
All strokes have their own vertices and follow the board. The slight profile represents raised paint, not carved relief.
"""
from geom import *
from paint import P
def painted_spandrels(c,A):
    b=B()
    # plywood backing in the reveal, split into four corner boards
    for i in range(4):
        k=b.mark();a=i*pi/2
        pts=[(A+.004,-A-.004),(0,-A-.004)]
        pts.extend([(r.x,r.y)for r in [xyz(t*pi/2,2.012)for t in seq(92)]])
        pts.append((A+.004,0))
        b.prism(pts,.839,.889,P['powder'],'xy')
        b.move(k,frame(a=a))
    b.put('四角 · 内圆外方蓝地衬木',c)
    # Draw on an eighth sector, repeated around the reconstructed octant of the display.
    b=B()
    cnt=0
    def pos(p,drop):
        x,y=p[:2]
        ax=.529+x*.00210
        by=.025+(y-28)*.00180
        return V((2.052-ax,-2.052+by,.83892-drop))
    def brush(knots,w=15.6,s=1,mat=None,curvew=0):
        nonlocal cnt
        cnt+=1
        line=curve(*[(x,y,0.)for x,y in knots],n=9)
        full=len(line)
        pts=[]
        sgn=1 if s==1 else -1
        z=cnt*.000019
        def tip(t):return sqrt(max(.0001,1.-max(0,1.-t*20.,t*20.-19.)**2))
        for j,p in enumerate(line):
            axis=unit(line[min(full-1,j+1)]-line[max(0,j-1)])
            n=V((-axis.y,axis.x,0.))*sgn
            t=j/(full-1.)
            width=.5*w*(.825+.21*sin(pi*t)+.025*sin(9*t))*tip(t)
            if curvew:width*=1.+curvew*(1.-2*t)
            # Prevent the inner edge from folding over itself on the tightest curl.
            if 0<j<full-1:
                a0=unit(p-line[j-1]);a1=unit(line[j+1]-p)
                radius=(line[j+1]-line[j-1]).length/max(.0001,2.*a0.cross(a1).length)
                width=min(width,max(.743,radius*.821))
            pts.append([pos(p+n*width*u,z+.000116*(1-u*u))for u in (-1.,-.69,-.614,.39,.726,1.)])
        inks=['white','seaL','seaL','seaD','white'] if mat is None else [mat]*5
        b.surface(pts,lambda j,i:P[inks[i]],sm=False,rev=sgn>0)
    def leaf(px,py,dx,dy,w,bend=0.,cnt0=0.):
        origin=V((px,py,0.));e=V((dx,dy,0.));n=V((-dy,dx,0.)).normalized()
        for k,(width,length,paint) in enumerate(((1.,1.,'white'),(.766,.78,'lotuspink'),(.373,.698,'ver'))):
            rr=[]
            for q in seq(17):
                t=.013+q*.984;a=width*w*sin(pi*t)**.88*(1.23-.61*t)
                pt=origin+e*(length*t+(1-length)*.13)+n*bend*sin(1.46*pi*t)
                rr.append([pos(pt+n*a*u,.00011+.000048*k+.000014*(1-u*u)+cnt0) for u in (-1.,-.5,0.,.5,1.)])
            b.surface(rr,P[paint],sm=False,rev=True)
    def buds(px,py,a,r=38.,width=8.26):
        for k in (-1.32,-.42,.42,1.32):
            th=a+.218*k
            rad=r*(1.-abs(k)*.174)
            leaf(px+.652*k*width*(-sin(th)),py+.652*k*width*cos(th),rad*cos(th),rad*sin(th),width,1.8*k)
    def flower(x,y,r,ang):
        for i in range(5):
            a=ang+i*tau/5
            leaf(x+cos(a)*4,y+sin(a)*4,cos(a)*r,sin(a)*r,r*.304,5.67)
        center=pos((x,y),.000413)
        for rr,ma,z in [(r*.000617,'white',.0),(r*.000390,'seaD',.000064)]:
            b.rod(center-Z*z,center-Z*(z+.000151),rr,P[ma],28)
    # Four-petal tips between the paired tendrils, a frilled blossom under the diagonal stem.
    flower(216,114,42.,-.59)
    buds(147,61,2.77,35.0,7.4)
    buds(283,69,-.66,33.,7.8)
    buds(151,170,1.16,37.,8.01)
    buds(31,236,-.62,29.8,7.1)
    buds(15,88,3.67,31.,7.6)
    # Twelve measured backbone curls plus branching hook-like tips. Coordinates from rectified field.
    brush([(85,124),(66,115),(57,91),(58,67),(77,54),(98,56),(107,71),(102,91),(85,94),(82,81)],17.6,1)
    brush([(84,55),(70,38),(48,34),(32,46),(33,58)],13.4,-1,curvew=.22)
    brush([(95,56),(101,45),(98,34),(91,34)],9.7,1)
    brush([(97,145),(126,125),(158,123),(174,143),(172,169),(156,184),(138,175),(132,161),(139,151),(151,154)],18.4,1)
    brush([(145,122),(168,106),(178,78),(167,57),(151,56),(142,69),(146,82),(159,82)],15.,-1)
    brush([(168,54),(181,42),(200,36),(227,39),(253,52),(267,66),(262,81),(248,83),(244,72)],15.1,1)
    brush([(150,54),(146,43),(150,34),(159,34)],10.,1)
    brush([(58,171),(43,151),(50,131),(68,122),(86,126),(95,146),(86,168),(69,174),(57,165),(64,152)],16.7,-1)
    brush([(59,172),(29,173),(16,161),(20,149),(29,149)],12.8,1)
    brush([(51,169),(58,184),(43,197),(21,197),(7,180),(1,153),(-7,130),(-22,115),(-32,118)],16.3,1)
    brush([(79,180),(93,180),(109,192),(110,207),(103,217),(87,218),(82,206),(88,201)],13.8,1)
    brush([(98,218),(105,235),(119,239),(124,230),(120,224)],11.7,-1)
    brush([(104,238),(105,251),(94,257),(85,249)],10.3,1)
    brush([(-36,295),(-10,278),(22,269),(36,250),(33,231),(16,223),(5,235),(12,246),(20,241)],18.4,-1)
    brush([(-3,274),(14,278),(20,294),(14,304)],12.4,1)
    brush([(222,116),(212,133),(191,144),(173,139)],14.2,-1,curvew=-.35)
    brush([(204,138),(219,150),(219,168),(205,171),(202,163)],11.3,1)
    brush([(268,67),(286,92),(308,99),(328,90),(348,72),(350,52),(340,45),(329,51),(332,62)],14.7,-1)
    brush([(337,45),(325,42),(323,32),(331,29)],9.3,1)
    brush([(280,84),(290,110),(283,122),(271,123),(270,114)],11.2,1)
    brush([(343,43),(364,35),(390,36),(409,47),(409,62),(395,70),(380,59),(381,51)],14.6,1)
    brush([(410,53),(432,58),(462,55),(473,43),(471,34),(457,31),(448,40),(457,45)],12.8,-1)
    brush([(472,41),(487,46),(506,40),(512,33)],9.1,1)
    # Smaller rolled leaves approaching the square framing.
    brush([(-228,79),(-215,63),(-193,65),(-185,81),(-193,94),(-211,94),(-218,84),(-212,76)],11.,1)
    brush([(-193,64),(-174,49),(-157,50),(-147,62),(-154,77),(-165,74)],13.2,1)
    brush([(-145,62),(-132,54),(-121,59),(-117,73),(-124,84),(-138,77)],10.6,1)
    brush([(-119,61),(-97,54),(-80,61),(-62,78),(-55,100),(-62,120),(-80,123),(-90,113),(-88,101),(-75,101)],14.9,1)
    brush([(-63,78),(-51,57),(-31,45),(-12,46),(-4,58),(-9,73),(-22,76),(-31,66)],15.7,1)
    brush([(-43,51),(-51,41),(-65,35),(-73,42)],10.,1)
    # Keep every branch within the bounds of its triangular blue field.
    for n,(x,y,z)in enumerate(b.v):
        x=min(2.001,x);y=min(-x+.0006,max(-1.999,y))
        if x*x+y*y<2.046**2:y=-sqrt(max(0,2.046**2-x*x))
        b.v[n]=(x,y,z)
    me=b.mesh('宝相花 · 退晕叶脉、卷草与四出小花')
    for i in range(4):
        rot=frame(a=i*pi/2)
        inst(me,c,rot,name='卷草 · %d 上'%(i+1))
        reflect=M(( (0.,-1.,0.,0.), (-1.,0.,0.,0.), (0.,0.,1.,0.), (0.,0.,0.,1.) ))
        inst(me,c,rot@reflect,name='卷草 · %d 侧'%(i+1))
    # Multiple turned petals with raised cream outlines on the centre line
    b=B()
    def petal(a,origin,scale,w,dz,color):
        axis=V((sin(a),-cos(a),0.));u=V((cos(a),sin(a),0.))
        rows=[]
        for t in seq(16):
            wi=w*sin((t*.985+.008)*pi)**.735
            pt=origin+axis*scale*t
            rows.append([pt+u*(wi*s+.0031*sin(t*pi))-Z*(dz+.00009*(1-s*s))for s in (-1.,-.42,0.,.42,1.)])
        b.surface(rows,P[color])
    for j,(R,d,w,K)in enumerate([(2.596,.151,.033,11),(2.582,.112,.039,8),(2.539,.074,.035,6)]):
        for k in range(K):
            a=(k-(K-1)/2.)*(.257+j*.112)
            p=V((.066*sin(a),-R,.83874-j*.00032))
            for l,(r,m)in enumerate(((1.,'white'),(.828,'lotuspink'),(.548,'ver'))):
                petal(a,p,d*r,w*r*r,.000091*l+.000055*(k%2),m)
    for i,m in enumerate(('white','lotuspink','ver')):
        b.ball((0,-2.588,.8380-.0001*i),(.045-i*.009,.061-i*.009,.00018),P[m],29,6)
    me=b.mesh('岔角 · 折枝莲心')
    for i in range(4):inst(me,c,frame(a=(i+.5)*pi/2))
