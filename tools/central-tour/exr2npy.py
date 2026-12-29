import bpy,os,numpy as np
AQUI=os.path.dirname(os.path.abspath(__file__)); F=AQUI+'/fr/'
for m in ('solid','f04'):
    for f in os.listdir(F+m+'_z'):
        if f.endswith('.exr') and not os.path.exists(F+m+'_z/'+f[:-3]+'npy'):
            i=bpy.data.images.load(F+m+'_z/'+f); a=np.empty(len(i.pixels),'f'); i.pixels.foreach_get(a); a=a.reshape(i.size[1],i.size[0],-1)[::-1,:,0]; np.save(F+m+'_z/'+f[:-3]+'npy',a); bpy.data.images.remove(i)
print(a.min(),a.max(),a.shape)
