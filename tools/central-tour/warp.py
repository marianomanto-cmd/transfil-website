"""cuadros intermedios de los vuelos: reproyeccion por profundidad de los dos cuadros clave vecinos (escena quieta), a 2x para suavizar bordes"""
import os,sys,numpy as np,cv2,compose as C
F=C.FR; cv2.setNumThreads(1); w,h=1440,810; q=w/C.W; SS=2; W2,H2=w*SS,h*SS
def zr(m,k): return np.load(f'{F}{m}_z/{k:05d}.npy').astype(np.float32)
def cam(k): p,R,f=C.cam(C.pose(k/25)); return p,R,f*q
def grid(W,H): return np.meshgrid((np.arange(W)+.5).astype(np.float32),(np.arange(H)+.5).astype(np.float32))
G1,G2=grid(w,h),grid(W2,H2)
def unproj(z,c,G,s): p,R,f=c; X=np.stack([(G[0]-w*s/2)/(f*s)*z,-(G[1]-h*s/2)/(f*s)*z,z],-1); return X@R.astype(np.float32)+p.astype(np.float32)
def pr(X,c,s): p,R,f=c; Y=(X-p.astype(np.float32))@R.T.astype(np.float32); return w*s/2+f*s*Y[...,0]/Y[...,2],h*s/2-f*s*Y[...,1]/Y[...,2],Y[...,2]
K3,K5=np.ones((3,3)),np.ones((5,5))
def src(m,k):
    z=zr(m,k); im=cv2.imread(f'{F}{m}/{k:05d}.png').astype(np.float32); return im,z,cam(k),cv2.erode(z,K3),cv2.erode(z,K5)
def splat(S,T):
    x,y,z=pr(unproj(S[1],S[2],G1,1),T,SS); D=np.full(W2*H2,1e9,np.float32); i0=np.floor(x-1).astype(np.int32); j0=np.floor(y-1).astype(np.int32)
    o=np.argsort(-z.ravel(),kind='stable'); zz=z.ravel()[o]; i0=i0.ravel()[o]; j0=j0.ravel()[o]
    for a in range(3):
        for b in range(3):
            i,j=i0+a,j0+b; ok=(i>=0)&(i<W2)&(j>=0)&(j<H2); E=np.full(W2*H2,1e9,np.float32); E[j[ok]*W2+i[ok]]=zz[ok]; np.minimum(D,E,out=D)
    return D.reshape(H2,W2)
def mid(m,a,b,k,cache={}):
    st=b-a if b-a>1 else 3; ex=[x for x in (a-5 if k<200 else a-3,b+5 if k<200 else b+3,a-10 if k<200 else a-6,b+10 if k<200 else b+6) if os.path.exists(f'{F}{m}/{x:05d}.png') and os.path.exists(f'{F}{m}_z/{x:05d}.npy') and (x<=200)==(k<200)]
    for x in list(cache):
        if x not in [a,b]+ex: del cache[x]
    for x in [a,b]+ex:
        if x not in cache: cache[x]=src(m,x)
    A,B=cache[a],cache[b]; Tc=cam(k)
    # el splat de 3x3 engorda 1 px (de 2x) los objetos cercanos: se corrige con un cierre
    Da,Db=splat(A,Tc),splat(B,Tc); D=np.minimum(Da,Db); D=np.where(D>1e8,cv2.erode(D,K5),D); D=np.where(D>1e8,30,D); D=cv2.dilate(D,K3); 
    X=unproj(D,Tc,G2,SS); u=(k-a)/(b-a); num=0; den=0
    for S,wt in [(A,1-u),(B,u)]+[(cache[x],.03) for x in ex]:
        x,y,z=pr(X,S[2],1); mx,my=x-.5,y-.5; c=cv2.remap(S[0],mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); g=lambda I: cv2.remap(I,mx,my,cv2.INTER_NEAREST)
        z0=g(S[1]); ins=(x>0)&(x<w)&(y>0)&(y<h)&(z>z0*.97-.03); o5=(ins&(z<g(S[4])*1.022+.02)).astype(np.float32); o3=(ins&(z<g(S[3])*1.022+.02)).astype(np.float32); o5=cv2.GaussianBlur(o5,(5,5),0)*o5
        W=(wt*(o5+3e-3*o3*(wt>.04)+1e-5*(wt>.04)))[...,None]; num=num+c*W; den=den+W
    o=num/den; o=o.reshape(h,SS,w,SS,3).mean((1,3)); return np.clip(o+.5,0,255).astype(np.uint8)
if __name__=='__main__':
    m,lo,hi=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); ks=sorted(int(f[:5]) for f in os.listdir(F+m)); od=F+('warp' if m=='solid' else m+'w'); os.makedirs(od,exist_ok=True)
    for a,b in zip(ks,ks[1:]):
        if b-a>5 or a<lo or b>hi: continue
        for k in range(a+1,b): cv2.imwrite(f'{od}/{k:05d}.png',mid(m,a,b,k),[cv2.IMWRITE_PNG_COMPRESSION,1])
