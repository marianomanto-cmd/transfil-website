"""F02: cuadros intermedios por flujo optico entre vecinos rendereados (movimiento lento). python3 interp.py k0 k1 -> fr/f02i"""
import cv2,sys,os,numpy as np
F=os.path.dirname(os.path.abspath(__file__))+'/fr/'; os.makedirs(F+'f02i',exist_ok=True); cv2.setNumThreads(1)
dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
def half(A,B,u=.5):
    g=[cv2.cvtColor(x,cv2.COLOR_BGR2GRAY) for x in (A,B)]; h,w=g[0].shape; X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32)); O=[]
    for I,a,b,q in ((A,g[0],g[1],u),(B,g[1],g[0],1-u)):
        f=dis.calc(b,a,None); O.append(cv2.remap(I,X+f[...,0]*q,Y+f[...,1]*q,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32))
    return np.uint8(np.clip(O[0]*(1-u)+O[1]*u+.5,0,255))
def mask(w=1440,h=810,R=(.13,.745,.45,.72),f=10):
    X=np.arange(w)[None]; Y=np.arange(h)[:,None]; g=lambda u,a,b:np.clip(np.minimum(u-a-2,b-u-2)/f,0,1); return (g(X,R[0]*w,R[1]*w)*g(Y,R[2]*h,R[3]*h)).astype(np.float32)[...,None]
if __name__=='__main__':
    MK=mask()
    for k in range(int(sys.argv[1]),int(sys.argv[2])):
        p=lambda j,d='f02':f'{F}{d}/{j:05d}.png'
        if os.path.exists(p(k)): continue
        a=next(k-i for i in range(1,5) if os.path.exists(p(k-i))); b=next(k+i for i in range(1,5) if os.path.exists(p(k+i)))
        I=half(cv2.imread(p(a)),cv2.imread(p(b)),(k-a)/(b-a)); s=cv2.imread(p(k,'f02s'))
        if s is not None: I=np.uint8(I*(1-MK)+s*MK+.5)
        cv2.imwrite(p(k,'f02i'),I)
