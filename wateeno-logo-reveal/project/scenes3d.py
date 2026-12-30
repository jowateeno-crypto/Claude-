"""Blender (bpy) shots.  python3 scenes3d.py neon|word|phone first last [scale%] [step]"""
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
    S.cycles.samples=48; S.cycles.use_denoising=False; world((0,0,0,1)); S.cycles.max_bounces=2
    cam.data.lens=60; cam.location=(0,-4.9,0); Dp=.24
    root=empty('root')
    def glass(name):
        """dark translucent front, bright side walls, additive; 'h' cross-fades to the white-hot look"""
        m,N,K,o=mat(name); tc=N.new('ShaderNodeTexCoord'); sn=N.new('ShaderNodeSeparateXYZ'); K.new(tc.outputs['Normal'],sn.inputs[0]); az=N.new('ShaderNodeMath'); az.operation='ABSOLUTE'; K.new(sn.outputs[2],az.inputs[0])
        sx=N.new('ShaderNodeSeparateXYZ'); K.new(tc.outputs['Object'],sx.inputs[0])
        def ramp(src,lo,hi,c0,c1):
            mr=N.new('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHSTEP'; mr.inputs[1].default_value=lo; mr.inputs[2].default_value=hi; K.new(src,mr.inputs[0]); mx=N.new('ShaderNodeMixRGB'); mx.inputs[1].default_value=c0; mx.inputs[2].default_value=c1; K.new(mr.outputs[0],mx.inputs[0]); return mx.outputs[0]
        front=ramp(sx.outputs[1],-.5,.5,srgb('A8003C'),srgb('FF0A30')); side=ramp(sx.outputs[1],-.5,.45,srgb('C00026'),srgb('FF1440'))
        ef=N.new('ShaderNodeEmission'); K.new(front,ef.inputs[0]); es=N.new('ShaderNodeEmission'); K.new(side,es.inputs[0]); gf=N.new('ShaderNodeValue'); gs=N.new('ShaderNodeValue')
        gm=N.new('ShaderNodeMapRange'); gm.inputs[1].default_value=-.5; gm.inputs[2].default_value=.5; gm.inputs[3].default_value=.35; gm.inputs[4].default_value=1.15; K.new(sx.outputs[1],gm.inputs[0]); mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY'; K.new(gm.outputs[0],mu.inputs[0]); K.new(gf.outputs[0],mu.inputs[1]); K.new(mu.outputs[0],ef.inputs[1]); K.new(gs.outputs[0],es.inputs[1])
        em=N.new('ShaderNodeMixShader'); K.new(az.outputs[0],em.inputs[0]); K.new(es.outputs[0],em.inputs[1]); K.new(ef.outputs[0],em.inputs[2])
        tr=N.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(.62,.42,.52,1); ad=N.new('ShaderNodeAddShader'); K.new(tr.outputs[0],ad.inputs[0]); K.new(em.outputs[0],ad.inputs[1])
        # white hot: pure white face, side walls lit by a soft hot patch
        gx=N.new('ShaderNodeMath'); gx.operation='ABSOLUTE'; K.new(sx.outputs[1],gx.inputs[0]); wside=ramp(gx.outputs[0],.03,.20,(1,1,1,1),srgb('B4929C')); we=N.new('ShaderNodeEmission'); wm=N.new('ShaderNodeMixRGB'); K.new(az.outputs[0],wm.inputs[0]); K.new(wside,wm.inputs[1]); wm.inputs[2].default_value=(1,1,1,1); K.new(wm.outputs[0],we.inputs[0])
        h=N.new('ShaderNodeValue'); mx=N.new('ShaderNodeMixShader'); K.new(h.outputs[0],mx.inputs[0]); K.new(ad.outputs[0],mx.inputs[1]); K.new(we.outputs[0],mx.inputs[2]); K.new(mx.outputs[0],o.inputs[0])
        return m,gf.outputs[0],gs.outputs[0],h.outputs[0]
    def edgemat(name):
        m,N,K,o=mat(name); tc=N.new('ShaderNodeTexCoord'); no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=2.3; K.new(tc.outputs['Object'],no.inputs['Vector'])
        q=N.new('ShaderNodeValToRGB'); R=q.color_ramp; R.elements[0].position=.36; R.elements[0].color=srgb('B23CFF'); R.elements[1].position=.66; R.elements[1].color=srgb('FF2A48'); x=R.elements.new(.5); x.color=srgb('FFB9CC'); K.new(no.outputs[0],q.inputs[0])
        e=N.new('ShaderNodeEmission'); K.new(q.outputs[0],e.inputs[0]); K.new(e.outputs[0],o.inputs[0]); return m,e
    for n,r in PARTS.items():
        o=solid(n,[r],Dp); w=wires(n+'w',r,Dp,.0019); m,gf,gs,h=glass(n); o.data.materials.append(m)
        em,ee=edgemat(n+'e'); w.data.materials.append(em); e=empty(n+'p'); e.parent=root; o.parent=e; w.parent=e
        d=dict(play=0,right=.0,mid=.06,left=.12)[n]
        for f in rng:
            t=f/FPS; born=1 if n=='play' else p(t,5.3+d,5.52+d); flash=p(t,5.9,5.99)*(1-io(p(t,6.08,6.5),2)); dim=lerp(1,.55,p(t,6.5,6.95))
            gf.default_value=(.16+1.05*flash)*born*dim; gs.default_value=(.95+.5*flash)*lerp(1,.62,p(t,6.15,6.5))*born*dim; h.default_value=(1-io(p(t,5.52,5.78))) if n=='play' else 0
            ee.inputs[1].default_value=(1.05+.8*flash)*dim*born
            for v in(gf,gs,h,ee.inputs[1]): v.keyframe_insert('default_value',frame=f)
            k=out(p(t,5.32+d,5.85+d),4)
            if n=='play': s=lerp(1.75,1,io(p(t,5.4,5.85))); e.scale=(s,)*3
            else: e.scale=(1 if t>5.3+d else 0,)*3; e.location=((1-k)*dict(left=.9,mid=1.1,right=1.3)[n],(1-k)*1.4,0)
            e.keyframe_insert('scale',frame=f); e.keyframe_insert('location',frame=f)
    for f in rng:
        t=f/FPS; k=out(p(t,4.95,5.28),3)
        yaw=lerp(-1.25,-.74,k); yaw=lerp(yaw,-.5,p(t,5.28,5.85)); yaw=lerp(yaw,-.10,io(p(t,5.88,6.12),3)); yaw=lerp(yaw,0,out(p(t,6.12,6.55),2))
        root.rotation_euler=(lerp(.30,0,io(p(t,5.7,6.2))),lerp(-.35,0,k),yaw); root.location=(lerp(-.42,0,k),0,lerp(.55,0,k)); root.keyframe_insert('rotation_euler',frame=f); root.keyframe_insert('location',frame=f)
        s=lerp(.98,1.04,p(t,5,6.3))*1.36*lerp(1,.5,io(p(t,6.74,7.02),3)); root.scale=(s,)*3; root.keyframe_insert('scale',frame=f)

elif shot=='word':     # 9.5s - 10.5s
    S.cycles.samples=56; S.cycles.use_denoising=False; world(srgb('DB0012')); S.cycles.max_bounces=12; S.cycles.transmission_bounces=12
    cam.data.lens=60; cam.location=(0,-4.9,0); root=empty('root'); wr=empty('wr'); wr.parent=root; wr.location=(0,1.3,0)
    m,N,K,o=mat('white'); ge=N.new('ShaderNodeNewGeometry'); sx=N.new('ShaderNodeSeparateXYZ'); K.new(ge.outputs['Normal'],sx.inputs[0])
    ab=N.new('ShaderNodeMath'); ab.operation='ABSOLUTE'; K.new(sx.outputs[1],ab.inputs[0]); r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=srgb('A9A5A7'); r.color_ramp.elements[1].color=srgb('EFEDEE'); K.new(ab.outputs[0],r.inputs[0])
    e=N.new('ShaderNodeEmission'); K.new(r.outputs[0],e.inputs[0]); K.new(e.outputs[0],o.inputs[0])
    for i,l in enumerate(LOGO['word']):
        q=solid('l%d'%i,l,.62,6.2); q.data.materials.append(m); q.parent=wr
    g,N,K,o=mat('gl'); rf=N.new('ShaderNodeBsdfRefraction'); rf.inputs['Color'].default_value=(1,.93,.94,1); rf.inputs['Roughness'].default_value=0; rf.inputs['IOR'].default_value=1.22
    # front/back faces refract, side walls are a simple tinted pane (avoids black total internal reflection)
    tc=N.new('ShaderNodeTexCoord'); sz=N.new('ShaderNodeSeparateXYZ'); K.new(tc.outputs['Normal'],sz.inputs[0]); az=N.new('ShaderNodeMath'); az.operation='ABSOLUTE'; K.new(sz.outputs[2],az.inputs[0])
    tr=N.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(.97,.90,.91,1); em=N.new('ShaderNodeEmission'); em.inputs[0].default_value=srgb('FF6674'); em.inputs[1].default_value=.035; ad=N.new('ShaderNodeAddShader'); K.new(tr.outputs[0],ad.inputs[0]); K.new(em.outputs[0],ad.inputs[1])
    mx=N.new('ShaderNodeMixShader'); K.new(az.outputs[0],mx.inputs[0]); K.new(ad.outputs[0],mx.inputs[1]); K.new(rf.outputs[0],mx.inputs[2]); K.new(mx.outputs[0],o.inputs[0])
    we,N,K,o=mat('we'); tc=N.new('ShaderNodeTexCoord'); no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=2.6; K.new(tc.outputs['Object'],no.inputs['Vector']); q=N.new('ShaderNodeValToRGB'); q.color_ramp.elements[0].position=.40; q.color_ramp.elements[0].color=srgb('FF5068'); q.color_ramp.elements[1].position=.56; q.color_ramp.elements[1].color=(1,1,1,1); K.new(no.outputs[0],q.inputs[0]); e=N.new('ShaderNodeEmission'); K.new(q.outputs[0],e.inputs[0]); K.new(e.outputs[0],o.inputs[0])
    gw=empty('gw'); gw.parent=root
    for n,r in PARTS.items():
        a=solid(n,[r],.26); a.data.materials.append(g); a.parent=gw; b=wires(n+'w',r,.26,.0014); b.data.materials.append(we); b.parent=gw
    for f in rng:
        t=f/FPS; k=out(p(t,9.42,9.8),4); wr.location=(lerp(5.2,1.75,k)-lerp(0,1.45,p(t,9.6,10.5)),1.3,0); wr.keyframe_insert('location',frame=f); wr.rotation_euler=(0,0,lerp(.55,.10,k)-.22*p(t,9.7,10.4)); wr.keyframe_insert('rotation_euler',frame=f)
        gw.scale=(lerp(1.0,1.6,out(p(t,9.42,9.72))),)*3; gw.keyframe_insert('scale',frame=f)
        gw.rotation_euler=(0,0,lerp(-.7,.14,out(p(t,9.42,9.85)))-.2*p(t,9.85,10.3)); gw.keyframe_insert('rotation_euler',frame=f)
        root.rotation_euler=(0,0,1.75*inn(p(t,10.17,10.53),3)); root.keyframe_insert('rotation_euler',frame=f)

else:                  # phone 14.0s - 15.9s : the app, with reactions bursting out of it
    S.render.motion_blur_shutter=.32; S.cycles.samples=28; S.cycles.adaptive_threshold=.04; S.cycles.use_denoising=True; S.cycles.denoiser='OPENIMAGEDENOISE'; S.cycles.max_bounces=5; S.render.film_transparent=True
    S.render.image_settings.color_mode='RGBA'; world((1,1,1,1),.42)
    # studio environment: dark floor, bright horizon strips -> readable reflections in metal and glass
    N=S.world.node_tree.nodes; K=S.world.node_tree.links; bg=[n for n in N if n.type=='BACKGROUND'][0]; tc=N.new('ShaderNodeTexCoord'); sx=N.new('ShaderNodeSeparateXYZ'); K.new(tc.outputs['Generated'],sx.inputs[0])
    q=N.new('ShaderNodeValToRGB'); R=q.color_ramp; R.elements[0].position=.0; R.elements[0].color=(.18,.18,.18,1); R.elements[1].position=1.; R.elements[1].color=(1.1,1.1,1.1,1)
    for pos,v in((.48,.35),(.55,1.5),(.62,1.5),(.70,.45)): x=R.elements.new(pos); x.color=(v,v,v,1)
    mr=N.new('ShaderNodeMapRange'); mr.inputs[1].default_value=-1; K.new(sx.outputs[2],mr.inputs[0]); K.new(mr.outputs[0],q.inputs[0]); K.new(q.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=.55
    cam.data.lens=70; cam.location=(0,-9.2,1.05); cam.rotation_euler=(math.pi/2-.115,0,0)
    def light(loc,size,pw):
        l=D.lights.new('l','AREA'); l.size=size; l.energy=pw; o=D.objects.new('l',l); C.objects.link(o); o.location=loc; o.rotation_euler=(Vector((0,0,.2))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    light((-3.5,-4,5),2.5,270); light((4.5,-2,2.5),1.5,130); light((0,4,4),3,130)
    root=empty('root'); spin=empty('spin'); spin.parent=root; pc=empty('pc'); pc.parent=root
    def pbr(name,col,rough=.3,metal=0,coat=.4):
        m=D.materials.new(name); m.use_nodes=True; q=m.node_tree.nodes['Principled BSDF']; q.inputs['Base Color'].default_value=srgb(col); q.inputs['Roughness'].default_value=rough; q.inputs['Metallic'].default_value=metal; q.inputs['Coat Weight'].default_value=coat; return m
    def rrect(w,h,r,n=12,cx=0,cy=0):
        P=[]
        for x,y,a0 in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,1),(-w/2+r,-h/2+r,2),(w/2-r,-h/2+r,3)):
            for i in range(n+1): a=(a0+i/n)*math.pi/2; P.append((cx+x+r*math.cos(a),cy+y+r*math.sin(a)))
        return P
    def puffy(name,rs,depth,bev,m,par,y=0):
        """extrusion with rounded edges; rings are inset by the bevel so the silhouette keeps its size"""
        cu=D.curves.new(name,'CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=depth/2-bev; cu.bevel_depth=bev; cu.bevel_resolution=4; cu.offset=-bev
        for r in rs:
            sp=cu.splines.new('POLY'); sp.points.add(len(r)-1); sp.use_cyclic_u=True
            for q,v in zip(sp.points,r): q.co=(v[0],-v[1],0,1)
        t=D.objects.new('t',cu); C.objects.link(t); bpy.context.view_layer.update(); me=D.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); D.objects.remove(t)
        me.materials.clear(); me.materials.append(m); o=D.objects.new(name,me); C.objects.link(o); o.rotation_euler=(math.pi/2,0,0); o.location=(0,y,0); o.parent=par; return o
    BLK=pbr('blk','141416',.28); WHT=pbr('wht','F6F6F8',.3); REDM=pbr('red','E8001A',.28); YL=pbr('yl','FDB913',.3); STEEL=pbr('steel','55555C',.25,1.); BACK=pbr('back','1A1A1D',.35)
    # phone: 1.36 x 2.78
    PW,PH,DP=1.36,2.78,.17
    puffy('frame',[rrect(PW,PH,.21)],DP,.035,STEEL,spin); puffy('bk',[rrect(PW-.05,PH-.05,.19)],.02,.006,BACK,spin,DP/2+.004); puffy('fr',[rrect(PW-.035,PH-.035,.195)],.02,.006,BLK,spin,-DP/2-.004)
    puffy('bl',[[(-v[0]*.55,v[1]*.55) for v in r] for r in PARTS.values()],.02,.004,WHT,spin,DP/2+.016)
    puffy('cam',[rrect(.56,.56,.16,cx=-PW/2+.36,cy=-PH/2+.36)],.09,.03,BLK,spin,DP/2+.03)
    LENS=pbr('lens','050507',.05,0,1.)
    for cx,cy in((-.12,-.12),(-.12,.12),(.12,0)): puffy('ln',[[( -PW/2+.36+cx+.095*math.cos(a),-PH/2+.36+cy+.095*math.sin(a)) for a in [i*math.pi/20 for i in range(40)]]],.06,.02,LENS,spin,DP/2+.08)
    puffy('key',[rrect(.03,.34,.014,cx=PW/2+.006,cy=-.35)],.06,.01,STEEL,spin)
    SW,SH=PW-.11,PH-.11; sr=rrect(SW,SH,.16); me=D.meshes.new('scr'); me.from_pydata([(x,-DP/2-.0165,z) for x,z in sr],[],[tuple(range(len(sr)))]); uv=me.uv_layers.new(name='u')
    for l in me.loops: x,z=sr[l.vertex_index]; uv.data[l.index].uv=(x/SW+.5,z/SH+.5)
    o=D.objects.new('scr',me); C.objects.link(o); o.parent=spin
    m,N,K,ou=mat('screen'); b=N.new('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value=(.01,.01,.01,1); b.inputs['Roughness'].default_value=.12; b.inputs['Specular IOR Level'].default_value=.3
    t1=N.new('ShaderNodeTexImage'); t1.image=D.images.load(HERE+'/frames/tex.png'); t2=N.new('ShaderNodeTexImage'); t2.image=D.images.load(HERE+'/frames/tex_gray.png'); mx=N.new('ShaderNodeMixRGB')
    K.new(t1.outputs[0],mx.inputs[1]); K.new(t2.outputs[0],mx.inputs[2]); K.new(mx.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=.96; K.new(b.outputs[0],ou.inputs[0]); me.materials.append(m); G=mx.inputs[0]
    # reaction badges (unit radius)
    circ=lambda r,cx=0,cy=0,n=48:[(cx+r*math.cos(i*2*math.pi/n),cy+r*math.sin(i*2*math.pi/n)) for i in range(n)]
    heart=[(.60*16*math.sin(a)**3/17,-.60*(13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a))/17-.03) for a in [i*math.pi/32 for i in range(64)]]
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    # round the cusps, otherwise the bevel inset spikes at the tip
    heart=list(Polygon(heart).buffer(-.13).buffer(.24).buffer(-.11).simplify(.002).exterior.coords)[:-1]
    def uni(*ps,rd=.0):
        g=unary_union([Polygon(q).buffer(0) for q in ps]); g=g.buffer(rd).buffer(-2*rd).buffer(rd) if rd else g; return list(g.exterior.coords)[:-1]
    bubble=lambda k:uni(rrect(2.1*k,1.6*k,.62*k,cy=-.1*k),[(-.75*k,.3*k),(-.8*k,1.08*k),(.05*k,.55*k)],rd=.05*k)
    note=uni(circ(.2,-.27,.37),circ(.2,.31,.25),[(-.17,.37),(-.17,-.42),(-.07,-.42),(-.07,.37)],[(.41,.25),(.41,-.54),(.51,-.54),(.51,.25)],[(-.17,-.45),(.51,-.60),(.51,-.36),(-.17,-.21)])
    def badge(kind,par):
        if kind in('heart','chat','note','follow'):
            base={'heart':WHT,'chat':BLK,'note':YL,'follow':WHT}[kind]; puffy('c',[circ(1)],.42,.16,base,par)
        if kind=='heart': puffy('i',[heart],.26,.09,REDM,par,-.24)
        if kind=='chat':
            puffy('i',[bubble(.55)],.2,.07,WHT,par,-.24)
            for i in(-1,0,1): puffy('d',[circ(.085,i*.29,-.05,20)],.08,.02,BLK,par,-.34)
        if kind=='note': puffy('i',[note],.2,.04,BLK,par,-.24)
        if kind=='follow':
            puffy('i',[circ(.23,-.12,-.27)],.2,.07,BLK,par,-.24); puffy('i',[[(-.12+.46*math.cos(a),.5+.46*math.sin(a)) for a in [math.pi+i*math.pi/24 for i in range(25)]]],.2,.06,BLK,par,-.24)
            puffy('i',[rrect(.36,.1,.045,6,.46,-.12)],.2,.03,REDM,par,-.25); puffy('i',[rrect(.1,.36,.045,6,.46,-.12)],.2,.03,REDM,par,-.25)
        if kind=='voice':
            puffy('c',[bubble(1.05)],.42,.15,BLK,par)
            for i,h in enumerate((.3,.62,.95,.5,.78,.36)): puffy('b',[rrect(.13,h,.06,6,(i-2.5)*.26,-.1)],.16,.04,WHT,par,-.24)
        if kind=='like':
            puffy('c',[bubble(1.05)],.42,.15,WHT,par); puffy('i',[[(x,y-.08) for x,y in heart]],.26,.09,REDM,par,-.24)
    # x, y(depth), z, radius, kind  -- framed so the W on the screen stays clear
    B=[(-.98,-.45,1.02,.30,'heart'),(.95,-.35,1.12,.27,'voice'),(-.50,.35,1.72,.27,'chat'),(.42,.25,1.78,.29,'like'),(-1.08,.25,.34,.21,'note'),(1.10,.2,.42,.23,'heart'),
       (-.95,-.5,-.62,.25,'like'),(1.02,.3,-.98,.24,'chat'),(-1.12,.4,-1.28,.19,'follow'),(.02,.5,2.05,.21,'note'),(-1.12,.6,1.62,.19,'follow'),(1.12,.6,1.68,.19,'chat'),
       (.80,-.55,-1.34,.21,'note'),(-.55,-.6,-1.46,.17,'heart'),(-.75,.7,2.25,.15,'heart'),(.78,.7,2.28,.15,'heart'),(-.66,-.4,1.36,.12,'note')]
    random.seed(7); ks=[]
    for i,(x,y,z,r,kd) in enumerate(B):
        e=empty('b%d'%i); e.parent=pc; badge(kd,e); ks.append((e,Vector((x,y,z)),r,random.random(),random.uniform(-1,1)))
    wave=[]; kinds=['heart','chat','like','note','voice','follow']
    for i in range(30):
        e=empty('w%d'%i); e.parent=pc; badge(kinds[i%6],e); wave.append((e,i*2.39996+random.uniform(-.2,.2),random.uniform(.15,.30),random.random(),random.uniform(-1,1),15.38+.3*(i/30)))
    for f in rng:
        t=f/FPS; hop=lambda t0,A,T: A*math.sin(math.pi*p(t,t0,t0+T)) if t0<t<t0+T else 0
        go=p(t,15.36,15.92)
        for x,pos,r,rn,rs in ks:
            t0=14.10+rn*.22; k=back(p(t,t0,t0+.36),1.7); q=Vector((pos.x*lerp(.15,1,k),lerp(.35,pos.y,p(k,0,.8)),lerp(.2,1,k)*pos.z))
            q*=1+hop(15.0+rn*.06,.17,.36); q.z+=.035*math.sin(t*4+rn*6)
            # SHARE: short anticipation, then everything radiates out of the phone and past the camera
            pull=.22*math.sin(math.pi*p(t,15.30,15.44)); q*=1-pull; sp=inn(go,2)*(1+rn*.5); dr=Vector((pos.x,0,pos.z)).normalized()
            q+=dr*3.6*sp; q.y-=3.0*sp*(.4+rn)
            x.location=q; x.scale=(max(.0001,r*k*(1+.5*sp)),)*3; x.rotation_euler=(.14*math.sin(t*3+rn*9)+sp*rs*.35,.16*rs+.1*math.sin(t*3.4+rn*5)+sp*rs*.3,-.32*pos.x+(1-min(k,1))*rs*3+.15*math.sin(t*2.6+rn*4))
            for a in('location','scale','rotation_euler'): x.keyframe_insert(a,frame=f)
        for x,ang,r,rn,rs,t0 in wave:
            g=p(t,t0,t0+.62); e=out(g,2); q=Vector((math.cos(ang)*4.3*e,-.5-3.2*g*rn,math.sin(ang)*5.2*e)); on=1 if g>0 else 0
            x.location=q; x.scale=(max(.0001,r*on*back(p(g,0,.35),1.5)),)*3; x.rotation_euler=(rs*g*.5,rs*.4+rs*g*.4,-.25*math.cos(ang)); 
            for a in('location','scale','rotation_euler'): x.keyframe_insert(a,frame=f)
        beat=.06*math.sin(math.pi*p(t,15.32,15.42)); bye=inn(p(t,15.66,15.92),3)
        s=1.02*lerp(.5,1,back(p(t,13.97,14.22)))*lerp(1,1.17,back(p(t,14.95,15.18),1.2))
        root.scale=(s,)*3; root.keyframe_insert('scale',frame=f); sc=(1-beat+.08*math.sin(math.pi*p(t,15.42,15.62)))*(1-bye); spin.scale=(max(.0001,sc),)*3; spin.keyframe_insert('scale',frame=f)
        yaw=lerp(-2*math.pi-.5,-.30,out(p(t,13.97,14.6),4))+.14*p(t,14.6,15); yaw=lerp(yaw,0,p(t,14.95,15.1))
        spin.rotation_euler=(0,-.06*io(p(t,15.15,15.35))*(1-p(t,15.4,15.55)),yaw+2.6*bye); spin.keyframe_insert('rotation_euler',frame=f)
        G.default_value=0
        bpy.context.view_layer.update(); c=[]
        for u,v in((120,520),(780,520),(780,1000),(120,1000)):
            co=spin.matrix_world@Vector(((u/900-.5)*SW,-DP/2-.017,(.5-v/1900)*SH)); q=world_to_camera_view(S,cam,co); c.append((q.x*W,(1-q.y)*H))
        extra[f]=c
    if f0<=420 and f1>=477: json.dump(extra,open('frames/box.json','w'))

os.makedirs('frames/'+shot,exist_ok=True)
import time
for f in range(f0,f1+1,step):
    S.frame_set(f); S.render.filepath=f'{HERE}/frames/{shot}/{f:04d}.png'; a=time.time(); bpy.ops.render.render(write_still=True); print(shot,f,round(time.time()-a,1),flush=True)
