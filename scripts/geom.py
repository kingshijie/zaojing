"""Reusable solid-building tools for the Wanshan Zhengjue reconstruction. Metres, Z positive up."""
import bpy, math, random
import numpy as np
from math import sin,cos,pi,tau,sqrt,hypot,atan2,radians
from mathutils import Vector as V, Matrix as M
from mathutils.geometry import tessellate_polygon

Z=V((0,0,1));X=V((1,0,0));Y=V((0,1,0));O=V((0,0,0))
def xyz(a,r,z=0): return V((r*sin(a),-r*cos(a),z))
def frame(p=(0,0,0),a=0,s=(1,1,1)):
    return M.Translation(V(p)) @ M.Rotation(a,4,"Z") @ M.Diagonal((*s,1.0))
def polar(a,r,z=0,scale=(1,1,1)):return frame(xyz(a,r,z),a,scale)
def align(p,x,y,z):
    return M((V(x),V(y),V(z))).transposed().to_4x4() if p is None else M.Translation(p)@M((V(x),V(y),V(z))).transposed().to_4x4()
def col(name,parent=None):
    c=bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(c)
    return c
def obj(name,geo,c,mat=None,parent=None):
    ob=bpy.data.objects.new(name,geo)
    if parent is not None:ob.parent=parent
    if mat is not None:ob.matrix_local=mat
    if geo is None:
        ob.empty_display_type='PLAIN_AXES'
        ob.empty_display_size=.025
    c.objects.link(ob)
    return ob
def inst(data,coll,xform=None,parent=None,name=None):
    return obj(name or data.name,data,coll,xform,parent)
def multi(parts,coll,mat=None,parent=None,prefix=''):
    return [inst(p,coll,mat,parent,prefix+p.name) for p in parts]
def unit(p):
    a=V(p);a.normalize();return a
def normbasis(d):
    n=unit(d)
    x=unit(Y.cross(n) if abs(n.y)<.97 else n.cross(X)); y=n.cross(x)
    return x,y,n
def blend(a,b,t):return a+(b-a)*t
def seq(n):return [i/n for i in range(n+1)]
def bez(a,b,c,d,n=8):
    a,b,c,d=map(V,(a,b,c,d))
    return [a*((1-t)**3)+b*(3*t*(1-t)**2)+c*(3*t*t*(1-t))+d*t**3 for t in seq(n)]
def curve(*pts,n=6,closed=False):
    ps=list(map(V,pts))
    ps=([ps[-1]]+ps+ps[:2]) if closed else [ps[0]]+ps+[ps[-1]]
    out=[]
    for a,b,c,d in zip(ps,ps[1:],ps[2:],ps[3:]):
        out+=bez(b,b+(c-a)/6,c-(d-b)/6,c,n)[:-1]
    return out+[ps[-2]]
def circle(n,r=1,offset=0):
    return [(r*cos(tau*k/n+offset),r*sin(tau*k/n+offset)) for k in range(n)]
def roundrect(x,y,b=0,n=1):
    x=abs(x)*.5;y=abs(y)*.5
    b=min(b,x*.9,y*.9)
    if b<=1e-7:return [(x,y),(-x,y),(-x,-y),(x,-y)]
    return [(dx*(x-b)+b*cos((i+u)*pi/2),dy*(y-b)+b*sin((i+u)*pi/2)) for i,(dx,dy) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]) for u in seq(n)]
def mesh_np(name,points,faces,materials,mi=None,smooth=True,colors=None,uv=None):
    """Fast creation of indexed, uniform sided surfaces."""
    mesh=bpy.data.meshes.new(name)
    ps=np.array(points,dtype=np.float32).reshape(-1,3)
    fs=np.ascontiguousarray(faces,dtype=np.int32)
    n,l=fs.shape
    mesh.vertices.add(len(ps));mesh.vertices.foreach_set('co',ps.ravel())
    mesh.loops.add(n*l);mesh.loops.foreach_set('vertex_index',fs.ravel())
    mesh.polygons.add(n);mesh.polygons.foreach_set('loop_start',np.arange(n,dtype=np.int32)*l)
    for m in materials:mesh.materials.append(m)
    if mi is not None:mesh.polygons.foreach_set('material_index',np.asarray(mi,dtype=np.int32).ravel())
    if smooth:mesh.polygons.foreach_set('use_smooth',np.ones(n,dtype=bool))
    mesh.update(calc_edges=True)
    if colors is not None:set_colors(mesh,colors)
    if uv is not None:
        uv_layer=mesh.uv_layers.new(name='测图 UV',do_init=False)
        uv_layer.uv.foreach_set('vector',np.asarray(uv,dtype=np.float32).reshape(-1,2)[fs.ravel()].ravel())
    return mesh
def set_colors(mesh,colors):
    a=mesh.color_attributes.new(name='pigment',type='BYTE_COLOR',domain='POINT')
    v=np.asarray(colors).reshape(-1,3)
    buf=np.ones((len(v),4),dtype=np.float32);buf[:,:3]=v
    a.data.foreach_set('color_srgb',buf.ravel())
def grid_faces(nx,ny,wrapx=False,wrapy=False,reverse=False):
    m=np.arange(nx*ny,dtype=np.int32).reshape(ny,nx)
    if wrapx:m=np.column_stack((m,m[:,0]))
    if wrapy:m=np.vstack((m,m[0]))
    f=np.stack((m[:-1,:-1],m[:-1,1:],m[1:,1:],m[1:,:-1]),axis=-1).reshape(-1,4)
    return f[:,::-1] if reverse else f
class B:
    """Accumulate one editable set of joinery. Coordinates may be transformed per part."""
    def __init__(self):
        self.v=[]; self.f=[]; self.mi=[]; self.sm=[]; self.mats={};self.trans=None
    def mark(self):return len(self.v)
    def edit(self,first,func):
        self.v[first:]=[tuple(func(*p)) for p in self.v[first:]]
    def move(self,first,matrix):
        self.v[first:]=[tuple(matrix@V(p)) for p in self.v[first:]]
    def extend(self,vs):
        s=len(self.v);m=self.trans
        if m is not None:self.v.extend(tuple(m@V(p)) for p in vs)
        else:self.v.extend(map(tuple,vs))
        return s
    def face(self,f,mat,sm=False):
        self.f.append(f);self.mi.append(self.mats.setdefault(mat,len(self.mats)));self.sm.append(sm)
    def mesh(self,name):
        me=bpy.data.meshes.new(name)
        for m in self.mats:me.materials.append(m)
        me.from_pydata(self.v,[],self.f,shade_flat=False)
        me.polygons.foreach_set("material_index",np.asarray(self.mi,dtype=np.int32))
        me.polygons.foreach_set("use_smooth",np.asarray(self.sm,dtype=bool))
        me.update();return me
    def put(self,name,c,mat=None,parent=None):
        return inst(self.mesh(name),c,mat,parent)
    def surface(self,rows,mat,closed=False,loop=False,sm=True,rev=False,caps=False):
        nr=len(rows);nc=len(rows[0]);s=self.extend(p for row in rows for p in row)
        if caps and not loop:
            self.face(tuple(range(s,s+nc))[::1 if rev else -1],mat if not callable(mat) else mat(0,0))
            self.face(tuple(range(s+(nr-1)*nc,s+nr*nc))[::-1 if rev else 1],mat if not callable(mat) else mat(nr-2,0))
        for j in range(nr if loop else nr-1):
            a=s+j*nc;b=s+((j+1)%nr)*nc
            for i in range(nc if closed else nc-1):
                k=(i+1)%nc;f=(a+i,a+k,b+k,b+i)
                self.face(f[::-1] if rev else f, mat(j,i) if callable(mat) else mat, sm(j,i) if callable(sm) else sm)
    def box(self,p,d,mat,b=0,a=0,axis=None):
        x,y,z=p;w,l,h=map(abs,d);b=min(b,w*.36,l*.36,h*.36)
        ct,st=cos(a),sin(a)
        def pt(i,j,k):
            if axis is not None:return V(p)+axis[0]*i+axis[1]*j+axis[2]*k
            return x+ct*i-st*j,y+st*i+ct*j,z+k
        if b<1e-7:
            co=roundrect(w,l)
            self.surface([[pt(i,j,k)for i,j in co] for k in (-h*.5,h*.5)],mat,True,sm=False,caps=True)
        else:
            # small straight chamfers on salvaged timbers
            co=roundrect(w,l,b);cap=roundrect(w-b*1.36,l-b*1.36,b*.32)
            self.surface([[pt(i,j,k)for i,j in poly] for k,poly in [(-h*.5,cap),(-h*.5+b,co),(h*.5-b,co),(h*.5,cap)]],mat,True,sm=False,caps=True)
    def beam(self,p,q,w,h,mat,b=0,up=Z):
        p,q=V(p),V(q);d=q-p
        if d.length<1e-7:return
        n=d.normalized();y=up.cross(n)
        if y.length<.001:y=Y.copy()
        y.normalize()
        self.box((p+q)/2,(d.length,w,h),mat,b,axis=(n,y,n.cross(y)))
    def prism(self,poly,base,top,mat,plane='xz',tri=True):
        pp=[]
        for p in poly:
            if not pp or (V(p)-V(pp[-1])).length>1e-7:pp.append(p)
        if (V(pp[-1])-V(pp[0])).length<1e-7:pp.pop()
        if len(pp)<3:return
        if sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(pp,pp[1:]+pp[:1]))<0:pp.reverse()
        def pt(i,j,k):
            if plane=='xz':return (i,k,j)
            if plane=='yz':return (k,i,j)
            if plane=='xy':return (i,j,k)
            return plane(i,j,k)
        s=len(self.v);n=len(pp)
        bb,tt=sorted((base,top),reverse=plane=='xz')
        self.surface([[pt(x,z,t) for x,z in pp] for t in (bb,tt)],mat,closed=True,caps=not tri,sm=False)
        if tri:
            for a,b,c in tessellate_polygon([[V((x,z,0)) for x,z in pp]]):
                self.face((s+c,s+b,s+a),mat);self.face((s+n+a,s+n+b,s+n+c),mat)
    def lathe(self,p,profile,mat,n=16,d=Z,sm=True,caps=True,aspect=1.0,az=0):
        ux,uy,uz=normbasis(d);p=V(p)
        dirs=[ux*x+uy*(y*aspect) for x,y in circle(n,1,az)]
        rows=[[p+uz*h+q*max(.00001,r) for q in dirs] for h,r in profile]
        self.surface(rows,mat,True,sm=sm,caps=caps)
    def rod(self,p,q,r,mat,n=10,r2=None,sm=True):
        p,q=V(p),V(q);d=q-p
        if d.length<.000001:return
        self.lathe(p,[(0,r),(d.length,r if r2 is None else r2)],mat,n,d,sm)
    def ball(self,p,r,mat,n=12,m=8,axes=None):
        if isinstance(r,(int,float)):r=(r,r,r)
        u,v,w=(X,Y,Z) if axes is None else axes
        dirs=[(u*(i*r[0])+v*(j*r[1])) for i,j in circle(n)]
        p=V(p)
        self.surface([[p+d*cos(t)+w*(sin(t)*r[2]) for d in dirs] for t in np.linspace(-pi/2+.04,pi/2-.04,m+1).tolist()],mat,True,caps=True)
    def tube(self,pts,r,mat,n=7,axis=None,aspect=1,closed=False,sm=True):
        pts=list(map(V,pts));prev=None;rows=[]
        for i,p in enumerate(pts):
            t=unit(pts[(i+1)%len(pts) if closed else min(len(pts)-1,i+1)]-pts[i-1 if i or closed else 0])
            if t.length<.001:continue
            if axis is not None:v=V(axis)
            elif prev is not None:v=prev
            else:v=normbasis(t)[1]
            u=v.cross(t)
            if u.length<1e-5:u=normbasis(t)[0]
            u.normalize();prev=t.cross(u)
            rr=(r(i/(len(pts)-1)) if callable(r) else r[i] if isinstance(r,(tuple,list,np.ndarray)) else r)
            rows.append([p+max(.000007,rr)*(u*x+prev*(y*aspect)) for x,y in circle(n)])
        if len(rows)>1:self.surface(rows,mat,True,closed,sm,caps=not closed)
    def ring(self,prof,mat,n=256,start=0,span=tau,sm=True,closed=True):
        # profile goes outward along bottom, upward along outside
        full=abs(span-tau)<1e-6
        aa=[start+span*i/n for i in range(n+int(not full))]
        self.surface([[xyz(a,r,z) for a in aa] for r,z in prof],mat,full,closed,sm)
    def band(self,r0,r1,z0,z1,mat,n=256,start=0,span=tau,b=0):
        x,y=sorted((r0,r1));z,w=sorted((z0,z1));b=min(b,(y-x)*.36,(w-z)*.36)
        prof=[(x+b,z),(y-b,z),(y,z+b),(y,w-b),(y-b,w),(x+b,w),(x,w-b),(x,z+b)] if b else [(x,z),(y,z),(y,w),(x,w)]
        self.ring(prof,mat,n,start,span,False)
    def sector(self,r,thick,z0,z1,a,b,mat,n=8):
        v=[(r-thick/2,z0),(r+thick/2,z0),(r+thick/2,z1),(r-thick/2,z1)]
        self.surface([[xyz(blend(a,b,t),rr,z) for rr,z in v] for t in seq(n)],mat,True,sm=False,rev=True,caps=True)
def link_group(mats,name,c,parent=None,matrix=None):
    ob=obj(name,None,c,matrix,parent)
    multi(mats,c,parent=ob)
    return ob
