import tour3d as T,sys,os,time
AQUI=os.path.dirname(os.path.abspath(__file__)); F=AQUI+'/fr'
REG={'f01':(.20,.74,.28,.80),'f02':(.02,.84,.20,.72),'f03':(.22,.76,.08,.72)}
for m in sys.argv[1:]:
    T.build(m); os.makedirs(f'{F}/{m}',exist_ok=True); J={'f01':range(300,358),'f03':range(1150,1208),'f02':list(range(665,998,4))+list(range(667,998,4))+list(range(666,998,2))}[m]; k0={'f01':300,'f02':750,'f03':1150}[m]
    if not os.path.exists(f'{F}/{m}/plate.png'): T.setup(1440,28); t=time.time(); T.shot(k0/25,f'{F}/{m}/plate.png'); print('K',m,'plate',round(time.time()-t,1),flush=True)
    T.setup(1440,14,REG[m])
    for k in J:
        o=f'{F}/{m}/{k:05d}.png'
        if os.path.exists(o): continue
        t=time.time(); T.shot(k/25,o); print('K',m,k,round(time.time()-t,1),flush=True)
