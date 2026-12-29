"""Arma el video final: cuadros sin texto + flujo + rotulos, por idioma."""
import sys,os,math,subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from functools import lru_cache
from texts import T
cv2.setNumThreads(1)
W,H,S,FPS=1600,900,2,25; HERE=os.path.dirname(os.path.abspath(__file__))+'/'; WEB=HERE+'../../'; FR=HERE+'fr/'
CH=[('intro',0,8),('f01',8,24),('f02',24,41),('f03',41,55),('f04',55,71),('outro',71,81)]; TR=2.6
sm=lambda a,b,x:(lambda k:k*k*(3-2*k))(min(1,max(0,(x-a)/(b-a))))
ADV0,ADV1=31.5,36.5
rise=lambda t: sm(26.8,ADV0,t)-sm(ADV0,ADV1+1,t)
# camara (copiada de tour3d para no cargar bpy)
import re
src=open(HERE+'tour3d.py').read(); ns=dict(math=math,np=np); a=src.index("P={'i0'"); b=src.index('def setcam'); exec(src[a:b],ns); pose=ns['pose']; POSES=ns['P']
def cam(ps):
    p,t,l=ps; p=np.array(p,float); f=np.array(t)-p; f/=np.linalg.norm(f); r=np.cross(f,[0,0,1]); r/=np.linalg.norm(r); u=np.cross(r,f); return p,np.stack([r,u,f]),l/36*W
def proj(ps,X):
    p,Rm,f=cam(ps); q=(np.asarray(X,float)-p)@Rm.T; return np.stack([W/2+f*q[...,0]/q[...,2],H/2-f*q[...,1]/q[...,2]],-1)
# ── sprites ──
P=PA=WEB+'node_modules/@fontsource-variable/'
@lru_cache(None)
def F(n,w,s,sub='latin'): f=ImageFont.truetype(f'{P}inter/files/inter-greek-wght-normal.woff2' if sub=='greek' else f'{PA}archivo/files/archivo-latin-wght-normal.woff2',int(s*S*(1 if sub=='greek' else 1.04))); f.set_variation_by_axes([w]); return f
INK,MUT,BLUE='#10141a','#5b6573','#0b5fd3'
def runs(txt,n,w,s):
    out=[]; 
    for c in txt:
        k='arrow' if c=='→' else 'greek' if c=='Δ' else 'latin'
        if out and out[-1][0]==k: out[-1][1]+=c
        else: out.append([k,c])
    return [(k,t,(s*1.05*S if k=='arrow' else F(n,w,s,'greek' if k=='greek' else 'latin').getlength(t))/S) for k,t in out]
def tw(txt,n,w,s): return sum(r[2] for r in runs(txt,n,w,s))
class Sp:
    PAD=30
    def __init__(s,w,h): s.w,s.h=w,h; s.im=Image.new('RGBA',(int((w+60)*S),int((h+60)*S))); s.d=ImageDraw.Draw(s.im); s.sh=None
    def panel(s,x,y,w,h,bar=False):
        o=30; b=[(x+o)*S,(y+o)*S,(x+o+w)*S,(y+o+h)*S]; m=Image.new('RGBA',s.im.size); ImageDraw.Draw(m).rounded_rectangle([b[0],b[1]+6*S,b[2],b[3]+6*S],3*S,fill=(16,20,26,72)); s.im.alpha_composite(m.filter(ImageFilter.GaussianBlur(9*S))); s.d=ImageDraw.Draw(s.im)
        s.d.rounded_rectangle(b,3*S,fill='white'); 
        if bar: s.d.rectangle([b[0],b[1],b[0]+4*S,b[3]],fill=BLUE)
    def r(s,x0,y0,x1,y1,c,**k): s.d.rectangle([(v+30)*S for v in (x0,y0,x1,y1)],fill=c,**k)
    def e(s,x,y,r,c): s.d.ellipse([(x-r+30)*S,(y-r+30)*S,(x+r+30)*S,(y+r+30)*S],fill=c)
    def t(s,x,y,txt,n,w,z,c=INK,a='l',ls=0):
        if a=='r': x-=tw(txt,n,w,z)+ls*len(txt)
        if a=='m': x-=tw(txt,n,w,z)/2
        base=(y+30)*S+z*S*.36
        for k,q,l in runs(txt,n,w,z):
            if k=='arrow':
                X0,X1,Y=(x+30+z*.08)*S,(x+30+z*.92)*S,(y+30)*S; h=z*.24*S; lw=max(2,int(z*.1*S)); s.d.line([X0,Y,X1,Y],fill=c,width=lw); s.d.line([X1-h,Y-h,X1,Y,X1-h,Y+h],fill=c,width=lw,joint='curve')
            elif ls:
                for ch in q: s.d.text(((x+30)*S,base),ch,font=F(n,w,z),fill=c,anchor='ls'); x+=F(n,w,z).getlength(ch)/S+ls
                continue
            else: s.d.text(((x+30)*S,base),q,font=F(n,w,z,'greek' if k=='greek' else 'latin'),fill=c,anchor='ls')
            x+=l
    def done(s):
        a=np.asarray(s.im.resize((s.im.width//S,s.im.height//S),Image.LANCZOS)).astype(np.float32); al=a[...,3:]/255; return a[...,:3]*al,al
def wrap(txt,n,w,z,mx):
    L=[];c=''
    for k in txt.split():
        q=(c+' '+k).strip()
        if tw(q,n,w,z)>mx: L.append(c); c=k
        else: c=q
    return L+[c]
@lru_cache(None)
def s_brand(L):
    b=T[L]['brand']; w=tw(b,'archivo',500,13.5)+76+22; s=Sp(w,62); s.panel(0,0,w,62,True); l=Image.open(WEB+'public/img/logo-mark.png').convert('RGBA'); l.thumbnail((44*S,34*S),Image.LANCZOS); s.im.alpha_composite(l,((18+30)*S,(14+30)*S)); s.t(76,22,'TRANS-FIL','archivo',700,20,ls=.6); s.t(76,45,b,'archivo',500,13.5,MUT); return s.done()
def card_geo(L,c):
    code,ti,de=T[L]['ch'][c]; D=wrap(de,'archivo',400,17,612); return D,78+len(D)*25+22
@lru_cache(None)
def s_card(L,c):
    code,ti,de=T[L]['ch'][c]; D,h=card_geo(L,c); s=Sp(664,h); s.panel(0,0,664,h,True); x=26
    if code: s.d.rounded_rectangle([(x+30)*S,(21+30)*S,(x+58)*S,(49+30)*S],3*S,fill=BLUE); s.t(x+14,35,code[-1],'archivo',700,17,'white','m'); x+=40
    z=27
    while tw(ti,'archivo',700,z)>664-x-22: z-=.5
    s.t(x,35,ti,'archivo',700,z)
    for i,q in enumerate(D): s.t(26,74+i*25,q,'archivo',400,17,'#2f3742')
    return s.done()
KC=['#8a5a2c','#c9a57c','#38b6ea','#6b3d12','#4b423d','#f6f4ee']
def leg_w(L): g=T[L]['lg']; a=max(tw(x,'archivo',500,13.5) for x in g[::2]); b=max(tw(x,'archivo',500,13.5) for x in g[1::2]); return a,b,18+29+a+22+29+b+18
@lru_cache(None)
def s_leg(L):
    a,b,w=leg_w(L); s=Sp(w,94); s.panel(0,0,w,94)
    for i,(n,c) in enumerate(zip(T[L]['lg'],KC)):
        x,y=18+(i%2)*(29+a+22),14+(i//2)*24; s.r(x,y+4,x+20,y+13,c,outline='#9aa3ad' if i==5 else None,width=S); s.t(x+29,y+8.5,n,'archivo',500,13.5,'#2a313b')
    return s.done()
@lru_cache(4000)
def s_plc(L,c,adv,lv):
    p=T[L]['plc']; rows={'f01':['well','mag'],'f02':['belt'],'f03':['skim'],'f04':['pump']}[c]; m={'f01':None,'f02':('bath',lv),'f03':('lvl',58),'f04':('dp',None)}[c]; w=326; h=34+28*len(rows)+(50 if m else 8); s=Sp(w,h); s.panel(0,0,w,h)
    s.t(16,20,p['title'],'archivo',500,13.5,MUT); s.t(w-16,20,p['mode'],'archivo',600,13,BLUE,'r')
    for i,r in enumerate(rows):
        y=48+i*28; q=p['run'] if r!='belt' else p['adv'] if adv else p['filt']; s.t(16,y,p[r],'archivo',600,14.5); s.t(w-16,y,q,'archivo',600 if adv else 500,14.5,'#b45309' if adv else '#2a313b','r'); s.e(w-16-tw(q,'archivo',600 if adv else 500,14.5)-13,y,5,'#f59e0b' if adv else '#16a34a')
    if m:
        y=48+28*len(rows); s.t(16,y,p[m[0]],'archivo',600,14.5); s.t(w-16,y,f'{m[1]} %' if m[1] else p['ok'],'archivo',500,14,'#2a313b','r'); s.r(16,y+16,w-16,y+21,'#e3e7ec'); s.r(16,y+16,16+(w-32)*(m[1]/100 if m[1] else .24),y+21,'#38b6ea' if m[1] else '#16a34a')
    return s.done()
@lru_cache(None)
def s_lab(txt): w=tw(txt,'archivo',600,17)+26; s=Sp(w,36); s.panel(0,0,w,36); s.t(13,18,txt,'archivo',600,17); return s.done()
def put(I,sp,x,y,al=1.):
    c,a=sp; x=int(round(x))-30; y=int(round(y))-30; h,w=a.shape[:2]; x0,y0=max(0,x),max(0,y); x1,y1=min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0 or al<=.003: return
    c=c[y0-y:y1-y,x0-x:x1-x]; a=a[y0-y:y1-y,x0-x:x1-x]; R=I[y0:y1,x0:x1]; R*=1-a*al; R+=c*al
def hexc(h): h=h.lstrip('#'); return tuple(int(h[i:i+2],16) for i in (0,2,4))
SH=4
def aline(I,pts,c,w): cv2.polylines(I,[np.round(np.asarray(pts)*2**SH).astype(np.int32)],False,c,w,cv2.LINE_AA,SH)
# ── rotulos: tramo -> [(clave, punto 3D, centro del rotulo en px)] ──
CX,TZ1=-2.02,1.42
LAB=[('f01',10.8,23.6,'f01',[]),('f02',26.8,40.6,'f02',[]),('f03',43.8,54.6,'f03',[]),('f04',57.8,62.2,'f04',[]),('f04',64.8,70.6,'f04b',[]),('outro',73.8,81.5,'out',[])]
exec(open(HERE+'labels.py').read())
def label_layer(I,L,t,Z):
    for (c,a,b,ps,items) in LAB:
        if not a-.1<t<b+.1: continue
        for i,(k,X,(bx,by)) in enumerate(items):
            al=sm(a+i*.12,a+i*.12+.5,t)*(1-sm(b-.4,b,t))
            if al<=.003: continue
            q=zoom(proj(POSES[ps],[X])[0],Z); txt=T[L]['lb'][k]; w=tw(txt,'archivo',600,17)+26; h=36; x=min(max(bx-w/2,20),W-20-w); y=by-h/2
            ex=min(max(q[0],x+12),x+w-12); ey=y+h if q[1]>y+h else y if q[1]<y else y+h/2
            if y<=q[1]<=y+h: ex=x if q[0]<x else x+w
            O=I if al>.995 else I.copy(); aline(O,[q,(ex,ey)],(255,255,255),4); aline(O,[q,(ex,ey)],hexc(INK),2)
            p=tuple(np.round(q*2**SH).astype(int).tolist()); cv2.circle(O,p,7*2**SH,hexc(INK),-1,cv2.LINE_AA,SH); cv2.circle(O,p,int(4.6*2**SH),(255,255,255),-1,cv2.LINE_AA,SH)
            if O is not I: I[:]=I*(1-al)+O*al
            put(I,s_lab(txt),x,y,al)
# ── flujo dentro de los canos ──
def flow_layer(I,t,Z):
    for (a,b,ps,items) in FLOW:
        al=sm(a,a+.6,t)*(1-sm(b-.5,b,t))
        if al<=.003: continue
        O=I.copy()
        for (col,wd,X) in items:
            X=np.array(X,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))]; n=max(2,int(d[-1]/.03)); u=np.linspace(0,d[-1],n); Xs=np.stack([np.interp(u,d,X[:,i]) for i in range(3)],-1); q=zoom(proj(POSES[ps],Xs),Z)
            w=max(3,int(wd)); aline(O,q,(255,255,255),w+3); aline(O,q,hexc(col),w)
            s=(t*.55)%.36
            while s<d[-1]-.05:
                x=np.array([np.interp(s,u,q[:,i]) for i in (0,1)]); y=np.array([np.interp(s+.05,u,q[:,i]) for i in (0,1)]); v=y-x; L_=np.linalg.norm(v)
                if L_>.3 and s>.03:
                    v/=L_; nrm=np.array([-v[1],v[0]]); k=w*.62; aline(O,[x-v*k+nrm*k,x+v*k*.5,x-v*k-nrm*k],(255,255,255),2)
                s+=.36
        I[:]=I*(1-al)+O*al
# ── imagen base ──
REG={'f01':(.20,.74,.28,.80),'f02':(.02,.84,.20,.72),'f03':(.22,.76,.08,.72)}
@lru_cache(2)
def plate(m): return cv2.cvtColor(cv2.imread(f'{FR}{m}/plate.png'),cv2.COLOR_BGR2RGB).astype(np.float32)
@lru_cache(4)
def fmask(m,h,w):
    a=np.zeros((h,w),np.float32); x0,x1,y0,y1=REG[m]; f=.008*w; X=np.arange(w)[None]; Y=np.arange(h)[:,None]; g=lambda u,a,b: np.clip(np.minimum(u-a-2,b-u-2)/f,0,1)
    return (g(X,x0*w,x1*w)*g(Y,y0*h,y1*h)).astype(np.float32)[...,None]
@lru_cache(130)
def img(p):
    im=cv2.cvtColor(cv2.imread(p),cv2.COLOR_BGR2RGB); m=p.split('/')[-2].rstrip('i')
    if m in REG: a=fmask(m,*im.shape[:2]); im=np.uint8(im*a+plate(m)*(1-a)+.5)
    return im
def sf(k,mode='solid'):
    for d in ((mode,'fix','warp') if mode=='solid' else (mode,'fix',mode+'w',mode+'i') if mode=='f04' else (mode,mode+'i')):
        p=f'{FR}{d}/{k:05d}.png'
        if os.path.exists(p): return img(p).astype(np.float32)
    raise FileNotFoundError((mode,k))
# (modo, inicio, fin, region x0 x1 y0 y1 (de arriba), cuadros propios desde, bucle desde)
CUT={'f01':(10.6,24.0),'f02':(26.6,41.0),'f03':(43.6,55.0)}
XF=8
def loopf(mode,k,k0):
    i=(k-k0)%50; A=sf(k0+i,mode)
    if i<XF and k-k0>=50: A2=sf(k0+50+i,mode); a=(i+1)/(XF+1); A=A2*(1-a)+A*a
    return A
def base(k):
    t=k/FPS
    for m,(a,b) in CUT.items():
        if a<t<b:
            k0=int(round(a*FPS)); k1=int(round(b*FPS))
            c=sf(k,m) if m=='f02' and k<940 else loopf(m,k,{'f01':300,'f02':940,'f03':1150}[m])
            w=sm(a+.05,a+.85,t)*(1-sm(b-.75,b-.05,t))
            if w>=.999: return c
            return (sf(k0) if t<(a+b)/2 else sf(k1))*(1-w)+c*w
    if 57.6<t<71:
        k0=1440; w=sm(57.65,58.4,t)*(1-sm(70.25,70.95,t)); c=sf(1440 if t<=62.4 else 1615 if t>=64.6 else k,'f04')
        return c if w>=.999 else (sf(1440) if t<64 else sf(1775))*(1-w)+c*w
    if t>=73.6: return sf(1840)
    return sf(k)
HOLD=[(10.6,24),(26.6,41),(43.6,55),(57.6,62.4),(64.6,71),(73.6,82)]
def zoomf(t):
    z=1.
    for a,b in HOLD:
        if a<=t<=b: return 1+.035*(1-math.cos(math.pi*min(1,(t-a)/(b-a))))/2
        if b<t<b+1.4: return 1+.035*(1-sm(b,b+1.4,t))
    return z
def zoom(q,Z): return (np.asarray(q)-[W/2,H*.47])*Z+[W/2,H*.47]
def scaled(B,Z):
    s=W/B.shape[1]*Z; M=np.float32([[s,0,W/2-Z*W/2+(s-1)*.5],[0,s,H*.47*(1-Z)+(s-1)*.5]]); return np.clip(cv2.warpAffine(B,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),0,255)
def common(k): t=k/FPS; Z=zoomf(t); I=scaled(base(k),Z); flow_layer(I,t,Z); return I,Z
def text(I,L,t,Z):
    label_layer(I,L,t,Z); put(I,s_brand(L),28,26); i=max(j for j,c in enumerate(CH) if t>=c[1]); c,a,b=CH[i]
    if c in ('f01','f02','f03','f04'):
        al=sm(a+1.2,a+2.0,t)*(1-sm(b-.5,b-.05,t)); put(I,s_plc(L,c,c=='f02' and ADV0<=t<ADV1,int(round(58+20*rise(t))) if c=='f02' else 58),W-28-326,26,al)
    D,h=card_geo(L,c); al=sm(a+(.6 if i else .4),a+(1.4 if i else 1.2),t)*(1-(sm(b-.45,b-.05,t) if i<5 else 0)); O=I if al>=.999 else I[H-40-h-30:,:760].copy()
    if al>.003:
        y=H-28-h; put(I,s_card(L,c),28,y,al); sw=(612-30)/6
        for j in range(6):
            f=1 if j<i else 0 if j>i else (t-a)/(b-a); x=54+j*(sw+6)
            for x1,cc in ((x+sw,(221,227,234)),(x+sw*f,hexc(BLUE))):
                if x1-x<.3: continue
                R=I[int(y+h-20):int(y+h-17),int(x):int(x1)+1]; R[:]=R*(1-al)+np.array(cc)*al
    put(I,s_leg(L),W-28-leg_w(L)[2],H-28-94,sm(1.5,2.5,t))
    return I
def frame(k,L): I,Z=common(k); return np.clip(text(I,L,k/FPS,Z),0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='still':
        for a in sys.argv[2].split(','):
            for L in sys.argv[3].split(','): Image.fromarray(frame(int(round(float(a)*25)),L)).save(f'{HERE}out/s_{L}_{a}.png')
    else:
        k0,k1=int(sys.argv[2]),int(sys.argv[3]); LL=['es','en','pt']; os.makedirs(HERE+'seg',exist_ok=True)
        ff={L:subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','25','-i','-','-c:v','libx264','-preset','veryfast','-qp','10','-pix_fmt','yuv444p','-threads','1',f'{HERE}seg/{L}_{k0:05d}.mkv'],stdin=subprocess.PIPE) for L in LL}
        for k in range(k0,k1):
            I,Z=common(k)
            for L in LL: ff[L].stdin.write(np.clip(text(I.copy(),L,k/FPS,Z),0,255).astype(np.uint8).tobytes())
        for p in ff.values(): p.stdin.close(); p.wait()
