import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); AQUI=os.path.dirname(os.path.abspath(__file__))
import lib; from lib import *
rnd=random.Random(7)
def materials():
    mat('blue','#187dc6',.34,0,.35,noise=.07,bump=.06,bscale=140)
    mat('bluein','#1b6fae',.45,0,.1)
    mat('navyblue','#1d3f6e',.42,0,.2,noise=.05)
    mat('motorblue','#1c4fa0',.4,0,.25,noise=.05)
    mat('navy','#22306e',.38,0,.3,noise=.05)
    mat('green','#157a5f',.36,0,.3,noise=.06)
    mat('red','#b3261b',.42,0,.2)
    mat('beige','#d9d8cf',.5,0,.05,bump=.12,bscale=500)
    mat('black','#141518',.55); mat('rubber','#0c0c0d',.8); mat('plate','#1b1c20',.6)
    mat('zinc','#c9c4b4',.35,1); mat('steel','#c6c9cc',.3,1,noise=.08); mat('stain','#d0d2d4',.2,1,noise=.07)
    mat('galv','#aeb4b8',.45,.9,noise=.1); mat('yellow','#e8b21a',.45); mat('white','#f1f1ee',.55)
    mat('cloth','#f3f1ea',.95,bump=.5,bscale=420); mat('roll','#efece3',.95,bump=.25,bscale=300)
    mat('sludge','#54422d',.62,noise=.22,bump=1,bscale=60)
    mat('finos','#3a3330',.5,.45,noise=.2,bump=.8,bscale=160)
    mat('wetcloth','#e3d6bd',.7,noise=.15,bump=.4,bscale=300,Emission_Color=(.75,.66,.5,1),Emission_Strength=.14)
    mat('dirty','#6b4a2a',.12,coat=.4); mat('semi','#c3a784',.1,coat=.5)
    mat('mk_dirty','#8a5a2c',.4); mat('mk_clean','#38b6ea',.4); mat('mk_hp','#1187c4',.4); mat('mk_water','#3f9d63',.4)
    mat('floor','#9a9ea2',.2,noise=.12); mat('wall','#dfe3e6',.7); mat('column','#bcc3c9',.55); mat('trim','#0b5fd3',.45)
    mat('green_led','#1f9d4d',.3); mat('panel_glass','#0a1018',.08,coat=1)
    m=mat('window',(1,1,1,1)); b=m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(.93,.97,1,1); b.inputs['Emission Strength'].default_value=1.7
    # vidrio de corte
    m=mat('ghost','#9ccdf0',.05); nt=m.node_tree; b=nt.nodes['Principled BSDF']; t=nt.nodes.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(.93,.97,1,1)
    mx=nt.nodes.new('ShaderNodeMixShader'); lw=nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.12
    mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=.05; mr.inputs['To Max'].default_value=.45
    nt.links.new(lw.outputs['Facing'],mr.inputs['Value']); nt.links.new(mr.outputs[0],mx.inputs[0]); nt.links.new(t.outputs[0],mx.inputs[1]); nt.links.new(b.outputs[0],mx.inputs[2])
    nt.links.new(mx.outputs[0],nt.nodes['Material Output'].inputs['Surface'])
    # liquidos: superficie con ondas
    for n,c,al,sc,st in (('clean','#4fc1ec',.80,5,.35),('dirtyliq','#9a764c',.94,9,.5),('oil','#4a2f10',.96,3,.2)):
        m=mat(n,c,.04,coat=.6); nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Alpha'].default_value=al
        g=nt.nodes.new('ShaderNodeNewGeometry'); w=nt.nodes.new('ShaderNodeTexNoise'); w.inputs['Scale'].default_value=sc; w.inputs['Detail'].default_value=3
        bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=st; bp.inputs['Distance'].default_value=.05
        nt.links.new(g.outputs['Position'],w.inputs['Vector']); nt.links.new(w.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal'])
    m=mat('drop','#d8f3fd',.05,Transmission_Weight=.35,IOR=1.33,Emission_Color=(.5,.85,1,1),Emission_Strength=.16)
    m=mat('sheet','#b8986e',.06,Alpha=.8,coat=.5)
def logo_tex(name,path,w,h,loc,face='-y',m=None):
    if name not in M:
        mt=mat(name,'#ffffff',.45); nt=mt.node_tree; im=nt.nodes.new('ShaderNodeTexImage'); im.image=D.images.load(path); nt.links.new(im.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color'])
        if name=='hmi':
            nt.links.new(im.outputs[0],nt.nodes['Principled BSDF'].inputs['Emission Color']); nt.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.9
    me=D.meshes.new(name); x,y,z=loc
    v=[(x-w/2,y,z-h/2),(x+w/2,y,z-h/2),(x+w/2,y,z+h/2),(x-w/2,y,z+h/2)]
    me.from_pydata(v,[],[(0,1,2,3)]); uv=me.uv_layers.new(); 
    for i,c in enumerate(((0,0),(1,0),(1,1),(0,1))): uv.data[i].uv=c
    me.materials.append(M[name]); o=D.objects.new(name,me); lib.COL.objects.link(o); return o

def hall():
    box('piso',-30,30,-20,14,-.2,0,'floor',0)
    # juntas de piso
    for x in range(-24,28,4): box('junta-piso',x-.004,x+.004,-20,6,0,.0008,'column',0)
    for y in (-6,-2,2): box('junta-piso',-30,30,y-.004,y+.004,0,.0008,'column',0)
    Y=6.2
    box('muro',-30,30,Y,Y+.2,0,9,'wall',0)
    for i in range(150): box('panel',-30+i*.4,-30+i*.4+.05,Y-.025,Y,2.2,4.6,'wall',.008)
    box('zocalo',-30,30,Y-.04,Y,0,2.2,'column',.01); box('zocalo-linea',-30,30,Y-.05,Y,2.14,2.2,'trim',.004)
    for i in range(20): box('ventana',-29+i*3,-29+i*3+2.7,Y-.02,Y-.005,4.9,6.6,'window',0)
    for x in range(-24,28,6):
        for q in (0,.28): box('columna',x-.16,x+.16,Y-.5+q,Y-.48+q,0,9,'column',.002)
        box('columna-alma',x-.008,x+.008,Y-.5,Y-.2,0,9,'column',0)
    # reja de piso
    box('canal',-4.4,6.9,-2.05,-1.62,.0005,.002,'rubber',0)
    bm=bmesh.new()
    for i in range(int(11.3/.035)): bmesh.ops.create_cube(bm,size=1,matrix=Matrix.Translation((-4.4+i*.035,-1.835,.006))@Matrix.Diagonal((.006,.43,.012,1)))
    for j in range(5): bmesh.ops.create_cube(bm,size=1,matrix=Matrix.Translation((1.25,-2.05+j*.1075,.007))@Matrix.Diagonal((11.3,.008,.014,1)))
    obj(bm,'reja','galv',0)

def skid():
    x0,x1,y0,y1=-3.35,6.45,-1.2,1.2
    for y,s in ((y0,1),(y1,-1)):
        box('viga-alma',x0,x1,y,y+s*.012,.09,.27,'blue',.002)
        for z in (.09,.258): box('viga-ala',x0,x1,y,y+s*.07,z,z+.012,'blue',.002)
    for x,s in ((x0,1),(x1,-1)): box('viga-fin',x,x+s*.012,y0,y1,.09,.27,'blue',.002)
    box('bandeja-piso',x0+.01,x1-.01,y0+.02,y1-.02,.15,.162,'blue',.002)
    for x in (-3,-1.1,.8,2.7,4.5,6.1):
        for y in (y0+.08,y1-.08):
            cyl('pata',.022,.012,.1,'zinc','z',(x,y,0),seg=16); cyl('pata-base',.055,0,.014,'zinc','z',(x,y,0),seg=24)

TX0,TX1,TY,TZ0,TZ1=-3.3,2.45,1.02,.162,1.42
def tank(cut=None,level=1.02):
    """cut=(xa,xb): tramo del frente abierto"""
    t=.008
    box('cuba-fondo',TX0,TX1,-TY,TY,TZ0,TZ0+t,'blue',.001)
    box('cuba-fondo-pared',TX0,TX1,TY-t,TY,TZ0,TZ1,'blue',.002)
    for x,s in ((TX0,1),(TX1,-1)): box('cuba-lado',x,x+s*t,-TY,TY,TZ0,TZ1,'blue',.002)
    segs=[(TX0,TX1)] if not cut else [(TX0,cut[0]),(cut[1],TX1)]
    for a,b in segs:
        box('cuba-frente',a,b,-TY,-TY+t,TZ0,TZ1,'blue',.002)
    if cut:
        a,b=cut; box('corte-vidrio',a,b,-TY,-TY+.004,TZ0,TZ1-.01,'ghost',0)
        for x in (a,b): box('corte-canto',x-.006,x+.006,-TY-.002,-TY+t+.002,TZ0,TZ1,'white',.001)
    # borde plegado
    for y,s in ((-TY,-1),(TY,1)): 
        box('cuba-borde',TX0-.03,TX1+.03,y,y+s*.045,TZ1-.006,TZ1,'blue',.002); box('cuba-borde2',TX0-.03,TX1+.03,y+s*.04,y+s*.046,TZ1-.03,TZ1,'blue',.002)
    # costuras verticales y refuerzos
    for x in (-1.42,.52):
        if cut and cut[0]<x<cut[1]: continue
        box('costura',x-.003,x+.003,-TY-.0025,-TY,TZ0,TZ1-.01,'bluein',.001)
    box('zocalo-cuba',TX0,TX1,-TY-.012,-TY,TZ0,TZ0+.05,'blue',.002)
    # tapa derecha (skimmer) y pasarela trasera
    box('tapa',.95,TX1+.02,-TY+.0,TY,TZ1,TZ1+.006,'blue',.002)
    for y in (-1,1): box('tapa-lateral',TX0-.0,.948,min(y*.80,y*TY),max(y*.80,y*TY),TZ1,TZ1+.005,'blue',.001)
    for x in (1.2,2.2): handle((x,.55,TZ1+.006),'x')
    for x,y in ((1.0,-.95),(1.0,.95),(2.38,.95),(2.38,-.95),(1.7,.95)): bolt((x,y,TZ1+.006),'z',.9)
    # liquido
    box('soluble-limpio',TX0+.01,TX1-.01,-TY+.012,TY-.01,TZ0+.01,level,'clean',0)
    # visor de nivel y purga
    cyl('purga',.03,0,.12,'steel','-y',(-2.95,-TY,.3),seg=24); ballvalve((-2.95,-TY-.17,.3),'y',.026,'yellow','z')

BX0,BX1,BY,BZ=-3.46,.55,.78,1.60
def belt(cut=None):
    # laterales con bulones
    for s in (-1,1):
        y=s*BY
        for a,b in ([(BX0-.12,BX1+.6)] if not(cut and s<0) else [(BX0-.12,cut[0]),(cut[1],BX1+.6)]): box('banda-lateral',a,b,y-.004,y+.004,TZ1+.004,TZ1+.40,'blue',.002)
        if cut and s<0:
            for x in cut: box('corte-canto2',x-.006,x+.006,y-.008,y+.008,TZ1+.004,TZ1+.40,'white',.001)
        for a,b in ([(BX0-.12,BX1+.6)] if not(cut and s<0) else [(BX0-.12,cut[0]),(cut[1],BX1+.6)]): box('banda-ala',a,b,min(y,y+s*.05),max(y,y+s*.05),TZ1+.394,TZ1+.402,'blue',.002)
        box('banda-ala-inf',BX0-.12,BX1+.6,min(y,y+s*.05),max(y,y+s*.05),TZ1+.004,TZ1+.012,'blue',.002)
        n=22
        for i in [i for i in range(n) if not(cut and s<0 and cut[0]-.02<BX0+i*(BX1+.4-BX0)/(n-1)<cut[1]+.02)]: bolt((BX0+.0+i*(BX1+.4-BX0)/(n-1),y+s*.004,TZ1+.085),'y' if s>0 else '-y',.85)
        for i in range(7): 
            x=BX0+.25+i*.56
            if cut and s<0 and cut[0]<x<cut[1]: continue
            box('banda-nervio',x-.004,x+.004,min(y,y+s*.045),max(y,y+s*.045),TZ1+.012,TZ1+.394,'blue',.001)
    # malla portante + rodillos
    for i in range(16): cyl('rodillo',.022,-BY+.01,BY-.01,'steel','y',(BX0+.1+i*.235,0,BZ-.045),seg=20)
    for x in (BX0,BX1+.1): cyl('polea',.075,-BY+.02,BY-.02,'steel','y',(x,0,BZ-.075),seg=40); 
    for s in (-1,1):
        cyl('chumacera',.045,0,.03,'black','-y' if s<0 else 'y',(BX0,s*(BY+.004),BZ-.075)); 
    # tela: perfil en y con bordes levantados
    def cloth_strip(path,w,m,edge=.0,name='tela',nx=1,wr=0):
        bm=bmesh.new(); ys=[-w,-w+.012,-w+.05,-w+.12]+[(-w+.12)+(2*w-.24)*j/14 for j in range(1,14)]+[w-.12,w-.05,w-.012,w]
        rows=[]
        for (x,z,e) in path:
            r=[]
            for y in ys:
                d=(w-abs(y)); up=e*max(0,1-d/.12)**1.6*((1-min(1,max(0,min((x-cut[0]+.12)/.12,(cut[1]+.12-x)/.12)))*.86) if cut and y<0 else 1)
                r.append(bm.verts.new((x+wr*math.sin(y*9+z*5)*(.6 if z<BZ-.15 else 0),y,z+up)))
            rows.append(r)
        for a,b in zip(rows,rows[1:]):
            for j in range(len(ys)-1): bm.faces.new((a[j],a[j+1],b[j+1],b[j]))
        o=obj(bm,name,m,0,sharp=60); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.0018 if not cut else .006; ss=o.modifiers.new('ss','SUBSURF'); ss.levels=1; ss.render_levels=1; return o
    # tramo horizontal + bajada al deposito
    p=[]
    for i in range(41):
        x=BX1+.15-(BX1+.15-(BX0+.02))*i/40; k=min(1,(x-BX0-.05)/.5,(BX1+.2-x)/.35); k=max(0,k)
        p.append((x,BZ+.004-.02*k,.20*k))
    cloth_strip(p,BY-.02,'cloth')
    q=[(BX0+.02,BZ+.004,0)]
    for i in range(1,9):
        a=i*math.pi/16; q.append((BX0-.078*math.sin(a),BZ-.075+.078*math.cos(a),0))
    for i in range(1,16):
        f=i/15; q.append((BX0-.078-.10*f-.05*math.sin(f*3),BZ-.075-f*.78,0))
    q+= [(BX0-.30,BZ-.90,0),(BX0-.42,BZ-.905,0),(BX0-.62,BZ-.90,0)]
    cloth_strip(q,BY-.06,'wetcloth',wr=.02,name='tela-usada')
    # barro sobre la tela usada y sobre la tela
    def cake(xa,xb,n,m,zf,h):
        bm=bmesh.new(); ny=40; g=[]
        from mathutils import noise
        for i in range(n+1):
            r=[]
            for j in range(ny+1):
                x=xa+(xb-xa)*i/n; y=-(BY-.17)+2*(BY-.17)*j/ny
                e=min(1,i/6,(n-i)/6,j/4,(ny-j)/4); v=noise.noise(Vector((x*3,y*3,1)))*.6+noise.noise(Vector((x*11,y*11,4)))*.4
                r.append(bm.verts.new((x,y,zf(x)-.004+h*max(0,e)*(.55+.9*v))))
            g.append(r)
        for a,b in zip(g,g[1:]):
            for j in range(ny): bm.faces.new((a[j],a[j+1],b[j+1],b[j]))
        return obj(bm,'barro',m,0,sharp=80)
    base=lambda x: BZ+.004-.02*max(0,min(1,(x-BX0-.05)/.5))
    cake(BX0+.06,-1.75,60,'sludge',base,.034)
    # soluble sin finos, encharcado sobre la tela
    bm=bmesh.new(); xa,xb=-2.05,BX1-.02; w=BY-.075
    pts=[]
    for i in range(9): pts.append((xa+.10*math.cos(math.pi/2+i*math.pi/8*1)-.0,(-w+.0)+0))
    bm.free()
    b=box('soluble-sobre-tela',xa,xb,-w,w,BZ-.012,BZ+.062,'dirtyliq',.02)
    # sensor de flotante (como en el catalogo)
    x,y=-.25,-BY
    if cut: x=.47
    box('flotante-soporte',x-.03,x+.03,y-.006,y+.0,TZ1+.30,TZ1+.52,'yellow',.002); box('flotante-caja',x-.05,x+.05,y-.03,y+.05,TZ1+.52,TZ1+.60,'steel',.006)
    tube('flotante-varilla',[(x,y+.05,TZ1+.56),(x,y+.18,TZ1+.55),(x+.10,y+.30,TZ1+.32)],.005,'steel',R=.04,res=4)
    lathe('flotante',[(0,-.03),(.045,-.024),(.066,0),(.045,.024),(0,.03)],'stain','z',(x+.10,y+.32,BZ+.075),seg=36)
    # motor de avance
    gearmotor((BX1+.42,-BY-.075,TZ1+.17),1.05,'z')

def rollo():
    """portarrollo con tapa, cierres y rollo de tela nueva"""
    x0,x1=BX1+.02,BX1+.98; z0=TZ1+.40; cx,cz=x0+.42,z0+.345
    pts=[(x0+.05,z0),(x1,z0),(x1,z0+.45),(x1-.22,z0+.72),(x0+.30,z0+.72),(x0+.05,z0+.50)]
    for s in (-1,1):
        cu=D.curves.new('portarrollo-lateral','CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=.003; cu.bevel_depth=.0008
        sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1); sp.use_cyclic_u=True
        for i,p in enumerate(pts): sp.points[i].co=(*p,0,1)
        N=72; sp=cu.splines.new('POLY'); sp.points.add(N-1); sp.use_cyclic_u=True
        for i in range(N): sp.points[i].co=(cx+.262*math.cos(2*math.pi*i/N),cz+.262*math.sin(2*math.pi*i/N),0,1)
        o=D.objects.new('portarrollo-lateral',cu); lib.COL.objects.link(o); cu.materials.append(M['blue']); o.rotation_euler=(math.pi/2,0,0); o.location=(0,s*BY,0)
        lathe('ventana-aro',[(.258,-.008),(.272,-.008),(.272,.004),(.258,.004)],'black','-y' if s<0 else 'y',(cx,s*BY,cz),seg=72,closed=True)
        box('portarrollo-barra',cx-.30,cx+.30,min(s*BY,s*(BY+.012)),max(s*BY,s*(BY+.012)),cz-.035,cz+.035,'blue',.003)
    # tapa trasera y techo
    def plate(a,b,name='portarrollo-chapa'):
        (xa,za),(xb,zb)=a,b; bm=bmesh.new(); y=BY-.004
        v=[bm.verts.new(c) for c in ((xa,-y,za),(xb,-y,zb),(xb,y,zb),(xa,y,za))]; bm.faces.new(v)
        o=obj(bm,name,'blue',0); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.005; return o
    plate(pts[1],pts[2]); plate(pts[2],pts[3]); plate(pts[3],pts[4]); plate(pts[4],pts[5])
    for y in (-.45,.45): handle((x1-.10,y,z0+.60),'y')
    for y in (-.5,0,.5):
        box('cierre',x1,x1+.012,y-.02,y+.02,z0+.30,z0+.36,'black',.003)
    # visera inferior abierta: se ve el rollo
    for i,rr in enumerate((.235,)):
        cyl('rollo-tela-nueva',rr,-BY+.09,BY-.09,'roll','y',(cx,0,cz),seg=72,bev=.004)
    cyl('rollo-nucleo',.042,-BY-.03,BY+.03,'steel','y',(cx,0,cz),seg=30)
    # espiral del rollo visible en la cara
    for r in [.055+.012*i for i in range(15)]: lathe('rollo-capa',[(r,0),(r+.0025,.0012),(r+.005,0)],'roll','-y',(cx,-BY+.09,cz),seg=64)
    # ventana lateral circular: disco visor
    cyl('buje',.075,0,.03,'black','-y',(cx,-BY-.012,cz),seg=36); cyl('buje2',.05,.03,.045,'steel','-y',(cx,-BY-.006,cz),seg=36)
    for i in range(6): 
        a=i*math.pi/3; bolt((cx+.06*math.cos(a),-BY-.042,cz+.06*math.sin(a)),'-y',.6)
    # tela que baja del rollo a la banda
    bm=bmesh.new(); y=BY-.09; P=[(cx-.235*math.cos(.35),cz+.235*math.sin(-.35)),(x0+.12,BZ+.12),(x0+.10,BZ+.03),(x0+.03,BZ+.006)]
    A=[(bm.verts.new((a,-y,b)),bm.verts.new((a,y,b))) for a,b in P]
    for a,b in zip(A,A[1:]): bm.faces.new((a[0],a[1],b[1],b[0]))
    o=obj(bm,'tela-bajada','cloth',0,sharp=60); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.002
    logo_tex('chapa_logo',os.path.join(AQUI,'chapa.png'),.24,.09,(x1-.15,-BY-.0075,z0+.42))

def magnetic(open_=False):
    """separador magnetico sobre bastidor, atenuador arriba"""
    z=2.13; xa,xb=-3.0,-1.75; Y=.80
    # bastidor tubular
    for x in (xa+.05,xb-.05):
        for y in (-.93,.93): box('bastidor-col',x-.03,x+.03,y-.03,y+.03,TZ1,z-.062,'blue',.006); box('bastidor-base',x-.07,x+.07,y-.06,y+.06,TZ1,TZ1+.01,'blue',.002)
        box('bastidor-trav',x-.028,x+.028,-.899,.899,z-.059,z-.002,'blue',.006)
    for y in (-.93,.93): box('bastidor-larg',xa+.015,xb-.015,y-.03,y+.03,z-.061,z+.001,'blue',.006)
    cx,cz,R=-2.72,z+.27,.17
    # laterales
    side=[(-3.02,z+.0),(-1.80,z+.0),(-1.74,z+.12),(-1.74,z+.30),(-2.30,z+.36),(-2.52,z+.47),(-2.92,z+.47),(-3.02,z+.34)]
    for s in (-1,1):
        y=s*Y
        if open_ and s<0: prism('mag-lateral-corte',side,y-.006,y,'ghost',bev=0)
        else: prism('mag-lateral',side,min(y,y+s*.008),max(y,y+s*.008),'blue',bev=.002)
    def pl(a,b,m='blue',ya=-Y,yb=Y,t=.006):
        bm=bmesh.new(); v=[bm.verts.new(c) for c in ((a[0],ya,a[1]),(b[0],ya,b[1]),(b[0],yb,b[1]),(a[0],yb,a[1]))]; bm.faces.new(v); o=obj(bm,'mag-chapa',m,0); q=o.modifiers.new('s','SOLIDIFY'); q.thickness=t; return o
    pl((-1.74,z+.30),(-2.30,z+.36)); pl((-2.30,z+.36),(-2.50,z+.46)); pl((-1.74,z+.12),(-1.74,z+.30)); pl((-1.80,z+.0),(-1.74,z+.12))
    pl((-2.75,z+.05),(-1.95,z+.0),'bluein')
    # tambor y rasqueta
    cyl('tambor',R,-Y+.02,Y-.02,'stain','y',(cx,0,cz),seg=72,bev=.004)
    cyl('tambor-eje',.03,-Y-.12,Y+.05,'steel','y',(cx,0,cz),seg=24)
    pl((cx-.02,cz+R+.03),(cx-.24,cz+.10),'white',-Y+.03,Y-.03,.006)      # rasqueta
    pl((cx-.17,cz+.045),(-3.84,1.76),'stain',-Y+.06,Y-.06,.004)            # canaleta de finos
    for s in (-1,1):
        y=s*(Y-.06); prism('canaleta-borde',[(cx-.17,cz+.045),(-3.84,1.76),(-3.84,1.84),(cx-.17,cz+.13)],y-.003,y+.003,'blue',bev=.001)
    # finos ferrosos: capa irregular pegada a la chapa + granos sueltos
    from mathutils import noise
    ax,az,bx,bz=cx-.17,cz+.049,-3.84,1.764; u=Vector((bx-ax,0,bz-az)); L=u.length; u.normalize(); nn=Vector((-u.z,0,u.x)); nn=nn if nn.z>0 else -nn
    bm=bmesh.new(); na,nb=130,170; g=[]
    for i in range(na+1):
        r=[]
        for j in range(nb+1):
            y=-(Y-.08)+2*(Y-.08)*j/nb; d=L*i/na; q=noise.noise(Vector((d*5,y*4,0)))*.7+noise.noise(Vector((d*22,y*22,3)))*.45+noise.noise(Vector((d*70,y*70,6)))*.25
            e=min(1,j/8,(nb-j)/8); h=max(-.004,(q-.02)*.022*e+.002); p=Vector((ax,y,az))+u*d+nn*h; r.append(bm.verts.new(p))
        g.append(r)
    for a,b in zip(g,g[1:]):
        for j in range(nb): bm.faces.new((a[j],a[j+1],b[j+1],b[j]))
    obj(bm,'finos-capa','finos',0,sharp=180)
    bm=bmesh.new()
    for i in range(1500):
        d=rnd.uniform(.02,L); y=rnd.uniform(-Y+.1,Y-.1); k=rnd.uniform(.0025,.0055); p=Vector((ax,y,az))+u*d+nn*.002
        bmesh.ops.create_icosphere(bm,subdivisions=1,radius=k,matrix=Matrix.Translation(p)@Matrix.Diagonal((1.3,1,.8,1)))
    obj(bm,'finos','finos',0)
    # tapa de inspeccion con perillas
    box('mag-tapa',-2.28,-1.80,-.70,.70,z+.36,z+.375,'blue',.004).rotation_euler=(0,.10,0)
    for x,y in ((-2.22,-.64),(-2.22,.64),(-1.86,-.64),(-1.86,.64)): 
        cyl('perilla',.026,.03,.06,'black','z',(x,y,z+.375-.1*(x+2.04)),seg=8); cyl('perilla-v',.008,0,.03,'zinc','z',(x,y,z+.375-.1*(x+2.04)),seg=12)
    gearmotor((cx,-Y-.10,cz-.0),1.1,'x')
    # bajada del soluble sin finos hacia la tela
    prism('mag-vertedero',[(-1.80,z),(-1.50,z-.22),(-1.50,z-.16),(-1.76,z+.05)],-Y+.02,Y-.02,'blue',bev=.002)
    bm=bmesh.new(); n=60; rows=[]
    from mathutils import noise
    for i in range(16):
        f=i/15; r=[]
        for j in range(n+1):
            y=-(Y-.08)+2*(Y-.08)*j/n; y*=1-.08*f
            q=noise.noise(Vector((y*7,f*1.2,2)))
            r.append(bm.verts.new((-1.50+.13*math.sqrt(f)+.02*q*f,y,z-.17-(z-.17-BZ-.05)*f**1.25)))
        rows.append(r)
    for a,b in zip(rows,rows[1:]):
        for j in range(n): bm.faces.new((a[j],a[j+1],b[j+1],b[j]))
    o=obj(bm,'cortina','sheet',0,sharp=90); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.008
    # horquilla de dos bajadas y bridas
    hz=z+.345
    for y in (-.42,.42):
        cyl('bajada',.075,0,.12,'blue','z',(-2.02,y,hz-.02),seg=36); flange((-2.02,y,hz+.125),'z',.075,'blue',8)
    tube('horquilla',[(-2.02,-.42,hz+.14),(-2.02,-.42,hz+.36),(-2.02,.42,hz+.36),(-2.02,.42,hz+.14)],.075,'blue',R=.2,res=14)
    cyl('cuello',.10,hz+.34,hz+.54,'blue','z',(-2.02,0,0),seg=48); flange((-2.02,0,hz+.55),'z',.10,'blue',8)
    # atenuador: tolva cilindro-conica abierta
    a0=hz+.565; t=.006
    prof=[(.10,a0),(.10,a0+.06),(.52,a0+.40),(.52,a0+.86),(.555,a0+.86),(.555,a0+.872),(.52-t,a0+.872),(.52-t,a0+.40),(.10-t,a0+.06),(.10-t,a0)]
    lathe('atenuador',prof,'blue','z',(-2.02,0,0),seg=96,closed=True,sharp=25)
    lathe('atenuador-cordon',[(.522,a0+.395),(.527,a0+.402),(.522,a0+.41)],'blue','z',(-2.02,0,0),seg=96)
    cyl('atenuador-liquido',.51,a0+.66,a0+.665,'dirtyliq','z',(-2.02,0,0),seg=64,bev=0)
    for a in (0.9,2.4,4.0,5.5):
        x,y=-2.02+.5*math.cos(a),.5*math.sin(a); cyl('oreja',.03,-.005,.005,'blue','x',(x,y,a0+.90),seg=20)
    # soportes del atenuador
    for y in (-.93,.93):
        box('portico',-2.05,-1.99,y-.03,y+.03,z,a0+.5,'blue',.006); box('portico-brazo',-2.05,-1.99,min(y,y*.55),max(y,y*.55),a0+.44,a0+.5,'blue',.006)
    # entrada desde la nave: baja, codo con cupla roja, brida
    iz=a0+.70
    cyl('entrada-boca',.07,.50,.70,'blue','-x',(-2.02,0,iz),seg=36); flange((-2.74,0,iz),'x',.07,'green',8)
    tube('entrada',[(-2.75,0,iz),(-3.35,0,iz),(-3.35,0,6.6)],.07,'green',R=.15,res=14)
    coupling((-3.12,0,iz),'x',.07); coupling((-3.35,0,iz+.24),'z',.07); coupling((-3.35,0,5.4),'z',.07)
    for zc in (iz+.42,): band((-3.35,0,zc+.16),'z',.07,'mk_dirty',.13)
    band((-2.95,0,iz),'x',.07,'mk_dirty',.05)
    return a0

def bin_():
    x0,x1,y,zt,zb=-4.55,-3.42,.84,.88,.17
    def side(p): 
        bm=bmesh.new(); bm.faces.new([bm.verts.new(q) for q in p]); o=obj(bm,'carro-chapa','navy',0); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.006; b=o.modifiers.new('b','BEVEL'); b.width=.002
    i=.09
    T=[(x0,-y,zt),(x1,-y,zt),(x1,y,zt),(x0,y,zt)]; B=[(x0+i,-y+i,zb),(x1-i,-y+i,zb),(x1-i,y-i,zb),(x0+i,y-i,zb)]
    for k in range(4): side([T[k],T[(k+1)%4],B[(k+1)%4],B[k]])
    side(B)
    for a,b in ((0,1),(1,2),(2,3),(3,0)):
        P,Q=T[a],T[b]; box('carro-borde',min(P[0],Q[0])-.02,max(P[0],Q[0])+.02,min(P[1],Q[1])-.02,max(P[1],Q[1])+.02,zt-.03,zt+.012,'navy',.004) if 0 else tube('carro-borde',[P,Q],.014,'navy',res=4)
    for x in (x0+.2,x1-.2):
        for yy in (-y+.2,y-.2):
            cyl('rueda',.065,-.02,.02,'rubber','y',(x,yy,.065),seg=32,bev=.006); box('rueda-horq',x-.03,x+.03,yy-.03,yy+.03,.125,.172,'zinc',.004); 
            for s in (-1,1): box('rueda-placa',x-.018,x+.018,yy+s*.027-.002,yy+s*.027+.002,.055,.14,'zinc',.001)
    tube('carro-manija',[(x0+.02,-.25,.72),(x0-.09,-.25,.76),(x0-.09,.25,.76),(x0+.02,.25,.72)],.013,'zinc',R=.04,res=6)
    # contenido
    bm=bmesh.new(); from mathutils import noise; n=30; g=[]
    for a in range(n+1):
        r=[]
        for b in range(n+1):
            X=x0+.05+(x1-x0-.1)*a/n; Yy=-y+.05+(2*y-.1)*b/n; h=noise.noise(Vector((X*4,Yy*4,0)))*.05+noise.noise(Vector((X*14,Yy*14,0)))*.02
            r.append(bm.verts.new((X,Yy,.62+h+.10*math.exp(-((X-x1+.4)**2+Yy**2)/.12))))
        g.append(r)
    for a,b in zip(g,g[1:]):
        for j in range(n): bm.faces.new((a[j],a[j+1],b[j+1],b[j]))
    obj(bm,'residuos','sludge',0,sharp=80)

SX,SY,SZ=1.93,-.80,1.50
def skimmer():
    y0,y1=SY-.085,SY+.085; r=.56
    def arc(a,b,R,n=28): return [(SX+R*math.cos(math.radians(a+(b-a)*i/n)),SZ+R*math.sin(math.radians(a+(b-a)*i/n))) for i in range(n+1)]
    hood=arc(52,180,r)+[(SX-r,TZ1+.006),(SX+.30,TZ1+.006),(SX+.30,TZ1+.02),(SX-.02,SZ+.07)]
    # carcasa hueca: dos caras + canto
    for y,s in ((y0,-1),(y1,1)): prism('skimmer-cara',hood,min(y,y+s*.006),max(y,y+s*.006),'blue',bev=.002)
    A=arc(52,180,r); bm=bmesh.new(); V=[(bm.verts.new((a,y0,b)),bm.verts.new((a,y1,b))) for a,b in A+[(SX-r,TZ1+.006)]]
    for a,b in zip(V,V[1:]): bm.faces.new((a[0],a[1],b[1],b[0]))
    o=obj(bm,'skimmer-canto','blue',0); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.005; m.offset=0
    prism('skimmer-tapa-corte',[(SX-.02,SZ+.07),(SX-.014,SZ+.077),(A[0][0]+.004,A[0][1]),(A[0][0]-.004,A[0][1]+.006)],y0,y1,'black',bev=.001)
    cyl('skimmer-disco',.53,-.004,.004,'stain','y',(SX,SY,SZ),seg=128,bev=.001)
    cyl('skimmer-buje',.05,-.10,.10,'steel','y',(SX,SY,SZ),seg=32)
    # rasquetas + canaleta hacia la derecha
    e=(SX+.62,TZ1+.03); s0=(SX+.02,SZ+.06)
    for q in (-.012,.012): prism('rasqueta',[(s0[0],s0[1]+.012),(e[0]-.10,TZ1+.115),(e[0]-.10,TZ1+.10),(s0[0],s0[1]-.004)],SY+q-.003,SY+q+.003,'white',bev=.001)
    for y in (y0,y1): prism('canaleta-lado',[(SX+.02,SZ+.05),(e[0],TZ1+.06),(e[0],TZ1+.008),(SX+.02,TZ1+.008)],y-.003,y+.003,'blue',bev=.001)
    prism('canaleta-fondo',[(SX+.02,SZ+.0),(e[0],TZ1+.022),(e[0],TZ1+.018),(SX+.02,SZ-.004)],y0,y1,'blue',bev=.001)
    prism('aceite-canaleta',[(SX+.05,SZ+.012),(e[0]-.01,TZ1+.035),(e[0]-.01,TZ1+.022),(SX+.05,SZ-.002)],SY-.05,SY+.05,'oil',bev=.002)
    gearmotor((SX-.05,y0-.085,SZ+.0),1.15,'z')
    # bidon de aceite con manguera
    cyl('boquilla-aceite',.022,0,.10,'steel','-y',(e[0]-.06,y0,TZ1+.03),seg=20)
    bx,by=2.78,-.98
    lathe('bidon',[(0,.163),(.13,.163),(.145,.18),(.145,.50),(.13,.54),(.05,.57),(.05,.60),(0,.60)],'white','z',(bx,by,0),seg=48,bev=0)
    tube('manguera-aceite',[(e[0]-.06,y0-.09,TZ1+.03),(e[0]-.06,y0-.16,TZ1+.02),(bx-.10,by-.05,1.0),(bx,by,.80),(bx,by,.58)],.016,'green',R=.12,res=6)
    logo_tex('chapa_logo',os.path.join(AQUI,'chapa.png'),.17,.064,(SX-.24,y0-.0085,SZ+.16))
    # sensor de nivel
    cyl('nivel-tubo',.02,TZ1,TZ1+.30,'steel','z',(2.28,-.3,0),seg=24); cyl('nivel-cabezal',.05,TZ1+.30,TZ1+.42,'steel','z',(2.28,-.3,0),seg=36); cyl('nivel-cap',.052,TZ1+.42,TZ1+.44,'black','z',(2.28,-.3,0),seg=36); cyl('nivel-brida',.07,TZ1+.006,TZ1+.022,'steel','z',(2.28,-.3,0),seg=36)
    cyl('nivel-varilla',.008,.45,TZ1,'steel','z',(2.28,-.3,0),seg=16); lathe('nivel-flotante',[(0,-.05),(.05,-.03),(.055,0),(.05,.03),(0,.05)],'stain','z',(2.28,-.3,1.02),seg=36)

DECK=.162
def pumps():
    for k,y in enumerate((-.72,-.12)):
        x=3.02; z=.46
        # aspiracion: cuba -> valvula -> bomba
        cyl('aspiracion',.055,0,.18,'blue','x',(TX1,y,z),seg=36); flange((TX1+.18,y,z),'x',.055,'blue',8)
        ballvalve((TX1+.27,y,z),'x',.055,'red','z'); cyl('aspiracion2',.055,.34,.48,'navyblue','x',(TX1,y,z),seg=36); flange((TX1+.46,y,z),'x',.055,'navyblue',8)
        # voluta
        lathe('voluta',[(0,-.07),(.09,-.07),(.12,-.055),(.165,-.04),(.175,0),(.165,.04),(.13,.05),(.13,.09),(.10,.16),(0,.16)],'navyblue','x',(x,y,z),seg=56,bev=0)
        cyl('impulsion',.048,0,.24,'navyblue','z',(x,y+.0,z),seg=36); flange((x,y,z+.25),'z',.048,'navyblue',8)
        for i in range(8): 
            a=i*math.pi/4; bolt((x+.052,y+.15*math.cos(a),z+.15*math.sin(a)),'x',.8)
        motor('bomba',(x+.18,y,z),'x',.155,.52,'navyblue',34)
        for xx in (x+.26,x+.50): box('bomba-pata',xx-.03,xx+.03,y-.15,y+.15,DECK+.03,z-.12,'navyblue',.006)
        box('bomba-base',x-.08,x+.62,y-.17,y+.17,DECK,DECK+.03,'blue',.004)
        for xx in (x+.0,x+.56):
            for yy in (-.14,.14): bolt((xx,y+yy,DECK+.03),'z',.9)
        # subida al colector
        tube('impulsion-cano',[(x,y,z+.27),(x,y,1.36),(x,.45,1.36)],.045,'green',R=.12) if k==0 else tube('impulsion-cano',[(x,y,z+.27),(x,y,1.36)],.045,'green')
        ballvalve((x,y,z+.38),'z',.045,'yellow','-y' if 0 else 'x'); coupling((x,y,z+.56),'z',.045); gauge((x,y-.06,z+.70)); cyl('gauge-t',.009,0,.06,'steel','-y',(x,y,z+.70),seg=12)
    # colector -> intercambiador (boca superior)
    tube('colector',[(3.02,.45,1.36),(3.55,.45,1.36),(3.55,.32,1.36),(3.80,.32,1.36)],.045,'green',R=.1); coupling((3.28,.45,1.36),'x',.045)
    band((3.42,.45,1.36),'x',.045,'mk_clean',.05)
    # bandeja portacables
    box('bandeja',2.62,2.72,-1.13,-.95,DECK,DECK+.05,'galv',.002) if 0 else None

def exchanger():
    xa,xb,yc,w,z0,z1=3.86,4.40,.45,.27,.26,1.78
    for x in (xa,xb): prism('placa-bastidor',[(yc-w,z0),(yc+w,z0),(yc+w,z1-.04),(yc+w-.04,z1),(yc-w+.04,z1),(yc-w,z1-.04)],x,x+.035,'navy',plane='yz',bev=.004)
    n=52; bm=bmesh.new(); L=(xb-xa-.06)
    for i in range(n):
        x=xa+.045+L*i/n
        bmesh.ops.create_cube(bm,size=1,matrix=Matrix.Translation((x,yc,(z0+z1)/2))@Matrix.Diagonal((.0062,2*w-.05-(.012 if i%2 else 0),z1-z0-.12-(.012 if i%2 else 0),1)))
    obj(bm,'placas','plate',0)
    bm=bmesh.new()
    for i in range(n): 
        x=xa+.0495+L*i/n; bmesh.ops.create_cube(bm,size=1,matrix=Matrix.Translation((x,yc,(z0+z1)/2))@Matrix.Diagonal((.0014,2*w-.046,z1-z0-.116,1)))
    obj(bm,'placas-acero','steel',0)
    cyl('guia-sup',.02,xa,xb+.45,'zinc','x',(0,yc,z1-.05),seg=20); cyl('guia-inf',.02,xa,xb+.45,'zinc','x',(0,yc,z0+.05),seg=20); box('guia-col',xb+.42,xb+.47,yc-.04,yc+.04,DECK,z1-.02,'navy',.005)
    for z in (.42,.78,1.14,1.50):
        for s in (-1,1):
            y=yc+s*(w+.022); cyl('tensor',.011,xa-.05,xb+.16,'zinc','x',(0,y,z),seg=16); cyl('tensor-funda',.017,xb+.04,xb+.15,'red','x',(0,y,z),seg=18)
            for x in (xa-.02,xb+.035): cyl('tuerca',.024,0,.022,'zinc','x',(x,y,z),seg=6,bev=.002)
            for x in (xa,xb): box('oreja-tensor',x+.002,x+.033,min(yc+s*(w-.01),y+s*.018),max(yc+s*(w-.01),y+s*.018),z-.03,z+.03,'navy',.003)
    for y in (yc-w+.06,yc+w-.06): box('pie',xa-.03,xb+.08,y-.03,y+.03,DECK,z0+.0,'blue',.004)
    for y in (.32,.58):
        for z in (.46,1.36): flange((xa-.018,y,z),'x',.045,'green',8,pair=True)
    # agua de torre: canos negros que bajan de la nave
    for y,z,xx in ((.58,1.36,3.62),(.58,.46,3.74)):
        tube('agua-torre',[(xa-.03,y,z),(xx,y,z),(xx,y+ .24,z),(xx,y+.24,6.6)],.042,'black',R=.09); coupling((xx,y+.24,z+.35),'z',.042); band((xx,y+.24,z+.75),'z',.042,'mk_water',.08)
    logo_tex('chapa_logo',os.path.join(AQUI,'chapa.png'),.001,.001,(0,9,0))

FX=(5.08,5.72); FY=.22
def bags(open_=False):
    # mesa con agujeros redondos
    x0,x1,y0,y1,zt=4.80,6.00,FY-.24,FY+.24,.60
    box('mesa-tapa',x0,x1,y0,y1,zt-.008,zt,'blue',.002)
    def holed(plane,a0,a1,t):
        o=None; bm=bmesh.new(); hs=[(FX[0],.36,.14),(FX[1],.36,.14)] if plane=='xz' else [(FY,.36,.14)]
        # placa con agujeros: puente por tramos
        cu=D.curves.new('mesa-lado','CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=.004; cu.bevel_depth=.001
        s=cu.splines.new('POLY'); P=[(a0,DECK),(a1,DECK),(a1,zt-.008),(a0,zt-.008)]; s.points.add(3); s.use_cyclic_u=True
        for i,p in enumerate(P): s.points[i].co=(*p,0,1)
        for cx,cz,r in hs:
            s=cu.splines.new('POLY'); N=48; s.points.add(N-1); s.use_cyclic_u=True
            for i in range(N): s.points[i].co=(cx+r*math.cos(2*math.pi*i/N),cz+r*math.sin(2*math.pi*i/N),0,1)
        o=D.objects.new('mesa-lado',cu); lib.COL.objects.link(o); cu.materials.append(M['blue']); bm.free()
        if plane=='xz': o.rotation_euler=(math.pi/2,0,0); o.location=(0,t,0)
        else: o.rotation_euler=(math.pi/2,0,math.pi/2); o.location=(t,0,0)
    holed('xz',x0,x1,y0+.004); holed('xz',x0,x1,y1-.004); holed('yz',y0,y1,x0+.004); holed('yz',y0,y1,x1-.004)
    r=.165
    for x in FX:
        b=.60
        lathe('filtro-cuerpo',[(0,b),(r,b),(r,b+1.12),(r+.045,b+1.12),(r+.045,b+1.145),(0,b+1.145)],'blue','z',(x,FY,0),seg=80,bev=.003,sharp=40)
        cyl('filtro-junta',r+.04,b+1.145,b+1.151,'rubber','z',(x,FY,0),seg=64,bev=0)
        R=r+.045; lathe('filtro-domo',[(R,b+1.151),(R,b+1.175),(r+.012,b+1.18)]+[((r+.008)*math.cos(t),b+1.19+.11*math.sin(t)) for t in [i*math.pi/2/14 for i in range(15)]],'blue','z',(x,FY,0),seg=80,sharp=30)
        for i in range(4):
            a=math.pi/4+i*math.pi/2; px,py=x+(R+.012)*math.cos(a),FY+(R+.012)*math.sin(a)
            box('bulon-orej',-.02,.03,-.018,.018,-.035,.035,'blue',.003,rot=(0,0,a)).location=(px,py,b+1.155)
            cyl('bulon-ojo',.008,b+1.10,b+1.235,'zinc','z',(px+.012*math.cos(a),py+.012*math.sin(a),0),seg=12); cyl('bulon-perilla',.026,b+1.20,b+1.235,'black','z',(px+.012*math.cos(a),py+.012*math.sin(a),0),seg=8,bev=.005)
        cyl('filtro-purga',.022,0,.12,'steel','-y',(x,FY-.05,.50),seg=20)
        logo_tex('chapa_logo',os.path.join(AQUI,'chapa.png'),.14,.053,(x,FY-r-.012,1.42)); box('chapa-sop',x-.075,x+.075,FY-r-.011,FY-r+.05,1.388,1.452,'blue',.002)
        for i in range(3): cyl('filtro-aro',r+.004,b+.02+i*.0,b+.035,'blue','z',(x,FY,0),seg=64) if i==0 else None
    z=1.56
    # intercambiador -> filtro 1 ; filtro1 -> filtro2 ; bocas con brida al frente
    ya=FY-.165-.09; 
    for x in FX: cyl('boca',.045,.14,.255,'blue','-y',(x,FY,z),seg=30); flange((x,ya-.0,z),'y',.045,'green',8)
    yb=ya-.10
    tube('puente',[(FX[0],ya-.01,z),(FX[0],yb,z),(FX[1],yb,z),(FX[1],ya-.01,z)],.045,'green',R=.08)
    cx=(FX[0]+FX[1])/2; ballvalve((cx-.13,yb,z),'x',.045,'red','z'); ballvalve((cx+.13,yb,z),'x',.045,'red','z')
    cyl('gauge-t',.009,0,.10,'steel','z',(cx,yb,z+.04),seg=12); gauge((cx,yb-.005,z+.18),r=.055)
    # bajada con cupla roja al colector inferior
    tube('bajada-hp',[(cx,yb,z),(cx,yb,.30),(cx-.0,-.60,.30)],.04,'green',R=.09); coupling((cx,yb,1.30),'z',.04); flange((cx,yb,1.02),'z',.04,'green',8); band((cx,yb,.80),'z',.04,'mk_clean',.07)
    # salida del intercambiador (boca inferior) hacia filtros y baja presion
    coupling((4.05,-.02,.46),'x',.055)
    X=4.62; tube('baja-presion',[(3.83,.32,.46),(3.60,.32,.46),(3.60,-.02,.46),(X,-.02,.46),(X,-.02,1.95),(X,.62,1.95),(X,.62,6.6)],.055,'green',R=.14,res=14)
    coupling((X,-.02,.72),'z',.055); ballvalve((X,-.02,1.05),'z',.055,'yellow','x'); coupling((X,.62,2.35),'z',.055); band((X,-.02,1.42),'z',.055,'mk_clean',.12); band((X,.62,2.9),'z',.055,'mk_clean',.14)
    q=1.24; tube('a-filtro',[(X,-.02,q),(X,.56,q),(FX[1],.56,q),(FX[1],FY+.1,q)],.04,'green',R=.09); tube('a-filtro1',[(FX[0],.56,q),(FX[0],FY+.1,q)],.04,'green'); coupling((X,.22,q),'y',.04)
    for x in FX: flange((x,FY+.24,q),'y',.04,'green',8)
    # bombas verticales multietapa
    for x in (5.02,5.78):
        y=-.72; box('vert-base',x-.11,x+.11,y-.13,y+.13,DECK,DECK+.03,'black',.004)
        lathe('vert-pie',[(0,DECK+.03),(.10,DECK+.03),(.10,DECK+.06),(.078,DECK+.09),(.078,DECK+.17),(.092,DECK+.18),(.092,DECK+.20),(0,DECK+.20)],'black','z',(x,y,0),seg=48)
        cyl('vert-camisa',.066,DECK+.20,DECK+.50,'stain','z',(x,y,0),seg=56)
        for i in range(4):
            a=math.pi/4+i*math.pi/2; cyl('vert-tensor',.006,DECK+.18,DECK+.54,'zinc','z',(x+.082*math.cos(a),y+.082*math.sin(a),0),seg=12)
        lathe('vert-cabeza',[(0,DECK+.50),(.092,DECK+.50),(.092,DECK+.53),(.06,DECK+.56),(.06,DECK+.64),(.09,DECK+.66),(.09,DECK+.68),(0,DECK+.68)],'black','z',(x,y,0),seg=48)
        motor('vert-motor',(x,y,DECK+.69),'z',.092,.33,'motorblue',26,'x')
        for s in (-1,1): cyl('vert-boca',.034,0,.15,'black','x' if s>0 else '-x',(x,y,DECK+.12),seg=28); flange((x+s*.165,y,DECK+.12),'x',.034,'black',4,R=.075)
    zc=DECK+.12
    tube('col-asp',[(5.02+.18,-.72,zc),(5.78-.18,-.72,zc)],.034,'green'); tube('col-asp-t',[(cx,-.58,.30),(cx,-.72,zc)],.034,'green')
    # impulsion alta presion
    tube('hp1',[(5.78+.18,-.72,zc),(6.20,-.72,zc),(6.20,-.72,.95),(6.20,.62,.95),(6.20,.62,6.6)],.038,'green',R=.1,res=12); tube('hp0',[(5.02-.18,-.72,zc),(4.72,-.72,zc),(4.72,-.98,zc),(6.20,-.98,zc),(6.20,-.74,zc)],.03,'green',R=.07)
    coupling((6.20,-.72,.62),'z',.038); ballvalve((6.20,-.30,.95),'y',.038,'yellow','z'); coupling((6.20,.62,1.5),'z',.038); band((6.20,.10,.95),'y',.038,'mk_hp',.09); band((6.20,.62,2.4),'z',.038,'mk_hp',.12); gauge((6.20,-.79,.80)); 

def cabinet():
    x0,x1,y0,y1=6.75,7.95,-.55,.0; z0,z1=.12,2.12
    box('tablero-zocalo',x0+.01,x1-.01,y0+.015,y1-.01,0,z0,'black',.003); box('tablero',x0,x1,y0,y1,z0,z1,'beige',.008)
    xm=x0+.66
    for a,b in ((x0+.006,xm-.0025),(xm+.0025,x1-.006)): box('tablero-puerta',a,b,y0-.02,y0,z0+.01,z1-.012,'beige',.005)
    Y=y0-.02
    for x in (xm-.075,xm+.075):
        box('manija-base',x-.016,x+.016,Y-.008,Y,1.0,1.17,'steel',.004); box('manija-pal',x-.009,x+.009,Y-.02,Y-.006,1.02,1.15,'black',.004)
    cx=x0+.33
    logo_tex('chapa_logo',os.path.join(AQUI,'chapa.png'),.34,.128,(cx,Y-.0035,1.90)); box('logo-base',cx-.175,cx+.175,Y-.003,Y,1.832,1.968,'steel',.001)
    box('hmi-marco',cx-.16,cx+.16,Y-.012,Y,1.50,1.74,'black',.006); logo_tex('hmi',os.path.join(AQUI,'hmi.png'),.27,.17,(cx,Y-.0126,1.62))
    for i,c in enumerate(('green_led','yellow','white','black')):
        x=cx-.10+i*.066; cyl('pulsador-aro',.0165,0,.006,'steel','-y',(x,Y,1.42),seg=28); cyl('pulsador',.0125,.006,.016,c,'-y',(x,Y,1.42),seg=28); box('pulsador-chapa',x-.018,x+.018,Y-.0012,Y,1.448,1.462,'yellow',0)
    cyl('parada-base',.034,0,.004,'yellow','-y',(cx,Y,1.29),seg=36); lathe('parada',[(0,.0),(.013,.0),(.013,.02),(.024,.024),(.024,.034),(.018,.04),(0,.041)],'red','-y',(cx,Y,1.29),seg=36)
    for x in (x0+.09,x1-.09):
        lathe('cancamo',[(.018+.007*math.cos(t),.007*math.sin(t)) for t in [i*math.pi/4 for i in range(8)]],'zinc','y',(x,(y0+y1)/2,z1+.028),seg=24,closed=True); cyl('cancamo-b',.014,0,.008,'zinc','z',(x,(y0+y1)/2,z1),seg=20)
    for i in range(9): box('tablero-rejilla',x1-.44,x1-.16,Y-.006,Y,.42+i*.018,.428+i*.018,'black',.001)
    # columna luminosa
    x=x1-.25; cyl('baliza-pie',.012,0,.10,'steel','z',(x,-.28,z1),seg=16)
    for i,c in enumerate(('green_led','yellow','red')): cyl('baliza',.03,.10+i*.052,.15+i*.052,c,'z',(x,-.28,z1),seg=32)
    cyl('baliza-tapa',.031,.256,.27,'black','z',(x,-.28,z1),seg=32)
    # conductos corrugados al skid
    for k,y in enumerate((-.12,-.2)): tube('conducto',[(x0+.02,y,.07),(6.45,y,.06)],.024,'black',R=.06)
def cabling():
    # bandeja portacables galvanizada por el borde de la cuba (como en la foto)
    for a,b in ((.98,2.47),): 
        y=-TY-.0
        box('band-b',a,b,-TY-.11,-TY-.045,TZ1-.075,TZ1-.071,'galv',.001); box('band-c',a,b,-TY-.112,-TY-.109,TZ1-.075,TZ1-.01,'galv',.001)
    for i in range(12): box('band-r',1.03+i*.12,1.09+i*.12,-TY-.1135,-TY-.1118,TZ1-.05,TZ1-.035,'black',0)
    box('band-v',TX1+.012,TX1+.016,-TY+.02,-TY+.10,.2,TZ1-.02,'galv',.001); 
    box('caja',.58,.88,-TY-.16,-TY-.012,TZ1+.03-.36,TZ1+.03,'beige',.006); box('caja-tapa',.585,.875,-TY-.168,-TY-.158,TZ1-.325,TZ1+.025,'beige',.004); cyl('caja-cierre',.009,0,.006,'black','-y',(.85,-TY-.168,TZ1-.15),seg=16)
    for x,(p,q,z) in zip((.65,.72,.79),((SX-.05,-.98,1.75),(BX1+.42,-.90,1.88),(1.2,-1.09,TZ1-.05))):
        cable([(x,-TY-.09,TZ1+.03),(x,-TY-.09,TZ1+.09),(x+.12,-TY-.03,TZ1+.05),(p-.12,q-.03,TZ1+.02),(p,q,z)],.0055)

def liquids_drops(xa=-2.25,xb=.3,level=1.02):
    bm=bmesh.new()
    for i in range(1000):
        x=xa+.235*round((rnd.uniform(xa,xb)-xa)/.235)+rnd.gauss(0,.035); y=-.95+1.6*rnd.random()**1.5 if 0 else rnd.uniform(-.74,.70); f=rnd.random(); z=BZ-.09-(BZ-.09-level)*f; L=.010+.03*f; r=rnd.uniform(.0026,.0050)
        bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1,matrix=Matrix.Translation((x,y,z))@Matrix.Diagonal((r,r,L,1)))
    obj(bm,'gotas','drop',0,sharp=180)
    for i in range(34): 
        x,y,r=rnd.uniform(xa,xb),rnd.uniform(-.98,.7),rnd.uniform(.012,.05); lathe('onda',[(r-.006,-.001),(r,.0014),(r+.006,-.001)],'clean','z',(x,y,level),seg=32)
def lights():
    def area(n,loc,rot,sx,sy,p,c=(1,1,1)):
        l=D.lights.new(n,'AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=p; l.color=c; o=D.objects.new(n,l); lib.COL.objects.link(o); o.location=loc; o.rotation_euler=rot; o.visible_camera=False; return o
    area('techo1',(-1,-1.0,7.2),(0,0,0),9,.8,260); area('techo2',(4,-3.2,7.2),(0,0,0),9,.8,260); area('techo3',(1,3,7.2),(0,0,0),12,1.0,260)
    area('clave',(-7,-8,6.0),(math.radians(58),0,math.radians(-42)),2.2,1.6,1500,(1,.96,.90)); area('relleno',(9,-7,4),(math.radians(68),0,math.radians(50)),5,4,70,(.92,.96,1))
    w=D.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; b=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); b.inputs[0].default_value=(.88,.93,1,1); b.inputs[1].default_value=.12
def camera(p,t,lens,fstop=None):
    c=D.cameras.new('cam'); o=D.objects.new('cam',c); lib.COL.objects.link(o); o.location=p; d=Vector(t)-Vector(p); o.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); c.lens=lens; c.sensor_width=36
    if fstop: c.dof.use_dof=True; c.dof.focus_distance=d.length; c.dof.aperture_fstop=fstop
    bpy.context.scene.camera=o; return o
def build(mode='full'):
    reset(); lib._cache.clear(); M.clear(); lib.COL=bpy.context.scene.collection; materials()
    hall(); skid()
    cut={'full':None,'f02':(-2.35,.35)}.get(mode)
    tank(cut); belt((-1.40,.36) if cut else None); rollo(); magnetic(mode=='f01'); bin_(); skimmer(); pumps(); exchanger(); bags(); cabinet(); cabling()
    if cut: liquids_drops()
    lights()
SHOTS={'full':((-2.9,-12.2,3.6),(1.36,0,1.36),36,None),'f02':((.75,-5.3,2.95),(-.93,-.1,1.42),40,None),'skim':((3.35,-3.4,2.35),(1.75,-.5,1.45),50,None),'right':((6.0,-6.2,2.5),(4.9,0,1.05),38,None),'left':((-6.4,-4.6,3.2),(-2.5,0,1.9),40,None)}
PTS={'nozzles':(-1.45,-.35,2.0),'newCloth':(1.03,-.70,2.32),'sludge':(-1.98,.40,1.63),'cloth':(-.62,-.77,1.602),'drip':(-.45,-.85,1.14),'usedCloth':(-3.58,-.70,1.1),'tank':(-.6,-1.02,.55)}
def project(shot,cam):
    from bpy_extras.object_utils import world_to_camera_view as f
    import json; bpy.context.view_layer.update(); json.dump({k:[f(bpy.context.scene,cam,Vector(v)).x,1-f(bpy.context.scene,cam,Vector(v)).y] for k,v in PTS.items()},open(f'{AQUI}/out/{shot}.json','w'))
def render(shot,out,w,h,spp):
    s=bpy.context.scene; p,t,l,f=SHOTS[shot]; cam=camera(p,t,l,f)
    s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'
    c.max_bounces=6; c.diffuse_bounces=3; c.glossy_bounces=3; c.transmission_bounces=4; c.transparent_max_bounces=10; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=4
    s.render.resolution_x=w; s.render.resolution_y=h; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - High Contrast'; s.view_settings.exposure=.3
    project(shot,cam)
    s.render.filepath=out; s.render.image_settings.file_format='PNG'; s.render.threads_mode='AUTO'; s.render.use_persistent_data=True
    bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    import time
    mode=sys.argv[1]; global_only=len(sys.argv)>5; shots=sys.argv[2].split(','); w=int(sys.argv[3]); spp=int(sys.argv[4]); t=time.time(); build(mode); print('build',time.time()-t,len(D.objects),flush=True)
    if global_only:
        for sh in shots: bpy.context.scene.render.resolution_x=1600; bpy.context.scene.render.resolution_y=900; project(sh,camera(*SHOTS[sh]))
        sys.exit()
    for sh in shots:
        t=time.time(); render(sh,f'{AQUI}/out/{mode}_{sh}.png',w,w*9//16,spp); print(sh,'render',time.time()-t,flush=True)
