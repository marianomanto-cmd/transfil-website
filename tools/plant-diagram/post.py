"""Arma los assets web del diagrama: webp por capa + src/lib/plant-diagram.json (flujo, flechas y anclas en % del cuadro).
  python3 post.py <carpeta de renders> <repo>"""
import sys,json,math,os
from PIL import Image
IN,REPO=sys.argv[1],sys.argv[2]
# punta de flecha: circuito, tramo, fracción del recorrido
ARR={'ancho':[(0,'colector',.30),(0,'colector',.62),(0,'impulsion',.40),(0,'impulsion',.80),(1,'principal',.14),(1,'principal',.40),(1,'principal',.62),(1,'principal',.83),(2,'principal',.12),(2,'principal',.35),(2,'principal',.55),(2,'principal',.78),(3,'vuelta',.60),(3,'ida',.27)],}
ARR['alto']=ARR['ancho']
# crop = (arriba, abajo): franja del render que queda en el cuadro
SZ={'ancho':dict(w=2400,arrow=14.5,pipe={0:7,1:7,2:4.8,3:5.4},p=70,crop=(.02,.945)),'alto':dict(w=1200,arrow=13,pipe={0:5.6,1:5.6,2:4,3:4.6},p=48,crop=(.0,1.))}
out={}
for v,S in SZ.items():
    J=json.load(open(f'{IN}/{v}.json')); W=S['w']; k0,k1=S['crop']; fy=lambda y:(y-k0)/(k1-k0)
    cut=lambda im:im.crop((0,round(im.height*k0),im.width,round(im.height*k1)))
    for a in J['anch'].values(): a[1]=fy(a[1])
    for d in J['paths'].values():
        for q in d.values():
            for a in q: a[1]=fy(a[1])
    base=cut(Image.open(f'{IN}/{v}_base.png').convert('RGBA')); H=round(W*base.height/base.width)
    base.resize((W,H),Image.LANCZOS).save(f'{REPO}/public/img/planta-{v}-base.webp',quality=84,alpha_quality=100,method=6)
    if v=='ancho': base.resize((1600,round(1600*H/W)),Image.LANCZOS).save(f'{REPO}/public/img/planta-{v}-base-1600.webp',quality=82,alpha_quality=100,method=6)
    r={'w':W,'h':H,'flows':[],'arrows':[],'anchors':{k:[round(a[0]*100,2),round(a[1]*100,2)] for k,a in J['anch'].items()}}
    for c in range(4):
        L=cut(Image.open(f'{IN}/{v}_c{c}.png').convert('RGBA')); al=L.getchannel('A'); bb=al.getbbox(); L=L.resize((W,H),Image.LANCZOS)
        L.save(f'{REPO}/public/img/planta-{v}-c{c+1}.webp',quality=82,alpha_quality=90,method=6)
        if v=='ancho': L.resize((1600,round(1600*H/W)),Image.LANCZOS).save(f'{REPO}/public/img/planta-{v}-c{c+1}-1600.webp',quality=82,alpha_quality=90,method=6)
        vis=lambda p:0<=p[0]<1 and 0<=p[1]<1 and al.getpixel((int(p[0]*al.width),int(p[1]*al.height)))>150
        for name,pts in J['paths'][str(c)].items():
            s=0; seg=[]; prev=None; allp=[]
            def flush():
                global seg
                if len(seg)>1 and seg[-1][2]-seg[0][2]>14:
                    # simplificar: soltar puntos casi alineados
                    k=[seg[0]]
                    for a,b in zip(seg[1:],seg[2:]):
                        o=k[-1]; d=abs((b[0]-o[0])*(a[1]-o[1])-(b[1]-o[1])*(a[0]-o[0]))/max(1e-6,math.hypot(b[0]-o[0],b[1]-o[1]))
                        if d>.25: k.append(a)
                    k.append(seg[-1]); r['flows'].append({'c':c+1,'w':S['pipe'][c]*(1 if name in('colector','impulsion','principal','ida','vuelta') else .75),'o':round(seg[0][2],1),'d':'M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y,_ in k)})
                seg=[]
            for p in pts:
                x,y=p[0]*W,p[1]*H
                if prev: s+=math.hypot(x-prev[0],y-prev[1])
                prev=(x,y); allp.append((x,y,s))
                if vis(p): seg.append((x,y,s))
                else: flush()
            flush()
            for cc,nn,f in ARR[v]:
                if (cc,nn)!=(c,name): continue
                t=f*s; i=next(i for i,q in enumerate(allp) if q[2]>=t); a,b=allp[max(0,i-3)],allp[min(len(allp)-1,i+3)]
                if not vis((allp[i][0]/W,allp[i][1]/H)): print('flecha tapada',v,cc,nn,f)
                r['arrows'].append({'c':c+1,'x':round(allp[i][0],1),'y':round(allp[i][1],1),'a':round(math.degrees(math.atan2(b[1]-a[1],b[0]-a[0])),1)})
    r['arrow']=S['arrow']; r['period']=S['p']; out[v]=r
json.dump(out,open(f'{REPO}/src/lib/plant-diagram.json','w'),separators=(',',':'))
print({f:os.path.getsize(f'{REPO}/public/img/{f}')//1024 for f in sorted(os.listdir(f'{REPO}/public/img')) if f.startswith('planta-')}, os.path.getsize(f'{REPO}/src/lib/plant-diagram.json')//1024)
