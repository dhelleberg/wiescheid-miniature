"""Non-destructive linear-light finishing. All inputs are cached plates."""
from config import *
from math import floor

def grade(profile):
    w,h,fps,_=PROFILES[profile]
    s=bpy.data.scenes.new('02  Grade  |  '+profile)
    format_scene(s,profile)
    r=s.render
    r.engine='BLENDER_WORKBENCH'
    r.use_compositing=True
    r.compositor_device='CPU'
    r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB'
    r.image_settings.color_depth='16';r.image_settings.compression=28
    r.filepath='//Film/'+profile+'/Grade/Shot-####'
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.view_settings.exposure=-.08
    tree=bpy.data.node_groups.new('Wiescheid • '+profile+' • Finish','CompositorNodeTree')
    s.compositing_node_group=tree
    tree.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    def node(typ,label,x,y,color=(.13,.25,.23),width=192):
        n=tree.nodes.new(typ);n.name=n.label=label;n.location=(x,y);n.width=width
        n.use_custom_color=True;n.color=color;n.select=False
        return n
    def connect(io,value):
        if isinstance(value,bpy.types.NodeSocket):tree.links.new(value,io)
        else:io.default_value=value
    def daynight(socket,day,night):
        for sec,value in [(0,day),(5,day),(14,night),(30,night),(39,day),(48,day)]:
            socket.default_value=value;socket.keyframe_insert('default_value',frame=1+sec*fps)
    def mix(label,x,y,a,b,fac,mode='MIX'):
        n=node('ShaderNodeMix',label,x,y)
        n.data_type='RGBA';n.blend_type=mode
        connect(n.inputs[0],fac);connect(n.inputs[6],a);connect(n.inputs[7],b)
        return n
    def num(label,x,y,a,b,op='MULTIPLY'):
        n=node('ShaderNodeMath',label,x,y,(.22,.19,.15));n.operation=op
        connect(n.inputs[0],a);connect(n.inputs[1],b)
        return n.outputs[0]
    def seq(n):
        n.image=img;n.frame_start=1;n.frame_duration=s.frame_end;n.frame_offset=0
        n.use_auto_refresh=True;n.use_cyclic=False
    img=bpy.data.images.load(str(root/profile/'EXR/Plate-0001.exr'))
    img.name='Plates • '+profile
    plate=node('CompositorNodeImage','01   |   Linear EXR',-1680,340,(.12,.19,.31),238)
    seq(plate)
    assert plate.layer=='Village',plate.layer
    matt=node('CompositorNodeCryptomatteV2','Hero vehicles',-1380,970,(.29,.17,.13))
    matt.source='IMAGE';seq(matt)
    matt.layer_name='Village.CryptoObject'
    matt.matte_id=','.join(['Regionalbahn / Wagen '+str(i) for i in range(1,5)]+['D-7158 • Platzrunde','Bahn / Roter Regionalzug'])
    img.source='SEQUENCE'
    seq(plate);seq(matt)
    p=plate.outputs
    base=p['Combined']
    connect(matt.inputs[0],base)
    if profile=='Preview':
        clean=node('CompositorNodeDenoise','02   |   Guided denoise',-1380,340)
        for k in ['Image','Albedo','Normal']:connect(clean.inputs[k],base if k=='Image' else p['Denoising '+k])
        base=clean.outputs[0]
    else:
        plate.label='01–02   |   Cycles denoised'
    # Lift the moving train and glider without raising the forest floor.
    stop=num('Vehicle lift  •  EV',-1120,790,matt.outputs['Matte'],.13)
    hero=node('CompositorNodeExposure','03   |   Train & glider',-873,340)
    connect(hero.inputs[0],base);connect(hero.inputs[1],stop)
    glow=node('CompositorNodeGlare','Emissive lights only',-1340,-215,(.34,.22,.11),214)
    for k,v in [('Image',p['Emission']),('Type','Fog Glow'),('Quality','High'),('Threshold',1.45),('Strength',.34),('Size',.43)]:
        connect(glow.inputs[k],v)
    bloom=mix('04   |   Halation',-585,340,hero.outputs[0],glow.outputs['Glare'],.8,'ADD')
    mist=num('Aerial perspective',-833,-355,p['Mist'],.105)
    haze=mix('05   |   Haze',-310,340,bloom.outputs[2],(.6,.68,.77,1),mist)
    daynight(haze.inputs[7],(.51,.605,.71,1),(.029,.05,.11,1))
    grade=mix('06   |   Day / blue hour',-33,340,haze.outputs[2],(1,1,1,1),.68,'MULTIPLY')
    daynight(grade.inputs[7],(1.038,1.005,.963,1),(.97,1.016,1.087,1))
    exposure=node('CompositorNodeExposure','07   |   Exposure',240,340)
    connect(exposure.inputs[0],grade.outputs[2])
    daynight(exposure.inputs[1],0.,.28)
    coords=node('CompositorNodeImageCoordinates','Frame coordinates',-130,-276)
    connect(coords.inputs[0],base)
    distance=node('ShaderNodeVectorMath','Optical centre',134,-276)
    distance.operation='DISTANCE';connect(distance.inputs[0],coords.outputs['Normalized'])
    distance.inputs[1].default_value=(.5,.5,0.)
    falloff=node('ShaderNodeMapRange','Edge falloff  •  EV',411,-276)
    falloff.interpolation_type='SMOOTHERSTEP'
    for i,v in enumerate([distance.outputs['Value'],.24,.75,0.,-.18]):connect(falloff.inputs[i],v)
    vign=node('CompositorNodeExposure','08   |   Soft vignette',675,340)
    connect(vign.inputs[0],exposure.outputs[0]);connect(vign.inputs[1],falloff.outputs[0])
    noise=node('ShaderNodeTexWhiteNoise','Fine silver grain',135,-728)
    noise.noise_dimensions='4D';connect(noise.inputs['Vector'],coords.outputs['Pixel'])
    noise.inputs['W'].driver_add('default_value').driver.expression='frame'
    grain=num('Zero-centred grain',416,-728,noise.outputs['Value'],.5,'SUBTRACT')
    grain=num('Grain strength  •  EV',675,-728,grain,.034)
    finish=node('CompositorNodeExposure','09   |   Grain',940,340)
    connect(finish.inputs[0],vign.outputs[0]);connect(finish.inputs[1],grain)
    out=node('NodeGroupOutput','10   |   AgX delivery',1200,340,(.28,.13,.12))
    connect(out.inputs['Image'],finish.outputs[0])
    tree.nodes.active=plate
    s.frame_set(1)
    return s
