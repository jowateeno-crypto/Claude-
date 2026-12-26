# simple glossy hint-objects with alpha: pause bars -> play triangle, server slabs
import bpy,sys,math,os,time
from mathutils import Vector
WHAT=sys.argv[1];OUT=sys.argv[2];RES=int(sys.argv[3]);SPP=int(sys.argv[4]);F0,F1,ST=map(int,sys.argv[5:8])
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;D=bpy.data;rad=math.radians
e=lambda t:(lambda u:u*u*u*(u*(6*u-15)+10))(min(max(t,0),1)); lerp=lambda a,b,t:a+(b-a)*t
def spring(t,f=2.3,d=5.2): return 1-math.exp(-d*t)*math.cos(2*math.pi*f*t) if t>0 else 0
def mat(n,c,m=0,r=.3,coat=0,em=None,es=0):
    M=D.materials.new(n);M.use_nodes=True;b=next(x for x in M.node_tree.nodes if x.type=='BSDF_PRINCIPLED');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Metallic'].default_value=m;b.inputs['Roughness'].default_value=r;b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.04
    if em:b.inputs['Emission Color'].default_value=(*em,1);b.inputs['Emission Strength'].default_value=es
    return M
RED=mat('r',(.72,.006,.012),0,.28,1.); BLK=mat('k',(.012,.012,.014),.2,.24,.8); LED=mat('l',(.2,0,0),0,.3,0,(1,.015,.02),1.6); SLV=mat('s',(.75,.75,.77),1,.22)
def area(l,t,sx,sy,p,c=(1,1,1)):
    L=D.lights.new('a','AREA');L.shape='RECTANGLE';L.size=sx;L.size_y=sy;L.energy=p;L.color=c;o=D.objects.new('a',L);o.location=l;o.rotation_euler=(Vector(t)-Vector(l)).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(o)
area((-4,-4,4),(0,0,0),1.2,5,700);area((4,-3,1.5),(0,0,0),.8,5,420);area((0,-2,5.5),(0,0,0),5,1.4,420);area((0,4,3),(0,0,0),5,2,500,(1,.5,.5))
w=D.worlds.new('w');sc.world=w;w.use_nodes=True;next(x for x in w.node_tree.nodes if x.type=='BACKGROUND').inputs[0].default_value=(.05,.05,.055,1)
root=D.objects.new('root',None);sc.collection.objects.link(root)
def prism(q,d,m,bev=.09):      # quad (x,z)*4 extruded in y
    me=D.meshes.new('p');me.from_pydata([(x,-d/2,z) for x,z in q]+[(x,d/2,z) for x,z in q],[],[(0,1,2,3),(7,6,5,4),(1,0,4,5),(2,1,5,6),(3,2,6,7),(0,3,7,4)]);me.materials.append(m)
    o=D.objects.new('p',me);sc.collection.objects.link(o);o.parent=root;b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=8;b.limit_method='NONE';me.polygons.foreach_set('use_smooth',[True]*6);o.modifiers.new('n','WEIGHTED_NORMAL');return o
cam=D.cameras.new('c');co=D.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co;cam.lens=35;co.location=(0,-9,0);co.rotation_euler=(rad(90),0,0)
if WHAT=='pp':
    # vertex order: BL,BR,TR,TL (front)
    A0=[(-.95,-1.25),(-.27,-1.25),(-.27,1.25),(-.95,1.25)];B0=[(.27,-1.25),(.95,-1.25),(.95,1.25),(.27,1.25)]
    A1=[(-.90,-1.30),(.30,-.592),(.30,.592),(-.90,1.30)];B1=[(-.30,-.946),(1.22,-.05),(1.22,.05),(-.30,.946)]
    a=prism(A0,.62,RED,.10);b=prism(B0,.622,RED,.10);N=150
    def upd(f):
        t=f/60
        if f<60:   # entrance: bars slam in with rotation, then settle
            s1=spring(t-.0);s2=spring(t-.09);root.rotation_euler=(rad(lerp(-20,-7,s1)),0,rad(lerp(75,-24,s1)));k=0;a.location=(0,0,lerp(4.2,0,min(1.2,s1)));b.location=(0,0,lerp(-4.2,0,min(1.2,s2)))
        else:      # morph: anticipation, full turn, snap to play
            u=(f-60)/60;k=e((u-.30)/.42);an=e(u/.28)*(1-e((u-.28)/.2));root.rotation_euler=(rad(lerp(-7,-5,k)),0,rad(lerp(-24,342,e((u-.12)/.72))+0));g=an*.16;a.location=(-g,0,0);b.location=(g,0,0)
            if u>1: root.rotation_euler=(rad(-5),0,rad(-18+18*e((u-1)/.5)))
        for o,P,Q in((a,A0,A1),(b,B0,B1)):
            for i in range(4):
                x=lerp(P[i][0],Q[i][0],k);z=lerp(P[i][1],Q[i][1],k)
                for j in(0,4): o.data.vertices[i+j].co.x=x;o.data.vertices[i+j].co.z=z
            o.data.update();o.modifiers['b'].width=lerp(.10,.045,k)
else:
    U=[];N=130
    for i in range(3):
        o=prism([(-1.25,-.27),(1.25,-.27),(1.25,.27),(-1.25,.27)],1.7,BLK,.10);U.append(o)
        l=prism([(-1.05,-.035),(.35,-.035),(.35,.035),(-1.05,.035)],.03,LED,.012);l.parent=o;l.location=(0,-.855,0)
        for k in range(4): d=prism([(.62+k*.13,-.045),(.70+k*.13,-.045),(.70+k*.13,.045),(.62+k*.13,.045)],.03,SLV if k<3 else LED,.018);d.parent=o;d.location=(0,-.855,0)
    def upd(f):
        t=f/60;s=spring(t,1.7,4.2);ex=e((f-62)/22)*(1-e((f-96)/22))
        root.rotation_euler=(rad(lerp(60,20,s)),0,rad(lerp(-150,-34,s)+t*16))
        for i,o in enumerate(U):
            si=spring(t-.06*i,2,5);o.location=(0,0,(i-1)*(.66+.42*ex)+lerp((i-1)*3.2,0,min(si,1.15)));o.rotation_euler=(0,0,rad((i-1)*16*ex))
r=sc.render;r.engine='CYCLES';c=sc.cycles;c.samples=SPP;c.use_adaptive_sampling=False;c.use_denoising=True;c.max_bounces=4;c.device='CPU'
r.film_transparent=True;r.resolution_x=RES;r.resolution_y=RES;r.use_persistent_data=True;r.image_settings.file_format='PNG';r.image_settings.color_mode='RGBA';sc.view_settings.view_transform='Standard';sc.view_settings.exposure=-.55
os.makedirs(OUT,exist_ok=True)
for f in range(F0,min(F1,N),ST):
    p=f'{OUT}/{WHAT}_{f:03d}.png'
    if os.path.exists(p):continue
    T=time.time();upd(f);bpy.context.view_layer.update();r.filepath=p;bpy.ops.render.render(write_still=True);print('FRAME',f,round(time.time()-T,1),flush=True)
