"""Irregular loss of lime ground, red priming and grime along the carved annular sill.
Ten supporting bracket feet in each bay. All distances are in metres.
The disposition of individual chips is a deterministic inference from the surviving type.
"""
import numpy as np
def undercoat(i,side,k):
    rg=np.random.default_rng(16517+i+874*(side+1))
    W,H=1250,88
    u=np.linspace(0,1,W,dtype='f')[None,:]
    v=np.linspace(0,1,H,dtype='f')[:,None]
    def noise(dx,dy):
        x=u*W/dx+rg.random();y=v*H/dy+rg.random()
        ar=rg.normal(0.,1.,(int(y[-1,0])+2,int(x[0,-1])+2)).astype('f')
        ix,iy=np.int32(x),np.int32(y)
        a=x-ix; b=y-iy
        a=a*a*(3.-2.*a); b=b*b*(3.-2.*b)
        return ((1.-b)*(ar[iy,ix]*(1.-a)+ar[iy,ix+1]*a)+b*(ar[iy+1,ix]*(1.-a)+ar[iy+1,ix+1]*a)).astype('f')
    little=noise(1,1); scuff=noise(8.7,4.3);grit=noise(2.72,2.11)
    broad=noise(152.,62.);woodgrain=noise(28.,1.33)
    flakes=scuff*.46+grit*.35+little*.29
    patina=noise(50.,26.)*.84+noise(15.,14.)*.52+.76*flakes+.39*broad
    x=abs((u*10.+.5-.137)%1-.5)
    tail=x-.149-(1.-v)**1.58*.386-.054*patina
    def ramp(x):
        f=np.clip(x,0.,1.)
        return f*f*(3.-2.*f)
    def mix(ca,cb,k):return ca+(cb-ca)*k[...,None]
    pigment=np.float32([100.,53.,45.]) if side==1 else np.float32([92.,53.,39.])
    # Narrow dark ochre and white surviving contours frame the eroded feet.
    coal=np.float32([72.,62.,51.]);umber=np.float32([50.,34.,23.])
    ochre=np.float32([117.,92.,57.])
    gesso=np.float32([163.,144.,117.])
    bare=np.float32([110.,91.,70.])
    if side<0 and i in (3,4,5):
        pigment=np.float32([67.,53.,47.]);bare=np.float32([85.,76.,66.]);coal=np.float32([57.,51.,48.])
    val=patina+.14*woodgrain
    col=mix(pigment,bare,ramp((broad+patina*.47-.35)*4.3))
    col=mix(col,umber,ramp((val-1.32)*4.4))
    col=mix(col,coal,1.-ramp(40.*(tail-.004)))
    col=mix(col,ochre,1.-ramp(90.*(np.abs(tail+.055)-.011)))
    col=mix(col,gesso,ramp((val-.631)*7.5)+.0)
    col=mix(col,gesso,.391*ramp((grit*.5+flakes-val*.36-.73)*5.2))
    col=mix(col,umber,.88*ramp((np.abs(little)+.45*flakes-1.7)*3.1))
    col*=np.clip(1.04-.10*broad+.067*grit+.07*woodgrain+.097*scuff+.119*little,.24,1.46)[...,None]
    # Six worn edge splinters and hairline separations in each sector.
    for j in range(9):
        x0=rg.random()
        y0=rg.random()
        p=(u-x0+rg.normal(0,.007)*(v-y0)+.00065*scuff+.0008*grit)
        crack=ramp(2.3-np.abs(p)*1740)*ramp((rg.uniform(.11,.55)-np.abs(v-y0))*26.)
        col*=1.-.815*crack[...,None]
        patina-=2.345*crack
    col*=np.clip(1.-.363*(1.-v)**1.78,.32,1.)[...,None]
    # A shallow cut in the earth coat and a rounded raised brace foot.
    h=.00051*patina-.00030*grit+.00029*woodgrain+.00083*broad
    h+=.0024*(1.-ramp((tail+.04)*35))+.0012*(1.-ramp((np.abs(tail+.067)-.016)*61.))
    s=np.s_[::k,::k]
    return (col[s]/255.).astype('f'),h[s],patina[s]

