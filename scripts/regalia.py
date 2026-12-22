"""Four sets of carved and painted armour.
The variants, in modelling order, correspond to photographs 3, 1, 4, 2 in the museum's 2026 comparative display.
The modelling coordinate system is the carver's local X (left to right), Z (sole up), negative Y (front), in mm.
"""
from guardians import *

def peony(b,fn,u,v,az,idx):
    # Painted floral vignette on white inlaid side panels. The line weight follows the curved face.
    for j in range(3):
        off=(-.069,.014,.06)[j]
        ctr=(-.11,.082,.113)[j];tv=(.066,.096,.043)[j]
        def pt(dx,dy):return fn(u+dx,v+dy)+xyz(az,.66)
        path=[pt(blend(-.02,ctr,t)+sin(t*pi)*off,blend(-.126,tv,t)) for t in seq(9)]
        b.tube(path,taper(.839,.52,.23),P['gown'],6)
        if j!=2:
            for k in range(5):
                a=k*tau/5; d=.031
                path=[pt(ctr+cos(a)*d*t,tv+sin(a)*d*t)for t in seq(5)]
                b.tube(path,taper(2.83 if j==1 else 2.01,.51,.05),P['blush' if idx in [2,3] else 'ash1'],7,xyz(az,1),aspect=.163)
        for i in range(2):
            pt0=path[3+i*2] if j==2 else pt(ctr*(.2+.3*i),-.055+i*.064)
            t=V((cos(az),sin(az),0))*(1-2*i)
            b.tube(curve(pt0,pt0+t*4+Z*3,pt0+t*10+Z*5,n=3),taper(2.55),P['gown' if j else 'skirt'],6,xyz(az,1),aspect=.23)

def beltmask(idx):
    # Each mask is sculpted independently of the cuirass to permit inspection and editing.
    b=B()
    if idx==0:
        return None
    m='bronze' if idx==1 else 'ash1' if idx==2 else 'gilt'
    h='gilt' if idx==1 else 'cloudD' if idx==2 else 'pfoil'
    k='pfoil' if idx!=2 else 'chalk'
    y0=-174
    if idx==1: # High relief on a broad gilt saddle-shaped plate
        shape(b,[(474,0,-166,34,15),(486,0,-174,62,22),(503,0,-177,56,25),(521,0,-174,65,25),(542,0,-173,50,19),(564,0,-161,27,11),(572,0,-154,12,5)],P[m],48,3)
        for s in [-1,1]:
            b.ball((s*39,-190,518),(21,18,18),P['gilt'],20,11)
            b.ball((s*28,-208,525),(10,7.5,8),P['woodD'],14,7)
            b.ball((s*26,-214.2,526),(5.9,3.7,4.6),P['pfoil'],12,7)
            path=curve((s*5,-201,526),(s*17,-214,535),(s*31,-211,536),(s*51,-200,541),(s*55,-187,553),n=6)
            b.tube(path,taper(6.3,.54,.16),P[h],9)
            b.tube([p+Z*5 for p in path],taper(2.4),P['pfoil'],7)
            # The two horns curve back towards the centre of the forehead.
            horn=curve((s*17,-184,536),(s*34,-181,554),(s*33,-163,571),(s*22,-161,579),(s*11,-172,577),(s*8,-179,569),n=6)
            b.tube(horn,taper(8.13,.44,.20),P[m],11)
            for j in [-1,1]:
                b.tube([p+X*(s*j*3.3)-Y*5.1 for p in horn],taper(1.89),P[h],6)
            curl(b,(s*47,-203,506),14.,-Y,k,.5,s,2.4,3.35)
            b.ball((s*16,-206,508),(14,7,8.66),P[h],17,8)
            b.ball((s*13,-212,508),(4.53,1.9,2.7),P['lid'],12,6)
            # upper jaw, fangs and lower jaw
            b.tube(curve((s*5,-207,498),(s*26,-205,497),(s*39,-204,500),(s*46,-193,494),n=5),taper(5.8,.44,.41),P[m],8)
            b.rod((s*33,-201,499),(s*30,-210,486),4.3,P[k],10,.64)
        shape(b,[(503,0,-206,8,9),(510,0,-206,17,13),(517,0,-201,11,11),(533,0,-195,9,9),(551,0,-180,21,12),(567,0,-169,6,8)],P[h],26,4)
        for i in range(3):
            a=i-1
            slash(b,[(0,-198,529),(a*10,-205,539),(a*12,-193,555),(0,-180,570)],2.1,k)
        b.ball((0,-196,491),(36,7,7.8),P['lid'],20,8)
        for j in range(-4,5):
            b.box((j*6.53,-204+.002*(j*6.53)**2,491+abs(j)*.28),(5.8,5.9,6.8),P['pfoil'],1.5,j*.066)
        for row,ma in enumerate([m,h,k]):
            b.tube([(q,-202+q*q*.0044,476+row*4+q*q*.002)for q in np.linspace(-51,51,33)],3.63,P[ma],8)
    if idx==3: # Twin curled lobes wrap the cheeks of the rounded mask
        b.ball((0,-173,518),(64,31,46),P[m],34,18)
        b.ball((0,-177,490),(68,26,23),P['bronze'],29,13)
        for s in (-1,1):
            b.ball((s*33,-191,527),(26,16,23),P[h],20,13)
            b.ball((s*25,-204,528),(11,6,9),P['bronze'],15,8)
            b.ball((s*25,-210,529),(5.3,3.1,4.3),P['gilt'],11,8)
            b.ball((s*32,-200,499),(24,14,20),P['bronze'],18,10)
            curl(b,(s*33,-215,501),22.6,-Y,'gilt',.9,s,3.,4.73)
            curl(b,(s*34,-214,501),22.6,-Y,'pfoil',1.24,s,3.,1.73)
            for j in range(3):
                path=curve((s*4,-204,518+j*5),(s*14,-210,541+j*3),(s*35,-206,543+j*5),(s*56,-182,546+j*4),(s*69,-169,560+j*6),n=4)
                b.tube(path,taper(5.2-j*.56,.57,.32),P[h if j else m],8)
            ear=curve((s*42,-183,516),(s*65,-181,525),(s*78,-170,534),(s*67,-169,517),(s*64,-178,502),n=5)
            b.tube(ear,taper(8.4,.732,.33),P[h],10)
            b.tube([p-Y*6.3 for p in ear],taper(2.31),P['bronze'],7)
        shape(b,[(499,0,-209,13,8),(506,0,-210,24,14),(512,0,-204,20,15),(519,0,-207,10,10),(545,0,-197,9,8),(558,0,-186,22,9),(568,0,-171,6,6)],P[h],34,3)
        for j in [-1,1]:
            b.ball((j*11,-221,505),(4.2,3.6,3.5),P['bronze'],10,7)
            b.tube(curve((0,-210,495),(j*14,-215,494),(j*26,-205,480),n=5),taper(3.85),P[k],9)
        for j in range(-3,4):b.box((j*5.7,-205,488),(4.6,4.5,7.8),P[k],1.3)
        b.tube([(x,-202+x*x*.004,475+x*x*.0019)for x in np.linspace(-54,54,36)],4.86,P[m],8)
    if idx==2:
        # Board 4, lower right. Curled end beneath the chin and pitted paint on the cheeks.
        # Relief depth and exact loss boundaries are estimates. The dark pinholes are recessed.
        rubbed='dustmask';ground='maskground'
        rng=np.random.default_rng(2987)
        def damask(xc,yc,zc,rx,dy,rz,tilt,ma,scale=1):
            # local patch on a domed remnant of the sculpted muzzle
            nu=int(rx*4.38);nv=int(rz*4.38)
            u=np.linspace(-1,1,nu+1)[None,:];v=np.linspace(-1,1,nv+1)[:,None]
            x=u*np.sqrt(1.-.497*v*v);z=v*np.sqrt(1.-.497*u*u)
            r=np.sqrt(np.clip(1.-.992*(x*x+z*z),.0001,1))
            y=yc-dy*r
            d=np.zeros_like(r)
            for j in range(-int(rz*.205),int(rz*.205)+1):
                for i in range(-int(rx*.195),int(rx*.195)+1):
                    a=(i+.48*(j%2)+rng.uniform(-.145,.145))*5.26/rx
                    h=(j+rng.uniform(-.22,.22))*4.74/rz
                    if a*a+h*h>.837 or rng.random()<.317:continue
                    sd=rng.uniform(1.08,2.13)*scale
                    sq=((x-a)*rx/sd)**2+((z-h)*rz/(sd*1.1))**2
                    d+=np.clip(1.-sq*.936,0.,1.)**.57*rng.uniform(1.34,2.28)
                    d-=.167*np.exp(-((sq-1.333)/.416)**2)
            y+=.722*d+.334*np.sin(x*29.+z*11.+np.cos(z*22.))*np.cos(z*22.6+x*6.)
            xx=xc+rx*x*cos(tilt)-rz*z*sin(tilt)
            zz=zc+rx*x*sin(tilt)+rz*z*cos(tilt)
            rows=np.stack((xx,y,zz),axis=2)
            avg=.25*(d[:-1,:-1]+d[:-1,1:]+d[1:,:-1]+d[1:,1:])
            def mat(j,i):
                a=avg[j,i]
                return P['woodD'if a>1.261 else ground if a>.782 else ma]
            b.surface(rows.tolist(),mat)
            # rolled grain exposed around each broken edge
            edge=np.concatenate((rows[0,:-1],rows[:-1,-1],rows[-1,::-1][:-1],rows[::-1,0][:-1]))
            b.surface([edge,edge+np.float64((0,10,0))],P[ground],True,rev=True)
        shape(b,[(481,0,-177,20,11),(493,0,-184,36,21),(510,0,-179,48,26),(541,0,-182,51,21),(559,0,-178,44,17),(577,0,-168,29,14),(597,0,-164,7,8)],P[ground],42,4)
        for s in [-1,1]:
            b.ball((s*51,-165,530),(22.,19.,36.),P[ground],23,15)
            path=curve((s*43,-172,490),(s*62,-183,509),(s*68,-185,537),(s*60,-179,566),(s*47,-172,572),(s*44,-185,565),n=6)
            b.tube(path,taper(7.3,.41,.56),P[rubbed],11)
            for j in [0,1,2]:
                path=curve((s*3,-205,546+j*5),(s*15,-211,556+j*4),(s*31,-198,557+j*6),(s*49,-184,545+j*6),(s*57,-178,561+j),n=5)
                b.tube(path,taper(5.13-j*.411),P[ground if j else rubbed],9)
            b.ball((s*24,-198,539),(16,10,12),P['woodD'],21,14)
            b.ball((s*24,-206,539),(9,5.9,7.2),P[rubbed],19,12)
            b.ball((s*23,-212,539),(4.4,2.1,3.7),P['bronze'],14,8)
            slash(b,[(s*9,-211,539),(s*19,-213,547),(s*32,-208,545),(s*43,-193,535)],3.89,ground)
            damask(s*46,-185,513,19.3,24.5,25.6,.37*s,ground)
            b.tube(curve((s*53,-177,488),(s*51,-194,492),(s*37,-213,501),(s*31,-218,509),n=4),taper(5.61,.46,.36),P[rubbed],11)
            damask(s*18,-203,517,18,18,16,.412*s,rubbed)
            slash(b,[(s*8,-199,551),(s*18,-196,564),(s*16,-185,574),(s*10,-177,583)],5.8,rubbed)
            curl(b,(s*34,-198,565),11.3,-Y,ground,.336,s,2.21,3.07)
        # Upturned central curl. The old surface is interrupted at the end.
        tip=curve((0,-185,511),(-2,-200,496),(-3,-207,482),(2,-214,469),(1,-218,461),(-8,-220,459),(-14,-218,465),(-10,-218,469),n=4)
        b.tube(tip,lambda t:13.6-9.8*t+.681*cos(9*pi*t),P[rubbed],20)
        for j in (-1,0,1):
            b.tube([p+X*j*(6.-q*4.)-Y*(12.2-q*9.4) for q,p in zip(seq(len(tip)-1),tip)],taper(1.65,.54,.36),P[ground if j else 'ash1'],7)
        damask(.7,-197,500,24.,23.,17.,.035,ground,.81)
        damask(.4,-205,533,12.,15.,16.4,-.15,ground,.832)
        for r,ma in [(9.3,'dustmask'),(6.6,'bronze'),(3.9,'lid')]:
            b.ball((1,-211+(r-9.3),551),(r,r*.621,r*.833),P[ma],18,10)
        slash(b,[(1,-170,583),(-3,-169,600),(-2,-160,606),(3,-158,599)],6.08,ground)
        curl(b,(0,-181,584),14.7,-Y,rubbed,1.11,-1,3.,4.96)
    wear(b,1335+idx,1.65)
    return geo(b,'腹前兽面 · '+('','卷角','长鼻','卷腮')[idx])

def skirtband(sw,idx):
    # Three stacked layers: flared front tasset with distinct hem, overlapping waist, sash with cloud curves.
    trimmed=['robes','bronze','vellum','gilt'][idx]
    # Flutes cut in one block. Vary the centreline gradually along the grain,
    # with a dark sharp groove on one edge of each broad, rounded ridge.
    def fluting(u,v):
        waves=(23. if idx==1 else 27.)
        phase=tau*waves*u+.72*sin(5.29*v+u*16.7)+.391*cos(9.*v+u*28.3)+.103*sin(v*25+u*36)
        fold=.5+.5*cos(phase-.278*sin(phase))
        amount=max(0.,sin(pi*v))**.51*min(1.,u*47.,(1.-u)*47.)
        return amount*(.18+.82*fold**.47)*(7.3+1.64*cos(u*43.+v*5)),fold
    def lower(u,v):
        a=(2*u-1)*((.624 if idx==0 else .727)-.119*v)
        r=164+(10 if idx==0 else 24)*(1.-v)+4.*cos(a*12)
        if idx in (1,3):r+=fluting(u,v)[0]
        z=359+51*abs(2*u-1)**1.67+v*(142-33*abs(2*u-1))
        return xyz(a,r,z)
    def inset(u,v):
        a=(2*u-1)*(.477+.067*v)
        r=166+9.6*(1.-v)+7.1*cos(a*6)*sin(v*pi)
        z=397+53*abs(2*u-1)**1.88+v*(101-45*abs(2*u-1)**1.5)
        return xyz(a,r,z)
    def middle(u,v):
        a=(2*u-1)*((.588 if idx==0 else .809)-.137*v)
        r=(151 if idx==0 else 156)+9.71*sin(v*pi)+8.1*cos(a*2.29)
        z=485+142*v+13*cos(a*3.1)
        return xyz(a,r,z)
    patch(sw,middle,('robes','mail','bronze','mail')[idx],45,26,'skirt',4.,15.)
    if idx==0:
        for j in (0,1):
            def layer(u,v):
                a=(2*u-1)*(.571-.026*(j+v))
                r=159+10.5*(sin(v*pi)**.67)+7.5*cos(a*2.29)-7.8*j
                z=503+53.0*j+55.*v+12.5*cos(a*3.011)
                return xyz(a,r,z)
            patch(sw,layer,'robes',40,17,'skirt',2.1,11.6)
            sw.tube([layer(u,.03)for u in seq(32)],2.8,P['fadedred'],8)
            for frac in (.171,.365,.649,.828):
                if (j==0 and .25<frac<.75)or(j==1 and abs(frac-.5)>.3):continue
                pts=[layer(frac+sin(v*2.83)*.033,v)for v in seq(13)]
                sw.tube(pts,taper(1.69,.51,.42),P['fadedred'],6)
    elif idx==2:
        link_armor(sw,middle,11,6,2,True,(.019,.06))
    else:
        # Space for dark ground between the paired chest ornaments and the belt mask
        def bridge(u,v):
            p=middle(.406+u*.188,v*.87+.095)
            p.y-=3.5+3.36*sin(pi*v);return p
        patch(sw,bridge,'fadedred' if idx==3 else 'bronze',10,12,'gilt',3.1,4.)
        for s in (-1,1):
            a=s*.386
            x=V((cos(a),sin(a),0));n=xyz(a,1)
            p=xyz(a,165.,573.)
            if idx==1:
                path=curve((s*36,-168,547),(s*81,-152,567),(s*123,-107,556),(s*107,-93,540),n=6)
                sw.tube(path,taper(8.6,.38,.44),P['bronze'],10)
                sw.tube([p-Y*6.7 for p in path],taper(1.9),P['gilt'],7)
            else:
                for j in range(5):
                    pts=curve((s*21,-163,537+j*5),(s*57,-164,555+j*9),(s*91,-143,569+j*10),(s*78,-134,581+j*6),n=4)
                    sw.tube(pts,taper(6.51,.53,.31),P['pfoil' if j%2 else 'bronze'],9)
    if idx in (1,3):
        nu=276 if idx==1 else 324
        nv=38
        def shades(j,i):
            u,v=(i+.5)/nu,(j+.5)/nv
            h,k=fluting(u,v)
            return P['lid' if k<.081 else 'bronze' if k<.322 else 'figold' if k<.519 else ('pfoil' if sin(u*52+v*4.11)>.425 else 'gilt')]
        sw.surface([[lower(u,v) for u in seq(nu)]for v in seq(nv)],shades)
        for side in [0.,1.]:
            for edge in [[lower(u,side)for u in seq(78)],[lower(side,v)for v in seq(29)]]:
                sw.surface([edge,[p-unit((p.x,p.y,0))*18. for p in edge]],P['bronze'])
                sw.tube(edge,4.4,P['figold'],9)
    else:patch(sw,lower,trimmed,40,20,'bronze',5.6,18.,False)
    if idx==0:
        patch(sw,inset,trimmed,39,15,'fadedred',4.2,15.)
        for j in (.018,.056):sw.tube([inset(u,j)-Y*1.39 for u in seq(39)],2.07,P['bronze' if j<.03 else 'blush'],7)
        for frac in (.161,.844):
            sw.tube([lower(frac+.044*cos(4.3*v),v)for v in seq(16)],taper(5.5),P['fadedred'],8)
    elif idx==2:
        link_armor(sw,lower,11,4,2,True,(.07,.12))
    else:
        if idx==1:
            # Short central pendant, tapering to a fine point down the gold fluting.
            for i in range(5):
                pts=[]
                for v in seq(25):
                    u=.491+.047*sin(v*5+.14)+.029*v-.016*sin(v*9.5+1.)
                    u+=.0231*(i-2)*(.142+.94*sin(v*2.34)**.7)
                    pts.append(lower(u,.226+.706*v)-Y*(5.16+5.5*v-1.2*abs(2-i)))
                sw.tube(pts,taper(4.12,.17,.86),P['lid' if i!=1 else 'mail'],9)
        else:
            for side in (-1,1):
                for i in range(3):
                    pts=[]
                    for t in seq(16):
                        u=.5+side*(.192+.153*t+.005*i)
                        v=.477+.047*i+.08*sin(t*4.13+.28)+.083*t
                        pts.append(lower(u,v)+xyz(side*(.281+.205*t),4.-i*.12))
                    sw.tube(pts,taper(4.78,.715,.27),P['mail' if i else 'bronze'],9)
    sw.tube([lower(u,.092)-Y*2 for u in seq(35)],5.85,P['fadedred'],8)
    sw.tube([lower(u,.137)-Y*2 for u in seq(35)],1.93,P['gilt'],8)
    for j in range(29):
        t=(j+.5)/29
        a=(2*t-1)*.727
        pt=lower(t,.013)+xyz(a,1.6,-9.31)
        ms=[['bronze','vellum','gown','fadedred','och','vellum'],['ash1','ash1','vellum'],['cloudD','bronze'],['woodD','bronze','gilt','robes']][idx]
        sw.box(pt,(9.11,8.7,22.13+4.*sin(j*1.58)),P[ms[j%len(ms)]],2.3,a)
    # Close-fitting belt with broad gilded plates on the red figure, round fittings on the dark figure.
    def belt(a,v):
        r=171.4+7.2*cos(2*a)+3.32*sin(v*pi)
        return V((r*sin(a),-r*cos(a)+.54,477+46*v+11*sin(a)**2-6.7*cos(a)))
    sw.surface([[belt(i*tau/96,t)for i in range(96)]for t in seq(7)],P['skirt' if idx!=2 else 'fadedred'],True)
    for j in (0,.96):
        sw.tube([belt(i*tau/108,j)for i in range(108)],3.1,P['bronze'],9,closed=True)
    for j in range(18):
        a=tau*j/18
        p=belt(a,.48);t=V((cos(a),sin(a),0))
        if idx and min(j,18-j)<1:continue
        if idx in (0,2) and j%3!=1:
            sw.box(p+xyz(a,2.),(56,8.5,41),P['pfoil' if j%3==0 else 'gilt'],3.1,a)
            if idx==0 and j==0:
                sw.box(p+xyz(a,6.),(32,3.,18),P['gilt'],1.4,a)
            for i in (-1,1):bead(sw,p+xyz(a,6.)+t*i*22,2.1,'bronze',a)
        else:
            if idx in [0,2]:sw.box(p,(55,5.2,36.71),P['bronze' if idx==0 else 'fadedred'],2.2,a)
            bead(sw,p+xyz(a,3.),21.1,'bronze' if j%2 else 'gilt',a)
            if idx in (1,3):
                curl(sw,p+xyz(a,13.),12.67,xyz(a,1),'gilt',.46*j,1,1.1,1.73)
def longcloth(b,sash,idx):
    # Edge decoration and the different panel hung between the boots
    if idx==2:
        for j in range(-5,6):
            path=[]
            for t in seq(36):
                v=.19+.76*t
                base=.5+.066*j+.041*sin(3.73*pi*t+.512*j)
                ef=1.-.81*exp(-((t-.025)/.132)**2)
                p=sash(base,v)-Y*(4.05+1.17*sin(j))
                p.z+=5.3*sin(j*1.03);path.append(p)
            b.tube(path,taper(3.86 if j%3 else 5.4,.41,.41),P['mail'] if abs(j)<4 else P['woodD'],8,Y,aspect=.74)
    else:
        for j in range(2):
            pts=[]
            for u in seq(21):
                p=sash(u,.69+j*.106-.408*sin(u*pi));p.y-=2.18*sin(u*pi);pts.append(p)
            b.tube(pts,taper(2.8),P[['skirt','lid','ash2','textile'][idx]],9,Y,aspect=.844)
        if idx==1:
            for side in (-1,1):
                for j in range(7):
                    v=.24+.076*j
                    pos=sash(.5+.376*side,v)
                    b.ball(pos,(6.6,2.8,10),P['ash1'],10,6)
        if idx==3:
            for j in range(6):
                pt=sash(.5,.11+j*.101)
                b.tube([pt+V((x,-3.,7.1*cos(x*.48+j)))for x in np.linspace(-9,9,15)],taper(1.45),P['ash1'],7)

def scarf(b,idx):
    if idx!=3:return
    # Broad pale folded scarf forming a V across the dark chest, looped towards the nape.
    def outer(a,v):
        r=144-43*v+12*sin(v*pi)
        z=631+62*v+76*(1-cos(a))*.57-12*cos(3*a+v*.79)+8*v
        return V((r*sin(a),-10.-r*cos(a),z))
    for i in range(2):
        t=(1-i*.57)
        b.surface([[outer(a,v)* (1. if i==0 else 1.)+xyz(a,-14*i) for a in np.arange(72)*tau/72]for v in seq(13)],P['vellum'],True,rev=bool(i))
    for v in (0,.052,.185,.32,.53,.62,.945):
        pts=[outer(a,v+.057*sin(4*a+v))for a in np.arange(72)*tau/72]
        b.tube(pts,3.2 if v==0 else 1.9,P['ash1' if v in (.052,.53) else 'vellum'],7,closed=True)
    for side in [-1,1]:
        pts=curve((side*98.,-92.,659.),(side*122,-114,664),(side*129,-111,698),(side*146,-103,742),(side*163,-89,764),n=6)
        b.tube(pts,taper(21.3,.51,.23),P['vellum'],12,Y,aspect=.57)
        for i in (-1,0,1):b.tube([p+X*i*11-Y*7 for p in pts],taper(3.1),P['ash1' if i==1 else 'vellum'],7)

def headdress(b,idx):
    # Central band, tall winglike leaves and worn roundels. Silhouettes follow the four distinct crowns.
    height=(41,65,68,47)[idx]
    extent=(68,58,67,81)[idx]
    def field(u,v):
        a=(u*2.-1)*extent/82.
        r=87+7.5*sin(v*pi)-12*v*v
        f=(1-abs(2*u-1)**2)**.57
        if idx==1:f=f*.715+.197*cos(3.71*a)**2+.088
        if idx==3:f=.48+.42*abs(sin(2.9*a))+.15*cos(3.11*a)**2
        if idx==2:f=.728*f+.36*abs(sin(a*6.42))
        return xyz(a,r+2.38*cos(10*u*pi),49-6*sin(a)**2+v*height*(.24+.76*f))
    patch(b,field,'bronze' if idx in [0,1] else 'gilt',46,17,'bronze',3.71,14.5)
    for j in range(17):
        u=.035+j*.058
        path=[]
        for v in seq(15):
            t=blend(.5,u,.35+.66*v)
            p=field(t,.13+.842*v)+xyz((2*t-1)*.72,3.2)
            path.append(p)
        b.tube(path,taper(3.23,.55,.12),P['pfoil' if j%3 else 'gilt'],7,Y,aspect=1.23)
    for f in (0,.054,.923):
        b.tube([field(t,f)+xyz((2*t-1)*.82,3.3)for t in seq(38)],1.95,P['pfoil' if f else 'mail'],7)
    if idx==1:
        # central rosette below the upright palmette
        for j in range(6):
            theta=j*tau/6
            d=V((cos(theta),0,sin(theta)))
            b.ball(V((0,-96,72))+d*15,(10.,6.,7.1),P['pfoil' if j%2 else 'gilt'],12,7,(d,(-Y).cross(d),-Y))
        b.ball((0,-104,72),(14.,5.,13.),P['bronze'],16,9)
    elif idx==3:
        # A small extra crest, in two lobes
        for s in (-1,1):
            for j in range(4):
                a0=(j-1.5)*3.1
                path=curve((s*3,-59,86),(s*(7+a0*.75),-61,104),(s*(17+a0),-53,121),(s*(21+a0*1.8),-35,129),(s*(17+a0),-19,112),n=6)
                b.tube(path,taper(7.2,.49,.37),P['bronze' if j==1 else 'gilt'],10,Y,aspect=1.77)
    elif idx==2:
        for s in [-1,1]:
            for j in range(3):
                path=curve((s*(40+j*12),-51,57),(s*(54+j*10),-43,92),(s*(51+j*11),-22.,116),(s*(55+j*9),-8,128+j*4.),n=6)
                b.tube(path,taper(10.1,.7,.18),P['bronze' if j==1 else 'gilt'],10,Y)
    for side in (-1,1):
        a0=side*(.862 if idx in [1,3] else 1.004)
        p=xyz(a0,88 if idx==0 else 91,69 if idx==0 else 75)
        n=xyz(a0,1)
        if idx==0:
            vec=Z.cross(n)
            b.ball(p,(31.,11.,21.),P['bronze'],24,16,(vec,n,-Z))
            for j in range(3):
                curl(b,p+n*9.97+vec*((j-1)*16.)+Z*(4.8 if j==1 else -1.9),11.74,n,'gilt' if j==0 else 'bronze',.184,side,2.34,3.54,27)
        else:
            b.ball(p,(25.,20.,24.),P['bronze'],20,14)
            curl(b,p+n*18.14,22,n,'gilt' if idx!=1 else 'pfoil',.24,side,3.8,5.67,29)
            curl(b,p+n*19.7,20.5,n,'bronze',.59,side,4.,1.73,29)
def brows(b,idx,pt):
    if idx==0:return
    # Model surviving ink traces as minute broken ridges over the carved cheeks.
    for s in (-1,1):
        for j in range((4,7,2,4)[idx]):
            a=sin(idx+j*1.482)
            pts=[pt(s*q,z+a*1.5,1.2+j*.123)for q,z in
               [(0.94,-38),(10,-35.7-.33*j),(19,-36.45-.515*j),(29,-39.4-.94*j),(36,-43.8-j*1.02),(47+3*a,-40.2-j*.83)]]
            slash(b,pts,(1.21 if j else 1.43) if idx==2 else (1.36 if j>0 else 1.82),'skinD' if idx==2 else 'lid' if idx!=3 else 'bronze')
        if idx==1:
            for j in range(8):
                pts=[pt(s*q,z-j*.89,1.87)for q,z in [(1.8,-67),(16,-66),(29,-64),(46,-58),(56,-50-j),(66,-39-j)]]
                slash(b,pts,1.+.44*sin(j*2.19),'lid')
        if idx==3:
            for j in range(6):
                pts=[pt(s*q,z,1.49)for q,z in [(6+j*4,-58),(8+j*4,-63-j*.51),(5+j*4,-69-j),(6+j*3,-76)]]
                slash(b,pts,2.2,'gilt' if j%2 else 'bronze')

