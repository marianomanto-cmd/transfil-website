import sys,os,time,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); AQUI=os.path.dirname(os.path.abspath(__file__))
import numpy as np, bpy, math, lib, central as C
from lib import *
from mathutils import Vector
C.SZ=1.46; LV=1.08; BZ=C.BZ; BX0=C.BX0; BX1=C.BX1; BY=C.BY; TZ1=C.TZ1; ZM=2.13
TAU=2*math.pi; LOOP=2.0
sm=lambda a,b,x:(lambda k:k*k*(3-2*k))(min(1,max(0,(x-a)/(b-a))))
R=np.random.RandomState(5)
DYN=[]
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
    return lambda U,V,t=0: sum(w*np.sin(u*U+v*V+TAU*c*t/LOOP+p) for u,v,c,p,w in a)/q
def rm(*names):
    for o in list(D.objects):
        if o.name.split('.')[0] in names: D.objects.remove(o)
def setmat(name,m):
    for o in D.objects:
        if o.name.split('.')[0]==name: o.data=o.data.copy(); o.data.materials.clear(); o.data.materials.append(M[m])

# ── proceso ─────────────────────────────────────────────
ADV0,ADV1=31.5,36.5
def rise(t): return sm(26.8,ADV0,t)-sm(ADV0,ADV1+1,t)
def adv(t): return .95*sm(ADV0,ADV1,t)
def flows():
    # cortina de soluble sin finos hacia la tela
    Y=.80; w1=waves(14,9,2.5,3,1); f=np.linspace(0,1,20)[:,None]; j=np.linspace(-1,1,90)[None]
    def cort(t):
        y=j*(Y-.08)*(1-.08*f); q=w1(y,f*3,t); x=-1.50+.13*np.sqrt(f)+.011*q*f; z=ZM-.17-(ZM-.17-BZ-.03)*f**1.25
        return np.stack([x+0*y,y+0*x,z+0*y],-1)
    g=Grid('cortina','sheet',cort); m=g.o.modifiers.new('s','SOLIDIFY'); m.thickness=.008
    # barro ya seco sobre la tela que sale, sigue el recorrido hasta el carro
    L1=-1.75-BX0; 
    def path(s):
        x=np.where(s<L1,-1.75-s,0); z=np.where(s<L1,BZ+.004-.02*np.clip((x-BX0-.05)/.5,0,1),0.); nx=np.zeros_like(s); nz=np.ones_like(s)
        a=(s-L1)/.078; k=(s>=L1)&(a<=math.pi/2); x=np.where(k,BX0-.078*np.sin(a),x); z=np.where(k,BZ-.075+.078*np.cos(a),z); nx=np.where(k,-np.sin(a),nx); nz=np.where(k,np.cos(a),nz)
        f=(s-L1-.078*math.pi/2)/.80; k=a>math.pi/2; x=np.where(k,BX0-.078-.10*f-.05*np.sin(f*3),x); z=np.where(k,BZ-.075-f*.78,z); nx=np.where(k,-1,nx); nz=np.where(k,.12,nz); return x,z,nx,nz
    w2=waves(26,16,16,0,2); w3=waves(20,60,60,0,3); s=np.linspace(.0,L1+.12+.78,150)[:,None]; yy=np.linspace(-(BY-.17),BY-.17,60)[None]
    def seco(t):
        d=adv(t)+.004*0; x,z,nx,nz=path(s); q=w2(s-d,yy)*.7+w3(s-d,yy)*.3; e=np.minimum(1,np.minimum((yy+BY-.17)/.07,(BY-.17-yy)/.07))*np.minimum(1,s/.1)
        h=np.maximum(-.005,.017+.011*q)*e-.003*(1-e); return np.stack([x+nx*h,yy+0*h,z+nz*h],-1)
    Grid('barro-seco','sludge',seco)
    # barro que se va reteniendo bajo el soluble
    w=BY-.075; xs=np.linspace(-2.05,BX1-.05,130)[:,None]; v=np.concatenate([[-w-.004,-w-.004],np.linspace(-w,w,40)])[None]; top=np.array([0]+[1]*41)[None]; w4=waves(24,26,20,0,4)
    def ret(t):
        d=adv(t); A=.005+.019*sm(24,ADV0,t)
        e=np.clip((BX1-.10-d-xs)/.22,0,1); th=A*e*(1+.35*w4(xs+d,v))+.0035*sm(ADV0+1,41,t); return np.stack([xs+0*v,v+0*xs,BZ-.012+np.maximum(0,th)*top+0*xs],-1)
    Grid('barro-retenido','sludge',ret)
    po=D.objects['soluble-sobre-tela']; z0,h0=BZ-.011,.073; fl=D.objects['flotante']; fz=fl.location.z
    def pool(t): h=h0+.062*rise(t); po.scale.z=h/.074; po.location.z=z0+h/2; fl.location.z=fz+.062*rise(t)
    Fn(pool)
def finos(cut):
    """tambor: finos pegados; canaleta: finos que bajan"""
    cx,cz,Rr,Y=-2.72,ZM+.27,.17,.80
    # patron con periodo 60 grados; 30 grados/s
    wa=waves(30,60,34,0,11,pu=math.pi/3); wb=waves(30,150,110,0,12,pu=math.pi/3); th=np.linspace(math.radians(-75),math.radians(148),200)[:,None]; yy=np.linspace(-Y+.05,Y-.05,150)[None]
    def tam(t):
        a=th-math.pi/6*t; q=wa(a,yy)*.6+wb(a,yy)*.5; e=np.minimum(1,np.minimum((th-th[0])/.25,(th[-1]-th)/.02+.2))*np.minimum(1,np.minimum((yy+Y-.05)/.04,(Y-.05-yy)/.04))
        r=Rr+np.maximum(-.004,.0065*(q+.75)*e-.001); return np.stack([cx+r*np.cos(th),yy+0*r,cz+r*np.sin(th)],-1)
    Grid('finos-tambor','finos',tam)
    ax,az,bx,bz=cx-.17,cz+.049,-3.84,1.764; L=math.hypot(bx-ax,bz-az); u=np.array([(bx-ax)/L,(bz-az)/L]); n=np.array([u[1],-u[0]]); n=n if n[1]>0 else -n
    wc=waves(30,60,26,0,13,pu=.3); wd=waves(30,190,150,0,14,pu=.3); d=np.linspace(0,L,130)[:,None]; y2=np.linspace(-Y+.08,Y-.08,150)[None]
    def can(t):
        q=wc(d-.15*t,y2)*.6+wd(d-.15*t,y2)*.5; e=np.minimum(1,np.minimum((y2+Y-.08)/.06,(Y-.08-y2)/.06)); h=np.maximum(-.004,.0075*(q-.12)*e); return np.stack([ax+u[0]*d+n[0]*h,y2+0*h,az+u[1]*d+n[1]*h],-1)
    Grid('finos-canaleta','finos',can)
    N=300; d0=np.concatenate([R.uniform(0,.3,N)]*4); d0=d0+np.repeat(np.arange(4)*.3,N); y0=np.tile(R.uniform(-Y+.1,Y-.1,N),4); k0=np.tile(R.uniform(.0028,.006,N),4)
    def gr(t):
        q=(d0+.15*t)%1.2; over=np.maximum(0,q-L); c=np.stack([ax+u[0]*q,y0,az+u[1]*q-over*6+.003],-1); return c,k0[:,None]*np.array([[1.3,1,.8]])
    Blobs('finos-granos','finos',gr)
def gotas(xa=-2.25,xb=.3):
    n=1000; x=np.stack([xa+.235*np.round((R.uniform(xa,xb,n)-xa)/.235)+R.normal(0,.035,n) for _ in range(4)]); y=R.uniform(-.74,.70,(4,n)); f0=R.uniform(0,1,n); r=R.uniform(.0026,.0050,n); idx=np.arange(n); z0=BZ-.09
    def g(t):
        c=f0+2*t; k=np.floor(c).astype(int)%4; f=c%1; X=x[k,idx]; f=f**1.5; return np.stack([X,y[k,idx],z0-(z0-LV)*f],-1),np.stack([r,r,.010+.030*f],-1)
    Blobs('gotas','drop',g)
    # ondas donde pegan las gotas
    m=60; X=R.uniform(xa,xb,m); Yy=R.uniform(-.98,.7,m); p0=R.uniform(0,1,m); a=np.linspace(0,TAU,25)
def aceite():
    SX,SY,SZ=C.SX,C.SY,C.SZ
    w=waves(30,9,9,1,21); x=np.linspace(.15,2.43,230)[:,None]; y=np.linspace(-1.005,.95,170)[None]
    def film(t):
        dd=np.hypot(x-SX,(y-SY)*1.3); q=w(x,y,t)*.55+.95-1.15*sm_(dd,.45,1.7)-.9*np.exp(-((x-SX+.25)**2/.09+(y-SY)**2/.01)); q=q+.12*np.sin(9*x+3*y); h=np.clip(q*.02,-.006,.0055); return np.stack([x+0*y,y+0*x,LV+h],-1)
    Grid('film-aceite','oil',film)
    # aceite adherido al disco: sube del bano hasta la rasqueta (gira en sentido antihorario visto de frente)
    wa=waves(26,26,30,0,22,pu=math.pi/3); th=np.linspace(math.radians(-150),math.radians(-20),150)[:,None]; r=np.linspace(.10,.528,60)[None]
    for s in (-1,1):
        def dis(t,s=s):
            q=wa(th-math.pi/6*t,r*1.); e=np.minimum(1,(.528-r)/.02+.3); h=np.clip(.0035*(q+1.0)*e,-.002,.005); h=np.where(SZ+r*np.sin(th)>SZ-.03,-.002,h); return np.stack([SX+r*np.cos(th),SY+s*(.0045+h),SZ+r*np.sin(th)],-1)
        Grid('aceite-disco','oil',dis)
    e0,e1=(SX+.05,SZ+.012),(SX+.61,TZ1+.035); wq=waves(18,60,60,0,23,pu=.2); f=np.linspace(0,1,90)[:,None]; yy=np.linspace(-.075,.075,16)[None]
    def cana(t):
        h=.004*wq(f*.56-.1*t,yy); return np.stack([e0[0]+(e1[0]-e0[0])*f+0*yy,SY+yy+0*f,e0[1]+(e1[1]-e0[1])*f+.004+h],-1)
    Grid('aceite-corre','oil',cana)
def sm_(x,a,b): k=np.clip((x-a)/(b-a),0,1); return k*k*(3-2*k)
def liquid_anim():
    ns=[]
    for m in ('clean','dirtyliq','oil'):
        for n in M[m].node_tree.nodes:
            if n.type=='TEX_NOISE': n.noise_dimensions='4D'; ns.append(n)
    Fn(lambda t:[n.inputs['W'].__setattr__('default_value',t*.45) for n in ns])
def build(mode):
    DYN.clear(); reset(); lib._cache.clear(); M.clear(); lib.COL=bpy.context.scene.collection; C.materials()
    C.hall(); C.skid(); cut={'f02':(-2.35,.35),'f03':(1.02,2.42)}.get(mode)
    C.tank(cut,LV); C.belt((-1.40,.36) if mode=='f02' else None); C.rollo(); C.magnetic(mode=='f01'); C.bin_(); C.skimmer(); C.pumps(); C.exchanger(); C.bags(); C.cabinet(); C.cabling(); C.lights()
    rm('barro','cortina','finos','finos-capa','aceite-canaleta'); 
    for o in D.objects:
        if o.name.startswith('nivel-flotante'): o.location.z=LV+.02
    flows(); finos(mode=='f01'); aceite(); liquid_anim()
    if mode=='f02': gotas()
    if mode=='f01':
        setmat('atenuador','ghost'); hz=ZM+.345; a0=hz+.565; t=.012
        lathe('atenuador-soluble',[(0,a0),(.10-t,a0),(.10-t,a0+.06),(.52-t,a0+.40),(.52-t,a0+.66),(0,a0+.655)],'dirtyliq','z',(-2.02,0,0),seg=72); rm('atenuador-liquido')
        lathe('atenuador-aro',[(.515,a0+.86),(.555,a0+.86),(.555,a0+.872),(.515,a0+.872)],'blue','z',(-2.02,0,0),seg=96,closed=True)
        prism('mag-soluble',[(-2.60,ZM+.03),(-1.79,ZM+.03),(-1.76,ZM+.15),(-2.62,ZM+.17)],-.785,.78,'dirtyliq',bev=0)
        for o in D.objects:
            if o.name.startswith('canaleta-borde') and o.data.vertices[0].co.y<0: o.data=o.data.copy(); o.data.materials.clear(); o.data.materials.append(M['ghost'])
        for o in list(D.objects):
            n=o.name.split('.')[0]; v=o.matrix_world.translation if o.parent else o.location
            if (n.startswith(('reductor','mr-','brida-motor')) or (n=='boltzinc' or n=='bolt')) and v.x<-2.0 and v.y<-.80 and 2.2<v.z<2.6: D.objects.remove(o)
            elif n=='mr-aletas' and o.data.vertices[0].co.x<-2 and o.data.vertices[0].co.z>2.2: D.objects.remove(o)
            elif n=='mag-chapa':
                c=[w.co.x for w in o.data.vertices]
                if min(c)>-2.51 and max(c)<-2.29: o.data=o.data.copy(); o.data.materials.clear(); o.data.materials.append(M['ghost']); o.modifiers.clear()
    if mode=='f03':
        rm('band-b','band-c','band-r','band-v'); setmat('tapa','ghost')
        for o in list(D.objects):
            if o.name.startswith('bolt') and .9<o.location.x<2.45 and abs(o.location.z-TZ1-.006)<.004: D.objects.remove(o)
        for o in list(D.objects):
            if o.name.startswith('manija') and o.type=='CURVE' and o.data.splines[0].points[0].co.x>1 and o.data.splines[0].points[0].co.x<2.4 and abs(o.data.splines[0].points[0].co.z-TZ1-.006)<.01: D.objects.remove(o)
        M['clean'].node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.55
        b=M['clean'].node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(.2,.65,.9,1); b.inputs['Emission Strength'].default_value=.16
        l=D.lights.new('cuba','AREA'); l.shape='RECTANGLE'; l.size=1.2; l.size_y=.5; l.energy=26; o=D.objects.new('cuba',l); lib.COL.objects.link(o); o.location=(1.7,.2,TZ1-.03); o.visible_camera=False
    if mode=='f04':
        setmat('filtro-cuerpo','ghost')
        for x in C.FX:
            b=.60; lathe('bolsa',[(0,b+.10),(.09,b+.11),(.118,b+.17),(.122,b+1.10),(.112,b+1.10),(.110,b+.18),(0,b+.13)],'cloth','z',(x,C.FY,0),seg=60)
            for z in (b+.3,b+.5,b+.7,b+.9): lathe('canasto',[(.124,z-.004),(.128,z),(.124,z+.004)],'stain','z',(x,C.FY,0),seg=60)
            lathe('filtro-soluble',[(0,b+.01),(.158,b+.01),(.158,b+1.10),(0,b+1.10)],'agua','z',(x,C.FY,0),seg=60)
def extra_mats():
    b=M['oil'].node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=srgb('#5e3408'); b.inputs['Roughness'].default_value=.16; b.inputs['Coat Weight'].default_value=.15; b.inputs['Specular IOR Level'].default_value=.25; b.inputs['Emission Color'].default_value=(.22,.09,.015,1); b.inputs['Emission Strength'].default_value=.2
    m=mat('agua','#8fd8f4',.05); nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Alpha'].default_value=.22
_om=C.materials
def _mats(): _om(); extra_mats()
C.materials=_mats

# ── camara ──────────────────────────────────────────────
CH=[('intro',0,8),('f01',8,24),('f02',24,41),('f03',41,55),('f04',55,71),('outro',71,81)]; TR=2.6
P={'i0':((-7.4,-9.4,2.7),(.2,0,1.45),33),'full':((-2.9,-12.2,3.6),(1.36,0,1.36),36),
 'f01':((-4.7,-6.7,3.95),(-2.45,0,1.98),32),'f02':((.75,-5.3,2.95),(-.93,-.1,1.42),40),'f03':((2.95,-4.1,3.05),(1.74,-.50,1.24),40),
 'f04':((3.7,-5.9,2.5),(4.25,0,1.02),38),'f04b':((6.3,-6.4,2.6),(5.75,0,1.22),36),'out':((5.0,-12.6,4.4),(1.75,0,1.45),34)}
ease=lambda x:4*x**3 if x<.5 else 1-(-2*x+2)**3/2
SEG=[(0,8,'i0','full','sine'),(8,10.6,'full','f01','e'),(24,26.6,'f01','f02','e'),(41,43.6,'f02','f03','e'),(55,57.6,'f03','f04','e'),(62.4,64.6,'f04','f04b','e'),(71,73.6,'f04b','out','e')]
def pose(t):
    last=P['i0']
    for a,b,k0,k1,e in SEG:
        if t<a: break
        k=min(1,(t-a)/(b-a)); k=-(math.cos(math.pi*k)-1)/2 if e=='sine' else ease(k); A,B=P[k0],P[k1]
        last=tuple(tuple(np.array(A[i])+(np.array(B[i])-np.array(A[i]))*k) if i<2 else A[2]+(B[2]-A[2])*k for i in range(3))
    return last
def setcam(p,t,l):
    c=bpy.context.scene.camera or C.camera(p,t,l); c.location=p; c.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); c.data.lens=l; return c
def setup(w,spp,border=None):
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.04; c.adaptive_min_samples=8; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_prefilter='FAST'
    c.max_bounces=5; c.diffuse_bounces=2; c.glossy_bounces=2; c.transmission_bounces=3; c.transparent_max_bounces=10; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=3; c.seed=3; c.use_light_tree=False
    r=s.render; r.resolution_x=w; r.resolution_y=w*9//16; r.use_persistent_data=True; r.image_settings.file_format='PNG'; r.image_settings.compression=30
    s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - High Contrast'; s.view_settings.exposure=.3
    r.use_border=bool(border); r.use_crop_to_border=False
    if border: r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=border[0],border[1],1-border[3],1-border[2]
def frozen(t):
    """en los vuelos el proceso queda quieto: los intermedios salen por profundidad"""
    return 0. if t<=8 else 24. if t<30 and t>=24 else 8. if t<=10.7 else 41. if t<50 else 55. if t<60 else 71.
def shot(t,out,cam=None,fz=False):
    for d in DYN: d.up(frozen(t) if fz else t)
    setcam(*(cam or pose(t))); bpy.context.scene.render.filepath=out; bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    mode,ts,w,spp=sys.argv[1],[float(x) for x in sys.argv[2].split(',')],int(sys.argv[3]),int(sys.argv[4]); t0=time.time(); build(mode); setup(w,spp); print('build',time.time()-t0,flush=True)
    for t in ts:
        t0=time.time(); shot(t,f'{AQUI}/out/test_{mode}_{t:g}.png'); print('T',mode,t,round(time.time()-t0,1),flush=True)
