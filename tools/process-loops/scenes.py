import sys,time,kit; from kit import *
SC={}
def scene(f): SC[f.__name__]=f; return f
@scene
def modulo():
    """02 Filtración: separador magnético, filtro de banda, skimmer"""
    hy=.5; tank(-1.42,1.75,.14,.98,.70,hy); foot((-.0,),.14,hy)
    band(-1.66,.55,1.22,.46,pool=(-.62,.46),drop=.46,roll=(.80,1.62,.23)); 
    for x in (-1.2,.5): box('col',x-.03,x+.03,hy-.04,hy+.02,.98,1.12,'blue',.004); box('col',x-.03,x+.03,-hy,-hy+.05,.98,1.10,'blue',.004)
    # separador magnetico
    cx,cz,Rr=-.86,1.93,.23; Y=.40
    side=[(-1.05,1.62),(-.50,1.62),(-.38,1.80),(-.38,2.10),(-.62,2.28),(-1.18,2.28),(-1.18,2.06)]
    prism('mag-atras',side,Y,Y+.02,'blue',bev=.004)
    def pl(a,b,m='blue'):
        bm=bmesh.new(); v=[bm.verts.new(c) for c in ((a[0],-Y,a[1]),(b[0],-Y,b[1]),(b[0],Y,b[1]),(a[0],Y,a[1]))]; bm.faces.new(v); o=obj(bm,'mag-chapa',m,0); q=o.modifiers.new('s','SOLIDIFY'); q.thickness=.014; q.offset=0
    for a,b in ((side[0],side[1]),(side[1],(-.42,1.74)),(side[3],side[4]),(side[4],side[5]),(side[5],side[6]),(side[2],side[3])): pl(a,b)
    pl((-1.05,1.62),(-1.10,1.80))
    prism('mag-liquido',[(-1.045,1.632),(-.505,1.632),(-.42,1.745),(-.44,1.80),(-1.09,1.80)],-Y+.004,Y-.004,'sucia',bev=0)
    drum(cx,cz,Rr,Y,(-1.86,1.36))
    sheet(-.42,1.775,-.20,1.29,Y-.03,'semil'); prism('labio',[(-.44,1.735),(-.36,1.725),(-.36,1.74),(-.44,1.752)],-Y,Y,'blue',bev=.002)
    for x in (-1.10,-.46): box('mag-col',x-.028,x+.028,Y-.01,Y+.05,1.4,1.66,'blue',.004)
    # entrada
    rp=.10; pts=[(-3.2,0,2.56),(-.62,0,2.56),(-.62,0,2.28)]
    tube('entrada-vidrio',pts,rp,'ghost',R=.2,res=14); fluidpipe(pts,rp*.88,'sucia','gotas',R=.2,n=110)
    for x in (-1.75,): flange((x,0,2.56),'x',rp,'blue',8)
    flange((-.62,0,2.30),'z',rp,'blue',8,pair=False)
    rain(70,-.68,-.55,-.07,.07,2.28,1.82,'gotas',(.010,.018),(.04,.08),3)
    rain(420,-.62,.46,-.44,.40,1.15,.70,k=3,xs=np.arange(-.60,.46,.085))
    # skimmer
    disc(1.22,.92,.37,-.30,.70,(1.80,.99),(1.93,.42,.80,.10)); film(.62,1.72,-.49,.46,.70,(1.2,-.25))
    prism('disc-soporte',[(1.17,.98),(1.27,.98),(1.27,1.0),(1.17,1.0)],-.28,.48,'blue',bev=.002) if 0 else None
    gearmotor((1.22,-.12,.92+.0),1.0,'z','y') if 0 else motor('mot-disco',(1.22,-.24,.92),'y',.09,.30,'motorblue',20)
    box('disco-puente',1.19,1.25,-.22,.49,.99,1.03,'blue',.004); box('disco-colgante',1.16,1.28,-.02,.02,.90,1.0,'blue',.004)
    box('bidon-mesa',1.80,2.06,-.48,-.20,.38,.415,'blue',.004); box('bidon-brazo',1.75,1.82,-.38,-.30,.30,.38,'blue',.004)
    # salida
    pts=[(1.75,.05,.27),(3.2,.05,.27)]; tube('salida-vidrio',pts,rp,'ghost',res=14); fluidpipe(pts,rp*.88,'agua',None); flange((1.79,.05,.27),'x',rp,'blue',8)
    cart(-2.32,-1.52,.80,.50,h=.13)
    return dict(az=14,el=17,c=(-.10,0,1.37),w=5.0,asp=16/9)
def fluidpipe(pts,r,m,grains=None,R=None,n=80,seed=12,V=.55,gr=(.008,.018)):
    tube('fluido',pts,r,m,R=R,res=14)
    if grains:
        q,s=polyline(pts,R); L=s[-1]; g=np.random.RandomState(seed); K=int(math.ceil(L/V)); s0=g.uniform(0,V,n); a=g.uniform(0,TAU,n); rr=r*np.sqrt(g.uniform(.2,1,n))*1.0; k=g.uniform(*gr,n); s0=np.concatenate([s0+i*V for i in range(K)]); a=np.tile(a,K); rr=np.tile(rr,K); k=np.tile(k,K)
        def fn(t):
            u=np.minimum(s0+V*t,L-.001); p=np.stack([np.interp(u,s,q[:,i]) for i in range(3)],-1); d=np.stack([np.interp(u+.01,s,q[:,i]) for i in range(3)],-1)-p+1e-9; d/=np.linalg.norm(d,axis=1)[:,None]; y=np.array([[0,1.,0]]); w=np.cross(d,y); return p+(y*np.cos(a)[:,None]+w*np.sin(a)[:,None])*rr[:,None],np.where(s0+V*t>L-.01,0,k)[:,None]*np.array([[1.2,1,1]])
        Blobs('granos',grains,fn)

def cano(sucio):
    """01 y 03: el mismo tramo de caño visto de cerca; sólo cambia el fluido"""
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1); bm.verts.ensure_lookup_table(); kit._ico=(np.array([v.co[:] for v in bm.verts]),np.array([[v.index for v in f.verts] for f in bm.faces])); bm.free()
    ES=kit._ico; w0=waves(8,3.2,3.2,0,55); vv,ff=ES; RG=(vv*(1+.13*np.clip(w0(vv[:,0]+.7*vv[:,2],vv[:,1]-.6*vv[:,2]),-1.6,1.6))[:,None],ff)
    rp=.62; L=4.0; z=1.5; q=np.random.RandomState(21)
    fondo=np.linspace(0,TAU,73)[None]; xx=np.array([[-L],[L]]); g=Grid('fluido','fsucio' if sucio else 'flimpio',lambda t:np.stack([xx+0*fondo,rp*.97*np.cos(fondo)*np.where(np.cos(fondo)<0,.06,1)+0*xx,z+rp*.97*np.sin(fondo)+0*xx],-1)); DYN.remove(g)
    N0=[n for n in M['fsucio' if sucio else 'flimpio'].node_tree.nodes if n.name.startswith('MOV')]; Fn(lambda t:[n.inputs[1].__setattr__('default_value',(-n['V']*(t-n['o']),0,0)) for n in N0]+[n.outputs[0].__setattr__('default_value',t) for n in M['fsucio' if sucio else 'flimpio'].node_tree.nodes if n.name=='PESO'])
    tube('vidrio',[(-L,0,z),(L,0,z)],rp,'vid',res=24,caps=False)
    for x in (-.98,.98):
        lathe('aro',[(rp+.002,-.045),(rp+.10,-.045),(rp+.10,.045),(rp+.002,.045)],'blue','x',(x,0,z),seg=96,bev=.008,closed=True); lathe('aro',[(rp+.002,-.045),(rp+.10,-.045),(rp+.10,.045),(rp+.002,.045)],'blue','x',(x+.105*(1 if x>0 else -1),0,z),seg=96,bev=.008,closed=True); cyl('junta',rp+.09,-.012,.012,'rubber','x',(x+.052*(1 if x>0 else -1),0,z),seg=90,bev=0)
        for i in range(12): a=(i+.5)*TAU/12; bolt((x+(.155 if x>0 else .045),(rp+.055)*math.cos(a),z+(rp+.055)*math.sin(a)),'x',1.9); bolt((x-(.045 if x>0 else .155),(rp+.055)*math.cos(a),z+(rp+.055)*math.sin(a)),'-x',1.9)
    def track(n,V,seed,rmax=.90,front=True):
        g=np.random.RandomState(seed); K=int(math.ceil(2*L/V))+1; u=g.uniform(0,V,n); rr=rp*rmax*np.sqrt(g.uniform(0,1,n)); a=g.uniform(0,TAU,n); y=rr*np.cos(a); zz=rr*np.sin(a); y=-np.abs(y) if front else y
        i=np.repeat(np.arange(K),n); return np.tile(u,K)-L+(i-1)*V+0,np.tile(y,K),np.tile(zz,K),g
    if sucio:
        # finos oscuros, viruta metálica y gotas de aceite, a distintas velocidades y con turbulencia
        for n,V,m,k,sd,wob in ((300,2.75,'finos',(.007,.015),1,.03),(170,2.45,'barrot',(.011,.027),2,.045),(20,2.6,'aceitog',(.018,.038),3,.03)):
            kit._ico=ES if m=='aceitog' else RG
            x,y,zz,g=track(n,V,sd); N=len(x)//n; kk=np.tile(g.uniform(*k,n),N); f1=np.tile(g.uniform(0,TAU,n),N); f2=np.tile(g.uniform(0,TAU,n),N); sh=np.tile(g.uniform(.7,1.5,(n,3)),(N,1)) if m!='aceitog' else np.array([[1.15,1,1]])
            Blobs('grano',m,lambda t,x=x,y=y,zz=zz,V=V,kk=kk,f1=f1,f2=f2,wob=wob,sh=sh:(np.stack([x+V*t+wob*np.sin(TAU*t+f1),y,z+zz+wob*np.sin(TAU*t+f2)],-1),kk[:,None]*sh))
        rizos(46,2.6,4,lambda n:track(n,2.6,4,.80),z)
    else:
        # flujo parejo: hilos rectos y paralelos, a una sola velocidad
        V=2.6; n=26; g=np.random.RandomState(5); lev=np.linspace(-.78,.78,9); X=[];Y=[];Z=[];LL=[]
        for i,l in enumerate(lev):
            for j in range(3): X.append((i*.37+j/3+.06*math.sin(i*2.1+j*1.7))%1*V); Z.append(l*rp*.92); Y.append(-math.sqrt(max(0,(.9*rp)**2-(l*rp*.92)**2))*.8); LL.append(.26)
        K=6; m=len(X); X=np.concatenate([np.array(X)-L+(i-1)*V for i in range(K)]); Y=np.tile(Y,K); Z=np.tile(Z,K); LL=np.tile(LL,K)
        Streaks('hilo','hilo',lambda t:np.stack([X+V*t,Y,z+Z],-1),np.tile([[1.,0,0]],(len(X),1)),.0075,LL)
    for x in (-1.0,1.0):
        prism('cuna',[(-.42,.06),(.42,.06),(.42,.20),(.30,.52),(-.30,.52),(-.42,.20)],x-.06,x+.06,'g1','yz',bev=.01) if 0 else None
    return dict(az=0,el=9,c=(0,0,z),w=2.38,asp=1.4)
def curl(seed,turns=2.2,r=.05,p=.030,w=.012):
    g=np.random.RandomState(seed); n=int(turns*16); a=np.linspace(0,turns*TAU,n); rr=r*(1+.25*np.linspace(0,1,n)); P=np.stack([rr*np.cos(a),rr*np.sin(a),p*a/TAU*2-p*turns],-1); bm=bmesh.new(); V=[]
    for q,b in zip(P,a): V.append((bm.verts.new(q-np.array([0,0,w])),bm.verts.new(q+np.array([.15*w*math.cos(b),.15*w*math.sin(b),w]))))
    for u,v in zip(V,V[1:]): bm.faces.new((u[0],u[1],v[1],v[0]))
    o=obj(bm,'viruta','viruta',0,sharp=60); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.004; return o
def rizos(n,V,seed,tr,z):
    x,y,zz,g=tr(n); N=len(x)//n; f=np.tile(g.uniform(0,TAU,n),N); ax=np.tile(g.uniform(0,TAU,(n,2)),(N,1)); sp=np.tile(g.choice([-1,1],n),N); base=[curl(i,1.4+.4*i,.028+.006*i,.018,.009) for i in range(4)]; O=[]
    for i in range(len(x)): o=base[(i%n)%4].copy(); lib.COL.objects.link(o); O.append(o)
    for b in base: b.location=(0,0,-50)
    def fn(t):
        for i,o in enumerate(O): o.location=(x[i]+V*t,y[i],z+zz[i]+.03*math.sin(TAU*t+f[i])); o.rotation_euler=(ax[i,0],ax[i,1]+sp[i]*TAU*t,f[i])
    Fn(fn)
@scene
def sucio(): return cano(True)
@scene
def limpio(): return cano(False)

# ── tarjetas A01-A04: arriba el proceso, en el medio lo que retiene, abajo la cuba limpia
CAM=dict(az=16,el=15,w=3.75,asp=4/3)
def retorno(x,z0,ztop,xend,y=.30,r=.045,extra=()):
    """bomba y caño de fluido limpio que vuelve a la máquina"""
    pump(x-.0,.42,y,.9,'x') if 0 else None
    return flowpipe('retorno',[(x-.38,y,z0),(x,y,z0),(x,y,ztop),(xend,y,ztop)]+list(extra),r,R=.13)
def rolldie(x,z,r,rt,w=.30,name='rodillo-c'):
    a=[(-1+i/7)*math.pi/2 for i in range(1,14)]; e=rt*1.03
    o=lathe(name,[(0,-w/2),(r*.90,-w/2),(r,-w/2+.012),(r,-e)]+[(r-e*math.cos(b)*.93,e*math.sin(b)) for b in a]+[(r,e),(r,w/2-.012),(r*.90,w/2),(0,w/2)],'steel','y',(0,0,0),seg=72,sharp=35)
    e0=D.objects.new('eje',None); lib.COL.objects.link(e0); e0.location=(x,0,z); o.parent=e0
    c=cyl('rodillo-cubo',r*.34,0,.035,'g3','-y',(0,-w/2,0),seg=40); c.parent=e0; c=cyl('rodillo-tuerca',r*.18,.035,.07,'steel','-y',(0,-w/2,0),seg=6); c.parent=e0
    for i in range(6):
        t=i*TAU/6; b=lathe('agujero',[(0,.001),(r*.085,.001)],'black','-y',(r*.63*math.cos(t),-w/2,r*.63*math.sin(t)),seg=24); b.parent=e0
    return e0
CAM=dict(az=15,el=14,w=4.12,asp=4/3,c=(-.05,0,1.50))
HY=.46; TK=dict(z0=.10,z1=.80,lv=.56)
def magbox(cx,cz,Rr,hy,end,xr,right=True):
    """batea con tambor magnético; el liquido rebalsa por la derecha"""
    x0,x1=cx-Rr-.06,xr; zb=cz-Rr-.07; zl=cz-.10
    side=[(x0,zb),(x1-.06,zb),(x1,zl-.05),(x1,zl+.12),(x0,zl+.12)]; prism('mag-atras',[(x0,zb),(x1-.06,zb),(x1,zl-.05),(x1,cz+Rr+.10),(x0,cz+Rr+.10)],hy,hy+.02,'blue',bev=.004)
    def pl(a,b):
        bm=bmesh.new(); bm.faces.new([bm.verts.new(c) for c in ((a[0],-hy,a[1]),(b[0],-hy,b[1]),(b[0],hy,b[1]),(a[0],hy,a[1]))]); o=obj(bm,'mag-chapa','blue',0); q=o.modifiers.new('s','SOLIDIFY'); q.thickness=.016; q.offset=0
    pl(side[0],side[1]); pl(side[1],side[2]); pl(side[0],(x0-.02,zl+.03))
    prism('mag-liquido',[(x0+.006,zb+.008),(x1-.064,zb+.008),(x1-.004,zl-.046),(x1-.01,zl),(x0+.0,zl)],-hy+.004,hy-.004,'sucia',bev=0)
    drum(cx,cz,Rr,hy,end); return x1,zl-.02
@scene
def a01():
    """Conformado: rodillos y tubo -> bandeja -> tambor magnético -> cuba con disco de aceite"""
    hy=HY; zt=2.30; rt=.125; rr=.25; xs=(-.52,.55); off=rt+rr-.105
    tank(-1.02,1.32,.10,.80,.56,hy)
    x0,x1=-2.7,-1.0; W=TAU*rt; bm=bmesh.new(); rows=[]; n=30
    for x in np.linspace(x0,x1,60):
        f=min(1,max(0,(x+2.35)/(x1+2.35))); f=f*f*(3-2*f); th=max(.02,f*TAU*.985); Rr=W/th
        rows.append([bm.verts.new((x,Rr*math.sin((j/n-.5)*th),zt-rt+Rr-Rr*math.cos((j/n-.5)*th))) for j in range(n+1)])
    for a,b in zip(rows,rows[1:]):
        for j in range(n): bm.faces.new((a[j],a[j+1],b[j+1],b[j]))
    o=obj(bm,'fleje','tubo',0,sharp=60); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.012; m.offset=1
    cyl('tubo',rt,x1-.01,2.6,'tubo','x',(0,0,zt),seg=64,bev=0)
    g=[]
    for x in xs:
        for s in (-1,1): g.append((rolldie(x,zt+s*off,rr,rt),s))
        for q in (-1,1): box('caja-col',x+q*.20-.045,x+q*.20+.045,.34,.46,1.70,2.86,'gl',.01)
        box('caja-yugo',x-.27,x+.27,.32,.48,2.84,2.95,'gl',.012); box('caja-base',x-.27,x+.27,.32,.48,1.62,1.72,'gl',.012)
        for s in (-1,1): box('caja-soporte',x-.15,x+.15,.33,.45,zt+s*off-.09,zt+s*off+.09,'g3',.008); cyl('eje',.05,.14,.34,'steel','y',(x,0,zt+s*off),seg=24)
    Fn(lambda t:[e.__setattr__('rotation_euler',(0,-s*TAU/3*t,0)) for e,s in g])
    xr=1.72; flowpipe('retorno',[(1.32,.30,.30),(xr,.30,.30),(xr,.30,3.02),(-.12,.30,3.02)],.045,R=.13); flange((1.345,.30,.30),'x',.045,'blue',6,s=.8)
    for i,x in enumerate((.0,1.06)):
        flowpipe('bajada',[(x,.30,3.02),(x,-.04,3.02),(x,-.04,2.86)],.034,R=.10,P=.21); p=(x-.02,-.04,2.80); nozzle(p,(-.50,-.02,-.86),s=1.25); jet((x-.045,-.04,2.76),(-.62,-.05,-.78),.40,.30,90,5,flat=(1,0,0),seed=30+i,l=(.02,.045))
    for i,x in enumerate(xs): rain(230,x-.30,x+.30,-.20,.12,zt-.12,1.60,'gotas',(.004,.008),(.03,.07),3,seed=40+i)
    rain(130,-.95,1.30,-.10,.10,zt-rt,1.60,'gotas',(.004,.007),(.03,.07),3,seed=77)
    A,B=(-.66,1.44),(1.42,1.62); prism('bandeja',[A,B,(B[0],B[1]-.02),(A[0],A[1]-.02)],-.40,.40,'blue',bev=.003); prism('bandeja-borde',[A,B,(B[0],B[1]+.10),(A[0],A[1]+.13)],.40,.42,'blue',bev=.003); prism('bandeja-borde',[(A[0],A[1]-.02),(B[0],B[1]-.02),(B[0],B[1]+.012),(A[0],A[1]+.012)],-.42,-.40,'blue',bev=.002)
    corriente(B,A,.40,'sucia'); sheet(-.67,1.455,-.76,1.02,.37,'sucia',seed=8)
    x1,zl=magbox(-1.10,1.10,.19,.40,(-1.66,.90),-.50); sheet(x1-.02,zl+.02,x1+.12,.57,.36,'aguat',seed=9)
    cart(-2.02,-1.30,.66,.46,h=.13)
    disc(.62,.80,.31,-.28,.56,(1.36,.86),(1.50,.40,.74,.09)); film(.0,1.29,-.45,.40,.56,(.65,-.2)); box('disco-puente',.59,.65,-.20,.45,.86,.90,'blue',.004); motor('mot-disco',(.62,-.22,.80),'y',.08,.26,'motorblue',20)
    box('bidon-mesa',1.38,1.62,-.46,-.20,.36,.395,'blue',.004); box('bidon-brazo',1.32,1.40,-.37,-.29,.28,.36,'blue',.004)
    return dict(CAM)
def path2(pts,R):
    q,s=polyline([(a,0,b) for a,b in pts],R); return (lambda u:(np.interp(u,s,q[:,0]),np.interp(u,s,q[:,2]))),s[-1]
@scene
def a02():
    """Torneado: viruta al transportador y al carro; el refrigerante pasa por la banda y vuelve limpio"""
    hy=HY; zc=2.42; tank(-1.05,1.12,.10,.80,.56,hy)
    # torno
    box('cabezal',-2.4,-1.36,-.36,.46,1.98,2.92,'gl',.03); box('cabezal-panel',-2.3,-1.46,-.372,-.36,2.08,2.82,'g1',.01); cyl('husillo',.30,-.10,.0,'g3','x',(-1.27,0,zc),seg=48)
    e=D.objects.new('plato',None); lib.COL.objects.link(e); e.location=(0,0,zc)
    def P(o): o.parent=e; return o
    P(cyl('plato-c',.40,-1.26,-1.03,'g2','x',(0,0,0),seg=80,bev=.012)); P(lathe('plato-aro',[(.402,-1.17),(.406,-1.165),(.406,-1.13),(.402,-1.125)],'steel','x',(0,0,0),seg=80))
    for i in range(3):
        a=i*TAU/3; 
        for (r0,r1,x1) in ((.17,.38,-.95),(.17,.30,-.87),(.17,.235,-.80)):
            o=P(box('mordaza',-1.03,x1,-.062-.0015*(x1+.9)*20,.062+.0015*(x1+.9)*20,-(r1-r0)/2,(r1-r0)/2,'jaw',.008)); rm=(r0+r1)/2; o.location=(o.location.x,rm*math.sin(a),rm*math.cos(a)); o.rotation_euler=(-a,0,0)
        b=a+TAU/6; 
        o=P(lathe('plato-aguj',[(0,.0),(.03,.0)],'black','x',(-1.029,.30*math.sin(b),.30*math.cos(b)),seg=24))
    P(cyl('barra',.165,-1.02,.02,'tubo','x',(0,0,0),seg=72,bev=.004)); P(cyl('barra-torneada',.115,.02,.92,'stain','x',(0,0,0),seg=72,bev=.004)); P(prism('chavetero',[(-.66,.164),(-.30,.164),(-.30,.167),(-.66,.167)],-.022,.022,'black',bev=0))
    for i in range(1): P(prism('chavetero',[(.40,.114),(.72,.114),(.72,.1165),(.40,.1165)],-.016,.016,'black',bev=0))
    Fn(lambda t:e.__setattr__('rotation_euler',(-TAU*5*t,0,0)))
    lathe('contrapunta',[(0,.86),(.055,.96),(.055,1.02),(.10,1.02),(.10,1.18),(0,1.18)],'steel','x',(0,0,zc),seg=40); box('contracabezal',1.18,1.62,-.22,.30,2.20,2.66,'gl',.03)
    # herramienta
    prism('inserto',[(.012,zc+.105),(.085,zc+.185),(.02,zc+.26),(-.055,zc+.18)],-.075,-.035,'insert',bev=.003); prism('porta',[(-.02,zc+.20),(.055,zc+.225),(.13,zc+.32),(.13,3.3),(-.05,3.3),(-.05,zc+.26)],-.035,.05,'g3',bev=.006); box('torreta',-.16,.24,-.10,.26,2.98,3.3,'gl',.015)
    p=(.46,-.12,2.90); d=(-.50,.03,-.42); nozzle(p,d,s=1.3); jet((.435,-.12,2.88),d,.50,.10,90,5,seed=51,l=(.02,.05))
    flowpipe('retorno',[(-1.05,.34,.30),(-1.90,.34,.30),(-1.90,.60,.30),(-1.90,.60,3.02),(.52,.60,3.02),(.52,-.12,3.02),(.47,-.12,2.93)],.045,R=.13); flange((-1.075,.34,.30),'x',.045,'blue',6,s=.8)
    # transportador de bisagra
    f,L=path2([(-1.0,1.50),(.62,1.50),(1.30,2.02),(1.42,2.02)],.35); pt=.115; n=int(L/pt)+1; D0=pt*4; SL=[]
    for i in range(n+1): SL.append(box('tablilla',-pt*.47,pt*.47,-.33,.33,-.007,.007,'stain',.003)); 
    HG=[cyl('bisagra',.013,-.335,.335,'g2','y',(0,0,0),seg=12,bev=0) for i in range(n+1)]
    def cad(t):
        for i,(o,h) in enumerate(zip(SL,HG)):
            u=(i*pt+D0*t)%((n+1)*pt)-pt/2; a,b=f(max(0,min(L,u))); a2,b2=f(max(0,min(L,u+.02))); a1,b1=f(max(0,min(L,u-.02))); an=math.atan2(b2-b1,a2-a1); o.location=(a,0,b); o.rotation_euler=(0,-an,0); h.location=(a+pt/2*math.cos(an),0,b+pt/2*math.sin(an))
    Fn(cad)
    q,s0=polyline([(a,0,b) for a,b in [(-1.06,1.50),(.62,1.50),(1.30,2.02),(1.46,2.02)]],.35)
    for y,zz in ((.35,.13),(-.37,.022)):
        U=[(a,c+zz) for a,_,c in q]; Lw=[(a,c-.05) for a,_,c in q][::-1]
        for i in range(len(U)-1): 
            j=len(U)-1-i; prism('transp-lateral',[U[i],U[i+1],Lw[j-1],Lw[j]],y,y+.02,'green',bev=0)
    for x in (-.98,): cyl('tambor-transp',.05,-.34,.34,'g3','y',(x,0,1.455),seg=30)
    motor('mot-transp',(1.40,.38,1.98),'y',.09,.26,'motorblue',20)
    base=[curl(60+i,1.6+.5*(i%3),.034+.007*(i%4),.022,.013) for i in range(7)]
    for b in base: b.location=(0,0,-50)
    g=np.random.RandomState(61); m=34; s1=g.uniform(0,D0,m); yy=g.uniform(-.27,.27,m); an=g.uniform(0,TAU,(m,3)); K=int((L+.55)/D0)+1; O=[]
    for k in range(K+1):
        for i in range(m): o=base[i%7].copy(); lib.COL.objects.link(o); O.append((o,s1[i]+(k-1)*D0,i))
    def vir(t):
        for o,s,i in O:
            u=s+D0*t; k=min(1,max(0,(u-.55-.25*((i*7)%5)/5)/.12)); 
            if u<=L: a,b=f(max(0,u)); o.location=(a,yy[i],b+.035+.035*((i*3)%4)/3); o.rotation_euler=tuple(an[i])
            else: v=u-L; o.location=(1.42+.5*v,yy[i],2.05-4.2*v**1.6); o.rotation_euler=(an[i][0]+6*v,an[i][1]+5*v,an[i][2]); k=1 if 2.05-4.2*v**1.6>1.0 else 0
            o.scale=(max(k,1e-4),)*3
    Fn(vir)
    m2=9; fa=np.linspace(0,1,m2,endpoint=False); g2=np.random.RandomState(9); FL=[]
    for i in range(m2): o=base[i%7].copy(); lib.COL.objects.link(o); FL.append(o)
    xe=g2.uniform(-.40,.10,m2); r0=g2.uniform(0,TAU,(m2,3))
    def cae(t):
        for i,o in enumerate(FL): v=(fa[i]+t)%1; o.location=(-.01+(xe[i])*v,-.14-.05*v,zc+.10-(zc+.10-1.56)*v**1.7); o.rotation_euler=(r0[i][0]+TAU*v,r0[i][1]+TAU*v,r0[i][2]); o.scale=(min(1,v/.12+.02),)*3
    Fn(cae)
    # viruta que nace en el filo
    viva=curl(99,4.2,.030,.030,.012); viva.location=(-.03,-.10,zc+.10); viva.rotation_euler=(.3,.5,0); Fn(lambda t:viva.__setattr__('rotation_euler',(.35,.6,-TAU*5*t)))
    cart(1.22,1.86,1.02,.36,fill=None)
    pila=[base[i%7].copy() for i in range(150)]; g3=np.random.RandomState(5)
    for o in pila: lib.COL.objects.link(o); a,b=g3.uniform(-.27,.27),g3.uniform(-.30,.30); o.location=(1.54+a,b,.93+.17*math.exp(-(a*a/.05+b*b/.09))*g3.uniform(.2,1)); o.rotation_euler=tuple(g3.uniform(0,TAU,3))
    rain(170,-.55,.40,-.20,.20,zc-.12,1.56,'gotas',(.004,.008),(.03,.07),3,seed=62); rain(260,-.62,.52,-.30,.30,1.44,1.13,'gotas',(.004,.008),(.03,.06),3,xs=np.arange(-.62,.52,pt),seed=63)
    band(-1.22,.66,1.06,.42,pool=(-.66,.56),drop=.36,roll=(.92,1.24,.15),side=.16,liquid='semil',mud='barro')
    rain(300,-.62,.54,-.40,.36,.99,.56,k=3,xs=np.arange(-.60,.54,.085)); cart(-1.86,-1.10,.68,.46,h=.12)
    return dict(CAM,c=(-.05,0,1.55))
@scene
def a03():
    """Rectificado: muela, pieza y refrigerante -> banda de papel -> cuba"""
    hy=HY; zp=2.02; Rm=.47; zc=zp+Rm; tank(-1.05,1.20,.10,.80,.56,hy)
    e=D.objects.new('muela',None); lib.COL.objects.link(e); e.location=(0,0,zc)
    def P(o): o.parent=e; return o
    P(lathe('muela-c',[(.17,-.13),(Rm-.012,-.13),(Rm,-.118),(Rm,.118),(Rm-.012,.13),(.17,.13)],'muela','y',(0,0,0),seg=128,sharp=40)); P(cyl('etiqueta',.255,-.133,-.130,'trim','y',(0,0,0),seg=72,bev=0)); P(cyl('brida',.19,-.165,-.13,'g2','y',(0,0,0),seg=60)); P(cyl('tuerca',.07,-.225,-.165,'steel','y',(0,0,0),seg=6))
    for i in range(6): a=i*TAU/6; P(bolt((.135*math.cos(a),-.165,.135*math.sin(a)),'-y',1.7))
    for i in range(3): 
        a=i*TAU/3; o=P(box('marca',-.03,.03,-.1345,-.133,-.006,.006,'white',0)); o.location=(.222*math.cos(a),-.134,.222*math.sin(a)); o.rotation_euler=(0,-a,0)
    Fn(lambda t:e.__setattr__('rotation_euler',(0,TAU*5*t,0)))
    arc=[(math.radians(8+i*(196-8)/40)) for i in range(41)]; pts=[((Rm+.10)*math.cos(a),zc+(Rm+.10)*math.sin(a)) for a in arc]; pin=[((Rm+.035)*math.cos(a),zc+(Rm+.035)*math.sin(a)) for a in arc][::-1]
    for i in range(40): prism('guarda',[pts[i],pts[i+1],pin[39-i],pin[40-i]],-.18,.20,'gl',bev=0)
    prism('guarda-fondo',pts+[((Rm+.10)*math.cos(arc[-1]),zc-.10)],.18,.20,'gl',bev=0); box('cabezal',-.30,.30,.20,.9,zc-.22,zc+.30,'gl',.03); 
    # mesa y pieza, vaivén
    tb=D.objects.new('mesa',None); lib.COL.objects.link(tb)
    def Q(o): o.parent=tb; return o
    Q(box('mesa-c',-.98,.98,-.26,.26,zp-.34,zp-.22,'g2',.01)); Q(box('mesa-iman',-.86,.86,-.23,.23,zp-.22,zp-.13,'stain',.006)); Q(box('pieza',-.66,.66,-.15,.15,zp-.13,zp,'tubo',.005))
    for i in range(18): Q(box('polo',-.82+i*.096,-.80+i*.096,-.232,.232,zp-.131,zp-.1285,'g3',0))
    Fn(lambda t:tb.__setattr__('location',(.17*math.sin(TAU*t),0,0)))
    box('bancada',-.80,.90,.0,.44,zp-.46,zp-.345,'gl',.012)
    xr=1.72; flowpipe('retorno',[(1.20,.30,.30),(xr,.30,.30),(xr,.30,2.62),(1.12,.30,2.62),(1.12,0,2.62),(.98,0,2.50)],.045,R=.12); flange((1.225,.30,.30),'x',.045,'blue',6,s=.8)
    p=(.86,0,2.40); d=(-.78,0,-.40); nozzle(p,d,s=1.5); jet((.835,0,2.385),d,.80,.055,130,6,seed=71,l=(.025,.06),r=(.006,.012))
    box('bandeja-fondo',-1.10,1.12,.425,.445,1.10,1.50,'blue',.004)
    # refrigerante sucio que escurre
    w=waves(16,9,3,1,75); X=np.linspace(-.52,.30,60)[:,None]; Y=np.linspace(-.150,.150,24)[None]
    Grid('pelicula','semil',lambda t:np.stack([X+0*Y,Y+0*X,zp+.002+np.clip(.012+.006*w(X,Y,t),0,1)*np.clip((X+.52)/.2,0,1)*np.clip((.30-X)/.1,0,1)],-1))
    rain(260,-.60,.38,-.17,-.155,zp,zp-.62,'gotas',(.004,.007),(.03,.07),3,seed=72); rain(260,-.95,.95,-.285,-.265,zp-.25,1.50,'gotas',(.004,.007),(.03,.07),3,seed=73)
    A,B=(-.10,1.40),(1.18,1.54); prism('bandeja',[A,B,(B[0],B[1]-.02),(A[0],A[1]-.02)],-.40,.42,'blue',bev=.003); prism('bandeja-borde',[A,B,(B[0],B[1]+.10),(A[0],A[1]+.13)],.42,.44,'blue',bev=.003); prism('bandeja-borde',[(A[0],A[1]-.02),(B[0],B[1]-.02),(B[0],B[1]+.012),(A[0],A[1]+.012)],-.42,-.40,'blue',bev=.002); corriente(B,A,.40,'sucia')
    A2,B2=(-.24,1.36),(-1.16,1.52); prism('bandeja',[A2,B2,(B2[0],B2[1]-.02),(A2[0],A2[1]-.02)],-.40,.42,'blue',bev=.003); prism('bandeja-borde',[(A2[0],A2[1]-.02),(B2[0],B2[1]-.02),(B2[0],B2[1]+.012),(A2[0],A2[1]+.012)],-.42,-.40,'blue',bev=.002); prism('bandeja-borde',[A2,B2,(B2[0],B2[1]+.10),(A2[0],A2[1]+.17)],.42,.44,'blue',bev=.003); corriente(B2,A2,.40,'sucia',seed=18)
    sheet(-.17,1.36,-.17,1.13,.36,'sucia',seed=19,taper=.02)
    band(-1.26,.62,1.06,.42,pool=(-.62,.52),drop=.38,roll=(.90,1.27,.17),side=.16,mud='barrog',liquid='semil',cake=.024)
    rain(320,-.60,.50,-.40,.36,.99,.56,k=3,xs=np.arange(-.58,.50,.085)); cart(-1.90,-1.12,.68,.46,fill='barrog',h=.12)
    return dict(CAM,c=(-.05,0,1.55))
def pieza(m='pz'):
    """cuerpo de caja con brida y nervios"""
    O=[lathe('pz',[(.0,.0),(.215,.0),(.215,.045),(.150,.055),(.135,.26),(.165,.27),(.165,.305),(.105,.305),(.105,.10),(0,.10)],m,'z',(0,0,0),seg=64,bev=.004)]
    for i in range(6): a=i*TAU/6; o=box('pz-nervio',.12,.20,-.010,.010,.03,.17,m,.003); o.rotation_euler=(0,0,a); o.location=(.16*math.cos(a),.16*math.sin(a),.10); O.append(o); O.append(lathe('pz-ag',[(0,.0455),(.014,.0455)],'black','z',(.185*math.cos(a+.52),.185*math.sin(a+.52),0),seg=16))
    O.append(cyl('pz-boca',.05,.0,.09,m,'-y',(0,-.13,.17),seg=36)); O.append(lathe('pz-boca-ag',[(0,.0905),(.032,.0905)],'black','-y',(0,-.13,.17),seg=28)); return O
@scene
def a04():
    """Lavado: túnel pasante con spray, piezas que entran sucias y salen limpias, filtro y cuba integrados"""
    hy=HY; tank(-1.05,1.15,.10,.80,.56,hy); zb=1.86; H=.44
    xa,xb=-1.02,1.02; zt=2.95; t=.02
    box('cabina-fondo',xa,xb,H,H+t,1.30,zt,'stain',.004); box('cabina-techo',xa-.02,xb+.02,-H-.01,H+t,zt,zt+.03,'gl',.006); box('canto',xa-.02,xb+.02,-H-.016,-H-.01,zt-.002,zt+.032,'white',0)
    for x,s in ((xa,1),(xb,-1)):
        a,b=min(x,x+s*t),max(x,x+s*t); box('cabina-lado',a,b,-H,H,2.44,zt,'stain',.003); box('cabina-lado',a,b,.30,H,1.48,2.44,'stain',.003); box('cabina-lado',a,b,-H,H,1.46,1.76,'stain',.003)
        box('canto',a-.002,b+.002,-H-.006,-H,2.44,zt,'white',0); box('canto',a-.002,b+.002,-H-.006,-H,1.46,1.76,'white',0)
    # cinta
    P=.68; pt=P/8; n=int(5.8/pt); V=[box('malla',-pt*.36,pt*.36,-.27,.27,-.010,.010,'steel',.003) for i in range(n)]
    Fn(lambda t:[o.__setattr__('location',(-3.2+i*pt+P*t,0,zb-.012)) for i,o in enumerate(V)])
    for y in (-.30,.29): box('cinta-larg',-2.5,2.5,y-.012,y+.012,zb-.075,zb-.0,'gl',.004)
    for x in np.arange(-1.9,2,.34): cyl('cinta-rod',.026,-.29,.29,'g2','y',(x,0,zb-.05),seg=18)
    # material: suciedad que desaparece al avanzar en el túnel (x del mundo)
    m=mat('pz','#c9ced3',.28,1); nt=m.node_tree; b=nt.nodes['Principled BSDF']; geo=nt.nodes.new('ShaderNodeNewGeometry'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(geo.outputs['Position'],sx.inputs[0]); tc=nt.nodes.new('ShaderNodeTexCoord'); no=nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=9; no.inputs['Detail'].default_value=5; nt.links.new(tc.outputs['Object'],no.inputs['Vector'])
    mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=-.72; mr.inputs['From Max'].default_value=.55; mr.inputs['To Min'].default_value=.12; mr.inputs['To Max'].default_value=.95; nt.links.new(sx.outputs[0],mr.inputs[0]); st=nt.nodes.new('ShaderNodeMapRange'); nt.links.new(no.outputs[0],st.inputs[0]); su=nt.nodes.new('ShaderNodeMath'); su.operation='ADD'; su.inputs[1].default_value=.07; nt.links.new(mr.outputs[0],st.inputs[1]); nt.links.new(mr.outputs[0],su.inputs[0]); nt.links.new(su.outputs[0],st.inputs[2])
    mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[6].default_value=srgb('#c9ced3'); mx.inputs[7].default_value=srgb('#5a3716'); nt.links.new(st.outputs[0],mx.inputs[0]); nt.links.new(mx.outputs[2],b.inputs['Base Color'])
    iv=nt.nodes.new('ShaderNodeMath'); iv.operation='SUBTRACT'; iv.inputs[0].default_value=1; nt.links.new(st.outputs[0],iv.inputs[1]); nt.links.new(iv.outputs[0],b.inputs['Metallic']); rg=nt.nodes.new('ShaderNodeMapRange'); rg.inputs[3].default_value=.24; rg.inputs[4].default_value=.42; nt.links.new(st.outputs[0],rg.inputs[0]); nt.links.new(rg.outputs[0],b.inputs['Roughness'])
    E=[]
    for k in range(8):
        e=D.objects.new('pieza',None); lib.COL.objects.link(e); E.append(e)
        for o in pieza(): o.parent=e; o.scale=(1.12,)*3 if 0 else (1,)*3
    Fn(lambda t:[e.__setattr__('location',(-3.06+k*P+P*t,0,zb)) for k,e in enumerate(E)])
    # spray arriba y abajo
    xr=1.72; flowpipe('retorno',[(1.15,.36,.30),(xr,.36,.30),(xr,.36,3.14),(.62,.36,3.14),(.62,.0,3.14)],.045,R=.12); flange((1.175,.36,.30),'x',.045,'blue',6,s=.8); flowpipe('colector',[(.66,.0,3.14),(-.70,.0,3.14)],.045,R=.1)
    for i,x in enumerate((-.60,.0,.60)):
        cyl('bajada-pico',.026,2.80,3.12,'steel','z',(x,0,0),seg=20); nozzle((x,0,2.76),(0,0,-1),s=1.35); jet((x,0,2.74),(0,0,-1),.56,.42,190,5,seed=80+i,l=(.02,.05),r=(.005,.010))
        nozzle((x+.30 if x<.5 else x-.0,0,1.60),(0,0,1),s=1.1) if x<.5 else None
        if x<.5: jet((x+.30,0,1.62),(0,0,1),.20,.45,50,3,seed=90+i,l=(.015,.03))
    # batea: el agua sucia cae y va a la banda
    rain(520,-.92,.92,-.40,.36,zb-.05,1.52,'gotas',(.004,.007),(.03,.07),3,seed=95)
    rain(200,-.80,.88,-.40,-.32,2.35,1.52,'gotal',(.004,.007),(.02,.05),2,seed=96)
    A,B=(-.10,1.36),(1.0,1.50); A2,B2=(-.24,1.36),(-1.0,1.50)
    for a,b in ((A,B),(A2,B2)): prism('batea',[a,b,(b[0],b[1]-.02),(a[0],a[1]-.02)],-H,H,'stain',bev=.002); prism('batea-canto',[(a[0],a[1]-.02),(b[0],b[1]-.02),(b[0],b[1]+.004),(a[0],a[1]+.004)],-H-.006,-H,'white',bev=0); corriente(b,a,.42,'sucia',seed=18 if b[0]<0 else 21)
    sheet(-.17,1.36,-.17,1.13,.36,'sucia',seed=19,taper=.02)
    band(-1.26,.62,1.06,.42,pool=(-.62,.52),drop=.38,roll=(.90,1.24,.15),side=.16,mud='barro',liquid='semil')
    rain(320,-.60,.50,-.40,.36,.99,.56,k=3,xs=np.arange(-.58,.50,.085)); cart(-1.90,-1.12,.68,.46,h=.12)
    return dict(CAM,c=(-.03,0,1.63),w=4.2)
def corriente(a,b,hy,m,xpad=0,h=.022,P=.30,seed=15):
    """lamina de liquido que corre por una chapa de a hacia b"""
    A=np.array(a);B=np.array(b); L=np.linalg.norm(B-A); u=(B-A)/L; n=np.array([u[1],-u[0]]); n=n if n[1]>0 else -n; w=waves(18,24,18,0,seed,pu=P); w2=waves(14,60,34,0,seed+1,pu=P); d=np.linspace(0,L,130)[:,None]; y=np.linspace(-hy+.006,hy-.006,50)[None]
    def fn(t): q=.6*w(d-P*2*t,y)+.4*w2(d-P*2*t,y); hh=h*np.clip(d/.25,0,1)*(1+.20*q); return np.stack([A[0]+u[0]*d+n[0]*hh,y+0*hh,A[1]+u[1]*d+n[1]*hh],-1)
    Grid('corriente',m,fn)
if __name__=='__main__':
    # vista previa: python3 scenes.py <escena> <t,t,...> <ancho px> <muestras>
    n=sys.argv[1]; w=int(sys.argv[3]); start(); V=SC[n](); camera(V['az'],V['el'],V['c'],V['w'],V['asp']); setup(w,round(w/V['asp']),int(sys.argv[4])); os.makedirs('out',exist_ok=True)
    for t in sys.argv[2].split(','): frame(float(t),os.path.abspath(f'out/{n}_{t}.png'))
