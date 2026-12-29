"""post.py <destino> [escenas]: compone los cuadros sobre el fondo claro del marco y codifica mp4 + webp.
La máscara de Cycles queda sin suavizar: se alisa sólo en el borde."""
import sys,os,glob,subprocess; import numpy as np, cv2
from PIL import Image
NAME={'modulo':'flow-filter','sucio':'flow-dirty','limpio':'flow-clean','a01':'app-a01','a02':'app-a02','a03':'app-a03','a04':'app-a04'}
def comp(p):
    im=cv2.imread(p,cv2.IMREAD_UNCHANGED).astype('f')/255; a=im[...,3:]; c=im[...,:3]*a; H,W=a.shape[:2]
    y=np.linspace(0,1,H,dtype='f')[:,None,None]; bg=(np.array([255,255,255.],'f')+(np.array([0xf4,0xf0,0xec],'f')-255)*y)/255
    out=c+bg*(1-a); e=a[...,0]; k=np.ones((3,3),np.uint8); edge=((cv2.dilate(e,k)-cv2.erode(e,k))>.35).astype('f'); edge=cv2.GaussianBlur(cv2.dilate(edge,k),(0,0),.8)[...,None]
    s=cv2.GaussianBlur(out,(0,0),.75); return np.clip((out*(1-edge)+s*edge)*255+.5,0,255).astype('uint8')
if __name__=='__main__':
    dst=sys.argv[1]; only=sys.argv[2:] or list(NAME); os.makedirs(dst+'/img',exist_ok=True); os.makedirs(dst+'/video',exist_ok=True)
    for n in only:
        F=sorted(glob.glob(f'fr/{n}/*.png')); 
        if not F: continue
        o=NAME[n]; f0=comp(F[0]); H,W=f0.shape[:2]; W2,H2=W//2*2,H//2*2
        Image.fromarray(f0[:H2,:W2,::-1]).save(f'{dst}/img/{o}.webp',quality=82,method=6)
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W2}x{H2}','-r','24','-i','-','-an','-c:v','libx264','-preset','veryslow','-crf','25','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','-movflags','+faststart',f'{dst}/video/{o}.mp4'],stdin=subprocess.PIPE)
        for f in F: p.stdin.write(comp(f)[:H2,:W2].tobytes())
        p.stdin.close(); p.wait(); print(o,W2,H2,len(F),os.path.getsize(f'{dst}/img/{o}.webp')//1024,'KB',os.path.getsize(f'{dst}/video/{o}.mp4')//1024,'KB')
