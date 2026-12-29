import tour3d as T,render as Rn,sys,os,time,bpy
AQUI=os.path.dirname(os.path.abspath(__file__)); F=AQUI+'/fr'
for m in sys.argv[1:]:
    KK=Rn.keys() if m=='solid' else Rn.K4
    KK=[k for k in KK if not os.path.exists(f'{F}/{m}_z/{k:05d}.exr')]
    T.build(m); os.makedirs(f'{F}/{m}_z',exist_ok=True); T.setup(1440,1); s=bpy.context.scene
    mt=bpy.data.materials.new('Z'); mt.use_nodes=True; nt=mt.node_tree; nt.nodes.clear(); c=nt.nodes.new('ShaderNodeCameraData'); e=nt.nodes.new('ShaderNodeEmission'); o=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(c.outputs['View Z Depth'],e.inputs['Strength']); nt.links.new(e.outputs[0],o.inputs[0])
    s.view_layers[0].material_override=mt; c_=s.cycles; c_.use_denoising=False; c_.use_adaptive_sampling=False; c_.max_bounces=0; c_.pixel_filter_type='BOX'; c_.filter_width=.01; c_.sample_clamp_direct=0
    for l in [o for o in s.objects if o.type=='LIGHT']: l.hide_render=True
    s.render.image_settings.file_format='OPEN_EXR'; s.render.image_settings.color_mode='RGB'; s.render.image_settings.color_depth='32'
    for k in KK:
        t=time.time(); T.setcam(*T.pose(k/25)); s.render.filepath=f'{F}/{m}_z/{k:05d}.exr'; bpy.ops.render.render(write_still=True); print('Z',m,k,round(time.time()-t,1),flush=True)
