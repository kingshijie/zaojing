"""Measure the three timber seats below the upper beam. Dimensions in metres."""
import bpy
import numpy as np
import sys,os,math
from mathutils import Vector
from collections import Counter
def supports(obs):
    shafts=[o for o in obs if '连接'in o]
    for hanger in sorted(shafts,key=lambda o:(o['连接'],o['节点序号'])):
        inv=hanger.matrix_world.inverted()
        mi,ma=np.array(hanger.bound_box).min(0),np.array(hanger.bound_box).max(0)
        mi[:2]=(-.01,-.025);ma[:2]=(.01,.025)
        yield hanger,inv,mi,ma
def crossing(obs,inv,mi,ma):
    pts=[(o,inv@o.matrix_world) for o in obs if o.type=='MESH' and '连接'not in o and not o.name.startswith('隐蔽承肩')]
    bb=np.array([o.bound_box[:]for o,_ in pts])
    t=np.array([q for _,q in pts])
    co=bb@t[:,:3,:3].transpose(0,2,1)+t[:,None,:3,3]
    use=np.where((co.max(1)>mi+.00001).all(1)&(co.min(1)<ma-.00001).all(1))[0]
    for idx in use:
        o,t=pts[idx];v=t.inverted();axis=v.to_3x3()
        def ray(x,y):
            p=v@Vector((x,y,ma[2]))
            d=axis@Vector((0,0,-1))
            return o.ray_cast(p,d,distance=(ma[2]-mi[2])*d.length)[0]
        if any(ray(x,y) for x in (0.,-.00897,.00897)for y in (0.,-.02297,.02297)):
            yield o,t
def study():
    obs=list(bpy.context.scene.objects)
    total=Counter()
    for hanger,inv,mi,ma in supports(obs):
        item=list(crossing(obs,inv,mi,ma))
        print(hanger.name,[(o.name,len(o.data.polygons))for o,_ in item]if hanger['节点序号']==1 else len(item),flush=True)
        total.update(o.name.split(' · ')[0] for o,t in item)
    print(total)
if __name__=='__main__':study()
