import bpy,json,math,sys,random,os
from mathutils import Vector,Euler
SH=json.load(open('shapes.json'));FPS=24;pi=math.pi
D=bpy.data;C=bpy.context
def cl(x,a=0,b=1):return max(a,min(b,x))
def P(t,a,b):return cl((t-a)/(b-a))
def sm(x):return x*x*(3-2*x)
def eo(x):return 1-(1-x)**3
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=C.scene;w=D.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.004,.004,.006,1);return s
def link(o):C.scene.collection.objects.link(o);return o
# ---- materials
def mat(name,base=(.5,.5,.5),metal=0,rough=.4,emit=None,es=0,coat=0,trans=0,ior=1.45,spec=.5):
    m=D.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];I=b.inputs
    I['Base Color'].default_value=(*base,1);I['Metallic'].default_value=metal;I['Roughness'].default_value=rough;I['Coat Weight'].default_value=coat;I['Coat Roughness'].default_value=.03
    I['Transmission Weight'].default_value=trans;I['IOR'].default_value=ior;I['Specular IOR Level'].default_value=spec
    if emit:I['Emission Color'].default_value=(*emit,1);I['Emission Strength'].default_value=es
    return m
def bs(m):return m.node_tree.nodes['Principled BSDF']
def noise(m,scale,detail=6,rough=.6,stretch=(1,1,1),coord='Object'):
    n=m.node_tree;tc=n.nodes.new('ShaderNodeTexCoord');mp=n.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=stretch;t=n.nodes.new('ShaderNodeTexNoise')
    t.inputs['Scale'].default_value=scale;t.inputs['Detail'].default_value=detail;t.inputs['Roughness'].default_value=rough;n.links.new(tc.outputs[coord],mp.inputs[0]);n.links.new(mp.outputs[0],t.inputs[0]);return t.outputs[0]
def ramp(m,src,a,b,lo,hi):
    r=m.node_tree.nodes.new('ShaderNodeMapRange');r.inputs[1].default_value=a;r.inputs[2].default_value=b;r.inputs[3].default_value=lo;r.inputs[4].default_value=hi;m.node_tree.links.new(src,r.inputs[0]);return r.outputs[0]
def bump(m,src,strength,dist=.02):
    b=m.node_tree.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=strength;b.inputs['Distance'].default_value=dist;m.node_tree.links.new(src,b.inputs['Height']);m.node_tree.links.new(b.outputs[0],bs(m).inputs['Normal']);return b
def lk(m,src,name):m.node_tree.links.new(src,bs(m).inputs[name])
def steel(name='steel',base=(.62,.63,.66),r=(.2,.42)):
    m=mat(name,base,1,.3);n=noise(m,5,8,.65,(1,1,1));lk(m,ramp(m,n,.35,.65,*r),'Roughness');s=noise(m,40,3,.6,(.12,3,3));bump(m,s,.05,.01);return m
def satin(name='satin',base=(.8,.81,.84)):return mat(name,base,.35,.3,coat=.6)
def wet(name='wet',base=(.018,.018,.021),puddle=(.47,.56)):
    m=mat(name,base,0,.3,spec=.6);n=noise(m,.55,5,.55);lk(m,ramp(m,n,*puddle,.035,.42),'Roughness');g=noise(m,38,6,.7);
    mx=m.node_tree.nodes.new('ShaderNodeMath');mx.operation='MULTIPLY';m.node_tree.links.new(g,mx.inputs[0]);m.node_tree.links.new(ramp(m,n,*puddle,.04,1),mx.inputs[1]);bump(m,mx.outputs[0],.5,.02);return m
def emis(name,col,s):
    m=D.materials.new(name);m.use_nodes=True;n=m.node_tree;n.nodes.clear();e=n.nodes.new('ShaderNodeEmission');o=n.nodes.new('ShaderNodeOutputMaterial');e.inputs[0].default_value=(*col,1);e.inputs[1].default_value=s;n.links.new(e.outputs[0],o.inputs[0]);return m
def es_sock(m):
    for n in m.node_tree.nodes:
        if n.type=='EMISSION':return n.inputs[1]
    return bs(m).inputs['Emission Strength']
# ---- geometry
def curve(key,size=1.0,ext=.12,bev=.014,mt=None,contours=None,fill=True,tube=0,center=True,subset=None):
    S=SH[key]['c'];
    if subset is not None:S=[S[i] for i in subset]
    pts=[p for c in S for p in[c['s']]+[q for g in c['c'] for q in g[1:]]];x0=min(p[0] for p in pts);x1=max(p[0] for p in pts);y0=min(p[1] for p in pts);y1=max(p[1] for p in pts)
    k=size;cx=(x0+x1)/2 if center else 0;cy=0
    cu=D.curves.new(key,'CURVE');cu.dimensions='2D' if fill else '3D';cu.resolution_u=10
    if fill:cu.fill_mode='BOTH';cu.extrude=ext;cu.bevel_depth=bev;cu.bevel_resolution=3;cu.offset=-bev*.8
    else:cu.bevel_depth=tube;cu.bevel_resolution=5
    for c in S:
        A=[dict(co=c['s'],l=None,r=None)]
        for g in c['c']:
            if g[0]=='l':
                if abs(g[1][0]-A[-1]['co'][0])+abs(g[1][1]-A[-1]['co'][1])<1e-6:continue
                A.append(dict(co=g[1],l=None,r=None))
            else:A[-1]['r']=g[1];A.append(dict(co=g[3],l=g[2],r=None))
        if len(A)>1 and abs(A[0]['co'][0]-A[-1]['co'][0])+abs(A[0]['co'][1]-A[-1]['co'][1])<1e-3:A[0]['l']=A[-1]['l'];A.pop()
        sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(A)-1);sp.use_cyclic_u=True;f=lambda p:((p[0]-cx)*k,(p[1]-cy)*k,0);n=len(A)
        for i,a in enumerate(A):
            b=sp.bezier_points[i];b.handle_left_type=b.handle_right_type='FREE';co=Vector(f(a['co']));b.co=co
            nx=Vector(f(A[(i+1)%n]['co']));pv=Vector(f(A[i-1]['co']));b.handle_left=f(a['l']) if a['l'] else co+(pv-co)/3;b.handle_right=f(a['r']) if a['r'] else co+(nx-co)/3
    o=link(D.objects.new(key,cu));
    if mt:cu.materials.append(mt)
    o['w']=(x1-x0)*k;o['y0']=y0*k;o['y1']=y1*k;return o
def stand(o,x,y,z,rz=0):o.rotation_euler=(pi/2,0,rz);o.location=(x,y,z);return o   # letters upright, facing -Y
def mesh(op,mt=None,smooth=True,**k):
    getattr(bpy.ops.mesh,'primitive_'+op+'_add')(**k);o=C.object
    if mt:o.data.materials.append(mt)
    if smooth and op not in('plane','cube'):bpy.ops.object.shade_smooth()
    return o
def box(sx,sy,sz,loc,mt,bev=.02,seg=4,rot=(0,0,0)):
    o=mesh('cube',mt,size=1,location=loc,rotation=rot);o.scale=(sx,sy,sz);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if bev:
        b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=seg;b.limit_method='ANGLE';bpy.ops.object.shade_smooth();
        w=o.modifiers.new('w','WEIGHTED_NORMAL')
    return o
def squircle(w,h,n=4.2,N=160,z=0):
    r=[]
    for i in range(N):
        a=2*pi*i/N;c,s=math.cos(a),math.sin(a);r.append((w*abs(c)**(2/n)*(1 if c>=0 else -1),h*abs(s)**(2/n)*(1 if s>=0 else -1),z))
    return r
def poly(pts,ext=0,bev=0,mt=None,tube=0,cyc=True):
    cu=D.curves.new('p','CURVE');cu.dimensions='3D' if tube else '2D'
    if tube:cu.bevel_depth=tube;cu.bevel_resolution=6
    else:cu.fill_mode='BOTH';cu.extrude=ext;cu.bevel_depth=bev;cu.bevel_resolution=5
    s=cu.splines.new('POLY');s.points.add(len(pts)-1);s.use_cyclic_u=cyc;s.use_smooth=True
    for p,q in zip(s.points,pts):p.co=(*q,1)
    o=link(D.objects.new('poly',cu))
    if mt:cu.materials.append(mt)
    return o
def area(loc,tgt,sx,sy,e,col=(1,1,1),spread=pi):
    l=D.lights.new('a','AREA');l.shape='RECTANGLE';l.size=sx;l.size_y=sy;l.energy=e;l.color=col;l.spread=spread;o=link(D.objects.new('a',l));o.visible_camera=False;o.location=loc;o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return o
def tubelight(a,b,r,col,s):
    m=emis('tube',col,s);v=Vector(b)-Vector(a);o=mesh('cylinder',m,radius=r,depth=v.length,location=(Vector(a)+Vector(b))/2,vertices=20);o.rotation_euler=v.to_track_quat('Z','Y').to_euler();o['m']=m.name;return o,m
def cam(lens=50,fstop=2.8):
    c=D.cameras.new('c');c.lens=lens;c.sensor_fit='VERTICAL';c.sensor_height=36;c.dof.use_dof=True;c.dof.aperture_fstop=fstop;o=link(D.objects.new('c',c));C.scene.camera=o;return o
def key(sock_or_obj,path,fn,F,idx=-1):
    for f in range(-1,F+2):
        setattr(sock_or_obj,path,fn(f/FPS));sock_or_obj.keyframe_insert(path,frame=f)
def linear():
    for a in D.actions:
        for fc in a.fcurves:
            for k in fc.keyframe_points:k.interpolation='LINEAR'
def shoot(c,pos,look,focus,F,roll=lambda t:0,shake=.0):
    c.rotation_mode='QUATERNION'
    for f in range(-1,F+2):
        t=f/FPS;p=Vector(pos(t));l=Vector(look(t));
        h=Vector((math.sin(t*5.1)+math.sin(t*8.3+1),math.sin(t*4.3+2),math.sin(t*6.1+4)+math.sin(t*9.7)))*shake
        c.location=p+h;q=(l+h*.5-p).to_track_quat('-Z','Y');q=q@Euler((0,0,roll(t))).to_quaternion();c.rotation_quaternion=q
        c.keyframe_insert('location',frame=f);c.keyframe_insert('rotation_quaternion',frame=f);c.data.dof.focus_distance=max(.05,(Vector(focus(t))-p).length);c.data.dof.keyframe_insert('focus_distance',frame=f)
def flick(t,t0,seq=(1,0,.6,0,0,1,.3,1),dt=.05):
    if t<t0:return 0
    i=int((t-t0)/dt);return seq[i] if i<len(seq) else 1
RED=(1,.012,.018);WARM=(1,.86,.76)
exec(open('shots.py').read())
def setup(res,spp):
    s=C.scene;r=s.render;r.engine='CYCLES';r.resolution_x=int(1080*res);r.resolution_y=int(1920*res);r.fps=FPS;c=s.cycles;c.device='CPU';c.samples=spp;c.use_adaptive_sampling=True;c.adaptive_threshold=.03;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_prefilter='FAST'
    c.max_bounces=6;c.diffuse_bounces=2;c.glossy_bounces=4;c.transmission_bounces=6;c.transparent_max_bounces=6;c.sample_clamp_indirect=4;c.caustics_reflective=False;c.caustics_refractive=False;c.blur_glossy=.6
    r.use_motion_blur=True;r.motion_blur_shutter=.5;r.use_persistent_data=True;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - High Contrast';s.view_settings.exposure=.35
    r.image_settings.file_format='PNG';r.image_settings.color_depth='16';r.image_settings.compression=15
    s.use_nodes=True;n=s.node_tree;n.nodes.clear();a=n.nodes.new('CompositorNodeRLayers');g=n.nodes.new('CompositorNodeGlare');o=n.nodes.new('CompositorNodeComposite');g.glare_type='BLOOM';g.quality='HIGH'
    for k,v in dict(Threshold=1.0,Strength=.35,Size=.65).items():
        if k in g.inputs:g.inputs[k].default_value=v
    n.links.new(a.outputs[0],g.inputs[0]);n.links.new(g.outputs[0],o.inputs[0])
if __name__=='__main__':
    import time
    a=sys.argv[1:];name=a[0];res=float(a[1]);spp=int(a[2]);out=a[3];fr=a[4:]
    F=LEN[name];s=reset();globals()['shot_'+name](F);linear();setup(res,spp);os.makedirs(out,exist_ok=True)
    L=range(F) if fr==['all'] else map(int,fr)
    for f in L:
        fn=f'{out}/{name}_{f:03d}.png'
        if fr==['all'] and os.path.exists(fn):continue
        t=time.time();s.frame_set(f);s.render.filepath=os.path.abspath(fn);bpy.ops.render.render(write_still=True);print('T',name,f,round(time.time()-t,1),flush=True)
