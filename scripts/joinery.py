"""Small woodwork, bracket sets, parapets and pierced aprons."""
from geom import *
from paint import P
from appliques import lintel,pendant,throat
def carved(part,seed,amount=1.,points=None):
    # Small continuous distortions of the carved members, all measurements in real metres.
    # Use a spatial field so a tenon and the neighbouring dressed surface move together.
    p=np.asarray(part.v,dtype='f') if points is None else points
    rng=np.random.default_rng(seed)
    delta=np.zeros_like(p)
    for s,k in [(.00046,29.),(.000249,71.),(.000127,215.),(.000067,589.)]:
        phase=np.float32(rng.uniform(0.,tau,size=4))
        f=np.float32(rng.normal(0,k,size=(3,4)))
        alpha=np.float32(rng.normal(0.,.562,size=(4,3)))
        t=np.sin(p@f+phase)
        delta+=np.float32(s)*(t@alpha)
    part.v=(p+np.float32(amount)*delta).tolist()
def dou(b,x,y,z,w,h,m,rot=0,notch=True):
    p=(x,y,z)
    c=cos(rot);s=sin(rot)
    rings=[[(x+a*c-d*s,y+a*s+d*c,z+v*h) for a,d in roundrect(w*t,w*t,w*.038)] for v,t in [(0,.64),(.16,.66),(.58,1),(1,1)]]
    b.surface(rings,m,True,sm=False,caps=True)
    if notch:
        for k in [-1,1]:
            b.box((x+k*w*.36*c,y+k*w*.36*s,z+h*1.10),(w*.255,w*.92,h*.27),m,a=rot)
def gong(b,x,y,z,w,d,h,m,rot=0,top=.88):
    # dougong arms with stepped, concave bracket shoulders
    shoulder=[(0,-.03),(.215,-.03),(.28,.025),(.34,.18),(.361,.315),(.435,.35),(.5,top*.78),(.5,1)]
    pp=[(x+w*i,z+h*k) for i,k in shoulder]+[(x-w*i,z+h*k) for i,k in shoulder[:0:-1]]
    s=b.mark();b.prism(pp,y-d*.5,y+d*.5,m)
    if rot:b.move(s,frame((x,y,z),rot)@M.Translation((-x,-y,-z)))
def ruyi_bracket(materials,mode=0):
    # 1 of 80, with a 2-step cantilever at 45 degrees, supporting one face of the first well
    # Outer end extends from local 0 to -0.152. Origin sits on the timber ring.
    b=B();m,m2,m3,md=materials
    dou(b,0,0,0,.038,.021,m2)
    gong(b,0,-.026,.020,.103,.018,.022,m,pi/2)
    gong(b,0,-.005,.023,.092,.019,.023,m)
    # The diagonals remain behind the two crosspieces, clear of their visible undersides.
    for i in [-1,1]:
        b.beam((i*.005,-.025,.046),(i*.031,-.077,.071),.011,.014,m2,.00083)
        dou(b,i*.031,-.073,.065,.017,.013,m)
        b.beam((i*.005,-.082,.083),(i*.012,-.132,.099),.009,.012,m2,.0007)
    # The paired vertical members are cut with a concave profile stepping back towards the foot.
    b.prism([(-.167,.083),(-.162,.077),(-.146,.076),(-.143,.068),(-.135,.063),
             (-.121,.06),(-.114,.052),(-.11,.045),(-.098,.04),(-.092,.031),(-.088,.015),
             (-.077,.01),(-.067,.004),(-.048,.004),(-.033,.045),(-.059,.091),(-.132,.109),
             (-.16,.103)],-.0075,.0075,m2,'yz')
    b.box((0,-.061,.043),(.02,.064,.017),m3,.0012)
    dou(b,0,-.067,.06,.026,.017,md)
    gong(b,0,-.084,.074,.117,.015,.018,m3,pi/2)
    # Widths refer to the measured span/pitch ratios of the exposed arms in wu22.
    # Lower tiles of each cross present an uninterrupted shadow gap in the axial photograph.
    for y,z,w,h in [(-.100,.035,.093,.0168),(-.138,.065,.0955,.0156)]:
        gong(b,0,y,z,w,.0148,h,m)
        dou(b,0,y,z-.005,.022,.0118,m2,notch=False)
        b.box((0,y-.0004,z-.0052),(.0142,.017,.003),m3,.00051)
        for k in (-1,1):
            x=k*(w/2-.0078)
            b.box((x,y,z+h*.605),(.0146,.0176,.0155),m2,.00092)
            b.box((x,y,z+.0026),(.0151,.0167,.0029),m3,.00058)
            dou(b,x,y,z+h,.0175,.0139,m2,notch=False)
            b.box((.435*x,y,z+h+.0052),(.018,.015,.0091),m,.00088)
            # projecting square tenons at the ends of the lower horizontal arm
            b.box((x+.0061*k,y+.0002,z+.01),(.0051,.0165,.0157),m3,.00064)
    for j in [-1,0,1]:
        dou(b,j*.036,-.137,.097,.0184,.0142,m2,notch=False)
    # The two arms have fine ledges on their upper arrises that carry into the upper block.
    for k in (-1,1):
        b.box((k*.026,-.099,.066),(.022,.016,.016),m,.00083)
        b.beam((k*.019,-.098,.069),(k*.016,-.136,.101),.0087,.0112,m2,.00066)
    gong(b,0,-.102,.067,.083,.014,.015,m3)
    for k in (-1,1):
        dou(b,k*.031,-.102,.08,.017,.014,m2,notch=False)
        b.box((k*.036,-.116,.097),(.014,.044,.012),m3,.00063)
    b.box((0,-.106,.111),(.016,.117,.016),m3,.0011)
    b.box((0,-.102,.059),(.015,.032,.015),m2,.00089)
    b.box((0,-.158,.09),(.015,.019,.019),m3,.0011)
    b.box((0,-.167,.089),(.012,.0021,.014),m2,.00045)
    b.box((0,-.074,.013),(.016,.034,.016),m3,.0011)
    b.edit(0,lambda x,y,z:(x*(.984 if y<-.081 else .895),y,z))
    carved(b,31+mode,1.317)
    return b.mesh('五踩如意斗栱 · '+str(mode+1))
def smallset(b,p,m,dm,s=1,angle=0,quality=1):
    # A miniature two-step bracket below a pavilion eave
    k=b.mark()
    if quality==0:
        b.box((0,0,.0035),(.012,.012,.007),dm)
        gong(b,0,-.005,.006,.026,.007,.008,m)
        b.box((0,-.013,.012),(.006,.036,.008),dm)
        gong(b,0,-.019,.015,.032,.007,.009,m)
        b.box((0,-.011,.0245),(.009,.034,.006),m)
    else:
        dou(b,0,0,0,.0135,.0076,dm,notch=False)
        gong(b,0,-.006,.006,.029,.007,.008,m)
        gong(b,0,-.008,.008,.033,.006,.008,dm,pi/2)
        for t in [-1,1]:
            b.box((t*.010,-.005,.015),(.007,.008,.005),dm)
            b.beam((t*.003,-.002,.013),(t*.011,-.018,.016),.005,.006,m)
        dou(b,0,-.018,.012,.009,.006,m,notch=False)
        gong(b,0,-.019,.017,.034,.0075,.008,m)
        for t in [-1,1]:
            b.box((t*.0127,-.019,.026),(.0075,.007,.005),dm)
        b.box((0,-.011,.024),(.007,.041,.008),dm)
        b.box((0,-.03,.021),(.0085,.006,.005),m)
    b.move(k,frame(p,angle,(s,)*3))
def apron(b,w,h,z,y,d,mat,band=None,style=0):
    # Lobed hanging lintel within one bay
    half=[(0,1),(.50,1),(.50,0),(.40,.02),(.39,.14),(.32,.155),(.315,.24),(.365,.29),(.357,.38),(.285,.43),(.238,.57),(.12,.58),(.09,.65),(0,.69)]
    if style==1:
        half=[(0,1),(.50,1),(.50,0),(.416,0),(.37,.09),(.405,.18),(.335,.265),(.353,.36),(.255,.46),(.217,.585),(.105,.61),(0,.70)]
    if style==2:
        half=[(0,1),(.5,1),(.50,0),(.42,.06),(.417,.18),(.338,.22),(.342,.32),(.29,.4),(.268,.56),(.155,.60),(.15,.68),(0,.68)]
    pts=half+[(-x,k) for x,k in half[-2:0:-1]]
    b.prism([(i*w,z+(t-1)*h) for i,t in pts],y-d/2,y+d/2,mat)
    if band:
        b.box((0,y,z-.06*h),(w,d+.0016,h*.12),band,.00032)
        for i in (-1,1):
            b.tube([(x*i*w,y-d/2,z+(t-1)*h+.0007) for x,t in half[2:]],.00076,band,5)
            b.ball((i*w*.435,y,z-h*1.032),(.003,.0033,.0055),band,7,4)
def fret_unit(w,body,edge,parapet=True):
    # Continuous pendant fringe, with real pierced cloud-head cutouts, cut from the lower edge.
    b=B()
    # The dark cut is not a painted motif. Neighbouring units form a paired set of opposing
    # hooked tips with a diamond in the middle. See the lower rail of the matched frontal view.
    a=[(0,0),(.5007,0),(.5007,-.054),(.467,-.11),(.359,-.091),(.276,-.091),
       (.216,-.103),(.184,-.126),(.164,-.159),(.164,-.214),(.181,-.24),
       (.219,-.253),(.257,-.237),(.269,-.207),(.252,-.187),(.222,-.191),
       (.228,-.169),(.279,-.152),(.364,-.154),(.434,-.175),(.499,-.225)]
    bottom=[(.499,-.225),(.499,-.258),(.464,-.305),(.431,-.326),
            (.405,-.327),(.382,-.355),(.33,-.368),(.291,-.408),(.223,-.444),
            (.196,-.465),(.118,-.481),(0,-.485)]
    def rounded(points,n=3):
        return [(p.x,p.y)for p in curve(*[(x,z,0)for x,z in points],n=n)]
    half=a[:2]+rounded(a[2:])+rounded(bottom)[1:]
    poly=half+[(-u,v)for u,v in half[-2:0:-1]]
    # Shallow chisel bevel, with dark remnants of old ground beyond the arris.
    path=np.asarray(poly)*w
    nxt=np.roll(path,-1,axis=0)-path
    nxt=nxt/np.maximum(.00001,np.linalg.norm(nxt,axis=1)[:,None])
    nrm=np.stack((nxt[:,1],-nxt[:,0]),axis=1)
    avg=(nrm+np.roll(nrm,1,axis=0))*.5
    inset=path+.00052*avg
    paths=[(inset,-.0049),(path,-.00438),(path,-.00365),(path,.00396),(inset,.00428)]
    def edgepigment(k,i):
        if k==0:return edge
        if k==1:return body
        return P['umber' if path[i,1]>-.27*w else 'dark']
    b.surface([[(x,y,z)for x,z in ps]for ps,y in paths],edgepigment,True,sm=False)
    n=len(path)
    for u,v,r in tessellate_polygon([[V((x,z,0))for x,z in inset]]):
        b.face((r,v,u),body)
        b.face((4*n+u,4*n+v,4*n+r),body)
    b.box((0,0,.001),(w*1.012,.011,.0027),edge,.00045)
    b.box((0,.003,-.0002),(w*1.006,.011,.0048),body,.00051)
    if parapet:
        # crenellated rail, alternating tall and short blocks with framed raised fields
        for k in (0,1):
            offset=(-.25+.5*k)*w
            wd=(.484 if k else .441)*w;h=(.308 if k else .226)*w
            def tablet(inset,depth,mat):
                u=wd/2-inset;c=h-inset
                b.prism([(offset+i,j)for i,j in [(-u,.002+inset),(u,.002+inset),(u,c-.004),(.76*u,c),(-.74*u,c),(-u,c-.005)]],-.004-depth,.006,mat)
            tablet(0,.0001,body)
            tablet(.002,.0012,edge)
            tablet(.0032,.0015,body)
    carved(b,round(w*13000),1.09)
    return b.mesh('小木作 · 云牙绦环与垛口')

