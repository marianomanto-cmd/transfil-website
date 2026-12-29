"""Diagrama de máquinas de /conformado: planta completa.
Topología según la pág. 4 del catálogo de filtración publicado. Uso:
  python3 planta.py <vista: ancho|alto> <capa: base|c0|c1|c2|c3|z|todo> <ancho px> <muestras> [salida]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import lib, central as C; from lib import *
import json,time
from mathutils import noise
OUT=os.environ.get('PLANTA_OUT','/tmp/planta').rstrip('/')+'/'
YL=7.0; ZL=1.16; RT=.075           # eje de la línea de conformado y radio del tubo
PX,PY=-7.7,3.15                    # pozo del back
TX,TY=-6.35,-3.75                  # torres
def mats():
    mat('g1','#a4acb5',.42,0,.15,noise=.05); mat('g2','#7b848f',.45,0,.1,noise=.05); mat('g3','#575f6a',.5,0,.1); mat('gl','#bcc3ca',.45,0,.1,noise=.04)
    mat('tubo','#b9bec4',.24,1,noise=.06); mat('cobre','#b4632f',.25,1); mat('concreto','#a9adb0',.85,noise=.05); mat('frp','#b7bec6',.55,noise=.04)
    for i,c in enumerate(('#7a4010','#00a0e4','#0a2a80','#14833f')): mat(f'c{i}',c,.38,0,.25)
CIRC={}; PATHS={}
def cpipe(i,name,pts,r,R=None):
    r*=RS; o=tube(f'c{i}-{name}',pts,r,f'c{i}',R=R or max(r*2.4,.22),res=10); CIRC.setdefault(i,[]).append(o)
    PATHS.setdefault(i,{})[name]=[tuple(p) for p in fillet(pts,R or max(r*2.4,.22),12)]; return o
# ── línea de conformado ───────────────────────────────────────────────
def bed(x0,x1,z=.72,w=.52):
    box('bancada',x0,x1,YL-w,YL+w,.09,z,'g1',.02); box('bancada-zocalo',x0+.05,x1-.05,YL-w+.05,YL+w-.05,0,.09,'g3',.004)
    box('bancada-tapa',x0-.03,x1+.03,YL-w-.03,YL+w+.03,z,z+.05,'g2',.008)
    n=max(1,round((x1-x0)/1.1)); s=(x1-x0)/n
    for i in range(n): box('bancada-panel',x0+i*s+.09,x0+(i+1)*s-.09,YL-w-.012,YL-w,.2,z-.1,'g2',.008)
    return z+.05
def roll(x,z):
    lathe('rodillo-perfil',[(0,-.17),(.12,-.17),(.15,-.16),(.15,-.085)]+[(.15-.062*math.cos(a),.085*math.sin(a)) for a in [(-1+i/5)*math.pi/2 for i in range(1,10)]]+[(.15,.085),(.15,.16),(.12,.17),(0,.17)],'steel','y',(x,YL,z),seg=40)
    cyl('rodillo-eje',.042,-.50,.95,'steel','y',(x,YL,z),seg=20); cyl('rodillo-tuerca',.062,-.505,-.45,'g3','y',(x,YL,z),seg=6)
def stand(x,zb):
    for s in (-1,1):
        y=YL+s*.32
        for q in (-1,1): box('caja-col',x+q*.13-.045,x+q*.13+.045,y-.09,y+.09,zb,1.72,'gl',.01)
        box('caja-yugo',x-.19,x+.19,y-.1,y+.1,1.72,1.82,'gl',.012)
        for z in (ZL-.215,ZL+.215): box('caja-soporte',x-.085,x+.085,y-.075,y+.075,z-.09,z+.09,'g3',.008)
        cyl('caja-husillo',.022,ZL+.3,1.98,'steel','z',(x,y,0),seg=14); cyl('caja-volante',.06,1.95,1.98,'g3','z',(x,y,0),seg=24)
    box('caja-puente',x-.05,x+.05,YL-.22,YL+.22,1.74,1.80,'gl',.008)
    roll(x,ZL-.215); roll(x,ZL+.215)
def group(xs,x0,x1):
    zb=bed(x0,x1)
    for x in xs: stand(x,zb)
    # reductores y transmisión por detrás
    box('transmision',x0+.05,x1-.05,YL+.95,YL+1.35,.09,1.55,'g2',.02)
    for x in xs: box('transmision-tapa',x-.16,x+.16,YL+.94,YL+.95,.85,1.48,'g3',.006)
    motor('mot-linea',(x0+.3,YL+1.36,.55),'y',.17,.5,'g3',22)
def strip():
    """fleje que se cierra hasta ser tubo"""
    x0,x1,xe=-10.1,-5.15,10.35; bm=bmesh.new(); rows=[]; W=2*math.pi*RT; n=26
    xs=[x0+(x1-x0)*i/60 for i in range(61)]
    for x in xs:
        f=max(0,min(1,(x+9.4)/(x1+9.4))); f=f*f*(3-2*f); th=max(.01,f*2*math.pi*.985); R=W/th; r=[]
        for j in range(n+1):
            a=(j/n-.5)*th; r.append(bm.verts.new((x,YL+R*math.sin(a),ZL-RT+R-R*math.cos(a))))
        rows.append(r)
    for a,b in zip(rows,rows[1:]):
        for j in range(n): bm.faces.new((a[j],a[j+1],b[j+1],b[j]))
    o=obj(bm,'fleje','tubo',0,sharp=60); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.008
    cyl('tubo',RT,x1-.02,xe,'tubo','x',(0,YL,ZL),seg=48,bev=.002); cyl('tubo-hueco',RT*.86,xe-.01,xe+.002,'black','x',(0,YL,ZL),seg=40,bev=0)
def welder(x=-3.75):
    zb=bed(x-.75,x+.75,.72)
    for s in (-1,1):
        lathe('rodillo-soldadura',[(0,-.11),(.13,-.11),(.15,-.07)]+[(.15-.055*math.cos(a),.07*math.sin(a)) for a in [(-1+i/4)*math.pi/2 for i in range(1,8)]]+[(.15,.07),(.13,.11),(0,.11)],'steel','z',(x+.28,YL+s*.17,ZL),seg=40)
        box('soporte-soldadura',x+.10,x+.46,YL+s*.17-.10,YL+s*.17+.10,zb,ZL-.13,'g3',.008); box('soporte-sup',x+.16,x+.40,YL+s*.17-.07,YL+s*.17+.07,ZL+.12,ZL+.22,'gl',.01)
    for k in range(3): lathe('bobina',[(.125+.018*math.cos(t),.018*math.sin(t)) for t in [i*math.pi/5 for i in range(10)]],'cobre','x',(x-.16+k*.055,YL,ZL),seg=48,closed=True)
    # generador de alta frecuencia
    prism('cabezal-hf',[(YL+.16,ZL-.05),(YL+.16,ZL+.12),(YL+.75,2.05),(YL+1.5,2.05),(YL+1.5,1.15),(YL+.95,1.15),(YL+.55,ZL-.05)],x-.27,x+.08,'gl','yz',bev=.012)
    box('generador',x-.62,x+.62,YL+1.25,YL+2.35,.08,2.35,'g1',.02); box('generador-zocalo',x-.6,x+.6,YL+1.27,YL+2.33,0,.08,'g3',0)
    for q in (-1,1): box('generador-puerta',x+q*.31-.285,x+q*.31+.285,YL+1.235,YL+1.25,.2,2.2,'gl',.008)
    for i in range(8): box('generador-rejilla',x+.62,x+.626,YL+1.55,YL+2.05,1.5+i*.05,1.525+i*.05,'g3',0)
def cooling(x0=-2.35,x1=.25):
    w=.5; box('tunel-base',x0,x1,YL-w,YL+w,.09,.9,'g1',.02); box('tunel-zocalo',x0+.05,x1-.05,YL-w+.05,YL+w-.05,0,.09,'g3',0)
    for i in range(2):
        a=x0+.12+i*(x1-x0)/2; box('tunel-panel',a,a+(x1-x0)/2-.24,YL-w-.012,YL-w,.2,.76,'g2',.008)
    box('tunel-labio',x0-.03,x1+.03,YL-w-.03,YL+w+.03,.9,.94,'g2',.006)
    P=[(YL-w,.94),(YL-w,1.38),(YL-.26,1.62),(YL+.26,1.62),(YL+w,1.38),(YL+w,.94)]
    prism('tunel-campana',P,x0,x1,'gl','yz',bev=.014)
    for x in (x0-.004,x1+.004): cyl('tunel-boca',.135,-.004,.004,'black','x',(x,YL,ZL),seg=40,bev=0); lathe('tunel-aro',[(.135,-.012),(.165,-.012),(.165,.012),(.135,.012)],'g3','x',(x,YL,ZL),seg=40,closed=True)
    for i in range(3):
        a=x0+.16+i*(x1-x0-.1)/3; o=box('tunel-tapa',0,(x1-x0)/3-.16,-.15,.15,-.006,.006,'g1',.004); o.location=(a+((x1-x0)/3-.16)/2,YL-w+.115,1.51); o.rotation_euler=(math.atan2(.24,.24),0,0)
        handle((a+((x1-x0)/3-.16)/2,YL-w+.09,1.50),'x')
def saw(x0=6.75,x1=9.75):
    zb=bed(x0,x1,.72)
    for y in (YL-.3,YL+.3): box('guia',x0+.1,x1-.1,y-.03,y+.03,zb,zb+.05,'steel',.004)
    xc=x0+.95; box('carro-corte',xc-.42,xc+.42,YL-.42,YL+.42,zb+.05,zb+.17,'g3',.01)
    for q in (-.3,.3): box('mordaza',xc+q-.06,xc+q+.06,YL-.17,YL+.17,zb+.17,ZL+.13,'gl',.01)
    prism('brazo-corte',[(YL+.18,zb+.17),(YL+.42,zb+.17),(YL+.46,1.9),(YL+.05,2.16),(YL-.05,1.98),(YL+.2,1.75)],xc-.19,xc-.07,'gl','yz',bev=.01)
    cyl('disco',.36,-.006,.006,'steel','x',(xc+.02,YL,1.62),seg=72,bev=0); D0=[(.40*math.cos(a),.40*math.sin(a)) for a in [i*math.pi/20 for i in range(21)]]
    prism('disco-guarda',[(YL+a,1.62+b) for a,b in D0],xc-.03,xc+.07,'g1','yz',bev=.008); motor('mot-corte',(xc-.2,YL,1.62),'-x',.15,.42,'g3',20)
    for i in range(3): 
        x=xc+.95+i*.5; cyl('rodillo-mesa',.05,-.26,.26,'steel','y',(x,YL,ZL-RT-.05),seg=24)
        for s in (-1,1): box('rodillo-sop',x-.035,x+.035,YL+s*.29-.02,YL+s*.29+.02,zb,ZL-.07,'g3',.004)
def applicator(x=5.75):
    w=.36; box('aplicador-placa',x-w-.06,x+w+.06,YL-.62,YL+.50,0,.04,'blue',.004); box('aplicador-base',x-w,x+w,YL-.56,YL+.44,.04,.86,'blue',.012)
    box('aplicador-puerta',x-w+.06,x+w-.06,YL-.575,YL-.56,.14,.76,'blue',.006); handle((x,YL-.575,.62),'x',up='z') if 0 else box('aplicador-manija',x+.16,x+.20,YL-.60,YL-.575,.40,.54,'black',.004)
    box('aplicador-camara',x-w,x+w,YL-.30,YL+.30,.86,1.52,'blue',.012)
    for s in (-1,1): cyl('aplicador-boca',.13,-.004,.004,'black','x',(x+s*(w+.003),YL,ZL),seg=40,bev=0); lathe('aplicador-aro',[(.13,-.014),(.165,-.014),(.165,.014),(.13,.014)],'blue','x',(x+s*w,YL,ZL),seg=40,closed=True)
    box('aplicador-visor',x-.2,x+.2,YL-.306,YL-.30,1.0,1.38,'panel_glass',.004)
    box('aplicador-columna',x-.22,x+.22,YL-.22,YL+.22,1.52,2.0,'blue',.01); box('aplicador-cabezal',x-.33,x+.33,YL-.34,YL+.30,2.0,2.55,'blue',.014)
    lathe('aplicador-vent-aro',[(.17,-.01),(.205,-.01),(.205,.012),(.17,.012)],'black','-y',(x,YL-.342,2.28),seg=48,closed=True); cyl('aplicador-vent',.17,0,.003,'black','-y',(x,YL-.342,2.28),seg=48,bev=0)
    for i in range(6): 
        o=box('aplicador-aspa',-.03,.03,-.003,.003,.02,.15,'g3',.002); o.location=(x,YL-.35,2.28); o.rotation_euler=(0,i*math.pi/3,0)
        o.location=(x+.085*math.sin(i*math.pi/3),YL-.35,2.28+.085*math.cos(i*math.pi/3))
    C.logo_tex('chapa_logo',C.HERE+'/chapa.png',.26,.098,(x,YL-.347,1.76)) if 0 else C.logo_tex('chapa_logo',C.HERE+'/chapa.png',.26,.098,(x,YL-.2235,1.76))
# ── back de transferencia, en pozo ────────────────────────────────────
PW=1.22
def back():
    t=.12; zb=-1.35
    box('pozo-piso',PX-PW,PX+PW,PY-PW,PY+PW,zb-.05,zb,'concreto',0)
    box('pozo-n',PX-PW-t,PX+PW+t,PY+PW,PY+PW+t,zb,-.001,'concreto',0); box('pozo-s',PX-PW-t,PX+PW+t,PY-PW-t,PY-PW,zb,-.001,'concreto',0)
    box('pozo-o',PX-PW-t,PX-PW,PY-PW,PY+PW,zb,-.001,'concreto',0); box('pozo-e',PX+PW,PX+PW+t,PY-PW,PY+PW,zb,-.001,'concreto',0)
    for a in ((PX-PW-.05,PX+PW+.05,PY+PW,PY+PW+.05),(PX-PW-.05,PX+PW+.05,PY-PW-.05,PY-PW),(PX-PW-.05,PX-PW,PY-PW,PY+PW),(PX+PW,PX+PW+.05,PY-PW,PY+PW)): box('pozo-marco',*a,-.03,.02,'g2',.003)
    r=.95; h=.16
    lathe('back-cuerpo',[(0,zb+.04),(r,zb+.04),(r,h-.05),(r+.06,h-.05),(r+.06,h),(r-.01,h),(r-.01,zb+.06),(0,zb+.06)],'blue','z',(PX,PY,0),seg=96,sharp=25)
    for z in (-.95,-.45): lathe('back-aro',[(r,z-.03),(r+.03,z-.03),(r+.03,z+.03),(r,z+.03)],'blue','z',(PX,PY,0),seg=96)
    cyl('back-soluble',r-.012,-.17,-.16,'dirtyliq','z',(PX,PY,0),seg=80,bev=0)
    # media tapa con bomba vertical
    A=[(PX+(r+.02)*math.cos(a),PY+(r+.02)*math.sin(a)) for a in [math.pi*1.0+math.pi*i/40 for i in range(41)]]
    prism('back-tapa',A+[(PX+r,PY+.12),(PX-r,PY+.12)],h,h+.02,'blue','xy',bev=.003)
    for i in range(12): a=math.pi+math.pi*(i+.5)/12; bolt((PX+(r-.03)*math.cos(a),PY+(r-.03)*math.sin(a),h+.02),'z',1.3)
    x,y=PX-.12,PY-.34
    cyl('back-bomba-brida',.24,h+.02,h+.05,'navyblue','z',(x,y,0),seg=48); cyl('back-bomba-linterna',.13,h+.05,h+.30,'navyblue','z',(x,y,0),seg=40); cyl('back-bomba-brida2',.19,h+.30,h+.33,'navyblue','z',(x,y,0),seg=40)
    motor('back-motor',(x,y,h+.34),'z',.19,.56,'motorblue',28,'x'); cyl('back-bomba-eje',.05,-1.1,h,'steel','z',(x,y,0),seg=20)
    bx=PX+.46; by=PY-.34
    flange((bx,by,h+.05),'z',.085,'blue',8); box('back-caja',PX-.72,PX-.44,PY-.42,PY-.22,h+.02,h+.34,'beige',.008)
    return (bx,by,h+.07)
# ── torres de enfriamiento ────────────────────────────────────────────
def tower(cx,cy):
    w=.98; zb,zt=.22,2.35
    for sx in (-1,1):
        for sy in (-1,1): box('torre-pata',cx+sx*(w-.1)-.06,cx+sx*(w-.1)+.06,cy+sy*(w-.1)-.06,cy+sy*(w-.1)+.06,0,zb,'g3',.004)
    box('torre-pileta',cx-w,cx+w,cy-w,cy+w,zb,.62,'g2',.03); box('torre-cuerpo',cx-w+.02,cx+w-.02,cy-w+.02,cy+w-.02,1.22,zt,'frp',.05)
    box('torre-fondo',cx-w+.12,cx+w-.12,cy-w+.12,cy+w-.12,.6,1.24,'black',0)
    for sx in (-1,1):
        for sy in (-1,1): box('torre-esq',cx+sx*(w-.08)-.06,cx+sx*(w-.08)+.06,cy+sy*(w-.08)-.06,cy+sy*(w-.08)+.06,.6,1.24,'frp',.01)
    for i in range(6):
        z=.69+i*.095
        for s in (-1,1):
            o=box('persiana',-w+.14,w-.14,-.045,.045,-.005,.005,'gl',.002); o.location=(cx,cy+s*(w-.07),z); o.rotation_euler=(s*-.7,0,0)
            o=box('persiana',-.045,.045,-w+.14,w-.14,-.005,.005,'gl',.002); o.location=(cx+s*(w-.07),cy,z); o.rotation_euler=(0,s*.7,0)
    for z in (1.6,1.98):
        for s in (-1,1): box('torre-nervio',cx-w+.1,cx+w-.1,cy+s*(w-.015)-.012,cy+s*(w-.015)+.012,z-.02,z+.02,'frp',.006); box('torre-nervio',cx+s*(w-.015)-.012,cx+s*(w-.015)+.012,cy-w+.1,cy+w-.1,z-.02,z+.02,'frp',.006)
    R=.74; lathe('torre-aro',[(R+.09,zt-.02),(R+.03,zt+.10),(R+.02,zt+.30),(R+.05,zt+.32),(R,zt+.32),(R-.01,zt+.10),(R-.01,zt-.02)],'frp','z',(cx,cy,0),seg=96,sharp=40)
    cyl('torre-pozo',R,zt-.0,zt+.012,'black','z',(cx,cy,0),seg=64,bev=0)
    for i in range(6):
        bm=bmesh.new(); a0=i*math.pi/3+.3; vs=[]
        for k in range(9):
            r=.13+(R-.17)*k/8; c=.10+.05*math.sin(math.pi*k/8); tw=.62-.38*k/8
            for s in (-1,1): p=Vector((r,s*c,s*c*tw)); q=Matrix.Rotation(a0,3,'Z')@p; vs.append(bm.verts.new((cx+q.x,cy+q.y,zt+.17+q.z)))
        for k in range(8): bm.faces.new((vs[2*k],vs[2*k+1],vs[2*k+3],vs[2*k+2]))
        o=obj(bm,'aspa','g2',0); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.012
    cyl('torre-cubo',.14,zt+.08,zt+.26,'g3','z',(cx,cy,0),seg=40)
    for i in range(4): a=i*math.pi/4; o=box('torre-reja',-R-.03,R+.03,-.008,.008,-.008,.008,'g3',0); o.location=(cx,cy,zt+.32); o.rotation_euler=(0,0,a)
    for r in (.25,.45,.65): lathe('torre-reja-aro',[(r-.007,zt+.313),(r+.007,zt+.313),(r+.007,zt+.327),(r-.007,zt+.327)],'g3','z',(cx,cy,0),seg=64,closed=True)
def towers():
    tower(TX-1.1,TY); tower(TX+1.1,TY)
# ── piso que sólo recibe sombra, con el hueco del pozo ────────────────
def floor():
    a,b,c,d=PX-PW,PX+PW,PY-PW,PY+PW; bm=bmesh.new(); L=60
    X=[-L,a,b,L]; Y=[-L,c,d,L]; g=[[bm.verts.new((x,y,0)) for y in Y] for x in X]
    for i in range(3):
        for j in range(3):
            if (i,j)!=(1,1): bm.faces.new((g[i][j],g[i+1][j],g[i+1][j+1],g[i][j+1]))
    o=obj(bm,'piso-sombra','gl',0); o.is_shadow_catcher=True; return o
# ── circuitos ─────────────────────────────────────────────────────────
STN={'conf':(-9.0,-8.25,-7.5,-6.75,-6.0,-5.25),'cal':(1.35,2.1,2.85,3.6)}
def circuits(bk):
    yc=YL-1.3; zc=.16                         # colector de retorno, por el piso
    cpipe(0,'colector',[(8.25,YL-.56,.42),(8.25,YL-.76,.42),(8.25,yc+.22,zc),(8.25,yc,zc),(PX+.45,yc,zc),(PX+.45,PY+.62,zc),(PX+.45,PY+.42,zc),(PX+.45,PY+.42,-.12)],.085,R=.2)
    for n,x in (('conformado',-7.12),('soldadura',-3.75),('refrigeracion',-1.05),('calibrado',2.5)):
        cpipe(0,n,[(x,YL-.54,.42),(x,YL-.76,.42),(x,yc+.24,zc),(x,yc+.02,zc)],.062,R=.16)
    bx,by,bz=bk; iz=3.735
    cpipe(0,'impulsion',[(bx,by,bz),(bx,by,iz),(bx,0,iz),(-2.76,0,iz)],.085,R=.32)
    # 1 · baja presión: conformado, soldadura, refrigeración, calibrado y corte
    ZH=3.3
    cpipe(1,'principal',[(4.62,.62,2.46),(4.62,.62,ZH),(10.75,.62,ZH),(10.75,YL,ZH),(-7.12,YL,ZH),(-7.12,YL,2.12)],.085,R=.38)
    for n,x,z in (('soldadura',-3.62,1.55),('refrigeracion',-1.05,1.66),('calibrado',2.475,2.12),('corte',7.72,2.06)): cpipe(1,n,[(x,YL,ZH),(x,YL,z)],.062)
    for n,x in (('conformado',-7.12),('calibrado',2.475)):
        d=1.125 if n=='conformado' else .75
        for s in (-1,1): cpipe(1,f'{n}-arco{s}',[(x,YL,2.75),(x+s*d,YL,2.75),(x+s*d,YL,2.0)],.055,R=.3)
    # 2 · alta presión: al impeder, en la entrada de la soldadura
    cpipe(2,'principal',[(6.20,.62,2.06),(6.20,.62,2.62),(11.55,.62,2.62),(11.55,YL+.95,2.62),(11.55,YL+.95,4.2),(-4.72,YL+.95,4.2),(-4.72,YL,4.2),(-4.72,YL,ZL+.09)],.058,R=.38)
    # 3 · agua de torre: ida y vuelta al intercambiador de placas
    xa=3.86; y=.58
    t=TX+2.08
    cpipe(3,'vuelta',[(xa-.03,y,1.36),(3.50,y,1.36),(3.50,y,2.75),(3.50,-1.75,2.75),(3.50,-1.75,.18),(t+.75,-1.75,.18),(t+.75,TY+.45,.18),(t+.75,TY+.45,1.8),(t-.03,TY+.45,1.8)],.066,R=.24)
    cpipe(3,'ida',[(t-.03,TY-.35,.42),(t+1.25,TY-.35,.42),(t+1.25,-2.35,.42),(t+1.25,-2.35,.18),(4.02,-2.35,.18),(4.02,-2.35,3.05),(4.02,.82,3.05),(3.68,.82,3.05),(3.68,.82,.46),(3.68,y,.46),(xa-.03,y,.46)],.066,R=.22)
RS=1.0
def lights():
    def area(n,loc,tgt,sx,sy,p,c=(1,1,1)):
        l=D.lights.new(n,'AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=p; l.color=c; o=D.objects.new(n,l); lib.COL.objects.link(o); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False
    area('clave',(-13,-9,17),(0,3,0),8,8,5200,(1,.98,.95)); area('relleno',(18,-14,10),(1,3,1),12,8,1500,(.95,.97,1)); area('contra',(2,22,13),(0,4,1),18,6,1700)
    w=D.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; b=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); b.inputs[0].default_value=(.93,.96,1,1); b.inputs[1].default_value=.75
def build():
    reset(); lib._cache.clear(); M.clear(); lib.COL=bpy.context.scene.collection; C.materials(); mats()
    C.skid(); C.tank(); C.belt(); C.rollo(); C.magnetic(); C.bin_(); C.skimmer(); C.pumps(); C.exchanger(); C.bags(); C.cabinet(); C.cabling()
    strip(); group(STN['conf'],-9.45,-4.85); welder(); cooling(); group(STN['cal'],.85,4.1); applicator(); saw()
    circuits(back()); towers(); lights(); return floor()
# azimut (grados, + = cámara a la derecha), elevación, centro, ancho en metros, proporción
VIEWS={'ancho':dict(az=27,el=33,c=(1.15,1.9,2.05),w=26.2,asp=16/9,rs=1.0),'alto':dict(az=42,el=40,c=(2.4,2.05,3.1),w=22.4,asp=1.62,rs=1.4,torre=(-3.3,-4.9))}
ANCH={'linea':(-8.6,YL-.55,.55),'back':(PX+.2,PY-1.0,.1),'atenuador':(-2.02,-.5,3.6),'central':(-.4,-1.02,.75),'aplicador':(5.75,YL-.35,2.3),'torre':(TX+.6,TY-.97,1.9),'lp':(-6.75,YL,3.38),'hp':(1.2,YL+.95,4.2),'imp':(-4.72,YL,2.6),'mag':(-2.6,-.8,2.45),'banda':(1.05,-.78,2.4),'skimmer':(1.8,-.9,1.7),'bolsa':(5.4,-.0,1.5)}
def camera(v):
    V=VIEWS[v]; a,e=math.radians(V['az']),math.radians(V['el']); d=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e))); c=Vector(V['c'])
    cam=D.cameras.new('cam'); o=D.objects.new('cam',cam); lib.COL.objects.link(o); dist=62; cam.sensor_width=36; cam.lens=36*dist/V['w']; o.location=c+d*dist; o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); cam.clip_end=300
    bpy.context.scene.camera=o; return o
def dump(v,cam):
    from bpy_extras.object_utils import world_to_camera_view as f
    s=bpy.context.scene; bpy.context.view_layer.update(); P=lambda p:[round(q,5) for q in (lambda r:(r.x,1-r.y,r.z))(f(s,cam,Vector(p)))]
    def dens(pts):
        q=[Vector(p) for p in pts]; out=[]
        for a,b in zip(q,q[1:]):
            n=max(1,int((b-a).length/.06)); out+=[a.lerp(b,i/n) for i in range(n)]
        return [P(p) for p in out+[q[-1]]]
    json.dump({'anch':{k:P(p) for k,p in ANCH.items()},'paths':{i:{n:dens(p) for n,p in d.items()} for i,d in PATHS.items()}},open(f'{OUT}{v}.json','w'))
def setup(w,h,spp):
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'
    c.max_bounces=6; c.diffuse_bounces=3; c.glossy_bounces=3; c.transmission_bounces=3; c.transparent_max_bounces=8; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=4
    s.render.film_transparent=True; s.render.resolution_x=w; s.render.resolution_y=h; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - High Contrast'; s.view_settings.exposure=.15
    s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'; s.render.use_persistent_data=True
if __name__=='__main__':
    v,layers,w,spp=sys.argv[1],sys.argv[2].split(','),int(sys.argv[3]),int(sys.argv[4]); t=time.time(); RS=VIEWS[v]['rs']; TX,TY=VIEWS[v].get('torre',(TX,TY)); ANCH['torre']=(TX+.6,TY-.97,1.9); fl=build(); cam=camera(v); setup(w,round(w/VIEWS[v]['asp']),spp); dump(v,cam); print('build',round(time.time()-t),len(D.objects),flush=True)
    allc={o for l in CIRC.values() for o in l}; rest=[o for o in D.objects if o.type in('MESH','CURVE') and o not in allc and o is not fl]
    for L in layers:
        t=time.time()
        if L=='todo':
            for o in allc: o.hide_render=False
        elif L=='base':
            for o in allc: o.hide_render=True
            for o in rest: o.is_holdout=False
            fl.hide_render=False
        else:
            i=int(L[1]); fl.hide_render=True
            for o in rest: o.is_holdout=True
            for k,l in CIRC.items():
                for o in l: o.hide_render=False; o.is_holdout=(k!=i)
        bpy.context.scene.render.filepath=f'{OUT}{v}_{L}.png'; bpy.ops.render.render(write_still=True); print(v,L,round(time.time()-t),flush=True)
