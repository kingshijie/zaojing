"""Small trefoil-shaped aprons and raised heads at the column necks.
Proportions picked from the square and round originals, in a local bay coordinate system."""
from geom import *
from paint import P
def pendant(b,p,r,m,back=False):
    # The worn pear-shaped stop projects below the cut curl, alongside the column.
    a=b.mark()
    b.lathe((0.,.0,.0),[(-1.21*r,.138*r),(-.978*r,.497*r),(-.55*r,.779*r),(-.18*r,.951*r),(.175*r,.936*r),(.579*r,.821*r),(.88*r,.392*r),(.946*r,.121*r)],m,11,aspect=.829)
    for s in [-1,1]:
        b.tube([V(q)*r for q in ((.0,-.012,-1.23),(s*.451,-.592,-.59),(s*.685,-.605,.046),(s*.591,-.572,.331),(s*.234,-.53,.733))],r*.133,m,5)
    b.move(a,frame(p,pi if back else 0))
def lintel(b,w,h,z,y,d,face,gold,style=0):
    # Lower profile, beaded lip and carved pendant, as one shared set for each small window.
    if style==0:
        p=[(0.,.793),(.037,.761),(.055,.735),(.11,.728),(.164,.706),(.218,.659),(.245,.606),
           (.199,.589),(.164,.576),(.149,.548),(.148,.504),(.169,.448),(.211,.406),(.251,.388),(.217,.348),(.203,.309),(.216,.274),
           (.251,.247),(.283,.237),(.336,.223),(.377,.185),(.409,.127),(.427,.071),(.42,.041),(.396,.086),(.37,.096),(.342,.071),
           (.337,.016),(.361,-.046),(.406,-.095),(.455,-.115),(.493,-.046),(.5,.102)]
    elif style==1:
        p=[(.0,.722),(.046,.668),(.122,.641),(.237,.61),(.288,.553),(.212,.565),(.189,.549),(.173,.503),(.165,.464),
           (.176,.405),(.199,.371),(.233,.355),(.268,.363),(.322,.339),(.351,.286),(.376,.206),(.421,.166),(.439,.111),
           (.422,.047),(.373,.118),(.329,.092),(.315,.037),(.346,-.059),(.418,-.108),(.466,-.055),(.49,.021),(.5,.095)]
    else:
        p=[(.0,.692),(.043,.617),(.071,.546),(.102,.499),(.174,.47),(.255,.445),(.224,.42),(.203,.366),(.227,.32),(.294,.304),
           (.352,.263),(.39,.185),(.447,.066),(.417,.009),(.357,.059),(.312,.029),(.325,-.024),(.391,-.081),(.465,-.045),(.50,.098)]
    half=[(.0,1.),(.5,1.)]+p[::-1]
    q=half+[(-x,t) for x,t in half[-2:0:-1]]
    b.prism([(x*w,z+(t-1)*h)for x,t in q],y-.5*d,y+.5*d,face)
    b.box((0.,y,z-.036*h),(w,d+.00113,h*.093),gold,.00026)
    for s in [-1,1]:
        for sh in [-1,1]:
            b.tube([(x*w*s,y+sh*(.5*d-.00024),z+(t-1)*h+.00021)for x,t in p],.000638 if style!=2 else .00047,gold,6,Y,aspect=.68)
        pendant(b,(s*w*.441,y-.0016,z-h*1.029),min(.00471,h*.135),gold)
def throat(b,p,w,h,body,cap,angle=0):
    # Residual red paint on the infill between bracket sets. Curved lower flank follows the carving.
    k=b.mark();d=.00623
    points=[(-.5,.0),(-.46,.18),(-.338,.21),(-.307,.39),(-.212,.43),(-.18,.569),(-.08,.792),(.0,.873)]
    points+=[(-x,y)for x,y in points[-2::-1]]
    b.prism([(x*w,h*z) for x,z in points],-.5*d,.5*d,body)
    b.tube([(x*w,-.5*d,h*z-.00055)for x,z in points],.000631,cap,6,Y,aspect=.81)
    b.move(k,frame(p,angle))

