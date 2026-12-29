"""python3 final.py <escena> [parte partes]: 72 cuadros, retomable"""
import sys,os,time; from scenes import *
N=72; SIZE={'modulo':1040,'sucio':720,'limpio':720}; n=sys.argv[1]; a,b=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (0,1)
start(); V=SC[n](); camera(V['az'],V['el'],V['c'],V['w'],V['asp']); w=SIZE.get(n,800); setup(w,round(w/V['asp']),9); s=bpy.context.scene; s.render.threads_mode='FIXED'; s.render.threads=2
os.makedirs(f'fr/{n}',exist_ok=True); t0=time.time()
for i in range(a,N,b):
    o=os.path.abspath(f'fr/{n}/{i:03d}.png')
    if os.path.exists(o): continue
    frame(i/N,o); print('F',n,i,round(time.time()-t0),flush=True)
