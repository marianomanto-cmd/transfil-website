"""Piezas comunes de las cinco animaciones (recuadro de filtración + A01-A04).
t va de 0 a 1 y todo es periódico: el cuadro 1 es igual al 0."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
# piezas y materiales compartidos con el diagrama de máquinas
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','plant-diagram'))
import numpy as np, bpy, math, lib, central as C
from lib import *
from mathutils import Vector, Matrix
TAU=2*math.pi; R=np.random.RandomState(11); DYN=[]
class Grid:
    """malla (nu x nv) cuyos vertices salen de fn(t)"""
    def __init__(s,name,mat,fn):
        s.fn=fn; P=fn(0.); nu,nv=P.shape[:2]; i=np.arange(nu*nv).reshape(nu,nv)
        F=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
        me=D.meshes.new(name); me.from_pydata(P.reshape(-1,3).tolist(),[],F.tolist()); me.polygons.foreach_set('use_smooth',[True]*len(F)); me.materials.append(M[mat]); me.update()
        s.o=D.objects.new(name,me); lib.COL.objects.link(s.o); DYN.append(s)
    def up(s,t): me=s.o.data; me.vertices.foreach_set('co',s.fn(t).astype('f').ravel()); me.update()
_ico=None
def ico():
    global _ico
    if _ico is None:
        bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1); bm.verts.ensure_lookup_table(); _ico=(np.array([v.co[:] for v in bm.verts]),np.array([[v.index for v in f.verts] for f in bm.faces])); bm.free()
    return _ico
class Blobs:
    """muchas gotas/granos en una malla: fn(t)->centros(n,3), escalas(n,3)"""
    def __init__(s,name,mat,fn):
        s.fn=fn; V,F=ico(); c,k=fn(0.); n=len(c); s.V=V
        me=D.meshes.new(name); me.from_pydata(s.co(c,k).reshape(-1,3).tolist(),[],(F[None]+(np.arange(n)*len(V))[:,None,None]).reshape(-1,3).tolist()); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.materials.append(M[mat]); me.update()
        s.o=D.objects.new(name,me); lib.COL.objects.link(s.o); DYN.append(s)
    def co(s,c,k): return c[:,None,:]+s.V[None]*k[:,None,:]
    def up(s,t): c,k=s.fn(t); me=s.o.data; me.vertices.foreach_set('co',s.co(c,k).astype('f').ravel()); me.update()
class Fn:
    def __init__(s,f): s.f=f; DYN.append(s)
    def up(s,t): s.f(t)
def waves(n,ku,kv,kt,seed,pu=None):
    """suma de senos. pu: periodo exacto en u (k multiplos de 2pi/pu). kt: ciclos enteros por LOOP"""
    r=np.random.RandomState(seed); a=[]
    for i in range(n):
        u=r.uniform(-ku,ku) if pu is None else TAU/pu*r.randint(1,max(2,int(ku*pu/TAU)))*r.choice([-1,1])
        a.append((u,r.uniform(-kv,kv),r.randint(-kt,kt+1) if kt else 0,r.uniform(0,TAU),1/(.35+abs(u)/ku)**.5))
    q=math.sqrt(sum(x[4]**2 for x in a)/2)
    return lambda U,V,t=0: sum(w*np.sin(u*U+v*V+TAU*c*t+p) for u,v,c,p,w in a)/q
def sm_(x,a,b): k=np.clip((x-a)/(b-a),0,1); return k*k*(3-2*k)
def inst(key,maker,loc,rot=(0,0,0),scale=1,_i=lib.inst):
    o=_i(key,maker,loc,rot,scale); o.parent=None; return o
lib.inst=inst
def mats():
    C.materials()
    mat('g1','#a4acb5',.42,0,.15,noise=.05); mat('g2','#7b848f',.45,0,.1,noise=.05); mat('g3','#575f6a',.5,0,.1); mat('gl','#c3cad1',.45,0,.1,noise=.04)
    mat('tubo','#c3c8ce',.24,1,noise=.06); mat('viruta','#c9cdd2',.28,1); mat('muela','#e4e0d6',.95,noise=.1,bump=.9,bscale=170); mat('muelab','#7d5b4a',.9)
    mat('jaw','#6d757f',.35,.8); mat('insert','#e0b23a',.3,.9); mat('suciod','#7a5128',.18,coat=.4); mat('barro','#4c3a27',.7,noise=.15,bump=.8,bscale=60); mat('barrog','#5b5148',.7,noise=.15,bump=.7,bscale=80)
    def liq(n,c,al,em=0,rough=.05,coat=.6):
        m=mat(n,c,rough,coat=coat); b=m.node_tree.nodes['Principled BSDF']; b.inputs['Alpha'].default_value=al
        if em: b.inputs['Emission Color'].default_value=srgb(c); b.inputs['Emission Strength'].default_value=em
        return m
    liq('agua','#43b9ec',.72,.12); liq('aguat','#5cc8f3',.80,.10); liq('sucia','#7d4f22',.92,.05); liq('suciat','#8a5c2c',.94); liq('semil','#b07f45',.88,.04)
    liq('chorro','#66cdf6',.34,.25,.1,.2); liq('gotal','#49bdf0',.95,.30); liq('gotas','#70461c',1,.02); liq('aceite','#8a5206',.85,.05); liq('aceited','#a8690c',.62,.04)
    liq('suciot','#8a5a2a',.62,.10); liq('vid','#e8f3fb',.14,0,.03,1); liq('hilo','#ffffff',.75,.6); mat('barrot','#5a3b1e',.7); liq('aceitog','#d08a1c',.95,.15)
    fluidmat('fsucio','#6d431a','#a8743a',2.6,(1.5,3.2,5.0),.12); fluidmat('flimpio','#1787d2','#56bff0',2.6,(.5,3.0,7.0),.26)
    b=M['finos'].node_tree.nodes['Principled BSDF']; b.inputs['Metallic'].default_value=.05; b.inputs['Specular IOR Level'].default_value=.25; b.inputs['Roughness'].default_value=.8; [M['finos'].node_tree.links.remove(l) for l in list(M['finos'].node_tree.links) if l.to_socket==b.inputs['Roughness']]
    m=M['vid']; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Alpha'].default_value=.04; b.inputs['Coat Weight'].default_value=0; b.inputs['Specular IOR Level'].default_value=.4
def fluidmat(name,c1,c2,V,sc,em):
    """color con vetas que corren en +x; dos copias fundidas para que el ciclo cierre"""
    m=mat(name,c1,.5); nt=m.node_tree; b=nt.nodes['Principled BSDF']; g=nt.nodes.new('ShaderNodeNewGeometry'); out=[]
    for o in (0,1):
        a=nt.nodes.new('ShaderNodeVectorMath'); a.name=f'MOV{o}'; a['V']=V; a['o']=float(o); nt.links.new(g.outputs['Position'],a.inputs[0]); s=nt.nodes.new('ShaderNodeVectorMath'); s.operation='MULTIPLY'; s.inputs[1].default_value=sc; nt.links.new(a.outputs[0],s.inputs[0]); n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1; n.inputs['Detail'].default_value=5; n.inputs['Distortion'].default_value=.6 if em<.3 else 0; nt.links.new(s.outputs[0],n.inputs['Vector']); out.append(n)
    v=nt.nodes.new('ShaderNodeValue'); v.name='PESO'; x=nt.nodes.new('ShaderNodeMix'); nt.links.new(v.outputs[0],x.inputs[0]); nt.links.new(out[0].outputs[0],x.inputs[2]); nt.links.new(out[1].outputs[0],x.inputs[3]); r=nt.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value=.35; r.inputs[2].default_value=.65; nt.links.new(x.outputs[0],r.inputs[0])
    c=nt.nodes.new('ShaderNodeMix'); c.data_type='RGBA'; c.inputs[6].default_value=srgb(c1); c.inputs[7].default_value=srgb(c2); nt.links.new(r.outputs[0],c.inputs[0]); nt.links.new(c.outputs[2],b.inputs['Base Color']); nt.links.new(c.outputs[2],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=em
def area(n,loc,tgt,sx,sy,p,c=(1,1,1)):
    l=D.lights.new(n,'AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=p; l.color=c; o=D.objects.new(n,l); lib.COL.objects.link(o); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False
def lights(k=1):
    area('clave',(-3.2,-5.2,6.2),(0,0,1.1),2.6,2.6,520*k,(1,.98,.95)); area('relleno',(5,-5.5,3),(0,0,1),4,4,150*k,(.95,.97,1)); area('contra',(1,5,5),(0,0,1.2),5,2,260*k)
    w=D.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; b=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); b.inputs[0].default_value=(.93,.96,1,1); b.inputs[1].default_value=.8
def floor():
    o=box('piso',-30,30,-30,30,-.02,0,'gl',0); o.is_shadow_catcher=True
def camera(az,el,c,w,asp,dist=16):
    a,e=math.radians(az),math.radians(el); d=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e))); c=Vector(c)
    cam=D.cameras.new('cam'); o=D.objects.new('cam',cam); lib.COL.objects.link(o); cam.sensor_width=36; cam.lens=36*dist/w; o.location=c+d*dist; o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); cam.clip_end=200; bpy.context.scene.camera=o; return o
class Streaks:
    """gotas alargadas segun una direccion fija por gota: fn(t)->centros"""
    def __init__(s,name,m,fn,dirs,r,L):
        s.fn=fn; V,F=ico(); n=len(dirs); d=np.asarray(dirs,float); d/=np.linalg.norm(d,axis=1)[:,None]
        a=np.where(np.abs(d[:,2:3])<.9,np.array([[0,0,1.]]),np.array([[1.,0,0]])); u=np.cross(d,a); u/=np.linalg.norm(u,axis=1)[:,None]; w=np.cross(d,u)
        r=np.broadcast_to(r,(n,)); L=np.broadcast_to(L,(n,)); s.off=(V[None,:,0:1]*u[:,None]*r[:,None,None]+V[None,:,1:2]*w[:,None]*r[:,None,None]+V[None,:,2:3]*d[:,None]*L[:,None,None])
        me=D.meshes.new(name); me.from_pydata((fn(0.)[:,None]+s.off).reshape(-1,3).tolist(),[],(F[None]+(np.arange(n)*len(V))[:,None,None]).reshape(-1,3).tolist()); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.materials.append(M[m]); me.update()
        s.o=D.objects.new(name,me); lib.COL.objects.link(s.o); DYN.append(s)
    def up(s,t): me=s.o.data; me.vertices.foreach_set('co',(s.fn(t)[:,None]+s.off).astype('f').ravel()); me.update()
def rain(n,x0,x1,y0,y1,z0,z1,m='gotal',r=(.004,.008),L=(.02,.05),k=2,xs=None,seed=1,zf=None):
    """lluvia de z0 a z1. xs: columnas preferidas. zf(x): altura de caida"""
    q=np.random.RandomState(seed); x=q.uniform(x0,x1,(k,n)) if xs is None else np.asarray(xs)[q.randint(0,len(xs),(k,n))]+q.normal(0,.018,(k,n)); y=q.uniform(y0,y1,(k,n)); f0=q.uniform(0,1,n); i=np.arange(n)
    def fn(t):
        c=f0+k*t; j=np.floor(c).astype(int)%k; f=(c%1)**1.5; X=x[j,i]; e=z1 if zf is None else zf(X); return np.stack([X,y[j,i],z0-(z0-e)*f],-1)
    return Streaks('lluvia',m,fn,np.tile([[0,0,1.]],(n,1)),q.uniform(*r,n),q.uniform(*L,n))
def jet(p,d,L,spread,n=70,k=3,m='gotal',r=(.005,.009),l=(.03,.06),flat=None,seed=3,cone=True):
    """abanico de spray desde p hacia d. spread en radianes; flat: eje a lo largo del cual se abre"""
    q=np.random.RandomState(seed); p=np.array(p,float); d=np.array(d,float); d/=np.linalg.norm(d); a=np.array(flat if flat is not None else (0,1.,0)); a=a-d*(a@d); a/=np.linalg.norm(a); b=np.cross(d,a)
    s1=q.uniform(-1,1,n)*spread; s2=q.uniform(-1,1,n)*spread*(.18 if flat is not None else 1)*(1 if flat is not None else np.sqrt(np.clip(1-(s1/spread)**2,0,1)))
    dr=d[None]+np.tan(s1)[:,None]*a[None]+np.tan(s2)[:,None]*b[None]; f0=q.uniform(0,1,n)
    Streaks('spray',m,lambda t:p[None]+dr*(L*((f0+k*t)%1))[:,None],dr,q.uniform(*r,n),q.uniform(*l,n))
    if cone:
        u=np.linspace(0,1,14)[:,None]; w=np.linspace(0,TAU,37)[None]; tn=math.tan(spread); kb=.18 if flat is not None else 1; wv=waves(8,5,4,2,seed)
        def cn(t):
            rr=(.006+tn*L*u)*(1+.05*wv(u*3,np.cos(w)*2,t)); return p+d*(L*u)[...,None]+a*(rr*np.cos(w))[...,None]+b*(rr*kb*np.sin(w))[...,None]
        Grid('cono','chorro',cn)
def nozzle(p,d,m='steel',s=1):
    d=Vector(d).normalized(); o=lathe('boquilla',[(0,-.10*s),(.028*s,-.10*s),(.028*s,-.05*s),(.036*s,-.05*s),(.036*s,-.02*s),(.018*s,0),(0,0)],m,'z',p,seg=24); o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); return o
def polyline(pts,R=None):
    q=np.array([tuple(p) for p in fillet(pts,R)]) if R else np.array(pts,float); s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]); return q,s
def flowpipe(name,pts,r,color='#1296e0',dash='#ffffff',R=None,P=.42,n=1,duty=.42,rev=False):
    """caño pintado con trazos blancos que avanzan P*n por ciclo"""
    q,s=polyline(pts,R or r*2.6); d=np.gradient(q,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; nn=np.array([0,1.,0]) if abs(d[0][1])<.9 else np.array([1.,0,0]); fr=[]
    for k in d: nn=nn-k*(nn@k); nn/=np.linalg.norm(nn); fr.append((nn.copy(),np.cross(k,nn)))
    a=np.linspace(0,TAU,25); V=[]; F=[]; U=[]; m=len(a)
    for i,(p,(u,w)) in enumerate(zip(q,fr)):
        for x in a: V.append(tuple(p+r*(u*math.cos(x)+w*math.sin(x)))); U.append(s[i])
    for i in range(len(q)-1):
        for j in range(m-1): F.append((i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j))
    me=D.meshes.new(name); me.from_pydata(V,[],F); me.polygons.foreach_set('use_smooth',[True]*len(F)); at=me.attributes.new('s','FLOAT','POINT'); at.data.foreach_set('value',U)
    k=f'fp{color}{dash}{P}{n}{rev}'
    if k not in M:
        mt=mat(k,color,.32,0,.35); nt=mt.node_tree; A=nt.nodes.new('ShaderNodeAttribute'); A.attribute_name='s'; O=nt.nodes.new('ShaderNodeMath'); O.operation='SUBTRACT'; nt.links.new(A.outputs['Fac'],O.inputs[0]); O.inputs[1].default_value=0
        W=nt.nodes.new('ShaderNodeMath'); W.operation='WRAP'; nt.links.new(O.outputs[0],W.inputs[0]); W.inputs[1].default_value=P; W.inputs[2].default_value=0; L=nt.nodes.new('ShaderNodeMath'); L.operation='LESS_THAN'; nt.links.new(W.outputs[0],L.inputs[0]); L.inputs[1].default_value=P*duty
        X=nt.nodes.new('ShaderNodeMix'); X.data_type='RGBA'; nt.links.new(L.outputs[0],X.inputs[0]); X.inputs[6].default_value=srgb(color); X.inputs[7].default_value=srgb(dash); nt.links.new(X.outputs[2],nt.nodes['Principled BSDF'].inputs['Base Color'])
        Fn(lambda t,O=O:O.inputs[1].__setattr__('default_value',P*n*t*(-1 if rev else 1)))
    me.materials.append(M[k]); o=D.objects.new(name,me); lib.COL.objects.link(o); return o
# ── cuba con el frente cortado ─────────────────────────────────────────
def tank(x0,x1,z0,z1,lv,hy=.5,m='blue',seed=5,oil=None,back=None):
    t=.022; b=back or z1
    box('cuba-fondo',x0,x1,-hy,hy,z0,z0+t,m,.003); box('cuba-atras',x0,x1,hy-t,hy,z0,b,m,.004)
    for x,s in ((x0,1),(x1,-1)): box('cuba-lado',x,x+s*t,-hy,hy,z0,z1,m,.004); box('canto',x-.001,x+s*(t+.004),-hy-.006,-hy,z0,z1,'white',0)
    box('canto',x0,x1,-hy-.006,-hy,z0,z0+t+.004,'white',0)
    box('cuba-borde',x0-.03,x1+.03,hy-.01,hy+.03,z1-.012,z1,m,.003)
    for x,s in ((x0,-1),(x1,1)): box('cuba-borde',min(x,x+s*.035),max(x,x+s*.035),-hy,hy,z1-.014,z1,m,.003)
    for x in (x0+.12,x1-.12): 
        for y in (-hy+.1,hy-.1): box('cuba-pata',x-.05,x+.05,y-.05,y+.05,0,z0,m,.006)
    box('agua-cuerpo',x0+t+.002,x1-t-.002,-hy+.012,hy-t-.002,z0+t+.002,lv-.012,'agua',0)
    w=waves(16,9,9,2,seed); X=np.linspace(x0+t+.001,x1-t-.001,110)[:,None]; Y=np.linspace(-hy+.006,hy-t,40)[None]; Y2=np.concatenate([Y[:,:1],Y],1); low=np.array([[lv-.03]+[0]*40])
    Grid('agua-superficie','aguat',lambda t:np.stack([X+0*Y2,Y2+0*X,np.where(low>0,low,lv+.006*w(X,Y2,t))],-1))
    box('corte-vidrio',x0+t,x1-t,-hy-.004,-hy,z0+t,z1-.01,'ghost',0)
def foot(xs,z,hy,m='blue',w=.035):
    for x in xs:
        for y in (-hy+.05,hy-.05): box('pata',x-w,x+w,y-w,y+w,0,z,m,.005)
# ── banda filtrante: la tela avanza a la izquierda y cae al carro ─────
def band(xl,xr,z,hy=.46,pool=(-.7,.7),drop=.5,P=.32,cake=.020,mud='barro',roll=(None,None,.2),side=.26,liquid='semil',pt=None,h=.055,seed=2,inflow=None):
    r=.05
    box('banda-atras',xl-.03,xr+.08,hy,hy+.02,z-.13,z+side,'blue',.004); box('banda-ala',xl-.03,xr+.08,hy-.0,hy+.05,z+side-.01,z+side,'blue',.003)
    box('banda-frente',xl-.03,xr+.08,-hy-.018,-hy,z-.13,z-.055,'blue',.004)
    for x in np.arange(xl+.13,xr,.17): cyl('rodillo',.024,-hy,hy,'steel','y',(x,0,z-.03),seg=20)
    for x in (xl,xr): cyl('polea',r-.004,-hy+.005,hy-.005,'steel','y',(x,0,z-r),seg=36); cyl('polea-eje',.02,-hy-.05,-hy+.02,'g3','y',(x,0,z-r),seg=20)
    # recorrido: s crece hacia la izquierda desde xr
    L1=xr-xl; L2=r*math.pi/2
    def path(s):
        a=np.clip((s-L1)/r,0,math.pi/2); f=np.maximum(0,s-L1-L2); x=np.where(s<L1,xr-s,xl-r*np.sin(a)-.10*f-.02*np.sin(f*9)); zz=np.where(s<L1,z,z-r+r*np.cos(a)-f); nx=np.where(s<L1,0,-np.sin(a)); nz=np.where(s<L1,1,np.cos(a)); return x,zz,nx,nz
    s=np.linspace(-.02,L1+L2+drop,150)[:,None]; y=np.linspace(-hy+.012,hy-.012,46)[None]
    def tela(t):
        x,zz,nx,nz=path(s); on=(s<L1-.05); up=.10*np.clip((y-(hy-.1))/.09,0,1)**1.5*np.clip((L1-.05-s)/.25,0,1)*np.clip(s/.2,0,1); return np.stack([x+0*y,y+0*x,zz+up],-1)
    g=Grid('tela','cloth',tela); m=g.o.modifiers.new('s','SOLIDIFY'); m.thickness=.006; m.offset=-1; DYN.remove(g)
    w1=waves(22,20,14,0,seed,pu=P); w2=waves(24,64,50,0,seed+1,pu=P); a,b=pool
    s2=np.linspace(xr-b+.03,L1+L2+drop-.02,170)[:,None]; y2=np.linspace(-hy+.03,hy-.06,60)[None]
    def bar(t):
        x,zz,nx,nz=path(s2); q=.65*w1(s2-P*t,y2)+.35*w2(s2-P*t,y2); e=np.minimum(1,np.minimum((y2+hy-.03)/.03,(hy-.06-y2)/.05)); g=np.clip((s2-s2[0])/(.45*(b-a)),0,1); hh=np.maximum(-.004,cake*g*(1+.55*q))*e; return np.stack([x+nx*hh,y2+0*hh,zz+.002+nz*hh],-1)
    Grid('barro-tela',mud,bar)
    # liquido sobre la tela
    w3=waves(14,14,12,2,seed+2); X=np.linspace(a,b,90)[:,None]; Y=np.linspace(-hy+.02,hy-.05,36)[None]; Yc=np.concatenate([Y[:,:1],Y],1); lo=np.array([[1.]+[0]*36])
    ed=np.clip(np.minimum((X-a)/.16,(b-X)/.05),0,1)**.5
    Grid('liquido-tela',liquid,lambda t:np.stack([X+0*Yc,Yc+0*X,np.where(lo>0,z+.004,z+.004+(h+.005*w3(X,Yc,t))*ed)],-1))
    if roll[0] is not None:
        cx,cz,rr=roll; cyl('rollo',rr,-hy+.02,hy-.02,'roll','y',(cx,0,cz),seg=72,bev=.004); cyl('rollo-nucleo',.034,-hy-.05,hy+.04,'steel','y',(cx,0,cz),seg=30)
        for q in np.arange(.05,rr-.01,.014): lathe('rollo-capa',[(q,0),(q+.003,.0016),(q+.006,0)],'roll','-y',(cx,-hy+.02,cz),seg=64)
        for q in (hy+.005,): box('rollo-soporte',cx-.05,cx+.05,q,q+.03,z-.1,cz+.06,'blue',.006)
        prism('rollo-brazo',[(cx-.035,z-.12),(cx+.035,z-.12),(cx+.035,cz+.045),(cx-.035,cz+.045)],-hy-.045,-hy-.02,'blue',bev=.005); cyl('buje',.055,0,.02,'g3','-y',(cx,-hy-.045,cz),seg=30)
        bm=bmesh.new(); yy=hy-.02; A=[(cx-rr*.98,cz-.03),(xr+.05,z-.03),(xr+.02,z+.001)]; V=[(bm.verts.new((p,-yy,c)),bm.verts.new((p,yy,c))) for p,c in A]
        for u,v in zip(V,V[1:]): bm.faces.new((u[0],u[1],v[1],v[0]))
        o=obj(bm,'tela-baja','cloth',0,sharp=60); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.005
def cart(x0,x1,zt,hy=.42,m='navy',fill='barro',h=.1,seed=3,front=True):
    zb=.12; i=.05
    TP=[(x0,-hy,zt),(x1,-hy,zt),(x1,hy,zt),(x0,hy,zt)]; B=[(x0+i,-hy+i,zb),(x1-i,-hy+i,zb),(x1-i,hy-i,zb),(x0+i,hy-i,zb)]
    def side(p): bm=bmesh.new(); bm.faces.new([bm.verts.new(q) for q in p]); o=obj(bm,'carro',m,0); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.01; b=o.modifiers.new('b','BEVEL'); b.width=.002
    for k in range(4): side([TP[k],TP[(k+1)%4],B[(k+1)%4],B[k]]); tube('carro-borde',[TP[k],TP[(k+1)%4]],.013,m,res=4)
    side(B)
    for x in (x0+.13,x1-.13):
        for y in (-hy+.13,hy-.13): cyl('rueda',.05,-.018,.018,'rubber','y',(x,y,.05),seg=28,bev=.005); box('horq',x-.02,x+.02,y-.02,y+.02,.09,.125,'zinc',.003)
    if fill:
        w=waves(20,16,16,0,seed); w2=waves(20,50,50,0,seed+4); X=np.linspace(x0+.02,x1-.02,50)[:,None]; Y=np.linspace(-hy+.02,hy-.02,60)[None]; xc=(x0+x1)/2
        g=Grid('carro-lleno',fill,lambda t:np.stack([X+0*Y,Y+0*X,zt-.07+h*np.exp(-((X-xc)**2/.05+Y**2/.12))+.012*w(X,Y)+.006*w2(X,Y)],-1)); DYN.remove(g)
# ── tambor magnético con finos, rasqueta y canaleta al carro ──────────
def drum(cx,cz,Rr,hy,end,liquid='sucia',lv=None,case=True,feed=None,pour=.30):
    """end=(x,z) donde descarga la canaleta (a la izquierda)"""
    cyl('tambor',Rr,-hy+.01,hy-.02,'stain','y',(cx,0,cz),seg=80,bev=.005); cyl('tambor-eje',.035,-hy-.06,hy+.05,'steel','y',(cx,0,cz),seg=28); cyl('tambor-cubo',.075,.0,.012,'g3','-y',(cx,-hy+.01,cz),seg=36)
    b0=[bolt((0,0,0),'-y',1.1) for _ in range(6)]
    def giro(t):
        for i,o in enumerate(b0): a=i*TAU/6-TAU/6*t; o.location=(cx+Rr*.62*math.cos(a),-hy+.009,cz+Rr*.62*math.sin(a))
    Fn(giro)
    # gira en sentido antihorario visto de frente (+): los finos suben por la derecha y van a la rasqueta
    wa=waves(30,34,34,0,31,pu=math.pi/3); wb=waves(30,70,90,0,32,pu=math.pi/3); th=np.linspace(math.radians(-80),math.radians(150),200)[:,None]; y=np.linspace(-hy+.02,hy-.03,110)[None]
    def fin(t):
        a=th-math.pi/3*t; q=.6*wa(a,y)+.5*wb(a,y); e=np.minimum(1,np.minimum((th-th[0])/.3,(th[-1]-th)/.03+.2))*np.minimum(1,np.minimum((y+hy-.02)/.02,(hy-.03-y)/.03)); r=Rr+np.maximum(-.004,Rr*.040*(q+1.9)*e-.001); return np.stack([cx+r*np.cos(th),y+0*r,cz+r*np.sin(th)],-1)
    Grid('finos-tambor','finos',fin)
    def giro2(t):
        for i,o in enumerate(b0): a=i*TAU/6+TAU/6*t; o.location=(cx+Rr*.62*math.cos(a),-hy+.009,cz+Rr*.62*math.sin(a))
    DYN[-2].f=giro2
    p0=(cx-Rr*.86,cz+Rr*.52); A=np.array(p0); B=np.array(end); L=np.linalg.norm(B-A); u=(B-A)/L; n=np.array([u[1],-u[0]]); n=n if n[1]>0 else -n
    prism('canaleta',[tuple(A),tuple(B),tuple(B-n*.012),tuple(A-n*.012)],-hy+.03,hy-.03,'stain',bev=.002)
    for s in (1,): prism('canaleta-borde',[tuple(A),tuple(B),tuple(B+n*.09),tuple(A+n*.09)],s*(hy-.03),s*(hy-.03)+.01,'blue',bev=.002)
    P=.24; wc=waves(28,60,30,0,33,pu=P); wd=waves(28,150,110,0,34,pu=P); d=np.linspace(0,L,100)[:,None]; y2=np.linspace(-hy+.04,hy-.05,100)[None]
    def can(t): q=.6*wc(d-P*t,y2)+.5*wd(d-P*t,y2); e=np.minimum(1,np.minimum((y2+hy-.04)/.04,(hy-.05-y2)/.04)); h=np.maximum(-.004,.014*(q+.1)*e); return np.stack([A[0]+u[0]*d+n[0]*h,y2+0*h,A[1]+u[1]*d+n[1]*h],-1)
    Grid('finos-canaleta','finos',can)
    q=np.random.RandomState(8); m=90; dd=q.uniform(0,.42,m); yy=q.uniform(-hy+.06,hy-.06,m); k=q.uniform(.006,.012,m)
    Blobs('finos-caen','finos',lambda t:(np.stack([B[0]+.0+u[0]*.1*((dd/.42+t)%1),yy,B[1]-.42*((dd/.42+t)%1)**1.6],-1),k[:,None]*np.array([[1.3,1,1]])))
def sheet(x0,z0,x1,z1,hy,m='semil',seed=6,thick=.012,k=4,taper=.05):
    """cortina de liquido que cae de (x0,z0) a (x1,z1)"""
    w=waves(16,11,2.2,k,seed); w2=waves(12,26,3,k,seed+1); f=np.linspace(0,1,24)[:,None]; j=np.linspace(-1,1,80)[None]
    def fn(t): y=j*hy*(1-taper*f); q=w(y,f*3-0,t)+.5*w2(y,f*3,t); return np.stack([x0+(x1-x0)*np.sqrt(f)+.010*q*f+0*y,y+0*f,z0-(z0-z1)*f**1.25+0*y],-1)
    g=Grid('cortina',m,fn); s=g.o.modifiers.new('s','SOLIDIFY'); s.thickness=thick
# ── disco recuperador de aceite ────────────────────────────────────────
def disc(cx,cz,Rr,y0,lv,end,can=None):
    cyl('disco',Rr,-.006,.006,'stain','y',(cx,y0,cz),seg=128,bev=.001); cyl('disco-buje',.055,-.05,.05,'steel','y',(cx,y0,cz),seg=32)
    b0=[bolt((0,0,0),'-y',1.2) for _ in range(6)]
    Fn(lambda t:[o.__setattr__('location',(cx+.10*math.cos(i*TAU/6-TAU/6*t),y0-.007,cz+.10*math.sin(i*TAU/6-TAU/6*t))) for i,o in enumerate(b0)])
    wa=waves(24,14,20,0,41,pu=math.pi/3); th=np.linspace(math.radians(-155),math.radians(12),150)[:,None]; r=np.linspace(Rr*.42,Rr*.995,50)[None]
    # gira horario: el aceite sube por la izquierda; la rasqueta esta a la derecha arriba
    th=np.linspace(math.radians(215),math.radians(20),190)[:,None]
    def dis(t):
        q=wa(th+math.pi/3*t,r*1.); h=np.clip(.0022*(.45*q+1.6)*np.minimum(1,(r-r[0,0])/.03+.0)*np.minimum(1,(th-th[-1])/.05),-.002,.007); return np.stack([cx+r*np.cos(th),y0-.0065-h,cz+r*np.sin(th)],-1)
    Grid('aceite-disco','aceited',dis)
    a=math.radians(18); s0=(cx+Rr*.38*math.cos(a),cz+Rr*.38*math.sin(a)+.01); 
    prism('rasqueta',[s0,(end[0],end[1]+.045),(end[0],end[1]+.030),(s0[0],s0[1]-.016)],y0-.05,y0-.010,'white',bev=.001)
    prism('canal-aceite',[(s0[0],s0[1]-.02),(end[0],end[1]+.02),(end[0],end[1]),(s0[0],s0[1]-.04)],y0-.085,y0-.012,'blue',bev=.002)
    wq=waves(16,40,40,0,42,pu=.2); f=np.linspace(0,1,60)[:,None]; yy=np.linspace(y0-.078,y0-.02,14)[None]; LL=math.hypot(end[0]-s0[0],end[1]-s0[1])
    Grid('aceite-canal','aceite',lambda t:np.stack([s0[0]+(end[0]-s0[0])*f+0*yy,yy+0*f,s0[1]-.012+(end[1]+.028-s0[1])*f+.004*wq(f*LL-.2*t,yy)],-1))
    if can:
        x,zb,zt,rr=can; lathe('bidon',[(0,zb),(rr-.01,zb),(rr,zb+.015),(rr,zt),(rr-.008,zt),(rr-.008,zb+.02),(0,zb+.02)],'white','z',(x,y0-.05,0),seg=56,sharp=30); cyl('bidon-aceite',rr-.01,zt-.06,zt-.05,'aceite','z',(x,y0-.05,0),seg=48,bev=0)
        q=np.random.RandomState(4); f0=np.linspace(0,1,14,endpoint=False); Streaks('gota-aceite','aceite',lambda t:np.stack([np.full(14,end[0]+.012),np.full(14,y0-.05),end[1]+.01-(end[1]-zt+.06)*((f0+2*t)%1)**1.4],-1),np.tile([[0,0,1.]],(14,1)),.010,.03)
def film(x0,x1,y0,y1,lv,c,seed=9,amt=1.0):
    w=waves(26,11,11,1,seed); X=np.linspace(x0,x1,150)[:,None]; Y=np.linspace(y0,y1,80)[None]
    def fn(t): d=np.hypot(X-c[0],(Y-c[1])*1.2); q=.38*w(X,Y,t)+amt-1.5*sm_(d,.16,.80); e=np.minimum(1,np.minimum(np.minimum((X-x0),(x1-X)),np.minimum(Y-y0,y1-Y))/.05); return np.stack([X+0*Y,Y+0*X,lv+np.where(e<.3,-.02,np.clip(q*.02,-.016,.011))],-1)
    Grid('film-aceite','aceite',fn)
def pump(x,z,y,s=1,ax='x'):
    lathe('voluta',[(0,-.07*s),(.09*s,-.07*s),(.12*s,-.055*s),(.165*s,-.04*s),(.175*s,0),(.165*s,.04*s),(.13*s,.05*s),(.13*s,.09*s),(.10*s,.16*s),(0,.16*s)],'navyblue',ax,(x,y,z),seg=56,bev=0)
    motor('bomba',(x+.16*s,y,z),ax,.15*s,.42*s,'motorblue',28); box('bomba-base',x-.1*s,x+.55*s,y-.14*s,y+.14*s,z-.24*s,z-.16*s,'blue',.004)
def setup(w,h,spp,border=None):
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.04; c.adaptive_min_samples=5; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_prefilter='FAST'
    c.max_bounces=5; c.diffuse_bounces=2; c.glossy_bounces=2; c.transmission_bounces=2; c.transparent_max_bounces=9; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=3; c.seed=3; c.use_light_tree=False
    r=s.render; r.film_transparent=True; r.resolution_x=w; r.resolution_y=h; r.use_persistent_data=True; r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGBA'; r.image_settings.compression=30
    s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - High Contrast'; s.view_settings.exposure=.25
    r.use_border=bool(border); r.use_crop_to_border=False
    if border: r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=border[0],border[1],1-border[3],1-border[2]
def start():
    DYN.clear(); reset(); lib._cache.clear(); M.clear(); lib.COL=bpy.context.scene.collection; mats(); floor(); lights()
def frame(t,out):
    for d in DYN: d.up(t)
    bpy.context.scene.render.filepath=out; bpy.ops.render.render(write_still=True)
