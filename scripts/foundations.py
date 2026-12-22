"""Coffered foundations. Each of the relief boards has modeled depth and locally sampled colour."""
import os
from pathlib import Path
from palaces import *
DATA=Path(__file__).resolve().parents[1]/'research'/'data'
LOD=max(1,int(os.getenv("LF_STRIDE","1")))
def samples(name,stride=None):
    k=stride or LOD
    with np.load(DATA/(name+'.npz')) as data:
        return [data[x][::k,::k].astype('f')/(255 if x=='rgb' else 65535) for x in ('rgb','h') if x in data]
def field(nx,ny):
    return np.linspace(0,1,nx,dtype='f')[None,:],np.linspace(0,1,ny,dtype='f')[:,None]
def radial(a,r,z):
    return np.stack(np.broadcast_arrays(np.sin(a)*r,-np.cos(a)*r,z),axis=-1)
def corner_return(p):
    # Complete the small bevel where the two returns meet. The corner can otherwise
    # fold into a line when extending a relief board into the timber.
    for i,j in ((0,1),(-1,-2)):
        for k,l in ((0,1),(-1,-2)):
            p[i,k]=p[j,k]+p[i,l]-p[j,l]
def model_relief(name,xyz,colors,ms=(None,),swap=False,metal=False):
    ny,nx=xyz.shape[:2]
    faces=grid_faces(nx,ny,reverse=swap)
    mats=[P[m or 'scld'] for m in ms]
    mi=None
    if metal:
        mi=(colors[:-1,:-1,0]-colors[:-1,:-1,2]>(.338 if name.startswith('1 ·') else .204)).astype('i')
    return mesh_np(name,xyz,faces,mats,mi,True,colors)
def distressed_cloud(rgb,h,idx):
    # Ageing concentrated along the incisions rather than a uniform tint on the high points.
    # Change in reflectance, separate from the relief displacement and the new physical light.
    avg=[None, (180.,157.,128.),(141.,129.,105.),(148.,132.,103.),(80.,67.,52.)][idx]
    pivot=np.float32(avg)/255.
    regrade=[0,1.623,1.445,1.199,1.08][idx]
    col=pivot+(rgb-pivot)*regrade
    cavity=np.clip((.57-h)*1.964,0.,1.)
    cavity=cavity*cavity*(3-2*cavity)
    factor=1.-[0,.417,.305,.29,.234][idx]*cavity
    scale=[None,(.716,.65,.536),(1.082,1.005,.864),(1.093,1.016,.887),(1.,1.,1.)][idx]
    if idx==2:
        # The exposed, much softer paint behind the lower ledge is differently weathered.
        v=np.linspace(0.,1.,h.shape[0])[:,None]
        underside=.5+.5*np.tanh((.601-v)*17.)
        col+=(col-pivot)*(.507*underside[...,None])
        factor*=1.-underside*(.069+.123*cavity)
        col*=1.+np.float32([.016,.059,.118])*underside[...,None]
    col*=np.float32(scale)*factor[...,None]
    if idx==3:
        bright=np.clip((rgb[...,0]-rgb[...,2]-.154)/.166,0.,1.)
        paler=rgb.mean(axis=2,keepdims=True)*np.float32([.981,.973,.915])
        col=blend(paler*.84+rgb*.118,col*np.float32([.942,.979,1.115]),.156+.755*bright[...,None])
        col=col*(1.-.085*cavity[...,None])
    if idx==4:
        col*=np.float32([1.061,1.153,1.176])
    return np.clip(col,.024,.998)
def lobe(t):
    return 1./(1.+(np.abs((t+pi/8)%(pi/4)-pi/8)/.15)**4.8)
def terrace(t):
    return np.clip((abs((t+pi/8)%(pi/4)-pi/8)-.097)/(.392699-.175),0,1)
def edges(i,a):
    # radius of the carved face, bottom height, outer ground, top of timber
    if i==1:return 1.571,1.731,.011,.055
    if i==2:
        v=terrace(a)
        return 1.452+.068*v,1.764-.028*v,.683+.003*np.cos(a*8),level2top(a)
    if i==3:return 1.357-.093*lobe(a),1.514,1.462,1.666
    if i==4:return 1.222,1.478-.027*np.cos(8*a),2.26,2.372
def level2top(a):return H2-.081*terrace(a)-.019
def undersides(c,i):
    rgb,h=samples('carved1' if i==1 else 'underside%d'%i)
    num=8;w=len(h[0])//num;n=len(h)
    dep=[0,.029,.024,.0174,.0123][i]
    rr=random.Random(4900+i)
    for j in range(num):
        start=j*1.0/num-(.5/num if i!=1 else .081/num)
        x,y=field(w,n)
        a=(start+x/num)*tau
        inds=(np.arange(w)+round(start*len(h[0])))%len(h[0])
        height=h[:,inds]
        color=distressed_cloud(rgb[:,inds],height,i)
        # gentle edge fall off, hand cuts, narrow gaps between the board ends
        rim=np.minimum(np.minimum(x,1-x)*w,np.minimum(y,1-y)*n)
        ease=np.minimum(1,np.minimum(y,1-y)*12)
        ease=ease*ease*(3-2*ease)
        ht=(.14+.82*height-.138*np.clip((.33-height)*4.2,0,1))*(.75+.25*np.minimum(1,rim*.235*LOD))*(.25+.75*ease)
        r0,r1,z0,z1=edges(i,a)
        r=blend(r0,r1,y)
        z=z0-dep*ht+.0042*np.exp(-.8*rim*LOD)+.0008*np.sin(119*a+y*6)+rr.uniform(-.00095,.00095)
        z+=.002*np.cos(a*18+y*1.5)*np.cos(y*13+a*5)
        a=a+(1-2*x)*.00088+.00082*np.sin(y*5+j)
        # slightly chisel the outline itself
        r=r+.0034*(height-.5)+.0006*np.sin(a*93+j)
        r+=.0036*(1-2*y)*(1-ease)
        if i==1:
            # The lower course rolls across the carved face and just under the painted ground.
            w1=np.minimum(y,1.-y)
            color=color*np.float32([1.,1.,.992])
            deltar=np.interp(w1,[0.,.095,.151,.201,.273,.34,.50],[0.,.0003,.003,.0092,.023,.044,.091])
            dz=np.interp(w1,[0.,.074,.122,.159,.208,.264,.319,.50],[.045,.030,.020,.012,.006,.003,.001,.001])
            nz=np.interp(w1,[0.,.095,.163,.203,.285,.40,.50],[.02,.07,.43,.71,.966,.9997,1.])
            nr=np.sqrt(1.-nz*nz)
            roll=np.clip(w1/.047,0,1)
            edge=np.maximum(.01,np.minimum(x,1.-x)*w*LOD)
            hi=(height-.49)*(.0147+.00128*np.sin(27.7*a+19.7*y))
            hi*=.69+.31*np.clip(edge/2.8,0.,1.)
            hi=hi*roll+.00049*np.sin(48*a+12*y)
            c0=1.651+np.sign(y-.5)*(.080-.080/.091*deltar+(.0024+hi)*nr)
            # Cool ash on the inner shoulder and pockets of old gilt along the outer lip of this sector.
            t=.75*np.clip((.063-np.abs((a/tau-.2858+.5)%1.-.5))/.047,0.,1.)
            g=.5+.5*np.tanh((.504-y)*14.)
            lum=color.mean(axis=-1)
            worn=np.float32([.914,1.001,1.092])[None,None,:]*lum[...,None]
            colored=color*np.float32([.869,.972,1.167])
            color=blend(color,blend(colored,worn*.911,g[...,None]),t[...,None])
            # Grey remnants on the inner face below the pavilion and adjacent gables.
            center=np.abs((a/tau-.104+.5)%1.-.5)
            window=np.clip((.078-center)/.028,0.,1.)
            grey=np.float32([.869,.936,1.021])*lum[...,None]
            color=blend(color,grey,(window*window*(3.-2.*window)*(.37+.62*g))[...,None])
            r=c0+.00051*np.sin(93*a+9.*y)
            z=dz-nz*(hi+.005)+.00054*np.sin(69.*a+5*y)+.00064*np.cos(151.*a+y*19.)
            z+=.0014*np.exp(-edge*.94)+rr.uniform(-.0007,.0007)
            z+=.00051*np.sin(15.*a+10.*y)
        points=radial(a,r,z)
        # return the edge of each carved plank into the timber core
        points=np.pad(points,((1,1),(1,1),(0,0)),mode='edge')
        color=np.pad(color,((1,1),(1,1),(0,0)),mode='edge')
        if i==1:
            points[0,:,:2]*=1.014
            points[-1,:,:2]*=.987
            points[[0,-1],:,2]+=.002
        else:
            points[[0,-1],:,2]+=.011
            points[0,:,:2]*=1.0019
            points[-1,:,:2]*=.9981
        points[1:-1,[0,-1],2]+=.035
        corner_return(points)
        if i==1:
            # The lip returns into the solid timber below the 46 mm lower bearing seat.
            # Compress just the rear edge of the skin. It never bridges the mortise.
            pz=points[...,2]
            points[...,2]=np.where(pz>.039,.039+.0059*np.tanh((pz-.039)/.0059),pz)
        color[[0,-1]]*=.67
        color[:,[0,-1]]*=.66
        label='%d · 卷云底雕 %02d'%(i,j+1)
        mats=['scld','sgold'] if i in (1,3) else ['scld']
        me=model_relief(label,points,color,mats,metal=i in (1,3))
        inst(me,c)
    # Solid wood under the relief, including the exposed edges at the keyed joints.
    b=B()
    for j in range(num):
        aa=np.linspace((j-(.5 if i!=1 else .081))*tau/num+.00066,(j+(.5 if i!=1 else 1.))*tau/num-.00066,76)
        def profile(t):
            r0,r1,z0,z1=map(float,edges(i,t))
            if i==1:r0+=.011;r1-=.011;z0+=.012
            return [xyz(t,r,z) for r,z in ((r0+.002,z0+.0001),(r1-.002,z0+.0001),(r1,z0+.009),(r1,z1-.008),(r1-.005,z1),(r0+.005,z1),(r0,z1-.007),(r0,z0+.006))]
        ma=[[None],['cloud','chalk','cloud','chalk'],['cloud','cloudD','cloud','cloud'],['cloudD','cloud','gilt','cloud'],['mal','mal','woodD','mal']][i]
        if i==3 and j==0:ma=['cloud']
        b.surface([profile(t) for t in aa],P[ma[j%len(ma)]],True,sm=False,rev=True,caps=True)
    b.put(str(i)+' · 分段云枋木胎',c)
def side2(c):
    """Continuous round undercut across the inside, soffit and outside. No vertical seams across the scrolls."""
    b=B()
    # Broad, rounded return where inner and outer planes meet, with lower raking corners at each pavilion.
    for i in range(8):
        rgb,h=samples('round2_%d'%i)
        H,W=h.shape;u,v=field(W,H)
        a=(i-.5+u)*pi/4+.0005*(1.-2.*u)+.00038*np.sin(v*5.+i*3.21)
        r0,r1,z0,z1=edges(2,a)
        # Broad upright carved faces leave a rounded, chamfered shoulder above the soffit.
        f=np.minimum(v,1.-v)
        k=np.interp(f,[0.,.06,.125,.197,.248,.284,.310,.34,.38,.419,.5],[.0,.002,.004,.012,.022,.047,.074,.127,.221,.31,.50])
        rr=blend(r0,r1,np.where(v<.5,k,1.-k))
        fz=np.interp(f,[0.,.089,.155,.218,.255,.278,.312,.341,.399,.5],[0.,.275,.503,.711,.849,.908,.96,.985,.998,1.])
        zi=blend(z1+.003,z0,fz)
        # Offset along the real cross-sectional normal rather than along world Z.
        dr=np.gradient(rr,axis=0);dz=np.gradient(zi,axis=0)
        size=np.maximum(.00001,np.hypot(dr,dz))
        mask=np.clip(np.minimum(u,1-u)*490.,0.,1.)
        end=np.clip(np.minimum(v,1.-v)*24.,0.,1.)
        strength=(.72+.28*mask)*(.25+.75*end)
        amp=.85+.15*np.sin(a*16.+.2)+.076*np.sin(a*40.+4.*v)
        amp*=.747+.253*np.clip((v-.38)/.20,0.,1.)
        detail=(.002+.021*h*amp)*strength+.00154*np.cos(49*a+3*v)+.00066*np.cos(141*a+23*v)
        detail+=.00039*np.cos(449*a-57*v)*np.sin(97*v+77.*a)
        rr=rr+dz/size*detail
        zi=zi-dr/size*detail+.0007*np.cos(37.*a-6*v)
        # inset the timber at each mitre and turn the top edge under the platform
        rr[0]=r0[0]+.006;rr[-1]=r1[-1]-.006
        points=radial(a,rr,zi)
        pts=np.pad(points,((0,0),(1,1),(0,0)),mode='edge')
        color=np.pad(distressed_cloud(rgb,h,2)*(.963+(i%4)*.031),((0,0),(1,1),(0,0)),mode='edge')
        for e in [0,-1]:
            pts[:,e,2]=.66*pts[:,e,2]+.34*z1[0,e]
            pts[:,e,:2]*=1.+.025*np.cos(pi*v)
            color[:,e]*=.53
        name='02 · 连雕云枋 %02d · 内、底、外'%(i+1)
        # Close the eight relief timbers behind their upper shoulder and the end grain.
        # The radial end strips share the original coloured vertices. Close with quads.
        ny,nx=pts.shape[:2]
        fs=grid_faces(nx,ny,wrapy=True)
        assert ny%2==0
        closures=[]
        for el in (0,nx-1):
            end_ids=el+np.arange(ny)*nx
            # the left hand surface boundary in UV would run towards smaller V
            if el:end_ids=end_ids[::-1]
            for j in range(1,ny-1,2):
                if j+2>=ny:break
                closures.append([end_ids[0],end_ids[j],end_ids[j+1],end_ids[j+2]])
        fs=np.vstack((fs,np.int32(closures)))
        me=mesh_np(name,pts,fs,[P['scld']],smooth=True,colors=color)
        inst(me,c)
        def profile(t):
            r0,r1,z0,z1=map(float,edges(2,t))
            return [xyz(t,r,z) for r,z in [(r0+.008,z1),(r0+.014,z1-.013),(r0+.036,z0+(z1-z0)*.59),
                (r0+.083,z0+(z1-z0)*.32),((r0+r1)/2,z0+.009),(r1-.086,z0+(z1-z0)*.32),
                (r1-.041,z0+(z1-z0)*.59),(r1-.014,z1-.013),(r1-.008,z1)]]
        b.surface([profile(t)for t in np.linspace((i-.5)*pi/4+.00037,(i+.5)*pi/4-.00037,96)],P['cloudD'],True,sm=False,rev=True,caps=True)
    b.put('二层 · 卷云枋木心',c)
def side1(c):
    """Ground and surviving paint carried down the shoulders, then folded under both arrises."""
    from ground import undercoat
    for side in (-1,1):
        for i in range(8):
            col,h,wear=undercoat(i,side,LOD)
            u,v=field(h.shape[1],h.shape[0]);a=(i-.5+u)*pi/4+.00069*(1-2*u)
            z=.098-.058*v+.00066*np.sin(38.*a+2.8*v)-.00028*wear
            # Hold the crumbled paint outside of the solid core and return each end.
            r=(1.731 if side>0 else 1.571)+side*np.clip(h+.0031+.00071*np.sin(67*a)+.00073*np.sin(112*a+v*.5),.00053,.009)
            r=r-side*(.0034 if side>0 else .007)*(1.-v)**11-side*.0012*v**14
            if side>0:
                # Roll the hidden coating around the outside of the eight mortises.
                r=1.730+.0038*np.tanh(np.minimum(0.,(r-1.730)/.0038))+np.maximum(0.,r-1.730)
            points=radial(a,r,z)
            points=np.pad(points,((1,1),(1,1),(0,0)),mode='edge')
            c2=np.pad(np.clip(col,0,1),((1,1),(1,1),(0,0)),mode='edge')
            for kk in [0,-1]:
                points[kk,:,:2]*=1.-(.00081 if side>0 else .008)*side
                points[1:-1,kk,:2]*=1.-(.00083 if side>0 else .007)*side
                c2[kk]*=.57;c2[:,kk]*=.67
            points[0,:,2]-=.002
            points[-1,:,2]+=.002
            corner_return(points)
            me=model_relief('底圈 · 地仗残彩%s%02d'%('外' if side>0 else '内',i+1),points,c2,['scld'],swap=side==1)
            inst(me,c)
def side3(c):
    """Scalloped inner lip, including remnants of the former gilt sectors along the risers."""
    for i in range(8):
        u0=[3,1,3,2,0,1,0,2][i]
        # The vertical return retains a much narrower, deeper series of carved heads.
        # Alternate surviving gold and stripped segments according to the axial reference.
        rgb,h=samples('rise3_'+str(u0))
        if i in [2,3,6]:rgb=rgb[:,::-1];h=h[:,::-1]
        u,v=field(h.shape[1],h.shape[0]);a=(i-.5+u)*pi/4+.00077*(1-2*u)
        r0,_,z0,z1=edges(3,a)
        color=distressed_cloud(rgb,h,3)
        if i==2:color*=np.float32([1.129,1.026,.843])
        if i==0:color*=np.float32([.954,.859,.722])
        edge=.58+.42*np.clip(45.*np.minimum(u,1.-u),0,1)
        dr=.003+.0168*h*edge
        z=blend(1.656,1.466,v)
        r=r0-dr*(.31+.69*np.clip(np.sin(v*pi),0,1)**1.33)
        r[0,:]=r0-.002;r[-1,:]=r0-.002
        p=radial(a,r,z)
        inst(model_relief('第三层 · 卷云立缘 %02d'%(i+1),p,.953*color,['scld','sgold'],metal=True),c)
def curb3(b):
    # Low foliate cresting photographed between gallery columns and lower scalloped lip.
    shape=[(-.511,-.01),(-.511,.09),(-.354,.162),(-.352,.244),(-.259,.273),(-.159,.249),
           (-.096,.306),(0.,.389),(.096,.306),(.159,.249),(.259,.273),(.352,.244),(.354,.162),(.511,.09),(.511,-.01)]
    n=176;w=.0461
    for j in range(n):
        t=j*tau/n
        r=1.367-.088*lobe(t)
        dr=(-.088*lobe(t+.001)+.088*lobe(t-.001))/.002
        rr=math.hypot(r,dr)
        k=b.mark()
        b.prism([(x*rr*tau/n,z*w)for x,z in shape],-.0035,.0035,P['tan' if j%7!=2 else 'woodD'])
        b.move(k,polar(t,r,1.707)@frame(a=-atan2(dr,r)))
    b.tube([xyz(a,1.367-.088*lobe(a),1.705)for a in np.arange(1024)*tau/1024],.0069,P['tan'],9,axis=Z,closed=True)
    b.tube([xyz(a,1.364-.088*lobe(a),1.692)for a in np.arange(1024)*tau/1024],.0064,P['dark'],9,axis=Z,closed=True)

def edge_deck(c,i,r_in,r_out,h,thick,pattern=0):
    # lower two curving galleries carry a pendant apron and the stepped cresting on both sides.
    b=B()
    n=640;aa=np.linspace(0,tau,n,endpoint=False)
    def bounds(a):
        if i==2:return (r_in+.026*wave2(a),r_out-.015*wave2(a),level2(a))
        if i==3:return (1.373-.090*lobe(a),r_out,h)
        return r_in,r_out,h
    def cut(t):
        ri,ro,z=bounds(t)
        # Return both edges behind the pendant aprons and leave the hooked windows open.
        return [xyz(t,r,k) for r,k in [(ri+.015,z-thick),(ro-.015,z-thick),(ro-.015,z-.006),(ro-.001,z-.003),(ro-.001,z),(ri+.001,z),(ri+.001,z-.003),(ri+.015,z-.006)]]
    b.surface([cut(a)for a in aa],lambda j,k:P['sable' if k in (0,1,2,6,7) else ('och' if i!=3 else 'dark')],True,True,False,True)
    for side in (-1,1):
        for dz,dd,mat in [(-.002,.0017,'raw'),(-thick+.001,.0019,'umber')]:
            b.tube([xyz(a,bounds(a)[int(side>0)]-(side*.015 if mat=='umber' else .0),bounds(a)[2]+dz)for a in aa],dd,P[mat],7,axis=Z,closed=True)
    b.put('%d · 望板地栿'%i,c)
    if pattern:
        for s in (-1,1):
            if i==3 and s<0:continue
            n=pattern if s>0 else (pattern-24 if i!=3 else pattern-16)
            rr0=0
            for j in range(100):
                inlet,outlet,_=bounds(j*tau/100);rr0+=(outlet if s>0 else inlet)*.01
            width=tau*rr0/n
            parts=[fret_unit(width,P['och' if i!=3 else 'red'],P['raw' if i!=3 else 'dark']),fret_unit(width,P['raw' if i!=3 else 'dark'],P['och' if i!=3 else 'red'])]
            for j in range(n):
                a=tau*j/n;ri,ro,z=bounds(a)
                r=ro if s>0 else ri
                matrix=polar(a,r+s*.0029,z-.004)
                if s<0:matrix=matrix@M.Rotation(pi,4,'Z')
                if i in [2,3]:
                    a1=a-pi/n;a2=a+pi/n
                    l0=bounds(a1);l1=bounds(a2);dr=l1[int(s>0)]-l0[int(s>0)]
                    dh=l1[-1]-l0[-1]
                    # a tilted deck under the vertical cresting
                    skew=M.Identity(4);skew[1][0]=-dr/width;skew[2][0]=s*dh/width
                    skew[0][0]=r/rr0+.012
                    matrix=matrix@skew
                inst(parts[int(j%13==0 or (j//18)%4==2)],c,matrix,name='牙条%02d · %s %03d'%(i,'外' if s>0 else '内',j+1))
def ring1(c):
    wood=col('01A ｜ 云枋、悬挑与栏板',c)
    douc=col('01B ｜ 如意斗栱 · 内外各八十攒',c)
    undersides(wood,1)
    side1(wood)
    b=B()
    b.band(1.575,1.728,.055,.094,P['dark'],b=.0025)
    for rr in (1.5684,1.7336):
        b.band(rr-.00195,rr+.00192,.0394,.0435,P['ash1'],b=.00049)
        b.band(rr-.00214,rr+.00219,.0431,.0461,P['oldfoot'],b=.0005)
    b.band(1.612,1.708,.06,.092,P['umber'],b=.0025)
    b.band(1.625,1.707,.084,H1-.014,P['sable'],b=.002)
    b.band(1.518,1.805,H1-.024,H1-.010,P['och'],b=.002)
    b.band(1.563,1.764,H1-.037,H1-.022,P['clay'],b=.002)
    b.band(1.495,1.818,H1-.0206,H1-.0121,P['och'],b=.0014)
    b.put('第一层 · 承斗通枋',wood)
    edge_deck(wood,1,1.467,1.846,H1,.018,160)
    br=[ruyi_bracket([P[j] for j in x.split()],k) for k,x in enumerate(['och och och dark','och clay och dark','raw och clay dark','red dark och umber','ash1 cloudD cloud dark','och dark red umber','dark red ash1 dark','och och clay dark','oldfoot oldfoot ash2 charred','ash2 oldfoot cloudD dark'])]
    for s in (-1,1):
        for k in range(80):
            a=tau*(k+.137)/80; t=polar(a,1.685 if s==1 else 1.635,.055,(1.003,.974 if s>0 else 1.003,.829))
            if s<0:t=t@M.Rotation(pi,4,'Z')
            code=(k//9+k//22+int(s==1))%3
            if k%20 in (1,8,17):code=5
            if k in (10,11,12,39,40,42,69,70,71,72):code=3 if k%3 else 5
            if s<0 and k in (7,10,13,29,43,48,50,77):code=6
            if s<0 and k in (13,44):code=4
            # In the registered axial views a long run of exposed grey feet survives on the inside.
            if s<0 and k in (1,2,3,4,5,6,7,8,9,10,12,13,16,20,23,24,25,26,27,28,29,30,31,32,33,34,35,36,37,39,40,41,42,43,44,45,46,47,63):
                code=8 if k%4 else 9
            if s<0 and k in (9,11):code=3 if k==11 else 7
            if s>0 and k in (23,24,25,26,27,28,29,33,35,36,37,38,39,51,52,53,54,76,77,78):
                code=9 if k%3==0 else 8
            if 54<k<66 and s>0:code=7 if k%3 else 1
            if s>0 and 50<=k<=68 and k!=50:code=7 if k%3 else 1
            ob=inst(br[code],douc,t,name=('内' if s<0 else '外')+'攒 · 如意 %02d'%(k+1))
            ob['斗栱']='第一层五踩如意';ob['面']='内' if s<0 else '外'
def ring2(c):
    wood=col('02A ｜ 高低云枋与爬廊栏板',c)
    side2(wood)
    edge_deck(wood,2,1.461,1.809,H2,.024,160)
    from hangers import hangers
    hangers(c)
def ring3(c):
    wood=col('03A ｜ 井枋、金云与抱厦挑台',c)
    undersides(wood,3)
    side3(wood)
    import cornice
    cornice.cove(wood)
    b=B()
    curb3(b)
    from hangers import beams
    beams(wood)
    b.band(1.364,1.65,1.651,1.701,P['dark'],b=.003)
    b.put('算桯枋 · 分段凹线脚与补配素木',wood)
    edge_deck(wood,3,1.286,1.65,H3,.020,128)
    b=B()
    for k in range(8):
        a=k*pi/4
        b.box(xyz(a,1.356,1.672),(.308,.11,.065),P['dark'],.003,a)
        # The partly exposed edge presents dark, curved mouldings behind the lower lip.
        for dz,r,w,m in [(.004,.001,.0029,'dark'),(.009,.001,.0022,'red'),(.188,.002,.004,'dark'),(.193,.003,.005,'woodD')]:
            b.tube([xyz(t,edges(3,t)[0]-r,1.462+dz)for t in np.linspace(a-pi/8,a+pi/8,120)],w,P[m],7,Z)
    b.put('前置抱厦下挑木',wood)
def step_relief(name,pts,color,mask,top):
    n,w=color.shape[:2]
    fs=grid_faces(w,n)
    fs=fs[mask[fs].all(axis=1)]
    idx,f=np.unique(fs.ravel(),return_inverse=True)
    f=f.reshape(-1,4)
    pts=pts[idx];rgb=color.reshape(-1,3)[idx]
    # turn the perimeter up into the beam, including the two shoulders of the advance
    es=np.stack((f.ravel(),np.roll(f,-1,axis=1).ravel()),axis=-1)
    ed=np.min(es,axis=1).astype('i8')*len(pts)+np.max(es,axis=1)
    _,k,j=np.unique(ed,return_index=True,return_counts=True)
    bound=es[k[j==1]]
    rim,loc=np.unique(bound.ravel(),return_inverse=True)
    ret=loc.reshape(-1,2)+len(pts)
    ring=pts[rim].copy();ring[:,2]=top
    fs=np.vstack([f,np.hstack([bound[:,::-1],ret])])
    return mesh_np(name,np.vstack((pts,ring)),fs,[P['scld']],smooth=True,colors=np.vstack((rgb,.723*rgb[rim])))
def ring4(c):
    wood=col('04A ｜ 丹绿卷云与上阳马下枋',c)
    b=B()
    # Crenellations and pierced row seen side-on above the red and green scrolls.
    frw=tau*1.211/144
    fr4=[fret_unit(frw,P[m],P[edge]) for m,edge in [('och','tan'),('tan','raw'),('och','raw')]]
    turn_color,turn_h=samples('back4')
    # Axial and inverse-projected views agree on an alternating long / short tab
    # and two shoulder steps over each third-storey porch. Dimensions in plan inferred.
    for i in range(8):
        pigment,h=samples('heads4_'+str(i))
        n,w=h.shape;u,v=field(w,n)
        t=2.*u-1.;k=np.abs(t)
        mask=((k>=.24218749)|(v<=.3928572))&((k>=.39843746)|(v<=.6785715))&((k<=.67968755)|(v<=.8303572))
        a=i*pi/4+t*(pi/8-.00052)
        r=1.222+.238*v
        # Shape undercut and worn spalls without carrying the painted contours across the cuts.
        height=2.26-.00164-.0146*h+.00064*np.sin(33*a+v*17.)+.00032*np.sin(99.*a+33*v)
        x=radial(a,r,height).reshape(-1,3)
        pigment=distressed_cloud(pigment,h,4)
        m=step_relief('第四层 · 进退彩云枋 %02d'%(i+1),x,pigment,mask.ravel(),2.263)
        inst(m,wood)
        # The shoulders are carved through rather than punched as sharp black silhouettes.
        # An oblique, recessed continuation meets the eave under the upper bearing.
        # This second row is only revealed in the central re-entrant; keep the high lip proud.
        k0=int(turn_h.shape[1]*.181);k1=int(turn_h.shape[1]*.819)
        hc=turn_h[:,k0:k1];cp=turn_color[:,k0:k1]
        if i%2:hc=hc[:,::-1];cp=cp[:,::-1]
        uu,vv=field(hc.shape[1],hc.shape[0])
        ta=i*pi/4+(uu-.5)*.329
        rp=1.295+.172*vv
        bot=2.275-.0129*hc+.0065*np.sin(np.pi*vv)+.0013*np.cos(ta*29.)
        fp=radial(ta,rp,bot)
        cp=cp*(.922+.031*(i%5))
        inst(model_relief('四层 · 云枋下口退晕 %d'%(i+1),fp,cp),wood)
        # A single continuous stave, sawn to the same notched profile.
        half=[(0.,1.3155),(.2421875,1.3155),(.2421875,1.3835),(.3984375,1.3835),
              (.3984375,1.46),(.6796875,1.46),(.6796875,1.419625),(1.,1.419625)]
        chain=[(-u,r)for u,r in half[:0:-1]]+half
        pts=[]
        for j,(frac,rad) in enumerate(chain):
            if j:
                last,prev=chain[j-1]
                s=max(1,round(59*abs(frac-last)))
                pts.extend([xyz(i*pi/4+(last+(frac-last)*v)*(pi/8-.00063),prev)[:2]for v in seq(s)[:-1]])
        pts.append(xyz(i*pi/4+pi/8-.00063,1.419625)[:2])
        pts.extend([xyz(t,1.222)[:2] for t in np.linspace(i*pi/4+pi/8-.00063,i*pi/4-pi/8+.00063,115)])
        b.prism(pts,2.2599,2.369,P['mal' if i%3==0 else 'sable'],'xy')
        for j in range(18):
            t=i*pi/4+(j-8.5)*pi/(4*18)
            mat=polar(t,1.2117,2.282,(1.,1.,.86))@M.Rotation(pi,4,'Z')
            inst(fr4[(i+j//6)%3],wood,mat,name='四层 · 穿花栏牙 %03d'%(18*i+j+1))
    for r,z,br,mm in [(1.218,2.275,.005616,'red'),(1.221,2.264,.003,'tan'),(1.225,2.281,.004,'dark'),(1.516,2.291,.007,'dark')]:
        b.band(r-br,r+br,z-br,z+br,P[mm],b=br*.42)
    b.band(1.294,1.513,2.279,2.355,P['mal'],b=.003)
    b.band(1.223,1.57,2.353,2.369,P['sable'],b=.003)
    b.band(1.512,1.598,2.276,2.405,P['woodD'],b=.006)
    b.put('第四层 · 彩云枋木胎、边线与承托',wood)
def ring5(c):
    # The enclosed square is a self-contained gallery carried at the four corners by carved braces
    wood=col('05A ｜ 四角拱木、云纹方枋与边饰',c)
    braces,heights=samples('braces')
    bw=len(braces[0])//4
    fr5=fret_unit(.055,P['och'],P['raw'])
    c5,h5=samples('rise5')
    b=B()
    def contour(side,offset=0):
        rad=.595+side*(.095+offset)
        reach=rad+side*.036
        jamb=.212+offset
        return [(-rad,-rad),(-jamb,-rad),(-jamb,-reach),(jamb,-reach),(jamb,-rad),(rad,-rad)]
    def trim(side,zz,offset,width,height,mat,bev):
        cc=contour(side,offset)
        for p,q in zip(cc,cc[1:]):
            t=V((q[0]-p[0],q[1]-p[1],0)).normalized()*(width*.355)
            b.beam(V((*p,zz))-t,V((*q,zz))+t,width,height,P[mat],bev)
    for i in range(4):
        a=i*pi/2
        color,h=samples('step5_'+str(i))
        n,w=h.shape;u,v=field(w,n)
        r=.468+.254*v
        q=2.*u-1.
        x=np.sign(q)*np.where(np.abs(q)<.375,.21*np.abs(q)/.375,.21+(np.abs(q)-.375)/.625*(r-.21))
        z=2.328-.0146*h+.00059*np.sin(61*x+4*v)+.00036*np.sin(43*v+21*x)
        pts=np.stack(np.broadcast_arrays(x,-r,z),axis=-1).reshape(-1,3)
        mask=((np.abs(q)<=.375)|((v>=.125)&(v<=.875))).ravel()
        m=step_relief('方井云枋 · 进退口 %d'%(i+1),pts,color,mask,2.333)
        inst(m,wood,frame(a=a))
        # The upright face of the square brow is a separate rolled carving; the
        # pendant fret hangs clear of the topmost fillet. Return each edge into the core.
        for side_ix,(xa,xb,y0) in enumerate([(-.487,-.212,-.5),(-.212,.212,-.464),(.212,.487,-.5)]):
            l0=round((xa+.487)/.974*(h5.shape[1]-1));l1=round((xb+.487)/.974*(h5.shape[1]-1))
            height=h5[:,l0:l1+1];pigment=c5[:,l0:l1+1]
            if i%2:height=height[:,::-1];pigment=pigment[:,::-1]
            uu,vv=field(height.shape[1],height.shape[0])
            z5=2.397-.07*vv+.00042*np.sin(17.*uu+2.*vv+.913*i)
            vol=.0106+.0127*height
            ease=np.minimum(1.,np.minimum(uu,1.-uu)*123.)*np.minimum(1.,np.minimum(vv,1.-vv)*19.)
            y5=y0-.001+(vol+.001)*ease
            p5=np.stack(np.broadcast_arrays(xa+(xb-xa)*uu,y5,z5),axis=-1)
            ob=inst(model_relief('方井 · 正面如意云 %d-%d'%(i+1,side_ix+1),p5,pigment*(.964+.033*(i%3))),wood,frame(a=a))
            ob['位置说明']='据方井门楼近照刻线，侧向遮挡段按同形制推配。'
        k=b.mark()
        shape=contour(1)+contour(-1)[::-1]
        for z0,z1,material in [(2.329,2.401,'cloudD'),(2.401,2.419,'woodD')]:
            base=b.mark()
            b.surface([[(*p,z)for p in shape]for z in (z0,z1)],P[material],True,sm=False)
            for sub in [(0,1,10,11),(1,4,7,10),(4,5,6,7),(1,2,3,4),(7,8,9,10)]:
                b.face(tuple(base+v for v in sub[::-1]),P[material])
                b.face(tuple(base+12+v for v in sub),P[material])
        for side in [-1,1]:
            if side>0:trim(side,2.358,.000,.011,.061,'woodD',.0019)
            trim(side,2.331,.003,.011,.010,'red',.0012)
            trim(side,2.328,.006,.0032,.0034,'raw',.00052)
            trim(side,2.412,.003,.022,.015,'dark',.0014)
            trim(side,2.379,.005,.008,.006,'dark',.0012)
            cc=contour(side,.008)
            for p,q in zip(cc,cc[1:]):
                dp,dq=V((*p,2.346)),V((*q,2.346))
                if side<0:
                    # Two return pieces, five to each side and eight across the central advance.
                    angle=atan2(q[1]-p[1],q[0]-p[0])
                    span=(dq-dp).length
                    count=max(1,round(span/.055))
                    for k2 in range(count):
                        pt=dp.lerp(dq,(k2+.5)/count);pt.z=2.4168
                        pt+=V((-sin(angle),cos(angle),0))*.0046
                        xm=frame(a=a)@frame(pt,angle+pi,(span/(count*.055),1.,1.02))
                        inst(fr5,wood,xm,name='方井 · 垛口镂牙 %d'%(i+1))
                if side<0:continue
                num=max(1,round((dq-dp).length/.0203))
                for j in range(num):
                    b.box(dp.lerp(dq,(j+.5)/num),(.011,.0075,.018),P['tan'] if (i+j)%5 else P['dark'],.0013,atan2(q[1]-p[1],q[0]-p[0]))
        b.move(k,frame(a=a))
        k=b.mark()
        # radial corner strut, slight arch. New repair visible in one quadrant.
        ang=a+pi/4
        pp=[(.821,2.318),(.95,2.315),(1.05,2.305),(1.16,2.28),(1.26,2.246),(1.311,2.27),(1.289,2.36),(1.139,2.38),(.85,2.391)]
        b.prism([(-r,z) for r,z in pp],-.092,.092,P['tan' if i==0 else 'cloudD'],'yz')
        for s in [-1,1]:
            b.beam((s*.092,-.821,2.319),(s*.092,-1.24,2.262),.008,.006,P['dark'])
        b.move(k,frame(a=ang))
        u1,v1=field(bw,len(braces))
        z=2.315-.068*v1**1.87
        he=heights[:,i*bw:(i+1)*bw];co=braces[:,i*bw:(i+1)*bw]
        pts=np.stack(np.broadcast_arrays((u1-.5)*.182,-.899-v1*.345,z-.016*he),axis=-1)
        inst(model_relief('角拱木纹 · %d'%(i+1),pts,co),wood,frame(a=ang))
    b.put('方井楞木 · 四隅斜托',wood)
