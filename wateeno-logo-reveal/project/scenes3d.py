"""Blender (bpy) shots.  python3 scenes3d.py neon|word|bucket first last [scale%] [step]"""
import bpy, sys, math, random, json
from mathutils import Vector, Euler
from bpy_extras.object_utils import world_to_camera_view
from common import *
shot,f0,f1=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); pct=int(sys.argv[4]) if len(sys.argv)>4 else 100; step=int(sys.argv[5]) if len(sys.argv)>5 else 1
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; C=S.collection; D=bpy.data
S.render.engine='CYCLES'; S.cycles.device='CPU'; S.render.resolution_x=W; S.render.resolution_y=H; S.render.resolution_percentage=pct
S.render.fps=30; S.view_settings.view_transform='Standard'; S.render.image_settings.file_format='PNG'
S.cycles.use_adaptive_sampling=True; S.render.use_persistent_data=True; S.render.use_motion_blur=True; S.render.motion_blur_shutter=.5
S.cycles.transparent_max_bounces=32; S.render.threads_mode='FIXED'; S.render.threads=4
cam=D.objects.new('cam',D.cameras.new('cam')); C.objects.link(cam); S.camera=cam
cam.data.sensor_fit='HORIZONTAL'; cam.rotation_euler=(math.pi/2,0,0)
def srgb(h):
    v=[int(h[i:i+2],16)/255 for i in(0,2,4)]; return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in v)+(1,)
def world(col,st=1):
    w=D.worlds.new('w'); S.world=w; w.use_nodes=True; n=w.node_tree.nodes; n.clear()
    b=n.new('ShaderNodeBackground'); o=n.new('ShaderNodeOutputWorld'); b.inputs[0].default_value=col; b.inputs[1].default_value=st
    w.node_tree.links.new(b.outputs[0],o.inputs[0])
def mat(name):
    m=D.materials.new(name); m.use_nodes=True; m.node_tree.nodes.clear(); N=m.node_tree.nodes
    return m,N,m.node_tree.links,N.new('ShaderNodeOutputMaterial')
def emis(name,col,st=1):
    m,N,K,o=mat(name); e=N.new('ShaderNodeEmission'); e.inputs[0].default_value=col; e.inputs[1].default_value=st; K.new(e.outputs[0],o.inputs[0]); return m,e
def solid(name,rings,depth,s=1.):
    """extruded mesh from rings (x right, y down) facing -Y"""
    cu=D.curves.new(name,'CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=depth/2
    for r in rings:
        sp=cu.splines.new('POLY'); sp.points.add(len(r)-1); sp.use_cyclic_u=True
        for q,v in zip(sp.points,r): q.co=(v[0]*s,-v[1]*s,0,1)
    t=D.objects.new('t',cu); C.objects.link(t); bpy.context.view_layer.update()
    me=D.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); D.objects.remove(t)
    o=D.objects.new(name,me); C.objects.link(o); o.rotation_euler=(math.pi/2,0,0); return o
def wires(name,ring,depth,rad,corners=True):
    cu=D.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=rad; cu.bevel_resolution=2
    for z in (depth/2,-depth/2):
        sp=cu.splines.new('POLY'); sp.points.add(len(ring)-1); sp.use_cyclic_u=True
        for q,v in zip(sp.points,ring): q.co=(v[0],-v[1],z,1)
    if corners:
        n=len(ring); acc=0
        # one connecting edge per convex rounded corner
        turn=[]
        for i in range(n):
            a=Vector(ring[i])-Vector(ring[i-1]); b=Vector(ring[(i+1)%n])-Vector(ring[i]); turn.append(a.angle_signed(b,0) if a.length>1e-6 and b.length>1e-6 else 0)
        i=0
        while i<n:
            j=i; tot=0
            while j<n and abs(turn[j])>.03 and (turn[j]>0)==(turn[i]>0): tot+=turn[j]; j+=1
            if abs(tot)>.7:
                v=ring[(i+j)//2]; sp=cu.splines.new('POLY'); sp.points.add(1)
                sp.points[0].co=(v[0],-v[1],depth/2,1); sp.points[1].co=(v[0],-v[1],-depth/2,1)
            i=max(j,i+1)
    o=D.objects.new(name,cu); C.objects.link(o); o.rotation_euler=(math.pi/2,0,0); return o
def empty(n):
    o=D.objects.new(n,None); C.objects.link(o); return o
def key(o,path,f,v,idx=-1):
    setattr(o,path,v); o.keyframe_insert(path,frame=f,index=idx)
rng=range(f0-1,f1+2)
PARTS=LOGO['W']
extra={}

if shot=='neon':      # 5.0s - 7.0s
    S.cycles.samples=24; S.cycles.use_denoising=False; world((0,0,0,1)); S.cycles.max_bounces=2
    cam.data.lens=60; cam.location=(0,-4.9,0); Dp=.24
    root=empty('root')
    def glass(name):
        m,N,K,o=mat(name); lw=N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.35
        r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=srgb('4A0010'); r.color_ramp.elements[1].color=srgb('FF2A6A'); e2=r.color_ramp.elements.new(.45); e2.color=srgb('D80A2A')
        K.new(lw.outputs[1],r.inputs[0]); e=N.new('ShaderNodeEmission'); K.new(r.outputs[0],e.inputs[0])
        # vertical falloff
        tc=N.new('ShaderNodeTexCoord'); sx=N.new('ShaderNodeSeparateXYZ'); K.new(tc.outputs['Object'],sx.inputs[0])
        mr=N.new('ShaderNodeMapRange'); mr.inputs[1].default_value=-.5; mr.inputs[2].default_value=.5; mr.inputs[3].default_value=.35; mr.inputs[4].default_value=1.; K.new(sx.outputs[1],mr.inputs[0])
        g=N.new('ShaderNodeValue'); mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY'; K.new(mr.outputs[0],mu.inputs[0]); K.new(g.outputs[0],mu.inputs[1]); K.new(mu.outputs[0],e.inputs[1])
        tr=N.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(.75,.6,.65,1); ad=N.new('ShaderNodeAddShader'); K.new(tr.outputs[0],ad.inputs[0]); K.new(e.outputs[0],ad.inputs[1])
        # white hot
        we=N.new('ShaderNodeEmission'); wr=N.new('ShaderNodeValToRGB'); wr.color_ramp.elements[0].color=(1,1,1,1); wr.color_ramp.elements[1].color=srgb('B98A96'); wr.color_ramp.elements[1].position=.55
        K.new(lw.outputs[1],wr.inputs[0]); K.new(wr.outputs[0],we.inputs[0]); h=N.new('ShaderNodeValue'); mx=N.new('ShaderNodeMixShader'); K.new(h.outputs[0],mx.inputs[0]); K.new(ad.outputs[0],mx.inputs[1]); K.new(we.outputs[0],mx.inputs[2]); K.new(mx.outputs[0],o.inputs[0])
        return m,g.outputs[0],h.outputs[0]
    piv={}
    for n,r in PARTS.items():
        o=solid(n,[r],Dp); w=wires(n+'w',r,Dp,.0032); m,g,h=glass(n); o.data.materials.append(m)
        em,ee=emis(n+'e',srgb('FF7FA8'),1.); w.data.materials.append(em); e=empty(n+'p'); e.parent=root; o.parent=e; w.parent=e
        for f in rng:
            t=f/FPS; g.default_value=(1.7*(1-p(t,5.85,6.3))+.75)*lerp(1,.55,p(t,6.5,6.95)); g.keyframe_insert('default_value',frame=f)
            h.default_value=(1-io(p(t,5.45,5.72))) if n=='play' else 0; h.keyframe_insert('default_value',frame=f)
            ee.inputs[1].default_value=lerp(1.3,.8,p(t,6.4,6.95))*(1 if n=='play' else p(t,5.3,5.5)); ee.inputs[1].keyframe_insert('default_value',frame=f)
            # hero triangle first, the rest slide in from the right / depth
            d=dict(play=0,right=.0,mid=.06,left=.12)[n]; k=out(p(t,5.32+d,5.85+d),4)
            if n=='play': c=Vector(((.03),0,-.015)); s=lerp(1.75,1,io(p(t,5.4,5.85))); e.scale=(s,)*3; e.location=(-c.x*(1-0)*0,0,0)
            else: e.scale=(1 if t>5.3+d else 0,)*3; e.location=((1-k)*dict(left=.9,mid=1.1,right=1.5)[n],(1-k)*1.6,0)
            e.keyframe_insert('scale',frame=f); e.keyframe_insert('location',frame=f)
    for f in rng:
        t=f/FPS
        yaw=lerp(-2.6,-.72,out(p(t,4.95,5.35),3)); yaw=lerp(yaw,-.5,p(t,5.35,5.8)); yaw=lerp(yaw,0,io(p(t,5.75,6.3),3)); yaw+=.1*math.sin((t-6.3)*3)*p(t,6.3,6.5)*(1-p(t,6.7,6.95))
        root.rotation_euler=(lerp(.32,0,io(p(t,5.6,6.3))),0,yaw); root.keyframe_insert('rotation_euler',frame=f)
        s=lerp(.96,1.04,p(t,5,6.3))*1.32*lerp(1,.5,io(p(t,6.72,7.02),3)); root.scale=(s,)*3; root.keyframe_insert('scale',frame=f)

elif shot=='word':     # 9.5s - 10.5s
    S.cycles.samples=32; S.cycles.use_denoising=False; world(srgb('DB0012')); S.cycles.max_bounces=12; S.cycles.transmission_bounces=12
    cam.data.lens=60; cam.location=(0,-4.9,0); root=empty('root'); wr=empty('wr'); wr.parent=root; wr.location=(0,.9,0)
    m,N,K,o=mat('white'); ge=N.new('ShaderNodeNewGeometry'); sx=N.new('ShaderNodeSeparateXYZ'); K.new(ge.outputs['Normal'],sx.inputs[0])
    ab=N.new('ShaderNodeMath'); ab.operation='ABSOLUTE'; K.new(sx.outputs[1],ab.inputs[0]); r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=srgb('A9A5A7'); r.color_ramp.elements[1].color=srgb('EFEDEE'); K.new(ab.outputs[0],r.inputs[0])
    e=N.new('ShaderNodeEmission'); K.new(r.outputs[0],e.inputs[0]); K.new(e.outputs[0],o.inputs[0])
    for i,l in enumerate(LOGO['word']):
        q=solid('l%d'%i,l,.34,3.7); q.data.materials.append(m); q.parent=wr
    g,N,K,o=mat('gl'); rf=N.new('ShaderNodeBsdfRefraction'); rf.inputs['Color'].default_value=(1,.93,.94,1); rf.inputs['Roughness'].default_value=0; rf.inputs['IOR'].default_value=1.22
    # front/back faces refract, side walls are a simple tinted pane (avoids black total internal reflection)
    tc=N.new('ShaderNodeTexCoord'); sz=N.new('ShaderNodeSeparateXYZ'); K.new(tc.outputs['Normal'],sz.inputs[0]); az=N.new('ShaderNodeMath'); az.operation='ABSOLUTE'; K.new(sz.outputs[2],az.inputs[0])
    tr=N.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(.86,.72,.74,1); em=N.new('ShaderNodeEmission'); em.inputs[0].default_value=srgb('FF6674'); em.inputs[1].default_value=.16; ad=N.new('ShaderNodeAddShader'); K.new(tr.outputs[0],ad.inputs[0]); K.new(em.outputs[0],ad.inputs[1])
    mx=N.new('ShaderNodeMixShader'); K.new(az.outputs[0],mx.inputs[0]); K.new(ad.outputs[0],mx.inputs[1]); K.new(rf.outputs[0],mx.inputs[2]); K.new(mx.outputs[0],o.inputs[0])
    we,_=emis('we',srgb('FFD9DE'),1.)
    gw=empty('gw'); gw.parent=root
    for n,r in PARTS.items():
        a=solid(n,[r],.26); a.data.materials.append(g); a.parent=gw; b=wires(n+'w',r,.26,.0032); b.data.materials.append(we); b.parent=gw
    for f in rng:
        t=f/FPS; k=out(p(t,9.42,9.8),4); wr.location=(lerp(3.4,.55,k)-lerp(0,1.0,p(t,9.7,10.5)),.9,0); wr.keyframe_insert('location',frame=f)
        gw.scale=(lerp(.9,1.36,out(p(t,9.42,9.72))),)*3; gw.keyframe_insert('scale',frame=f)
        gw.rotation_euler=(0,0,lerp(-.7,.14,out(p(t,9.42,9.85)))-.2*p(t,9.85,10.3)); gw.keyframe_insert('rotation_euler',frame=f)
        root.rotation_euler=(0,0,1.75*inn(p(t,10.17,10.53),3)); root.keyframe_insert('rotation_euler',frame=f)

else:                  # bucket 14.0s - 15.9s
    S.cycles.samples=24; S.cycles.adaptive_threshold=.04; S.cycles.use_denoising=True; S.cycles.denoiser='OPENIMAGEDENOISE'; S.cycles.max_bounces=5; S.render.film_transparent=True
    S.render.image_settings.color_mode='RGBA'; world((1,1,1,1),.42)
    cam.data.lens=70; cam.location=(0,-9.2,1.05); cam.rotation_euler=(math.pi/2-.115,0,0)
    def light(loc,size,pw,col=(1,1,1)):
        l=D.lights.new('l','AREA'); l.size=size; l.energy=pw; l.color=col; o=D.objects.new('l',l); C.objects.link(o); o.location=loc; o.rotation_euler=(Vector((0,0,.2))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    light((-3.5,-4,5),2.5,250); light((4.5,-2,2.5),1.5,110); light((0,4,4),3,110)
    root=empty('root'); spin=empty('spin'); spin.parent=root; pc=empty('pc'); pc.parent=root
    R1,R0,HH=.86,.6,1.75; seg=144
    # wall
    vs=[];fs=[]; 
    for j in range(2):
        for i in range(seg+1):
            a=2*math.pi*i/seg+math.pi/2; r=[R0,R1][j]; vs.append((r*math.cos(a),r*math.sin(a),[-HH/2,HH/2][j]))
    for i in range(seg): fs.append((i,i+1,seg+2+i,seg+1+i))
    me=D.meshes.new('wall'); me.from_pydata(vs,[],fs); uv=me.uv_layers.new(name='u')
    for l in me.loops: v=l.vertex_index; uv.data[l.index].uv=((v%(seg+1))/seg,v//(seg+1))
    for q in me.polygons: q.use_smooth=True
    wall=D.objects.new('wall',me); C.objects.link(wall); wall.parent=spin
    m,N,K,o=mat('paper'); b=N.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value=.42; b.inputs['Specular IOR Level'].default_value=.35
    t1=N.new('ShaderNodeTexImage'); t1.image=D.images.load(HERE+'/frames/tex.png'); t2=N.new('ShaderNodeTexImage'); t2.image=D.images.load(HERE+'/frames/tex_gray.png')
    mx=N.new('ShaderNodeMixRGB'); K.new(t1.outputs[0],mx.inputs[1]); K.new(t2.outputs[0],mx.inputs[2]); ge=N.new('ShaderNodeNewGeometry'); mb=N.new('ShaderNodeMixRGB'); mb.inputs[2].default_value=srgb('26262A')
    K.new(ge.outputs['Backfacing'],mb.inputs[0]); K.new(mx.outputs[0],mb.inputs[1]); K.new(mb.outputs[0],b.inputs['Base Color']); K.new(b.outputs[0],o.inputs[0]); me.materials.append(m); G=mx.inputs[0]
    red=D.materials.new('red'); red.use_nodes=True; pb=red.node_tree.nodes['Principled BSDF']; pb.inputs['Base Color'].default_value=srgb('D9000F'); pb.inputs['Roughness'].default_value=.35
    for r,z,w in((R1+.012,HH/2,.032),(R0+.004,-HH/2+.01,.016)):
        bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=w,major_segments=128,minor_segments=16,location=(0,0,z)); x=bpy.context.object; x.data.materials.append(red); x.parent=spin; [setattr(q,'use_smooth',True) for q in x.data.polygons]
    bpy.ops.mesh.primitive_circle_add(vertices=96,radius=R0,fill_type='NGON',location=(0,0,-HH/2+.02)); x=bpy.context.object; x.data.materials.append(m); x.parent=spin
    # popcorn kernels
    pm,N,K,o=mat('corn'); b=N.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value=.6; b.inputs['Subsurface Weight'].default_value=.0
    tc=N.new('ShaderNodeTexCoord'); no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=5.; K.new(tc.outputs['Object'],no.inputs['Vector'])
    r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.60; r.color_ramp.elements[0].color=srgb('FBF3DC'); r.color_ramp.elements[1].position=.78; r.color_ramp.elements[1].color=srgb('EDB95A'); K.new(no.outputs[0],r.inputs[0])
    K.new(r.outputs[0],b.inputs['Base Color']); K.new(b.outputs[0],o.inputs[0]); K.new(r.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=.10
    random.seed(4); kern=[]
    for v in range(5):
        parts=[]; 
        for i in range(random.randint(6,8)):
            u=Vector([random.gauss(0,1) for _ in range(3)]).normalized()*random.uniform(.55,.8) if i else Vector()
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=random.uniform(.42,.62),location=u); parts.append(bpy.context.object)
        for q in parts: q.select_set(True)
        bpy.context.view_layer.objects.active=parts[0]; bpy.ops.object.join(); x=bpy.context.object; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
        a=x.modifiers.new('r','REMESH'); a.mode='VOXEL'; a.voxel_size=.07; a.use_smooth_shade=True; a=x.modifiers.new('s','SMOOTH'); a.iterations=3; a.factor=.5
        tx=D.textures.new('n','CLOUDS'); tx.noise_scale=.5; a=x.modifiers.new('d','DISPLACE'); a.texture=tx; a.strength=.14
        bpy.context.view_layer.update(); nm=D.meshes.new_from_object(x.evaluated_get(bpy.context.evaluated_depsgraph_get())); nm.materials.clear(); nm.materials.append(pm); kern.append(nm); D.objects.remove(x)
    ks=[]
    for layer,(cnt,sc) in enumerate(((150,1.),(70,.8),(30,.55))):
        for i in range(cnt):
            # golden spiral on a dome
            u=(i+.5)/cnt; a=i*2.39996+layer; ph=u*math.pi*.56; rr=.93*sc
            pos=Vector((rr*math.sin(ph)*math.cos(a),rr*math.sin(ph)*math.sin(a),HH/2-.02+.66*sc*math.cos(ph)))+Vector([random.uniform(-.045,.045) for _ in range(3)])
            x=D.objects.new('k',random.choice(kern)); C.objects.link(x); x.parent=pc; x.scale=(random.uniform(.105,.14),)*3; rot=Vector([random.uniform(0,6.28) for _ in range(3)]); ks.append((x,pos,rot,random.random(),random.uniform(-1,1)))
    # a few spilling over the rim
    for a in (-1.9,-1.35,-1.1,-2.4,-.5):
        x=D.objects.new('k',random.choice(kern)); C.objects.link(x); x.parent=pc; x.scale=(.095,)*3; ks.append((x,Vector((.95*math.cos(a),.95*math.sin(a),HH/2-.06)),Vector((a,1,2*a)),random.random(),0))
    for f in rng:
        t=f/FPS; hop=lambda t0,A,T: A*math.sin(math.pi*p(t,t0,t0+T)) if t0<t<t0+T else 0
        fly=inn(p(t,15.42,15.8),2)
        for x,pos,rot,rn,rs in ks:
            up=hop(14.02+rn*.05,.26,.4)*(.4+rn)+hop(15.0+rn*.05,.42,.42)*(.35+rn)
            q=pos.copy(); q.z+=up; q.x*=1+up*.18+fly*.5; q.y*=1+up*.18; q.z+=fly*(3.6+rn*1.6); q.x+=fly*rs*.4
            x.location=q; x.rotation_euler=rot+Vector((up*rs,up*rs*2,fly*rs*5)); x.keyframe_insert('location',frame=f); x.keyframe_insert('rotation_euler',frame=f)
        s=1.2*lerp(.5,1,back(p(t,13.97,14.22)))*lerp(1,1.3,back(p(t,14.95,15.18),1.2)); fall=inn(p(t,15.45,15.88),2)
        root.scale=(s,)*3; root.keyframe_insert('scale',frame=f)
        yaw=lerp(-4.2,-.16,out(p(t,13.97,14.6),4))+.1*p(t,14.6,15); yaw=lerp(yaw,0,p(t,14.95,15.1))
        spin.rotation_euler=(.25*fall,-.10*io(p(t,15.18,15.42))-.5*fall,yaw); spin.keyframe_insert('rotation_euler',frame=f)
        spin.location=(.25*fall,0,-3.6*fall); spin.keyframe_insert('location',frame=f)
        G.default_value=p(t,15.32,15.42); G.keyframe_insert('default_value',frame=f)
        bpy.context.view_layer.update()
        # logo bounding box projected to pixels, for the selection overlay
        c=[]
        for v,un in((500-275,-1),(500-275,1),(500+275,1),(500+275,-1)):
            k=1-v/1280; a=math.pi*2*(.5+un*395/4096)+math.pi/2; r=lerp(R0,R1,k); co=spin.matrix_world@Vector((r*math.cos(a),r*math.sin(a),lerp(-HH/2,HH/2,k))); q=world_to_camera_view(S,cam,co); c.append((q.x*W,(1-q.y)*H))
        extra[f]=c
    if f0<=420 and f1>=477: json.dump(extra,open('frames/box.json','w'))

os.makedirs('frames/'+shot,exist_ok=True)
import time
for f in range(f0,f1+1,step):
    S.frame_set(f); S.render.filepath=f'{HERE}/frames/{shot}/{f:04d}.png'; a=time.time(); bpy.ops.render.render(write_still=True); print(shot,f,round(time.time()-a,1),flush=True)
