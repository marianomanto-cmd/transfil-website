import tour3d as T,sys,os,time
AQUI=os.path.dirname(os.path.abspath(__file__)); F=AQUI+'/fr'
def keys():
    S=[200]+list(range(0,201,40))+list(range(0,201,20))+list(range(0,201,10))+list(range(0,201,5))
    for a,b in ((200,265),(600,665),(1025,1090),(1375,1440),(1775,1840)): S+=[b]+list(range(a,b+1,3))
    return list(dict.fromkeys(S))
K4=list(dict.fromkeys([1440,1615]+list(range(1560,1616,3))))
if __name__=='__main__':
    for job in sys.argv[1:]:
        if job=='solid': T.build('solid'); T.setup(1440,24); J=[(k,None) for k in keys()]
        elif job=='f04': T.build('f04'); T.setup(1440,24); J=[(k,None) for k in K4]
        os.makedirs(f'{F}/{job}',exist_ok=True)
        for k,_ in J:
            o=f'{F}/{job}/{k:05d}.png'
            if os.path.exists(o): continue
            t=time.time(); T.shot(k/25,o,fz=True); print('K',job,k,round(time.time()-t,1),flush=True)
