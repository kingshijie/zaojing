"""Four inhabited levels. Local front is -Y. The foundations and accessible component meshes stay separate."""
from roofs import *
from functools import lru_cache
# individual elevations at the four building bases
R1=1.668; H1=.170; R2=1.667; H2=.877; R3=1.445; H3=1.707; R5=.60; H5=2.419
def wave2(a):
    # climb takes place along the five-bay galleries, leaving level platforms
    d=abs((a+pi/8)%(pi/4)-pi/8)
    return min(1,max(0,(d-.097)/(.392699-.175)))
def level2(a):return H2-.081*wave2(a)
def colors(code):
    # Beam, pillar, fascia, dougong, minor colour, field, roof, hip, tips
    v=[
    'och ochV raw och red raw tile clay raw',
    'red redV green green red dark cooltile clay dark',
    'och ochV och red och och clay och raw',
    'dark redV green deepgreen dark dark cooltile green tan',
    'red redV red dark red tan clay clay och',
    'och ochV raw och dark och tile och raw',
    'red redV green green clay woodD cooltile dark red',
    'umber dark green red dark woodD tile dark gilt',
    'dark redV dark red dark woodD tile clay gilt',
    'charred blackpost deepgreen deepgreen dark charred cooltile green dark',
    'och ochV green deepgreen red och cooltile dark och',
    'och redV red green och woodD tile green clay',
    'och ochV och dark och raw tile clay raw',
    'och redV green deepgreen dark raw tile och clay',
    'och redV raw dark red raw tile clay tan',
    'deepqu fadedmall deepqu deepqu deepgreen fadedmall cooltile clay brass',
    'deepqu fadedmall deepqu deepqu deepgreen redbase cooltile clay brass',
    'och ochV raw och och raw och och raw',
    'deepqu fadedmall deepqu deepgreen charred charred cooltile dark fadedmall',
    'red redV deepqu deepqu green redbase cooltile clay dark',
    ][code]
    return [P[x] for x in v.split()]
def timberpost(b,x,y,h,r,post,base,cap):
    b.lathe((x,y,0),[(0,r*1.13),(.006,r*1.14),(.007,r),(.016,r*.998),(h*.82,r*.94),(h-.01,r*.94),(h-.006,r*1.07),(h,r*1.07)],post,12)
    b.lathe((x,y,.001),[(0,r*1.21),(.003,r*1.21),(.004,r*1.13)],base,12)
    b.lathe((x,y,h-.009),[(0,r*1.005),(.0018,r*1.04),(.003,r)],cap,12)
def side_posts(b,f,depth,colx,h,beam,post,fas,fret,angle,sty,r=.009):
    k=b.mark();y=-depth/2
    for x in colx:timberpost(b,x,y,h,r,post,beam,fret)
    b.box((0,y,h-.003),(f+.021,.017,.013),beam,.0011)
    b.box((0,y,h+.005),(f+.024,.020,.005),fas,.0006)
    for j,(u,v) in enumerate(zip(colx,colx[1:])):
        ss=b.mark()
        # pierced fret under every lintel and its projecting decorated pin
        lintel(b,v-u-r*.55,(.029 if v-u<.067 else .034)*min(1.139,h/.147),h-.006,y,.007,post if post==P['fadedmall'] else beam,fret,2 if v-u<.067 else 0)
        b.move(ss,frame(((u+v)/2,0,0)))
    for x in colx:
        pendant(b,(x,y-r*.91,h-.0402),.00445,fret)
        # Paired high-relief stops beside the central opening, below the lintel.
        if h>.159:
            for s in (-1,1):
                u=x+s*r*.789
                if abs(u)>f*.5+.002:continue
                b.lathe((u,y-r*.591,h-.048),[(0,.00123),(.003,.0036),(.006,.0041),(.009,.00265),(.012,.00376),(.015,.0037)],post,10)
                b.ball((u,y-r*.938,h-.042),(.0022,.0023,.0033),fret,8,5)
    b.move(k,frame(a=angle))
def square_floor(b,br,w,d,H,mat,style=0,three=True,front=True):
    beam,post,fas,gongcol,cap,wall,tile,hip,tip=mat
    cols=[-w*.5,-w*.223,w*.223,w*.5] if three else [-w*.5,w*.5]
    for side in (0,pi):
        side_posts(b,w,d,cols,H,beam,post,fas,cap,side,style,r=.0093 if three else .008)
    for s in (-1,1):
        b.box((s*w/2,0,H-.003),(.015,d+.018,.013),beam,.001)
        b.box((s*w/2,0,H+.005),(.018,d+.015,.006),fas,.001)
        k=b.mark()
        if d>.158:
            timberpost(b,0,-w/2,H,.008,post,beam,cap)
            for j in (-1,1):
                t=b.mark();apron(b,d*.5-.006,.035,H-.006,-w/2,.009,beam,cap,style);b.move(t,frame((d*.25*j,0,0)))
        else:apron(b,d-.007,.040,H-.006,-w/2,.009,beam,cap,style)
        b.move(k,frame(a=pi*.5*s))
    # The light replacement panel of the open bay appears just behind the posts.
    # Leave the central void for the original vertical metal hanger.
    if wall in [P['och'],P['raw']] and H>.158 and front:
        for sg in (-1,1):
            b.box((0,.043*sg,H*.37),(w*.694,.005,H*.731),P['ochV'],.00138)
            for zx in (-1,1):
                b.box((zx*w*.196,.0455*sg,H*.309),(.0021,.00192,H*.619),P['och'],.00044)
                b.box((zx*w*.216,.045*sg,H*.307),(.0057,.0064,H*.599),P['red'],.00066)
    # fine central board behind the columns
    b.box((0,0,H*.462),(w*.962,.026,H*(.93 if front else .65)),wall if style==1 or wall in (P['fadedmall'],P['redbase'],P['raw'],P['och']) else (P['umber'] if wall in [P['woodD'],P['dark']] else P['woodD']),.0013)
    for side in (-1,1):
        # Shadowed backing behind the pillar rows, with narrow vertical joins in the panels
        for x in (-.353,-.231,.231,.353):
            b.box((x*w,.013*side,H*.495),(.004,.0019,H*.955),P['woodD' if style else 'umber'],.00032)
    for s in (-1,1):
        b.box((s*w*.449,0,H*.48),(.012,.024,H*.97),post,.00065)
        b.box((0,s*.014,.012),(w*.9,.007,.021),beam,.0007)
    for side in range(4):
        angle=pi*.5*side;u,v=(w,d) if side%2==0 else (d,w)
        locs=[-.5,-.25,0,.25,.5] if three and side%2==0 else [-.5,0,.5]
        for i,x in enumerate(locs):
            s=1 if x==0 or abs(x)==.5 else .88
            p=xyz(angle,v*.5,H+.008)+V((cos(angle),sin(angle),0))*(x*u)
            smallset(br,p,gongcol,cap,s,angle,1 if side%2==0 or x==0 else 0)
        for u0,u1 in zip(locs,locs[1:]):
            t=xyz(angle,v*.5+.002,H+.00824)+V((cos(angle),sin(angle),0))*(.5*(u0+u1)*u)
            throat(br,t,(u1-u0)*u*.81,.025,P['redbase'] if beam in (P['deepqu'],P['green'],P['deepgreen']) else post,beam,angle)
        for t in (-1,1):
            b.box((sin(angle)*(v*.5+.019),-cos(angle)*(v*.5+.019),H+.036+t*.002),(u+.06,.013,.004),fas if t>0 else beam,.0007,a=angle)
    b.box((0,0,H+.037),(w+.032,d+.032,.013),beam,.0011)
    for i in (-1,1):
        for j in (-1,1):
            smallset(br,(i*w*.5,j*d*.5,H+.008),gongcol,cap,1.08,atan2(i,-j),0)
def loft(b,br,w,d,h0,h1,mat,openwork=False):
    beam,post,fas,gongcol,cap,wall,tile,hip,tip=mat
    b.box((0,0,(h0+h1)/2),(w,d,h1-h0),wall,.0014)
    for side in range(4):
        a=side*pi/2
        u,v=(w,d) if side%2==0 else (d,w)
        t=b.mark()
        for hh,dz,mm in [(h0,.007,beam),(h0+.008,.004,cap),(h1-.006,.008,fas),(h1+.001,.005,beam)]:
            b.box((0,-v/2-.003,hh),(u+.016,.013,dz),mm,.00058)
        if openwork:
            b.box((0,-v*.5-.002,(h0+h1)/2),(u-.007,.005,h1-h0-.013),P['umber'])
            for k in range(13):
                x=(k/12-.5)*(u-.012)
                b.box((x,-v*.5-.006,(h0+h1)/2),(.0027,.004,h1-h0-.011),post,.00035)
            b.box((0,-v*.5-.006,h0+.02),(u,.004,.003),post)
        n=4 if side%2==0 else 2
        for k in range(n+1):
            x=(k/n-.5)*u
            b.box((x,-v/2-.002,(h0+h1)/2),(.008,.011,h1-h0),post,.0006)
            smallset(br,xyz(a,v/2+.004,h1+.004)+V((cos(a),sin(a),0))*x,gongcol,cap,.82,a,1 if side%2==0 else 0)
        b.move(t,frame(a=a))
    b.box((0,0,h1+.029),(w+.045,d+.042,.009),fas,.0007)
def circular_floor(b,br,roof,mat):
    beam,post,fas,gongcol,cap,wall,tile,hip,tip=mat; H=.162
    roofmat=tile,fas if fas in [P['green'],P['deepgreen']] else beam,hip,tip,tip
    b.lathe((0,0,0),[(0,.046),(.163,.044)],P['fadedmall'] if wall in (P['fadedmall'],P['redbase'],P['dark']) else wall,48)
    for i in range(8):
        a=(i+.5)*tau/8;x,y,z=xyz(a,.089)
        timberpost(b,x,y,H,.008,post,beam,cap)
        k=b.mark()
        lintel(b,.0648,.032,H-.006,-.0812,.0085,post,cap,1)
        b.move(k,frame(a=i*tau/8))
        pendant(b,(x*1.075,y*1.075,H-.038),.00449,P['tan'] if cap==P['deepgreen'] else cap)
    for r,h in [(.084,H),(.056,.302)]:
        b.band(r-.019,r+.009,h-.010,h+.005,beam,48,b=.0011)
        b.band(r-.022,r+.011,h+.004,h+.009,fas,48,b=.00098)
        b.band(r-.006,r+.024,h+.033,h+.041,beam,48,b=.001)
        b.lathe((0,0,h+.032),[(0,r+.006),(.01,r+.007)],beam,48)
        for i in range(12):
            a=tau*(i+.5)/12
            smallset(br,xyz(a,r,h+.008),gongcol,cap,.91,a,1)
            t=a+pi/12;infill=P['redbase']if beam in (P['deepqu'],P['green'],P['deepgreen']) else post
            throat(br,xyz(t,r+.002,h+.0081),r*.411,.026,infill,beam,t)
    for hh,r,w,m in [(.261,.064,.005,fas),(.268,.062,.011,beam),(.276,.061,.003,fas)]:
        b.band(r-.012,r,hh,hh+w,m,56,b=.00075)
    b.lathe((0,0,.238),[(0,.057),(.009,.062),(.021,.054),(.061,.056)],wall,40)
    for i in range(12):
        a=tau*i/12;b.box(xyz(a,.055,.28),(.007,.006,.046),post,.0006,a)
    round_roof(roof,.127,.216,.043,roofmat,.053)
    round_roof(roof,.106,.351,.059,roofmat,.012,top=True)
@lru_cache(None)
def pavilion(kind,code,detail):
    mat=colors(code)
    beam,post,fas,gongcol,cap,wall,tile,hip,tip=mat
    roofmat=tile,fas if fas in [P['green'],P['deepgreen']] else beam,hip,tip,tip
    upmat=roofmat
    if code in (12,13,14):
        upmat=(P['tile'],P['och'],P['clay'],P['och'],P['dark'])
    b=B();br=B();roof=B();top=B()
    if kind=='圆亭':
        circular_floor(b,br,roof,mat)
    elif kind=='十字歇山方亭':
        square_floor(b,br,.143,.133,.156,mat,1,False)
        roof_rect(roof,.246,.238,.208,.091,roofmat,'cross')
        # ornamental ridgelets over the four projecting frontons
        for s in range(4):
            ang=s*tau/4
            k=top.mark()
            top.prism([(-.033,.216),(.033,.216),(0,.251)],-.114,-.086,hip)
            for sign in [-1,1]:
                top.beam((sign*.035,-.117,.213),(0,-.117,.253),.007,.007,tip,.0009)
            top.move(k,frame(a=ang))
    else:
        main=kind in ['十字歇山','四角攒尖阁','抱厦阁','方井门楼']
        w=.188 if main else .183
        d=(.157 if main else .145) if kind in ['方井门楼','抱厦阁'] else (.181 if main else .171)
        hh=.164 if main else .161
        square_floor(b,br,w,d,hh,mat,detail%3,front=kind not in ('方井门楼','抱厦阁'))
        ups=.148 if main else .144
        upy=.114 if not main else .125
        roof_rect(roof,.252 if kind=='方井门楼' else .294 if main else .28,.240 if kind=='方井门楼' else .266 if main else .254,hh+.053,.048,roofmat,'hip',(ups-.010,upy-.009),seed=detail+21)
        loft(b,br,ups,upy,.261,.302,(colors(12) if code==13 else mat),detail==2 or kind=='方井门楼')
        roof_rect(top,.211 if kind=='方井门楼' else .242 if main else .231,.204 if kind=='方井门楼' else .219 if main else .211,.349,.089 if main else .079,upmat,'cross' if kind=='十字歇山' else 'point' if kind=='四角攒尖阁' else 'xie',seed=detail)
        if detail==1 and kind=='歇山阁':
            turned_knob(top,(0,0,.437),.67,hip,tip,2)
        if kind=='抱厦阁':
            # projecting bay over the inward face, with its own eave
            for s in (-1,1):
                timberpost(b,s*.056,-.147,.132,.007,post,beam,cap)
                smallset(br,(s*.056,-.147,.143),gongcol,cap,.76)
                b.beam((s*.056,-.149,.135),(s*.056,-.056,.135),.011,.012,beam,.0009)
            b.box((0,-.147,.135),(.139,.012,.014),fas,.0009)
            apron(b,.106,.034,.13,-.147,.006,beam,cap,1)
            roof_rect(roof,.212,.168,.179,.041,roofmat,'xie',rise=.015,centre=(0,-.131))
        if kind=='方井门楼':
            # In the head-on detail, solid noren-like side cheeks and recessed central panel
            # stop short of the tall, three-bay lintel. The porch remains open in front.
            for side in (-1,1):
                b.box((side*.077,.022,.062),(.032,.020,.124),P['ash1' if code==17 else 'dark'],.00266)
                b.box((side*.058,.006,.059),(.0052,.024,.115),P['ash2'],.00085)
                b.box((0.,side*.024,.098),(.111,.009,.008),P['umber'],.0008)
            b.box((0.,-.016,.045),(.108,.009,.078),P['ash1' if code==17 else 'dark'],.00185)
            for i in [-1,1]:
                for j in [-1,1]:b.box((.044*i,.032*j,.073),(.006,.045,.146),post,.0007)
    # The period buildings have long shafts and comparatively low roofs. Elevations calibrated
    # from the centres of the column heads, upper tiles and eaves in two near and two far views.
    def reshape(part,seed):
        if not part.v:return
        p=np.asarray(part.v,dtype='f')
        if kind not in ('方井门楼','十字歇山方亭','抱厦阁'):
            p[:,2]=np.interp(p[:,2],[0,.147,.173,.215,.261,.303,.349,.427,.49],[0,.169,.197,.238,.294,.317,.355,.426,.46])
        carved(part,seed,points=p)
    for o in [b,br,roof,top]:reshape(o,23+detail+code*17)
    parts=[b.mesh(kind+' · 柱网、楣子与隔板'),br.mesh(kind+' · 斗栱'),roof.mesh(kind+' · 檐瓦与椽头')]
    if top.v:parts.append(top.mesh(kind+' · 上檐脊饰'))
    return parts
@lru_cache(None)
def gallery(length,n,style,code):
    mat=colors(code)
    beam,post,fas,gongcol,cap,wall,tile,hip,tip=mat
    b=B();rf=B()
    H=.100 if style==1 else .119 if style==2 else .124
    D=.094 if style==1 else .102
    for side in [-1,1]:
        k=b.mark()
        if style!=2:
            b.box((0,-D*.5,H+.003),(length+.003,.014,.0105),fas,.00075)
            b.box((0,-D*.5,H-.003),(length+.003,.013,.005),beam,.0005)
        for i in range(n):
            x=(i+.5-n*.5)*length/n
            s=b.mark()
            apron(b,length/n-.003,.032 if style!=1 else .029,H-.003,-D*.5,.006,beam,fas,1 if style==2 else 2)
            b.move(s,frame((x,0,0)))
        if style==3:
            # Small pendant capitals of the inner colonnade and its stepped foot tablets.
            for j in range(n):
                x=(j+.5-n*.5)*length/n
                k0=b.mark()
                lintel(b,length/n-.006,.033,H-.004,-D*.5,.0066,beam,fas,2)
                b.move(k0,frame((x,0,0)))
                for s0 in (-1,1):
                    bx=x+s0*(length/n*.5-.008)
                    b.box((bx,-D*.5,.023),(.013,.013,.046),beam,.00083)
                    b.box((bx,-D*.5,.046),(.016,.015,.004),fas,.00051)
        for i in range(n+1):
            x=(i/n-.5)*length
            timberpost(b,x,-D*.5,H,.0063,post,beam,cap)
            b.box((x,0,H+.010),(.008,D+.027,.009),beam,.00067)
            if style==2 or style==5:
                smallset(b,(x,-D*.5,H-.001),gongcol,cap,.63,0,0)
            else:
                dou(b,x,-D*.5,H+.006,.011,.009,gongcol,notch=False)
                b.box((x,-D*.5,H+.017),(.02,.011,.005),fas)
        b.box((0,-D*.5-.006,H+.022),(length+.008,.012,.009),fas,.0007)
        if side==1:b.move(k,frame(a=pi))
    if style in [1,3]:
        b.box((0,0,H*.49),(length,.010,H*.98),P['dark' if style==3 and beam==P['och'] else 'sable'],.00095)
    b.box((0,0,H+.021),(length,.109,.012),beam,.00075)
    roof_rect(rf,length+.028,D+(.113 if style==3 else .061),H+.038,.031,(tile,beam,hip,tip,tip),'barrel',rise=.003,quality=0,seed=103)
    if style in (1,2):
        for obj in [b,rf]:
            p=np.asarray(obj.v,dtype='f')
            p[:,2]=np.interp(p[:,2],[0,H,H+.038,H+.081],[0,H+.017,H+.05,H+.088])
            carved(obj,101+17*code+style,points=p)
    else:
        carved(b,103+code*2);carved(rf,107+code*3)
    return b.mesh('廊 · 抱柱与花楣'),rf.mesh('廊 · 瓦垄与飞椽')
def gallery_arc(c,theta,r,base,arc,n,style,code,dh=0,scale=1.,prefix=''):
    length=arc*r
    mats=gallery(round(length,4),n,style,code)
    # bend a gallery mesh around the platform, tilt the roof but keep its posts vertical
    key=round(length,4),n,style,code,round(dh,4),round(r,4),scale
    if key not in gallery_arc.cache:
        ps=[]
        for src in mats:
            ob=src.copy()
            ob.name=src.name.split('.')[0]+(' · 爬山' if dh else ' · 平')
            co=np.empty((len(ob.vertices),3),np.float32);ob.vertices.foreach_get('co',co.ravel())
            u,v,z=co.T.copy()
            co[:,0]=(r-v*scale)*np.sin(u/r);co[:,1]=r-(r-v*scale)*np.cos(u/r)
            co[:,2]=z*scale+u*dh/length
            ob.vertices.foreach_set('co',co.ravel());ob.update();ps.append(ob)
        gallery_arc.cache[key]=ps
    multi(gallery_arc.cache[key],c,polar(theta,r,base),prefix=prefix)
gallery_arc.cache={}
def house(c,i,k,a,r,z,kind,code,variant,scale=(1,1,1),inside=False):
    num='L%d-%02d'%(k,i+1)
    ob=obj(num+'  '+kind,None,c,polar(a+0,r,z,scale)@M.Rotation(pi if inside else 0,4,'Z'))
    ob['type']='阁亭';ob['层']=k;ob['编号']=i+1;ob['形制']=kind;ob['相角']=round(math.degrees(a)%360,3)
    parts=pavilion(kind,code,variant)
    if k==1:
        # Keep the lowest suspended cloud sill a few millimetres above the tallest finials.
        z_peak=max(max(v.co.z for v in part.vertices)for part in parts)
        if ob.scale.z*z_peak>.483:ob.scale.z=.483/z_peak
    multi(parts,c,parent=ob,prefix=num+' ')
    ob['开间']='近照所见开间、背板和悬挂铁件。原有小像缺少逐座位置证据，本次不补。'
    return ob
def inhabited(c,layer):
    g=random.Random(131+layer)
    n={1:32,2:16,3:16,5:4}[layer]
    rooms=col('井 %d ｜ 阁亭 %02d 座'%(layer,n),c); walks=col('井 %d ｜ 廊庑'%layer,c)
    ds=tau/n
    for i in range(n):
        theta=i*ds
        if layer==1:
            kind=['十字歇山','歇山阁','圆亭','歇山阁'][i%4]
            if i%8==4:kind='四角攒尖阁'
            code=[10,0,3,0,2,5,4,1,10,9,3,0,1,3,1,0,2,0,6,0,5,6,4,1,11,1,3,5,1,2,4,9][i]
            if kind=='圆亭':code=[3,4,9,6,9,3,3,6][i//4]
            # The remaining frontons near the repaired third ring differ on the two sides.
            if i==0:code=12
            if i==1:code=15
            if i==2:code=16
            if i==3:code=15
            if i==4:code=17
            if i==5:code=15
            if i in (10,14):code=18 if i==10 else 16
            if i==9:code=15
            if i==31:code=11
            if i==30:code=4
            if i==29:code=9
            if i==28:code=14
            if i==27:code=3
            if i==23:code=12
            if i==24:code=13
            if i==25:code=14
            if i==26:code=4
            s=g.uniform(.977,1.024)
            house(rooms,i,1,theta,R1+g.uniform(-.003,.003),H1,kind,code,0 if kind in ('十字歇山','圆亭') else (i//3)%3,(s,.998,g.uniform(1.050,1.079) if kind!='歇山阁' else g.uniform(1.04,1.070)))
            trim={1:-.0049,2:.0049}.get(i%4,.0)
            gallery_arc(walks,theta+ds*.5+trim,R1,H1,.104-2*abs(trim),1,1,[6,3,0,10][(i+i//7)%4],scale=1.081,prefix='%02d '%(i+1))
        elif layer==2:
            high=i%2==0
            code=([10,0,11,1,0,5,11,0][i//2] if high else [6,1,0,4,1,3,1,3][i//2])
            kind='歇山阁' if high else '圆亭'
            if i==0:code=12
            if i==12:code=12
            if i in (11,13):code=4
            if i in (1,15):code=3
            if i in (3,5):code=9
            house(rooms,i,2,theta,R2,level2(theta),kind,code,0,(1.46,1.069,1.213) if high else (1.078,1.047,1.187))
            gallery_arc(walks,theta+ds*.50+(1 if high else -1)*.016,R2,H2-.0405,.257,5,2,[1,0,3,5][i%4],-.081 if high else .081,scale=1.079,prefix='%02d 爬廊 '%(i+1))
        elif layer==3:
            kind='抱厦阁' if i%2==0 else '十字歇山方亭'
            ob=house(rooms,i,3,theta,R3,H3,kind,[7,5,8,0][i%4],0,(1.22,.93,1.137) if i%2==0 else (1.00,.97,1.055),True)
            gallery_arc(walks,theta+ds*.5,R3,H3,.273,3,3,(5 if i in [0,3,4,15] else 8 if i%3 else 1),scale=1.06,prefix='%02d '%(i+1))
        else:
            house(rooms,i,5,theta,R5,H5,'方井门楼',[17,1,7,17][i],2,(1.89,1.35,1.36),True)
            for s in [-1,1]:
                from corners import passage
                mat=polar(theta,R5,H5,(1,1.23,1.45))
                multi(passage(s,[1,1,8,6][i]),walks,mat,prefix='%02d 转角 %s '%(i+1,'左' if s<0 else '右'))
    return rooms,walks
