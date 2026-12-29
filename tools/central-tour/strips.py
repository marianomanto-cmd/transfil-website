import tour3d as T,sys,os,time
AQUI=os.path.dirname(os.path.abspath(__file__)); F=AQUI+'/fr'
# franja de goteo de F02: se renderea en los cuadros que interp.py interpola (las gotas caen rapido)
REG=(.13,.745,.45,.72)
if __name__=='__main__':
    T.build('f02'); os.makedirs(f'{F}/f02s',exist_ok=True); T.setup(1440,14,REG)
    for k in range(665,998):
        o=f'{F}/f02s/{k:05d}.png'
        if (k-665)%int(sys.argv[1])==0 or os.path.exists(o) or os.path.exists(f'{F}/f02/{k:05d}.png'): continue
        t=time.time(); T.shot(k/25,o); print('S',k,round(time.time()-t,1),flush=True)
