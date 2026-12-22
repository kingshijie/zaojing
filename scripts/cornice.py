"""Moulded cove underside beneath the third well. Transverse section and fillets in metres."""
from foundations import *
# Upright shoulders and successive hollows. Height is the z of each moulding at the given fraction.
profile=((0.,1.461),(.013,1.452),(.049,1.449),(.071,1.45),(.076,1.442),
         (.121,1.442),(.128,1.447),(.157,1.449),(.175,1.444),(.189,1.443),
         (.212,1.446),(.262,1.452),(.318,1.457),(.363,1.459),(.458,1.461),
         (.5,1.458),(.57,1.453),(.598,1.449),(.611,1.444),(.68,1.439),
         (.702,1.435),(.732,1.435),(.758,1.438),(.766,1.447),
         (.787,1.448),(.803,1.438),(.844,1.434),(.977,1.434),(1.,1.438))
def cove(c):
    pigment=samples('coves')[0];width=len(pigment[0])//4
    d=pi/10
    for i in range(10):
        # The replacement follows two intervals of the painted rafters, its ends abut the existing wood.
        idx=(0,3,1,2,3,1,3,2,1,2)[i]
        rgb=pigment[:,idx*width:(idx+1)*width].copy()
        if i in [4,5,7,8]:rgb=rgb[:,::-1]
        v0=np.array(profile)
        h,w=rgb.shape[:2]
        u,v=field(w,h)
        a=(i-.5+u)*pi/5+.00061*(1-2*u)
        r=1.508+v*.232
        surface=np.interp(v,v0[:,0],v0[:,1])+.00057*sin(i*1.42)
        if i in (7,8):
            # Broad faded run around the two round pavilions in the frontal photograph.
            neutral=(.296*rgb[...,0]+.581*rgb[...,1]+.123*rgb[...,2])
            washed=neutral[...,None]*np.float32([1.202,1.084,.858])+.026
            fac=np.clip((a/pi*10.-13.32)*3.11,0.,1.)*np.clip((16.946-a/pi*10.)*3.24,0.,1.)
            rgb=blend(rgb,washed,.819*fac[...,None])
        wear=np.clip(rgb[...,0]-rgb[...,2],0.,1.)
        mottling=.00088*np.sin(3*v+33*a)+.00027*np.sin(2.62*u+23.97*v)
        z=surface+mottling+.0007*(1.-v)**.46
        z+=.00044*np.sin(3.08*u+41.3*v)*np.cos(34*a)
        z=z-.00103*wear if i else z+.00021*np.sin(v*73.3+u*4.8)
        # Return the back and end grain into the hidden timber.
        xyzrgb=radial(a,r,z)
        points=np.pad(xyzrgb,((1,1),(1,1),(0,0)),mode='edge')
        points[[0,-1],:,2]=1.486;points[:,[0,-1],2]=1.479
        points[0,:,:2]*=1.0018;points[-1,:,:2]*=.9981
        corner_return(points)
        alb=np.pad(rgb,((1,1),(1,1),(0,0)),mode='edge')
        alb[[0,-1],:]*=.762;alb[:,[0,-1]]*=.741
        label='算桯下口 · 补配段' if not i else '算桯下口 · 青绿凹线 %02d'%i
        from hangers import cove_mesh
        mesh=cove_mesh(label,points,alb,i)
        ob=inst(mesh,c)
        ob['依据']='以实物近照的凹凸线脚、粉化、脱落及色差估计，刻深和背面未测。'
    # Incised ornamental marks on the timber beneath the green rafters.
    # These follow the engraved rosette and lobed tips shown in the museum display drawing.
    b=B()
    def xyz_ring(x,y,drop):
        r=1.723+y
        a=x/1.723
        return xyz(a,r,1.43429-drop-.00071*sin(.973+3*y+33*a))
    def arc(ctrl,scale=1.,width=.00108):
        path=curve(*[(x*scale,y*scale,0)for x,y in ctrl],n=5)
        b.tube([xyz_ring(p.x,p.y,.00175)for p in path],width,P['umber'],6,Z,aspect=.49)
        b.tube([xyz_ring(p.x,p.y-.00051,.00225)for p in path],width*.421,P['gilt'],6,Z,aspect=.67)
    for r,m,wid in [(.0102,'woodD',.00134),(.0099,'gilt',.00064),(.0083,'bronze',.00053)]:
        b.tube([xyz_ring(x*r,y*r,.00212) for x,y in circle(32)],wid,P[m],6,Z,closed=True)
    arc([(0,.009),(.004,.003),(-.001,0),(-.003,-.004),(0,-.008)],width=.00081)
    for i in (-1,1):
        for j in (-1,1):
            arc([(.008*i,.006*j),(.021*i,.009*j),(.027*i,.007*j),(.028*i,0)])
            arc([(.029*i,0),(.034*i,.007*j),(.043*i,.0091*j),(.047*i,.006*j),(.050*i,.002*j),(.056*i,0)])
            arc([(.033*i,0),(.038*i,.004*j),(.044*i,.004*j),(.048*i,0)])
            arc([(.001*i,.010*j),(.006*i,.014*j),(.011*i,.013*j),(.011*i,.009*j)],width=.00087)
        arc([(.029*i,-.0086),(.031*i,0),(.029*i,.0086)])
        arc([(.031*i,-.0086),(.033*i,0),(.031*i,.0086)],width=.00064)
    mesh=b.mesh('槛枋瘢痕 · 金刚杵纹余线')
    # Omit the replacement timber where the paint is gone. Delineation of all other traces is conjectural.
    for i in range(2,19):
        a=(i+.5)*d
        dz=.00031-.00058*cos(a*8.02)
        ob=inst(mesh,c,frame((0,0,dz),a))
        ob['参考']='北京古代建筑博物馆「藻饰华章」金刚杵纹示意图。以实物纹样推排，存缺未逐个确定。'

