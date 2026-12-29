import bpy, bmesh, math, random
from mathutils import Vector, Matrix
D=bpy.data
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
COL=None
M={}
def srgb(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(((x/12.92) if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)
def mat(name,color,rough=.5,metal=0,coat=0,noise=0,bump=0,bscale=200,**kw):
    m=D.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes.get('Principled BSDF')
    c=srgb(color) if isinstance(color,str) else color
    b.inputs['Base Color'].default_value=c; b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.12
    for k,v in kw.items(): b.inputs[k.replace('_',' ')].default_value=v
    if noise or bump:
        tc=nt.nodes.new('ShaderNodeTexCoord')
        geo=nt.nodes.new('ShaderNodeNewGeometry')
    if noise:
        n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=2.3; n.inputs['Detail'].default_value=8; n.inputs['Roughness'].default_value=.65
        nt.links.new(geo.outputs['Position'],n.inputs['Vector'])
        r=nt.nodes.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value=.3; r.inputs['From Max'].default_value=.7
        r.inputs['To Min'].default_value=max(0,rough-noise); r.inputs['To Max'].default_value=min(1,rough+noise)
        nt.links.new(n.outputs[0],r.inputs['Value']); nt.links.new(r.outputs[0],b.inputs['Roughness'])
        h=nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Color'].default_value=c
        r2=nt.nodes.new('ShaderNodeMapRange'); r2.inputs['From Min'].default_value=.3; r2.inputs['From Max'].default_value=.7; r2.inputs['To Min'].default_value=.93; r2.inputs['To Max'].default_value=1.05
        nt.links.new(n.outputs[0],r2.inputs['Value']); nt.links.new(r2.outputs[0],h.inputs['Value']); nt.links.new(h.outputs[0],b.inputs['Base Color'])
    if bump:
        n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=bscale; n.inputs['Detail'].default_value=3
        nt.links.new(geo.outputs['Position'],n.inputs['Vector'])
        bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.002
        nt.links.new(n.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal'])
        if coat: nt.links.new(bp.outputs[0],b.inputs['Coat Normal'])
    M[name]=m; return m
def obj(bm,name,m,bev=0,loc=(0,0,0),rot=None,sharp=30,seg=2,parent=None):
    me=D.meshes.new(name); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth=True
    if isinstance(m,(list,tuple)):
        for x in m: me.materials.append(M[x])
    else: me.materials.append(M[m])
    o=D.objects.new(name,me); COL.objects.link(o); o.location=loc
    if rot is not None: o.rotation_euler=rot
    if bev:
        b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=seg; b.limit_method='ANGLE'; b.angle_limit=math.radians(sharp); b.harden_normals=True
    else: me.set_sharp_from_angle(angle=math.radians(sharp))
    if parent: o.parent=parent
    return o
def box(n,x0,x1,y0,y1,z0,z1,m,bev=.004,**k):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
    cx,cy,cz=(x0+x1)/2,(y0+y1)/2,(z0+z1)/2
    for v in bm.verts: v.co=Vector((v.co.x*abs(x1-x0),v.co.y*abs(y1-y0),v.co.z*abs(z1-z0)))
    bev=min(bev,.35*min(abs(x1-x0),abs(y1-y0),abs(z1-z0)))
    return obj(bm,n,m,bev,(cx,cy,cz),**k)
AX={'x':Matrix.Rotation(math.pi/2,4,'Y'),'y':Matrix.Rotation(-math.pi/2,4,'X'),'z':Matrix.Identity(4),'-x':Matrix.Rotation(-math.pi/2,4,'Y'),'-y':Matrix.Rotation(math.pi/2,4,'X'),'-z':Matrix.Rotation(math.pi,4,'X')}
def lathe(n,prof,m,ax='z',loc=(0,0,0),seg=48,bev=0,closed=False,**k):
    """prof: [(r,h)...] revolved about axis"""
    bm=bmesh.new(); rings=[]
    for r,h in prof:
        if r<1e-6: rings.append([bm.verts.new((0,0,h))])
        else: rings.append([bm.verts.new((r*math.cos(2*math.pi*i/seg),r*math.sin(2*math.pi*i/seg),h)) for i in range(seg)])
    pairs=list(zip(rings,rings[1:]))
    if closed: pairs.append((rings[-1],rings[0]))
    for a,b in pairs:
        for i in range(seg):
            j=(i+1)%seg
            if len(a)==1 and len(b)==1: continue
            if len(a)==1: bm.faces.new((a[0],b[i],b[j]))
            elif len(b)==1: bm.faces.new((a[i],a[j],b[0]))
            else: bm.faces.new((a[i],a[j],b[j],b[i]))
    bm.transform(AX[ax]); return obj(bm,n,m,bev,loc,**k)
def cyl(n,r,h0,h1,m,ax='z',loc=(0,0,0),seg=40,bev=.003,r2=None,**k):
    r2=r if r2 is None else r2
    e=min(bev,.3*abs(h1-h0),.3*min(r,r2)) if bev else 0
    if e: p=[(0,h0),(r-e,h0),(r-.3*e,h0+.3*e),(r,h0+e),(r2,h1-e),(r2-.3*e,h1-.3*e),(r2-e,h1),(0,h1)]
    else: p=[(0,h0),(r,h0),(r2,h1),(0,h1)]
    return lathe(n,p,m,ax,loc,seg,**k)
def prism(n,pts,t0,t1,m,plane='xz',bev=.004,**k):
    """extrude polygon. plane xz -> along y; xy -> along z; yz -> along x"""
    bm=bmesh.new()
    f={'xz':lambda a,b,t:(a,t,b),'xy':lambda a,b,t:(a,b,t),'yz':lambda a,b,t:(t,a,b)}[plane]
    A=[bm.verts.new(f(a,b,t0)) for a,b in pts]; B=[bm.verts.new(f(a,b,t1)) for a,b in pts]
    bm.faces.new(A); bm.faces.new(B[::-1]); L=len(pts)
    for i in range(L): bm.faces.new((A[i],A[(i+1)%L],B[(i+1)%L],B[i]))
    return obj(bm,n,m,bev,**k)
def fillet(pts,R,steps=10):
    P=[Vector(p) for p in pts]; out=[P[0]]
    for a,b,c in zip(P,P[1:],P[2:]):
        u=(a-b); v=(c-b); lu,lv=u.length,v.length; u.normalize(); v.normalize()
        ang=u.angle(v)
        if ang>math.pi-.02: out.append(b); continue
        d=min(R/math.tan(ang/2),lu*.49 if a!=P[0] else lu*.98,lv*.49 if c!=P[-1] else lv*.98); r=d*math.tan(ang/2)
        cen=b+(u+v).normalized()*(r/math.sin(ang/2)); s=b+u*d-cen; e=b+v*d-cen; th=s.angle(e)
        for i in range(steps+1):
            t=i/steps; out.append(cen+(s*math.sin((1-t)*th)+e*math.sin(t*th))/math.sin(th))
    out.append(P[-1]); return out
def tube(n,pts,r,m,R=None,res=10,caps=True):
    q=fillet(pts,R if R else r*2.6)
    c=D.curves.new(n,'CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=res; c.use_fill_caps=caps
    s=c.splines.new('POLY'); s.points.add(len(q)-1); s.use_smooth=True
    for i,p in enumerate(q): s.points[i].co=(*p,1)
    o=D.objects.new(n,c); COL.objects.link(o); c.materials.append(M[m]); return o
_cache={}
def inst(key,maker,loc,rot=(0,0,0),scale=1):
    if key not in _cache:
        o=maker(); _cache[key]=o; o.location=loc; o.rotation_euler=rot; o.scale=(scale,)*3; return o
    s=_cache[key]; o=s.copy(); COL.objects.link(o); o.location=loc; o.rotation_euler=rot; o.scale=(scale,)*3; return o
def boltmesh(m='zinc'):
    def f():
        bm=bmesh.new()
        bmesh.ops.create_cone(bm,cap_ends=True,segments=18,radius1=.0125,radius2=.0125,depth=.002,matrix=Matrix.Translation((0,0,.001)))
        bmesh.ops.create_cone(bm,cap_ends=True,segments=6,radius1=.0095,radius2=.0095,depth=.008,matrix=Matrix.Translation((0,0,.006)))
        bmesh.ops.create_cone(bm,cap_ends=True,segments=10,radius1=.0045,radius2=.0045,depth=.008,matrix=Matrix.Translation((0,0,.012)))
        return obj(bm,'bolt',m,.0008,seg=1)
    return f
ROT={'z':(0,0,0),'-z':(math.pi,0,0),'x':(0,math.pi/2,0),'-x':(0,-math.pi/2,0),'y':(-math.pi/2,0,0),'-y':(math.pi/2,0,0)}
def bolt(loc,ax='z',s=1,m='zinc'): return inst('bolt'+m,boltmesh(m),loc,ROT[ax],s)
VEC={'x':Vector((1,0,0)),'y':Vector((0,1,0)),'z':Vector((0,0,1))}
def flange(loc,ax,r,m,n=8,t=.018,pair=True,R=None,s=1):
    """flanged joint centred at loc; r = pipe radius"""
    R=R or r+.05; loc=Vector(loc); a=VEC[ax]
    cyl('flange',R,-t if pair else 0,-.0015 if pair else t,m,ax,loc,bev=.002)
    if pair:
        cyl('flange',R,.0015,t,m,ax,loc,bev=.002); cyl('junta',R-.006,-.002,.002,'rubber',ax,loc,bev=0)
    u=VEC['y' if ax!='y' else 'x']; w=a.cross(u)
    for i in range(n):
        th=2*math.pi*(i+.5)/n; p=loc+(u*math.cos(th)+w*math.sin(th))*(r+(R-r)*.55)
        bolt(p+a*t,ax,s); 
        if pair: bolt(p-a*t,'-'+ax,s)
def coupling(loc,ax,r):
    """grooved coupling, red"""
    loc=Vector(loc); w=.028
    lathe('cupla',[(r,-w),(r+.012,-w),(r+.018,-w*.6),(r+.018,w*.6),(r+.012,w),(r,w)],'red',ax,loc,seg=40,bev=.002)
    a=VEC[ax]; u=VEC['y' if ax!='y' else 'x']
    if ax=='x': u=VEC['z']
    for s in (1,-1):
        p=loc+u*s*(r+.026)
        b=box('cupla-oreja',-.022,.022,-.022,.022,-.013,.013,'red',.004); b.location=p
        v=a.cross(u); axn='x' if abs(v.x)>.5 else 'y' if abs(v.y)>.5 else 'z'
        cyl('cupla-bulon',.006,-.045,.045,'zinc',axn,p,seg=12,bev=.001)
def band(loc,ax,r,m,w=.05):
    lathe('marca',[(r+.0012,-w),(r+.0012,w)],m,ax,loc,seg=40)
def ballvalve(loc,ax,r,hm='yellow',up='z'):
    loc=Vector(loc)
    lathe('valvula',[(0,-.07),(r+.012,-.07),(r+.012,-.045),(r+.004,-.04),(r+.022,-.02),(r+.022,.02),(r+.004,.04),(r+.012,.045),(r+.012,.07),(0,.07)],'steel',ax,loc,seg=32,bev=.001)
    u=VEC[up]; cyl('vastago',.008,0,r+.05,'steel',up,loc,seg=12,bev=.001)
    p=loc+u*(r+.05); a=VEC[ax]; q=p+a*.15
    tube('palanca',[p-a*.015,p+a*.04,p+a*.06+u*.015,q+u*.015],.0085,hm,R=.02,res=4)
def gauge(loc,ax='-y',r=.045):
    loc=Vector(loc); d=AX[ax].to_3x3()@Vector((0,0,1))
    cyl('manometro',r,0,.032,'steel',ax,loc,seg=36); cyl('manometro-cara',r*.88,.0325,.0335,'white',ax,loc,seg=36,bev=0)
    o=box('aguja',-.0015,.0015,-.0015,.0015,-.006,r*.7,'red',0); o.location=loc+d*.035+Vector((0,0,.008)); o.rotation_euler=(0,.7,0)
def motor(n,loc,ax,r,L,m='navyblue',fins=28,box_up='z'):
    """TEFC motor: loc = drive-end centre, body extends along ax by L"""
    loc=Vector(loc); T=Matrix.Translation(loc)@AX[ax]
    cyl(n+'-cuerpo',r*.9,0,L*.78,m,ax,loc,bev=.004)
    cyl(n+'-tapa',r*.98,-.012,.025,m,ax,loc,bev=.006)
    lathe(n+'-ventilador',[(r*.9,L*.74),(r*1.06,L*.76),(r*1.06,L*.95),(r*.98,L),(r*.72,L*1.005),(r*.72,L*.99),(0,L*.985)],m,ax,loc,bev=.003)
    for q in (.12,.24,.36,.48,.60): lathe(n+'-reja',[(r*q,L*.992),(r*q,L*1.004),(r*(q+.05),L*1.004),(r*(q+.05),L*.992)],'black' if 0 else m,ax,loc,seg=28)
    cyl(n+'-hueco',r*.7,L*.94,L*.988,'black',ax,loc,bev=0)
    bm=bmesh.new()
    for i in range(fins):
        a=2*math.pi*i/fins
        if .19<i/fins<.31 and 0: continue
        mm=T@Matrix.Rotation(a,4,'Z')@Matrix.Translation((r*.98,0,L*.40))@Matrix.Diagonal((r*.2,.0045,L*.72,1))
        bmesh.ops.create_cube(bm,size=1,matrix=mm)
    obj(bm,n+'-aletas',m,0)
    u=VEC[box_up]; p=loc+(AX[ax].to_3x3()@Vector((0,0,L*.35)))+u*(r*1.12)
    b=box(n+'-bornera',-.055,.055,-.05,.05,-.035,.035,m,.008); b.location=p
    cyl(n+'-prensacable',.012,0,.03,'black','-y',p+Vector((0,-.05,0)),seg=12)
def gearmotor(loc,s=1,motor_ax='z',face='-y'):
    """worm gearbox (square) + small motor. loc = gearbox centre"""
    loc=Vector(loc); a=.075*s
    b=box('reductor',-a,a,-a*.8,a*.8,-a,a,'motorblue',.012*s); b.location=loc
    f=-1 if face=='-y' else 1
    cyl('reductor-tapa',a*.72,0,a*.18,'motorblue',face,loc+Vector((0,f*a*.8,0)),seg=32); cyl('reductor-eje',a*.36,a*.18,a*.26,'steel',face,loc+Vector((0,f*a*.8,0)),seg=24)
    for i in range(8):
        t=i*math.pi/4+.39; bolt(loc+Vector((math.cos(t)*a*.56,f*a*.98,math.sin(t)*a*.56)),face,.55*s)
    for i in range(5): 
        q=box('reductor-nervio',-a*1.06,a*1.06,-a*.6+i*a*.3-.003,-a*.6+i*a*.3+.003,-a*1.06,a*1.06,'motorblue',.001); q.location=loc
    v=AX[motor_ax].to_3x3()@Vector((0,0,1))
    cyl('brida-motor',a*.95,a,a*1.16,'motorblue',motor_ax,loc,seg=32)
    motor('mr',loc+v*a*1.2,motor_ax,a*.82,a*2.9,'motorblue',20,'y' if motor_ax=='z' else 'z')
def cable(pts,r=.006,m='black'): return tube('cable',pts,r,m,R=.08,res=4)
def handle(loc,ax='x',m='black',w=.12,up='z'):
    loc=Vector(loc); a=VEC[ax]; u=VEC[up]
    tube('manija',[loc-a*w/2,loc-a*w/2+u*.045,loc+a*w/2+u*.045,loc+a*w/2],.009,m,R=.022,res=5)
