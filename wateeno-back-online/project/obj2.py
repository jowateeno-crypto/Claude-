# celebration hint-objects (RGBA, real motion blur): tg toggle, bx surprise box, st star, pl plus, gp gamepad
import bpy,sys,math,os,time
from mathutils import Vector
WHAT=sys.argv[1];OUT=sys.argv[2];RES=int(sys.argv[3]);SPP=int(sys.argv[4]);F0,F1,ST=map(int,sys.argv[5:8])
if WHAT!='tg': RES=min(RES,1200);SPP=min(SPP,8)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;D=bpy.data;rad=math.radians
cl=lambda x:min(max(x,0),1);e=lambda t:(lambda u:u*u*u*(u*(6*u-15)+10))(cl(t));lerp=lambda a,b,t:a+(b-a)*t
spring=lambda t,f=2.,d=6.:1-math.exp(-d*t)*math.cos(2*math.pi*f*t) if t>0 else 0
def mat(n,c,m=0,r=.3,coat=0,es=0):
    M=D.materials.new(n);M.use_nodes=True;b=next(x for x in M.node_tree.nodes if x.type=='BSDF_PRINCIPLED');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Metallic'].default_value=m;b.inputs['Roughness'].default_value=r;b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.05
    if es:b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=es
    M['b']=b.name;return M
RED=mat('r',(.74,.006,.014),0,.28,1.);WHT=mat('w',(.86,.85,.83),0,.32,.6);BLK=mat('k',(.014,.014,.017),.1,.28,.8);GLD=mat('g',(1.,.46,.02),0,.26,1.);TRK=mat('t',(.09,.09,.10),0,.35,.6)
def area(l,sx,sy,p,c=(1,1,1)):
    L=D.lights.new('a','AREA');L.shape='RECTANGLE';L.size=sx;L.size_y=sy;L.energy=p;L.color=c;o=D.objects.new('a',L);o.location=l;o.rotation_euler=(-Vector(l)).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(o)
area((-4,-5,4),2.2,5,650);area((4.5,-4,1),1,5,380);area((0,-2,6),5,2,420);area((0,4,3),5,2,450,(1,.6,.5))
w=D.worlds.new('w');sc.world=w;w.use_nodes=True;next(x for x in w.node_tree.nodes if x.type=='BACKGROUND').inputs[0].default_value=(.16,.16,.17,1)
def emp(p=None): o=D.objects.new('e',None);sc.collection.objects.link(o);o.parent=p;return o
root=emp()
def shape(P,d,m,bev=.08,par=None,smooth=False,y=0):    # outline (x,z) → rounded solid, facing -Y
    c=D.curves.new('c','CURVE');c.dimensions='2D';c.fill_mode='BOTH';c.extrude=max(d/2-bev,.001);c.bevel_depth=bev;c.bevel_resolution=6;c.resolution_u=14
    if smooth:
        s=c.splines.new('BEZIER');s.bezier_points.add(len(P)-1)
        for b,(x,z) in zip(s.bezier_points,P): b.co=(x,z,0);b.handle_left_type=b.handle_right_type='AUTO'
    else:
        s=c.splines.new('POLY');s.points.add(len(P)-1)
        for b,(x,z) in zip(s.points,P): b.co=(x,z,0,1)
    s.use_cyclic_u=True;c.offset=-bev;c.materials.append(m);o=D.objects.new('s',c);sc.collection.objects.link(o);h=emp(par or root);o.parent=h;o.rotation_euler=(rad(90),0,0);h.location=(0,y,0);return h
def rnd(P,r,n=8):  # round polygon corners
    O=[];N=len(P)
    for i in range(N):
        a,b,c=Vector(P[i-1]),Vector(P[i]),Vector(P[(i+1)%N]);u=(a-b).normalized();v=(c-b).normalized();k=min(r,(a-b).length/2.01,(c-b).length/2.01);p,q=b+u*k,b+v*k
        for j in range(n+1): t=j/n;O.append(tuple((1-t)**2*p+2*t*(1-t)*b+t*t*q))
    return O
def cap(w,h,n=24): r=h/2;return [((w/2-r)+r*math.cos(a),r*math.sin(a)) for a in [math.pi*(j/n-.5) for j in range(n+1)]]+[(-(w/2-r)+r*math.cos(a),r*math.sin(a)) for a in [math.pi*(j/n+.5) for j in range(n+1)]]
circ=lambda r,n=48:[(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n)) for i in range(n)]
plus=lambda a,b:[(x+.013*y,y-.013*x+.007*x*x) for x,y in [(b,b),(b,a),(-b,a),(-b,b),(-a,b),(-a,-b),(-b,-b),(-b,-a),(b,-a),(b,-b),(a,-b),(a,b)]]
cam=D.cameras.new('c');co=D.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co;cam.lens=60 if WHAT=='bx' else 74;co.location=(0,-10,0);co.rotation_euler=(rad(90),0,0)
hold=lambda t:(rad(6*math.sin(t*2.2)),rad(9*math.sin(t*1.7+.6)))
if WHAT=='tg':
    N=115;shape(cap(3.5,1.7),.62,TRK,.16);on=shape(cap(3.5,1.7),.60,RED,.16);on.location.y=.03
    kn=emp(root);shape(circ(.70),.42,WHT,.12,kn);pa=emp(kn);pl=emp(kn)
    for x in(-.17,.17): h=shape(rnd([(x-.085,-.26),(x+.085,-.26),(x+.085,.26),(x-.085,.26)],.03),.06,BLK,.015,pa,y=-.215)
    shape(rnd([(-.20,-.31),(.34,0),(-.20,.31)],.06),.06,RED,.015,pl,y=-.215)
    def upd(f):
        t=f/60;s=spring(t,1.6,5.5);root.scale=[max(.001,s)]*3;k=spring(t-1.25,2.1,8.5) if t>1.25 else -.07*e((t-1.0)/.2);kn.location=(lerp(-.9,.9,k),-.30-.0*k,0)
        jig=math.exp(-7*max(t-1.27,0))*(t>1.27);root.rotation_euler=(rad(-14+jig*10*math.sin(t*34)),0,rad(lerp(26,-10,e(t/1.3))+jig*7*math.sin(t*28)));root.location=(0,0,.05*math.sin(t*3))
        o=t>1.31;on.location.y=-.035 if o else .3;on.scale=(1,1,1) if o else (.9,1,.9);pa.scale=[.001 if t>1.33 else 1]*3;pl.scale=[max(.001,spring(t-1.33,2.2,8))]*3
elif WHAT=='bx':
    N=125;R=lambda w,h:rnd([(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)],.07);b=emp(root);shape(R(2.2,1.7),2.2,RED,.05,b)
    shape(R(.36,1.72),2.24,WHT,.02,b);s=shape(R(.36,1.72),2.24,WHT,.02,b);s.rotation_euler=(0,0,rad(90))
    ld=emp(root);l=emp(ld);l.location=(0,0,.22);shape(R(2.42,.44),2.42,RED,.05,l);shape(R(.36,.46),2.46,WHT,.02,l);s=shape(R(.36,.46),2.46,WHT,.02,l);s.rotation_euler=(0,0,rad(90))
    bow=emp(l);bow.location=(0,0,.26)
    for q in(-1,1): h=shape([(0,0),(q*.42,.50),(q*.86,.44),(q*.80,.06)][::q],.30,WHT,.06,bow,True)
    shape(circ(.16),.36,WHT,.06,bow).location=(0,-.03,.1)
    def upd(f):
        t=f/60;d=t-.22;y=lerp(5.5,0,cl(t/.22)**2);sq=math.exp(-7*d)*math.cos(d*26) if d>0 else 0;root.location=(0,0,-.35+y-sq*.12);root.scale=(1+sq*.10,1+sq*.10,1-sq*.17)
        r=cl((t-.75)/.75)*(t<1.55);root.rotation_euler=(rad(16),0,rad(-32+8*math.sin(t*1.5)));b.rotation_euler=(0,rad(r*5.5*math.sin(t*47)),0)
        j=r*.10*abs(math.sin(t*31));u=max(t-1.55,0);ld.location=(u*2.0,0,.86+j+11*u-6*u*u);ld.rotation_euler=(0,rad(r*7*math.sin(t*47+.7)+u*190),rad(u*120))
else:
    N=100 if WHAT=='gp' else 78
    if WHAT=='st': shape(rnd([((1.45 if i%2==0 else .72)*math.sin(math.pi*i/5),(1.45 if i%2==0 else .72)*math.cos(math.pi*i/5)) for i in range(10)],.20),.72,GLD,.16)
    if WHAT=='pl': shape(rnd(plus(1.3,.44),.14),.80,RED,.15)
    if WHAT=='gp':
        H=[(.62,.60),(1.12,.64),(1.52,.34),(1.78,-.40),(1.70,-.92),(1.30,-1.0),(.86,-.46),(.42,-.34)];shape([(0,.55)]+H+[(0,-.34)]+[(-x,z) for x,z in H[::-1]],.72,WHT,.22,None,True)
        for w_,h_,y_ in((.33,.115,-.40),(.115,.33,-.402)): shape(rnd([(-w_,-h_),(w_,-h_),(w_,h_),(-w_,h_)],.03),.16,BLK,.03).location=(-.92,y_,.12)
        for i,(x,z,m) in enumerate([(0,.25,RED),(.25,0,GLD),(0,-.25,BLK),(-.25,0,RED)]): shape(circ(.125),.16,m,.04).location=(.92+x,-.41,.12+z)
        for x in(-.40,.40): shape(circ(.24),.2,BLK,.05).location=(x,-.42,-.10);shape(circ(.17),.1,TRK,.04).location=(x,-.52,-.10)
        shape(rnd([(-.09,-.11),(.13,0),(-.09,.11)],.03),.06,RED,.015).location=(0,-.37,.30)
        for x in(-1.05,1.05): shape(cap(.72,.24),.34,RED,.07).location=(x,.05,.62)
    def upd(f):
        t=f/60;s=spring(t,1.9,6.5);a,b=hold(t);root.scale=[max(.001,s)]*3;root.rotation_euler=(rad(-8)+a+rad(22 if WHAT=='gp' else 0),rad(lerp(-60,-8,s))*(.4 if WHAT=='gp' else 1),lerp(rad(-250),rad(-20),1-(1-cl(t/.8))**3)+b)
r=sc.render;r.engine='CYCLES';c=sc.cycles;c.samples=SPP;c.use_adaptive_sampling=False;c.use_denoising=True;c.max_bounces=4;c.device='CPU'
r.film_transparent=True;r.resolution_x=RES;r.resolution_y=RES;r.use_persistent_data=True;r.image_settings.file_format='PNG';r.image_settings.color_mode='RGBA';sc.view_settings.view_transform='Standard';sc.view_settings.exposure=-.6;r.use_motion_blur=True;r.motion_blur_shutter=.5
BB=dict(tg=(.02,.98,.2,.8),gp=(.04,.96,.16,.84),st=(.1,.9,.1,.9),pl=(.1,.9,.1,.9)).get(WHAT)
if BB: r.use_border=True;r.use_crop_to_border=False;r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=BB
AN=[o for o in D.objects if o.type=='EMPTY']
for f in range(-1,N+1):
    upd(max(f,0))
    for o in AN:
        for p in('location','rotation_euler','scale'):o.keyframe_insert(p,frame=f)
os.makedirs(OUT,exist_ok=True)
for f in range(F0,min(F1,N),ST):
    p=f'{OUT}/{WHAT}_{f:03d}.png'
    if os.path.exists(p):continue
    T=time.time();sc.frame_set(f);r.filepath=p;bpy.ops.render.render(write_still=True);print('FRAME',f,round(time.time()-T,1),flush=True)
