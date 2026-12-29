"""Zonas que se renderean de verdad en vez de reproyectar (fondo que se descubre detras de canos finos): fr/fix, pegadas sobre fr/warp y fr/f04w"""
import os,sys,time
AQUI=os.path.dirname(os.path.abspath(__file__)); F=AQUI+'/fr'
Z={'solid':(range(1,40),(0.,1.,0.,.53)),'f04':(range(1562,1600),(.13,.78,0.,.82))}
if __name__=='__main__':
    import tour3d as T,render as R
    os.makedirs(F+'/fixr',exist_ok=True)
    for m,(J,b) in Z.items():
        K=R.keys() if m=='solid' else R.K4; J=[k for k in J if k not in K and not os.path.exists(f'{F}/fix/{k:05d}.png') and not os.path.exists(f'{F}/fixr/{k:05d}.png')]
        if J: T.build(m); T.setup(1440,24,b)
        for k in J: t=time.time(); T.shot(k/25,f'{F}/fixr/{k:05d}.png',fz=True); print('X',m,k,round(time.time()-t,1),flush=True)
    import cv2,numpy as np
    for m,(J,b) in Z.items():
        d='warp' if m=='solid' else 'f04w'
        for k in J:
            r=f'{F}/fixr/{k:05d}.png'
            if not os.path.exists(r): continue
            I=cv2.imread(f'{F}/{d}/{k:05d}.png').astype(np.float32); X=cv2.imread(r).astype(np.float32); h,w=I.shape[:2]; f=14
            g=lambda n,a,z:np.clip(np.minimum(1e9 if a<=0 else np.arange(n)-a*n-2,1e9 if z>=1 else z*n-np.arange(n)-2)/f,0,1)
            M=(g(h,b[2],b[3])[:,None]*g(w,b[0],b[1])[None])[...,None].astype(np.float32); cv2.imwrite(f'{F}/fix/{k:05d}.png',np.uint8(I*(1-M)+X*M+.5))
    print('LISTO')
