"""Physically based oils, distressed polychromy and gilding. All distances in metres."""
from geom import *
PAINT={}
def linear(c):
    if isinstance(c,str):
        c=[int(c[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in c)+(1,)
def mat(name,base,dark,light,rough=.58,metal=0,grain=(1,1,1),chip=.30,patina=1,detail=1,vertex=False,raw=False):
    m=bpy.data.materials.new(name);m.diffuse_color=linear(base); m.use_nodes=True
    tree=m.node_tree;nodes=tree.nodes; nodes.clear()
    def val(k,a):
        if isinstance(a,bpy.types.NodeSocket):tree.links.new(a,k)
        else:k.default_value=a
    def nd(ty,x,y,label,**kw):
        k=nodes.new(ty);k.location=(x,y);k.label=label;k.width=180
        for p,v in kw.items():val(k.inputs[p],v)
        return k
    def link(k,a,b=None,c=None):
        for i,x in enumerate((a,b,c)):
            if x is not None:val(k.inputs[i],x)
        return k.outputs[0]
    def mathop(op,x,y,a,b,text):
        t=nd('ShaderNodeMath',x,y,text); t.operation=op
        return link(t,a,b)
    def mul(x,y,a,b,f,text,op='MULTIPLY'):
        t=nd('ShaderNodeMixRGB',x,y,text);t.blend_type=op
        return link(t,f,a,b)
    def mult(x,y,a,b):
        t=nd('ShaderNodeVectorMath',x,y,'顺木纹缩放');t.operation='MULTIPLY'
        return link(t,a,b)
    def noise(x,y,p,k,r,d,dist,label):
        t=nd('ShaderNodeTexNoise',x,y,label,Vector=p,Scale=k,Roughness=r,Detail=d,Distortion=dist)
        return t.outputs['Fac']
    def ramp(x,y,f,steps,title):
        node=nd('ShaderNodeValToRGB',x,y,title,Fac=f);cr=node.color_ramp
        for i,(pos,c) in enumerate(steps):
            e=cr.elements[i] if i<2 else cr.elements.new(pos)
            e.position=pos
            e.color=linear(c) if isinstance(c,str) else (c,c,c,1)
        return node.outputs[0]
    coord=nd('ShaderNodeTexCoord',-1700,160,'局部木构坐标').outputs['Object']
    rnd=nd('ShaderNodeObjectInfo',-1660,550,'各件色差').outputs['Random']
    coord=link(nd('ShaderNodeVectorMath',-1440,180,'变换各件木纹'),coord,rnd)
    low=noise(-1210,540,coord,9.5*detail,.63,4,.23,'大斑驳 / 油层氧化')
    mid=noise(-1210,185,coord,92*detail,.695,3.5,.36,'微小剥蚀')
    stretch=mult(-1200,-205,coord,grain)
    grain_noise=noise(-957,-220,stretch,172*detail,.61,2.5,.3,'木纤维与裂纹')
    dust=noise(-955,-580,coord,1190*detail,.62,2,0,'粉化与木孔')
    p=mul(-720,650,low,mid,.37,'不规则斑痕','MIX')
    g=ramp(-660,115,grain_noise,[(.18,.22),(.32,.57),(.35,.74),(.51,.91),(.68,1),(.765,.66)],'纹理透出')
    if vertex:
        col=nd('ShaderNodeVertexColor',-545,1030,'实物色彩取样')
        col.layer_name='pigment'
        a=col.outputs['Color']
        tint=ramp(-420,470,p,[(.23,.46),(.46,.87),(.7,1.16)],'彩层老化')
        a=mul(-200,820,a,tint,.70,'彩层起伏')
    else:
        a=ramp(-420,800,p,[(.245,dark),(.494,base),(.766,light)],'渗色 / 褪色')
    a=mul(40,730,a,g,patina,'木纹')
    chips=mul(-400,-180,mid,dust,.35,'细小剥落','MIX')
    chips=mul(-175,-50,chips,low,.37,'不连续地仗','MIX')
    # A chipped edge exposes a dark primer and finally the lighter timber. At the
    # relevant chip scale, a smaller contour forms fine ruptures in the old ground.
    antique=not vertex and patina>=.85 and chip>.264
    sculpture='力士 ·' in name
    relief=name.startswith(('scld ','sgold '))
    if antique or relief:
        edge=nd('ShaderNodeNewGeometry',-760,-994,'刃口与木棱').outputs['Pointiness']
        d=mathop('SUBTRACT',-466,-954,edge,.50,'棱角偏差')
        d=mathop('MULTIPLY',-219,-940,d,.194,'磨损增量')
        chips=mathop('SUBTRACT',11,-954,chips,d,'棱角失金')
        mask=ramp(-309,1055,low,[(.237,1),(.39,.85),(.54,.09),(.64,0)],'烟熏分布')
        chipped=nd('ShaderNodeTexVoronoi',-950,-1154,'漆面开片')
        chipped.voronoi_dimensions='3D';chipped.feature='DISTANCE_TO_EDGE'
        val(chipped.inputs['Vector'],stretch)
        val(chipped.inputs['Scale'],(52 if sculpture else 37)*detail)
        split=ramp(-652,-1410,chipped.outputs[0],[(.004,.75),(.014,.24),(.028,0)],'开片宽度')
        fissure=mathop('MULTIPLY',-396,-1334,split,mask,'局部开裂')
        a=mul(194,883,a,linear('2e1d13'),fissure,'裂缝上的尘积','MIX')
        a=mul(413,898,a,linear('674e38'),mathop('MULTIPLY',-20,1115,mask,.17 if relief else .41,'烟迹量'),'烟熏')
        chip=min(.429,chip+(.029 if relief else .061))
        if sculpture:
            # Delaminating ground. The same fracture distribution runs across adjoining materials.
            fast=mult(-1440,-1920,coord,(1.41,1.2,.51))
            cuts=noise(-1166,-1920,fast,61.49,.742,5.2,.255,'随纹开裂、鳞片状剥蚀')
            cluster=mul(-918,-1920,cuts,low,.311,'失金聚集区','MIX')
            split2=ramp(-633,-1830,cluster,[(.312,1.),(.417,.81),(.522,.052),(.64,.0)],'旧漆边色')
            a=mul(862,1291,a,linear('351d18'),mathop('MULTIPLY',-384,-1845,split2,.66,'裂缝深浅'),'局部残缺')
            chips=mul(-28,-1771,chips,cluster,.51,'叠加磨损','MIX')
            chip=min(.476,chip+.036)
    wear=ramp(55,30,chips,[(chip-.021,.97),(chip+.009,.16),(chip+.013,0),(.657,0),(.726,.48)],'残漆边缘')
    if antique:
        undercoat=ramp(228,1217,grain_noise,[(.236,'39251c'),(.39,'694734'),(.56,'976d45' if raw else 'a17f5c'),(.724,'be9769' if raw else 'd0b593')],'露出的木胎及灰底')
        if name.startswith('oldfoot '):
            undercoat=ramp(506,1227,grain_noise,[(.306,'453532'),(.419,'705b48'),(.536,'a7a5a0'),(.708,'c5bcb6')],'失色木胎与粉白地仗')
        if sculpture:
            undercoat=ramp(510,1390,grain_noise,[(.249,'271914'),(.392,'573c2b'),(.46,'795538'),(.538,'a88964'),(.658,'b5a18a'),(.762,'cbb598')],'木胎与残余的灰白地仗')
    else:undercoat=linear('9a6940' if raw else 'ba986f')
    a=mul(285,650,a,undercoat,wear,'露底','MIX')
    a=mul(514,635,a,rnd,.125,'修补色差')
    # Carbon and dust persist inside undercuts and joints. Short distance in metres,
    # limited by the thickness of the carved members. No occlusion on modern painted panels.
    if antique or relief:
        shelter=nd('ShaderNodeAmbientOcclusion',-350,-2130,'积尘 · 短距遮蔽', Distance=.043 if sculpture else .024)
        shelter.samples=3
        amount=.581 if sculpture else (.329 if vertex else .703)
        b0=mathop('SUBTRACT',-104,-2150,1.,shelter.outputs['AO'],'避光面')
        loss=mathop('MULTIPLY',133,-2145,b0,amount,'烟垢浓度')
        a=mul(742,878,a,linear('26180f'),loss,'凹处积尘')
    if metal>0:metal=mathop('MULTIPLY',510,90,metal,mathop('SUBTRACT',315,100,1,wear,'裸木'),'贴金残存')
    roughness=mathop('MULTIPLY_ADD',300,375,mid,.43,'失光'); val(roughness.node.inputs[2],rough-.215)
    h=mul(-104,-425,grain_noise,dust,.5,'木孔及纤维','MIX')
    h=mul(130,-290,h,mid,.34,'剥落表面','MIX')
    h=mul(382,-272,h,wear,.166,'漆面下陷','SUBTRACT')
    if antique or relief:h=mul(570,-622,h,fissure,.17,'开裂下陷','SUBTRACT')
    normal=nd('ShaderNodeBump',605,-235,'真实尺度微表面',Strength=(.63 if sculpture else .438)*patina,Distance=(.00242 if sculpture else .00145)/detail,Height=h).outputs[0]
    bs=nd('ShaderNodeBsdfPrincipled',880,580,'木胎 / 地仗 / 表面油饰')
    val(bs.inputs['Base Color'],a);val(bs.inputs['Roughness'],roughness);val(bs.inputs['Metallic'],metal)
    val(bs.inputs['IOR'],1.47);val(bs.inputs['Specular IOR Level'],.34)
    val(bs.inputs['Normal'],normal)
    out=nd('ShaderNodeOutputMaterial',1200,530,'成品');val(out.inputs[0],bs.outputs[0])
    return m
def setup():
    def ink(id,name,*p,**kw):
        PAINT[id]=mat(id+' · '+name,*p,**kw)
    # Milled and replacement wood, with orientation for the grain.
    H=(.36,2.1,2.7);W=(2.2,2.35,.30);G=(1.5,1.5,.84)
    ink('oldfoot','斗栱 · 烟黑露灰','574f48','231f22','aca69f',.674,.076,G,.415,1.26,2.61)
    ink('fadedmall','旧漆 · 烟熏紫栗','502c29','20151a','855549',.612,.039,W,.347,1.234,1.52)
    ink('deepqu','阁檐 · 旧石绿','254039','121819','71836b',.651,.047,H,.371,1.172,1.574)
    ink('redbase','檐下 · 露朱','7a2823','261212','b85c46',.659,.024,H,.363,1.22,1.713)
    ink('och','桐油松 · 蜜褐','a7531e','2e170d','dc8b3c',.574,0,H,.269,1,1.18,raw=True)
    ink('ochV','桐油松 · 直纹','a1521e','2c150e','dc9140',.588,0,W,.287,1,1.3,raw=True)
    ink('raw','补配松木 · 黄褐','a85b1d','4f2314','df9847',.584,0,H,.281,1,1.1,raw=True)
    ink('red','朱漆 · 残红','87402b','321914','be673c',.53,0,H,.342,1,1.14)
    ink('redV','朱漆 · 柱','883824','351911','c57342',.48,0,W,.329,1,1.18)
    ink('dark','旧木 · 暗栗','532a1d','21130f','925938',.61,0,H,.313,1,1.18,raw=True)
    ink('umber','旧木 · 油黑','38241a','160f0b','704727',.65,0,G,.311,.88,1.4,raw=True)
    ink('sable','木隙 · 褐黑','271813','0e0b0b','453528',.71,0,G,.24,.83,1.1,raw=True)
    ink('tan','新补木 · 素框','98633c','482613','dba26b',.58,0,H,.32,1,.61,raw=True)
    ink('green','石绿 · 氧化','384741','141d1b','7a8167',.64,.03,H,.376,1,1.32)
    ink('tile','黛青 · 屋瓦','45433c','1b1b18','847764',.60,.04,(1.4,.48,2.1),.344,.96,1.65)
    ink('cooltile','黛瓦 · 存青','384340','141c1d','78817b',.611,.056,(1.4,.48,2.1),.338,1.066,1.27)
    ink('deepgreen','檐下旧彩 · 石绿','2f4240','111d1d','778462',.63,.045,H,.357,1.107,1.32)
    ink('blackpost','柱 · 暗栗残朱','482819','160e0c','80543b',.556,.022,W,.346,1.047,1.03)
    ink('charred','旧木 · 深茶','36241e','140d0e','785137',.64,0,H,.321,1.034,1.19,raw=True)
    ink('clay','赭红 · 屋脊','894428','371c14','cb8452',.59,.03,H,.352,1,1.38)
    ink('gilt','残金 · 旧箔','ba883b','423321','f6cd78',.49,.68,G,.42,.97,1.02)
    ink('brass','沥粉 · 金线','d6a654','704626','ffe394',.42,.70,G,.315,.84,1.8)
    ink('iron','旧铁 · 锈层','482f23','1d1713','98552d',.68,.61,G,.258,1,1)
    ink('ash1','露板 · 灰褐木','71675b','292825','ab9678',.672,0,W,.349,1.03,.60,raw=True)
    ink('ash2','露板 · 深灰','544e43','201f1c','928577',.69,0,W,.343,1.02,.60,raw=True)
    ink('ash3','露板 · 浅灰','847968','4d4136','9d9587',.69,0,W,.369,.98,.70,raw=True)
    ink('chalk','地仗 · 白垩','b19d7f','604937','e8d7b7',.78,.025,G,.378,1.18,.77)
    ink('cloud','云雕 · 灰地','90836d','3d3730','c4b697',.72,.06,G,.365,1.05,.74)
    ink('cloudD','云雕 · 青灰','766f56','302a22','bcb396',.71,.12,G,.4,1.1,.73)
    ink('mal','旧彩 · 绿地','33433c','201e19','6d7156',.68,.12,G,.405,1.03,.8)
    ink('coral','旧彩 · 云丹','a65539','4c2720','d0936a',.67,.12,G,.406,1.03,.78)
    ink('woodD','旧彩 · 茶褐','6c4933','231916','b59054',.68,.08,W,.383,1,.88)
    ink('skin','力士 · 肉红','7b5442','372820','b18c76',.67,.03,G,.301,.92,.853)
    ink('skinD','力士 · 深赭','684132','2d1814','a77559',.63,.037,G,.327,.96,.852)
    ink('skinA','力士 · 黛面','403438','1e191b','746058',.65,.082,G,.286,1.016,.84)
    ink('skinB','力士 · 朱赭','86402e','40231a','be7955',.62,.038,G,.342,1.02,.851)
    ink('palm','力士 · 手部补配','916d4e','473124','b3986c',.635,.01,G,.276,.82,.898)
    ink('skinC','力士 · 粉面','996858','5e382e','d6a481',.667,.028,G,.342,1.034,.832)
    ink('dustmask','力士 · 斑蚀兽面','96816b','49312a','c9b7a1',.703,.061,G,.404,1.136,1.982)
    ink('maskground','力士 · 腹吞露底','776456','281615','bbac9e',.752,.015,W,.409,1.213,1.492,raw=True)
    ink('palmold','力士 · 握拳残金','6d563d','2b231f','b3a389',.671,.174,W,.42,1.092,1.241)
    ink('skinG','力士 · 青面','34453e','211f1b','ac7948',.54,.191,G,.34,1.07,.922)
    ink('robes','力士 · 腹甲退朱','65392f','301b19','9c7b69',.655,.042,G,.322,.99,.815)
    ink('mail','力士 · 旧黑甲','2e302a','181513','555344',.584,.085,G,.301,.98,.69)
    ink('textile','力士 · 垂带绛蓝','2f3443','171721','716d6c',.658,.027,W,.327,.97,.726)
    ink('blush','力士 · 绢地小花','9e493b','482328','d58569',.71,.038,G,.259,.84,.91)
    ink('lip','力士 · 唇红','7e3023','2b1712','c2583d',.558,.035,G,.328,.97,1.09)
    ink('lid','力士 · 墨线','312720','120f0c','714837',.69,.018,G,.303,.96,1.013)
    ink('iris','力士 · 睛','181814','0e0d0c','403a2a',.417,.043,G,.219,.51,.877)
    ink('shell','力士 · 目白','796656','403223','b69d81',.51,.027,G,.259,.86,.827)
    ink('fadedred','力士 · 绛红衣','6e2d21','240f0c','b95438',.69,.041,G,.381,1.067,.632)
    ink('gown','力士 · 残绿裳','364135','141914','796f53',.68,.073,G,.385,1.049,.598)
    ink('skirt','力士 · 褐裳','54372a','231714','87684b',.65,.066,W,.361,1.045,.638)
    ink('vellum','力士 · 甲带','a0896e','442f22','dec5a7',.69,.026,G,.394,.936,.817)
    ink('pfoil','力士 · 甲叶存金','ab8140','3c2713','f5d58c',.49,.714,G,.366,.907,.842)
    ink('figold','力士 · 旧金甲','795c38','302116','c9ac72',.521,.584,G,.382,1.15,.94)
    ink('bronze','力士 · 金褐甲','694a29','251912','b08b53',.58,.44,G,.394,1.09,.79)
    ink('fig','木胎 · 小像','ad6d3e','40211a','d59962',.61,.09,W,.338,1,1.45)
    # Painted panels and independently sampled relief colours
    ink('cloudblue','方井 · 白粉蓝地云板','2d3c83','081341','c6c4e4',.72,.018,G,.22,.53,1.0,vertex=True)
    ink('scan','阳马 · 丹青','916e51','443123','a88463',.742,.03,G,.304,.8,.72,vertex=True)
    ink('scld','残彩 · 云纹','9c8766','4e3827','bf9b76',.70,.09,G,.325,1.01,.78,vertex=True)
    ink('sgold','旧金 · 斑驳','b69a5a','60412c','e1ce86',.51,.50,G,.39,.91,1.2,vertex=True)
    ink('sky','星图 · 深蓝地','1c2734','0f131a','686b69',.595,.045,G,.25,.62,1.0,vertex=True)
    ink('palegold','星图 · 存金','e3d5a6','867040','fffada',.38,.47,G,.28,.65,1.65)
    ink('starp','星图 · 失色金','998357','372818','d8b477',.51,.47,G,.354,.67,1.4)
    ink('skyr','星图 · 残线','534532','251f1e','966f39',.58,.34,G,.25,.75,1.5)
    # Display surround, repaired with the more recent, brighter official polychromy
    for k,n,b,d,l in [
      ('blue','群青','223476','181d49','43559e'),('cobalt','青金蓝','324b99','152058','507acc'),
      ('blueL','浅青地','5787ae','335c85','9dbeda'),('white','白粉勾线','ebe2d2','afa79a','fcfaf6'),
      ('powder','岔角群青底','627eba','365892','86a3d8'),('seaD','卷草墨绿','0b4e48','153638','27635b'),
      ('seaL','卷草粉绿','4eb6a0','308572','9cdecc'),('lotuspink','莲瓣退晕','efaaa0','ae6563','ffd2b8'),
      ('turq','石绿色','08786f','01332d','109888'),('greenB','三绿','215845','0c2823','357660'),
      ('indigo','深青','182d4d','0e162e','224261'),('ver','朱红','9a261e','560f12','c84926'),
      ('ochre','石黄','da9132','956020','ffc65e'),('pink','胭脂','c55e53','872e2b','eb9d80'),
      ('black','墨地','181b1d','0b0c0d','403c30'),('bg','展陈背板','241b15','0f0d0a','482e18')]:
        ink(k,'方井 · '+n,b,d,l,.58,0,H,.247,.48,.61)
    return PAINT
P=PAINT
