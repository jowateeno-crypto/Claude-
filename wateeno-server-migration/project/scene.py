# Wateeno announcement – 3D shots (Blender/Cycles via bpy)
# usage: python scene.py SHOT OUTDIR SCALE SPP f0 f1 step
import bpy, sys, math, random, os
from mathutils import Vector
SHOT=sys.argv[1]; OUT=sys.argv[2]; SCALE=int(sys.argv[3]); SPP=int(sys.argv[4])
F0,F1,STEP=map(int,sys.argv[5:8])
FPS=24
LEN={'s1':84,'s2':92,'s3a':48,'s3b':94,'s4':42,'s5':168}[SHOT]
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; D=bpy.data
RED=(1,.012,.02); BLUE=(.03,.16,1); WHITE=(.75,.85,1); GREEN=(.08,1,.25); AMB=(1,.35,.05)

# ---------- materials
def mat(name,base=(.02,.02,.022),metal=0.,rough=.4,emit=None,es=0,bump=None):
    m=D.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links
    b=next(x for x in n if x.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=(*base,1); b.inputs['Metallic'].default_value=metal; b.inputs['Roughness'].default_value=rough
    if emit: b.inputs['Emission Color'].default_value=(*emit,1); b.inputs['Emission Strength'].default_value=es
    if bump:   # fine smudge / brushed roughness variation
        t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=bump
        c=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,.08)
        l.new(c.outputs['Object'],mp.inputs[0]); l.new(mp.outputs[0],t.inputs['Vector'])
        r=n.new('ShaderNodeMapRange'); r.inputs[3].default_value=max(.05,rough-.13); r.inputs[4].default_value=rough+.18
        l.new(t.outputs[0],r.inputs[0]); l.new(r.outputs[0],b.inputs['Roughness'])
    return m
GLOBALS={}
def gval(tree,key):
    v=tree.nodes.new('ShaderNodeValue'); GLOBALS.setdefault(key,[]).append(v); return v.outputs[0]
def M(tree,op,a,b=None,c=None):
    n=tree.nodes.new('ShaderNodeMath'); n.operation=op
    for i,x in enumerate((a,b,c)):
        if x is None: continue
        if isinstance(x,(int,float)): n.inputs[i].default_value=x
        else: tree.links.new(x,n.inputs[i])
    return n.outputs[0]
def emis(name,color,strength,kind='steady',alpha=False):
    """emitter gated by a power front along world Y. kinds: steady, led (random blink), flow (moving pulses)"""
    m=D.materials.new(name); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); L=t.links
    o=t.nodes.new('ShaderNodeOutputMaterial'); e=t.nodes.new('ShaderNodeEmission'); L.new(e.outputs[0],o.inputs[0])
    e.inputs[0].default_value=(*color,1)
    g=t.nodes.new('ShaderNodeNewGeometry'); s=t.nodes.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'],s.inputs[0])
    oi=t.nodes.new('ShaderNodeObjectInfo')
    # gate: 1 where y < front ; soft edge + per-object jitter
    fr=gval(t,'front'); jit=M(t,'MULTIPLY',oi.outputs['Random'],1.2)
    d=M(t,'SUBTRACT',fr,M(t,'ADD',s.outputs[1],jit)); gate=M(t,'MINIMUM',M(t,'MAXIMUM',M(t,'MULTIPLY',d,3.),0),1)
    if kind=='led':
        a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='rnd'
        r=M(t,'FRACT',M(t,'ADD',a.outputs['Fac'],M(t,'MULTIPLY',oi.outputs['Random'],7.31)))
        ph=M(t,'ADD',M(t,'MULTIPLY',gval(t,'time'),M(t,'ADD',M(t,'MULTIPLY',r,5.),1.)),M(t,'MULTIPLY',r,91.))
        blink=M(t,'GREATER_THAN',M(t,'FRACT',ph),.32)
        on=M(t,'GREATER_THAN',M(t,'FRACT',M(t,'MULTIPLY',r,13.7)),.18)
        k=M(t,'MULTIPLY',M(t,'ADD',M(t,'MULTIPLY',blink,.9),.1),on)
        gate=M(t,'MULTIPLY',gate,k)
    if kind=='flow':
        uv=t.nodes.new('ShaderNodeUVMap'); su=t.nodes.new('ShaderNodeSeparateXYZ'); L.new(uv.outputs[0],su.inputs[0])
        x=M(t,'FRACT',M(t,'ADD',M(t,'SUBTRACT',su.outputs[0],gval(t,'flow')),M(t,'MULTIPLY',oi.outputs['Random'],1.)))
        p=M(t,'POWER',x,7.)
        gate=M(t,'MULTIPLY',M(t,'ADD',M(t,'MULTIPLY',p,1.),.035),gval(t,'flowpow'))
    if kind!='steady': m.cycles.emission_sampling='NONE'
    if kind=='led': strength*=.2
    if kind=='flow': strength*=.3
    if kind=='steady': strength*=.4
    L.new(M(t,'MULTIPLY',M(t,'MULTIPLY',gate,strength),gval(t,'gain')),e.inputs[1])
    return m

BLACK=mat('black',(.018,.018,.02),.6,.42,bump=60)
RAIL=mat('rail',(.05,.05,.055),.9,.3,bump=90)
SILV=mat('silver',(.55,.56,.58),1,.27,bump=120)
DARK=mat('dark',(.004,.004,.005),0,.7)
FACE=mat('face',(.03,.031,.034),.7,.36,bump=140)
CAD=mat('caddy',(.10,.10,.108),.95,.3,bump=200)
PORT=mat('port',(.35,.33,.28),1,.35)
CAB=mat('cable',(.012,.012,.014),0,.45)
CABR=mat('cableR',(.35,.006,.01),0,.4)
CABB=mat('cableS',(.28,.29,.31),0,.4)

# ---------- mesh builder with many boxes in a single mesh
class MB:
    def __init__(s): s.v=[];s.f=[];s.m=[];s.r=[];s.mats=[]
    def mi(s,m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def box(s,x0,x1,y0,y1,z0,z1,m,bev=0,r=0):
        i=len(s.v); k=s.mi(m)
        if bev:   # front (y0) face chamfer
            b=bev
            s.v+=[(x0,y1,z0),(x1,y1,z0),(x1,y1,z1),(x0,y1,z1),(x0,y0+b,z0),(x1,y0+b,z0),(x1,y0+b,z1),(x0,y0+b,z1),
                  (x0+b,y0,z0+b),(x1-b,y0,z0+b),(x1-b,y0,z1-b),(x0+b,y0,z1-b)]
            q=[(8,9,10,11),(4,5,9,8),(5,6,10,9),(6,7,11,10),(7,4,8,11),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
        else:
            s.v+=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
            q=[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7),(3,2,1,0)]
        for a in q: s.f.append(tuple(i+j for j in a)); s.m.append(k); s.r.append(r)
    def mesh(s,name):
        me=D.meshes.new(name); me.from_pydata(s.v,[],s.f)
        for m in s.mats: me.materials.append(m)
        me.polygons.foreach_set('material_index',s.m)
        a=me.attributes.new('rnd','FLOAT','FACE'); a.data.foreach_set('value',s.r); me.update(); return me
def add(me,loc=(0,0,0),rot=(0,0,0),scale=(1,1,1),name='o'):
    o=D.objects.new(name,me); o.location=loc; o.rotation_euler=rot; o.scale=scale; sc.collection.objects.link(o); return o

U=.0445; W=.225   # half width of server face
def led(b,x,y,z,m,s=.0022): b.box(x-s,x+s,y-.0012,y+.001,z-s,z+s,m,r=random.random())
def storage(b,z,L):            # 2U, 24 vertical drive caddies
    h=2*U; b.box(-W,W,0,.7,z+.001,z+h-.001,FACE)
    b.box(-W,-W+.017,-.012,.0,z+.002,z+h-.002,SILV,.002); b.box(W-.017,W,-.012,0,z+.002,z+h-.002,SILV,.002)
    led(b,-W+.0085,-.0125,z+h*.72,L[0],.003); led(b,-W+.0085,-.0125,z+h*.55,L[1])
    n=24; w=(2*W-.038)/n
    for i in range(n):
        x=-W+.019+i*w
        b.box(x+.0008,x+w-.0008,-.009,0,z+.004,z+h-.004,CAD,.0014)
        b.box(x+.004,x+w-.004,-.0095,-.008,z+.016,z+h-.034,DARK)
        for j in range(5):
            zz=z+.02+j*.0068; b.box(x+.0036,x+w-.0036,-.0112,-.009,zz,zz+.0026,CAD)
        b.box(x+.0035,x+w-.0035,-.0135,-.009,z+h-.03,z+h-.024,SILV,.0012)
        led(b,x+w*.33,-.0095,z+h-.012,L[2],.0017); led(b,x+w*.67,-.0095,z+h-.012,L[i%3],.0017)
def compute(b,z,L,h=U):        # 1U, vent slots + handles
    b.box(-W,W,0,.7,z+.001,z+h-.001,FACE); b.box(-W,W,-.006,0,z+.002,z+h-.002,BLACK,.0015)
    b.box(-W,-W+.02,-.014,0,z+.003,z+h-.003,SILV,.002); b.box(W-.02,W,-.014,0,z+.003,z+h-.003,SILV,.002)
    for r in range(4):
        for i in range(22):
            x=-.13+i*.0075+(.00375 if r%2 else 0); zz=z+.008+r*.0076; b.box(x,x+.0052,-.0066,-.004,zz,zz+.0046,DARK)
    for i in range(6): led(b,-.195+i*.009,-.0065,z+h*.66,L[i%3])
    b.box(-.196,-.15,-.0068,-.005,z+h*.26,z+h*.42,PORT); b.box(-.194,-.152,-.0072,-.005,z+h*.29,z+h*.39,DARK)
    b.box(.145,.195,-.0075,-.005,z+h*.3,z+h*.7,DARK); led(b,.152,-.0078,z+h*.5,L[0],.0028)
def switch(b,z,L):             # 1U, 48 ports, link LEDs
    b.box(-W,W,0,.5,z+.001,z+U-.001,FACE); b.box(-W,W,-.004,0,z+.002,z+U-.002,BLACK,.001)
    for r in range(2):
        for i in range(24):
            x=-.205+i*.0165+(i//6)*.004; zz=z+.007+r*.0165
            b.box(x,x+.0135,-.0062,-.003,zz,zz+.0125,PORT); b.box(x+.0015,x+.012,-.0068,-.003,zz+.0015,zz+.0105,DARK)
            led(b,x+.003,-.0072,zz+.0138,L[i%3],.0013); led(b,x+.0105,-.0072,zz+.0138,L[2],.0013)
def blank(b,z,L):
    b.box(-W,W,0,.02,z+.001,z+U-.001,BLACK,.001)
    for i in range(20): x=-.19+i*.0195; b.box(x,x+.013,-.0008,.01,z+.013,z+.031,DARK)

def cable(pts,r,m,res=6):
    c=D.curves.new('c','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=2; c.resolution_u=res
    s=c.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1)
    for p,q in zip(s.bezier_points,pts): p.co=q; p.handle_left_type=p.handle_right_type='AUTO'
    c.materials.append(m); o=D.objects.new('cab',c); sc.collection.objects.link(o); return o

def rack_mesh(seed,L,strip,H=42,both=False):
    random.seed(seed); b=MB(); T=.12+H*U
    # frame
    for sx in (-1,1):
        x0,x1=sorted((sx*.235,sx*.30)); b.box(x0,x1,-.03,.0,0,T+.09,BLACK,.004); b.box(*sorted((sx*.285,sx*.30)),0,1.,0,T+.09,BLACK)
        b.box(*sorted((sx*.226,sx*.236)),-.004,.03,.1,T,RAIL)
        for i in range(H*3//2): z=.12+i*U*2/3; b.box(*sorted((sx*.2285,sx*.2335)),-.0052,-.003,z+.008,z+.014,DARK)
        if strip and (sx>0 or both): b.box(*sorted((sx*.262,sx*.270)),-.0325,-.029,.06,T+.04,strip)
    b.box(-.30,.30,-.03,1.,T,T+.09,BLACK); b.box(-.235,.235,-.03,1.,0,.115,BLACK); b.box(-.3,.3,.75,1.,0,T,DARK)
    b.box(-.06,.06,-.032,-.03,T+.035,T+.055,SILV)
    u=0
    while u<H:
        k=random.random(); z=.12+u*U
        if k<.42 and u<H-1: storage(b,z,L); u+=2
        elif k<.68: compute(b,z,L); u+=1
        elif k<.8 and u<H-1: compute(b,z,L,2*U); u+=2
        elif k<.93: switch(b,z,L); u+=1
        else: blank(b,z,L); u+=1
    return b.mesh('rack%d'%seed)
def rack_cables(M4,seed,mats,n=16):
    random.seed(seed)
    for i in range(n):
        z=random.uniform(.5,2.); x=random.uniform(-.2,.2); s=random.choice((-1,1)); d=random.uniform(.02,.055)
        pts=[(x,-.004,z),(x+s*.02,-d,z-.03),(s*.225,-d-.012,z-random.uniform(.04,.12)),(s*.24,-.045,z-.45),(s*.245,-.04,.1)]
        cable([M4@Vector(p) for p in pts],.0028,random.choice(mats))

def plane(x0,x1,y0,y1,z,m,flip=False):
    me=D.meshes.new('p'); v=[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)]
    me.from_pydata(v,[],[(3,2,1,0) if flip else (0,1,2,3)]); me.materials.append(m); return add(me)
def floor_mat():
    m=mat('floor',(.012,.012,.014),0,.12); t=m.node_tree; n=t.nodes; b=next(x for x in n if x.type=='BSDF_PRINCIPLED')
    g=n.new('ShaderNodeNewGeometry'); s=n.new('ShaderNodeSeparateXYZ'); t.links.new(g.outputs['Position'],s.inputs[0])
    def grid(o): return M(t,'LESS_THAN',M(t,'ABSOLUTE',M(t,'SUBTRACT',M(t,'FRACT',M(t,'DIVIDE',M(t,'ADD',o,30.),.6)),.5)),.4955)
    k=M(t,'MULTIPLY',grid(s.outputs[0]),grid(s.outputs[1]))
    nz=n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=3.; nz.inputs['Detail'].default_value=8; t.links.new(g.outputs['Position'],nz.inputs['Vector'])
    t.links.new(M(t,'ADD',M(t,'MULTIPLY',nz.outputs[0],.22),M(t,'SUBTRACT',.52,M(t,'MULTIPLY',k,.5))),b.inputs['Roughness'])
    bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.35; bp.inputs['Distance'].default_value=.004; t.links.new(k,bp.inputs['Height']); t.links.new(bp.outputs[0],b.inputs['Normal'])
    return m
def path_uv(pts,r,m,tile=.5,flat=False):
    """light path: thin tube with UV.x = arclength*tile"""
    P=[Vector(p) for p in pts]; v=[];f=[];uv=[];L=0;n=6; lens=[0]
    for a,b in zip(P,P[1:]): L+=(b-a).length; lens.append(L)
    for i,p in enumerate(P):
        d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); up=Vector((0,0,1)) if abs(d.z)<.95 else Vector((1,0,0))
        s=d.cross(up).normalized(); w=s.cross(d)
        for j in range(n): a=2*math.pi*j/n; v.append(p+s*math.cos(a)*r+w*math.sin(a)*r)
    for i in range(len(P)-1):
        for j in range(n): f.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j)); uv+=[lens[i],lens[i],lens[i+1],lens[i+1]]
    me=D.meshes.new('path'); me.from_pydata(v,[],f); u=me.uv_layers.new(name='UVMap')
    for k,x in enumerate(uv): u.data[k].uv=(x*tile,0)
    me.materials.append(m); return add(me)
def area(loc,rot,sx,sy,col,e):
    l=D.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.color=col; l.energy=e
    o=D.objects.new('a',l); o.location=loc; o.rotation_euler=rot; o.visible_camera=False; sc.collection.objects.link(o); return l
def corridor(n,Lm,stripL,stripR,cabs,gap=.62,ceil=2.75,cabn=6):
    ML=[rack_mesh(i,Lm,stripL) for i in (1,2,3)]; MR=[rack_mesh(i,Lm,stripR) for i in (4,5,6)]
    for i in range(n):
        y=i*.61
        for side,ms in ((-1,ML),(1,MR)):
            o=add(ms[(i*2+(side>0))%3],(side*(gap+.03),y,0),(0,0,math.radians(90 if side<0 else -90)))
            if i<cabn: bpy.context.view_layer.update(); rack_cables(o.matrix_world,i*10+side,cabs)
    plane(-3,3,-6,n*.61+4,0,floor_mat()); plane(-3,3,-6,n*.61+4,ceil,BLACK,True)
    b=MB()
    for sx in (-1,1):       # cable trays
        for k in (0,1): x=sx*(.38+k*.22); b.box(x-.006,x+.006,-3,n*.61,2.3,2.36,RAIL)
        for i in range(int(n*.61/.22)+12): b.box(*sorted((sx*.38,sx*.6)),-3+i*.22,-2.98+i*.22,2.3,2.315,RAIL)
    add(b.mesh('trays')); random.seed(3)
    for sx in (-1,1):
        for k in range(9):
            x=sx*(.4+k*.021); cable([(x+random.uniform(-.008,.008),y,2.325+random.uniform(0,.03)) for y in [j*.8-3 for j in range(int(n*.61/.8)+4)]],.007,random.choice(cabs),3)
    return n*.61
def ease(t): t=min(max(t,0),1); return t*t*(3-2*t)
def lerp(a,b,t): return a+(b-a)*t
cam_d=D.cameras.new('cam'); cam=D.objects.new('cam',cam_d); sc.collection.objects.link(cam); sc.camera=cam
cam_d.sensor_fit='VERTICAL'; cam_d.sensor_height=36; cam_d.clip_start=.01
def look(p,t,roll=0,lens=28,f=None,fs=2.8):
    p=Vector(p);t=Vector(t); q=(t-p).to_track_quat('-Z','Y'); cam.location=p; cam.rotation_mode='QUATERNION'
    from mathutils import Quaternion
    cam.rotation_quaternion=q@Quaternion((0,0,1),roll); cam_d.lens=lens
    if f: cam_d.dof.use_dof=True; cam_d.dof.focus_distance=f; cam_d.dof.aperture_fstop=fs
w=D.worlds.new('w'); sc.world=w; w.use_nodes=True
bg=next(x for x in w.node_tree.nodes if x.type=='BACKGROUND'); bg.inputs[0].default_value=(.5,.6,.8,1); bg.inputs[1].default_value=.006
def setg(**k):
    for a,v in k.items():
        for n in GLOBALS.get(a,[]): n.outputs[0].default_value=v

# ---------- shots : update(f) sets the state for local frame f (float)
if SHOT in('s1',):
    LE=[emis('l0',WHITE,55,'led'),emis('l1',GREEN,30,'led'),emis('l2',WHITE,35,'led')]
    st=emis('st',(.62,.76,1),7); tube=emis('tube',(.7,.82,1),16)
    N=corridor(18,LE,st,st,[CAB,CAB,CABB,CABR])
    for i in range(18): b=MB(); b.box(-.05,.05,0,.44,2.70,2.715,tube); add(b.mesh('t'),(0,i*.61-.1,0))
    fl=emis('fl',(.8,.9,1),60,'flow')
    for x in(-.42,-.36,.36,.42,.39,-.39): path_uv([(x,y*.5-3,.006) for y in range(34)],.0035,fl,.45)
    area((0,.9,2.6),(math.radians(-10),0,math.radians(0)),.5,.6,(.7,.8,1),7)
    key=area((0,-.6,2.6),(math.radians(20),0,0),.6,1.,(.7,.8,1),7)
    red=area((.35,1.5,1.4),(0,math.radians(90),0),.5,1.,RED,0)
    def update(f):
        t=f/LEN; k=ease(t)*.75+t*.25
        front=lerp(12.5,-1.5,min(1,(max(f-10,0)/52))**.8)
        g=1. if f<8 else (.75 if (int(f)%5==0 and f<40) else 1.)
        fp=max(0,1-f/44.)
        setg(front=front,time=min(f,60)/FPS*1.4,flow=1.6*(1-(1-min(f/44,1))**2),flowpow=fp**1.2,gain=g)
        key.energy=lerp(14,5,ease((f-20)/40)); red.energy=24*ease((f-46)/22)
        look((lerp(0,.12,k),lerp(-1.9,.55,k),lerp(1.5,1.32,k)),(lerp(0,-.62,ease((t-.25)/.75)),lerp(4,1.55,ease((t-.2)/.8)),lerp(1.35,1.28,k)),lerp(0,.02,t),26,lerp(4,1.25,ease((t-.2)/.7)),2.4)
elif SHOT in('s2','s4'):
    LE=[emis('l0',RED,60,'led'),emis('l1',WHITE if SHOT=='s4' else BLUE,55,'led'),emis('l2',RED if SHOT=='s2' else WHITE,34,'led')]
    sl=emis('sl',RED,17); sr=emis('sr',BLUE if SHOT=='s2' else WHITE,17 if SHOT=='s2' else 7); tube=emis('tube',(.85,.9,1),5 if SHOT=='s2' else 15)
    gap=.72; N=corridor(24,LE,sl,sr,[CAB,CABR,CABR,CABB],gap,cabn=5)
    for i in range(24):
        b=MB()
        if SHOT=='s2': b.box(-.008,.008,0,.58,2.70,2.712,tube)
        else:
            b.box(-.17,-.15,0,.58,2.70,2.712,tube); b.box(.15,.17,0,.58,2.70,2.712,tube)
        add(b.mesh('t'),(0,i*.61-.1,0))
    fr=emis('fr',RED,170,'flow'); fb=emis('fb',BLUE if SHOT=='s2' else (.9,.95,1),130 if SHOT=='s2' else 90,'flow'); fw=emis('fw',(1,.9,.88),110,'flow')
    random.seed(5)
    for i in range(7):
        x=-.55+i*.018; path_uv([(x,y*.5-3,.006) for y in range(44)],.0022,fr,.33)
        x=.55-i*.018; path_uv([(x,y*.5-3,.006) for y in range(44)],.0022,fb,.33)
    for i in range(12 if SHOT=='s2' else 8):    # paths arching between the two rows
        y0=random.uniform(4.2,11); s=random.choice((-1,1)); h=random.uniform(2.02,2.24); L=random.uniform(1.5,4); m=fr if s<0 else fb
        z0=random.uniform(.6,1.8); pts=[]
        for j in range(31):
            u=j/30; e=ease((u-.2)/.6); zz=z0+(h-z0)*ease(u/.25) if u<.5 else z0+(h-z0)*ease((1-u)/.25)
            pts.append((s*lerp(.70,-.70,e),y0+L*u,zz))
        path_uv(pts,.003,m,.3)
    key=area((0,.5,2.6),(math.radians(15),0,0),.8,2.,(.85,.9,1),22 if SHOT=='s2' else 26)
    def update(f):
        t=f/LEN
        if SHOT=='s2':
            k=1-(1-t)**2.4
            setg(front=lerp(3,19,ease(f/22)),time=f/FPS+3,flow=f/FPS*.75,flowpow=ease((f-8)/22),gain=1)
            a=lerp(-.25,.0,k); look((lerp(.30,-.12,k),lerp(-1.4,2.3,k),lerp(.62,1.45,k)),(lerp(-.1,.10,k),lerp(3.,8.,k),lerp(1.3,1.32,k)),lerp(.10,0,k),lerp(20,25,k),lerp(2.6,3.6,k),2.8)
        else:
            k=ease(t)*.5+t*.5
            setg(front=lerp(6.5,19,ease(f/24)),time=f/FPS+9,flow=f/FPS*.6,flowpow=ease((f-4)/18)*.8,gain=lerp(.7,1.15,ease(f/30)))
            look((0,lerp(4.4,1.2,k),lerp(2.0,1.25,k)),(0,lerp(8,7.5,k),lerp(1.15,1.35,k)),0,lerp(26,22,k),lerp(3.,3.6,k),4)
elif SHOT=='s3a':
    LE=[emis('l0',RED,42,'led'),emis('l1',BLUE,40,'led'),emis('l2',WHITE,26,'led')]
    random.seed(11); b=MB(); b.box(-.235,-.226,-.004,.03,-.2,1,RAIL); b.box(.226,.235,-.004,.03,-.2,1,RAIL)
    for i,fn in enumerate((storage,storage,switch,storage,compute,storage,storage)):
        fn(b,[0,2*U,4*U,5*U,7*U,8*U,10*U][i],LE)
    add(b.mesh('m')); ff=emis('ff',RED,75,'flow'); fw=emis('fw',(1,.85,.8),70,'flow')
    for i in range(12):
        x=-.19+i*.0165+(i//6)*.004+.0068; z=4*U+.013
        cable([(x,-.004,z),(x,-.03,z),(x+.006,-.05,z-.03),(x+.03,-.06,-.12)],.0031,CAB)
        pts=[]
        for j in range(25):
            u=j/24; pts.append((x+.10*u*u,-.004-.075*math.sin(min(u*2.2,1.2))-.02*u,z+.0165-.34*u**2))
        if i%2==0: path_uv(pts,.0016,ff if i%4 else fw,5)
    area((-.5,-.6,.8),(math.radians(50),0,math.radians(-40)),.5,.9,(.8,.88,1),17); area((.1,-.9,1.1),(math.radians(42),0,0),.7,.3,(.9,.94,1),12); area((.5,-.25,.1),(math.radians(80),0,math.radians(60)),.1,.6,RED,3.2)
    def update(f):
        t=f/LEN; setg(front=99,time=f/FPS*2+4,flow=-f/FPS*1.7,flowpow=1,gain=1)
        look((lerp(-.20,-.05,t),lerp(-.34,-.29,t),lerp(.40,.30,t)),(lerp(-.07,.03,t),0,lerp(.225,.215,t)),lerp(-.12,-.04,t),42,lerp(.36,.31,t),5.6)
elif SHOT=='s3b':
    OL=[emis('o0',WHITE,16,'led'),emis('o1',AMB,14,'led'),emis('o2',WHITE,9,'led')]; NL=[emis('l0',RED,60,'led'),emis('l1',BLUE,45,'led'),emis('l2',WHITE,34,'led')]
    so=emis('so',(.7,.8,1),.9); sn=emis('sn',RED,20)
    for i in range(3):
        o=add(rack_mesh(20+i,OL,so),(-.66-.36*i,.12+.5*i,0),(0,0,math.radians(48))); n=add(rack_mesh(30+i,NL,sn,both=True),(.66+.36*i,.12+.5*i,0),(0,0,math.radians(-48)))
        bpy.context.view_layer.update(); rack_cables(o.matrix_world,i,[CAB,CABB]); rack_cables(n.matrix_world,i+5,[CAB,CABR])
    b=MB()
    for i in range(6): b.box(-1.4+i*.5,-1.36+i*.5,3.2,3.3,0,3,BLACK)
    add(b.mesh('bk')); plane(-4,4,3.5,3.51,0,BLACK); plane(-4,4,-4,4,0,floor_mat())
    f1=emis('f1',RED,95,'flow'); f2=emis('f2',(1,.8,.75),80,'flow'); random.seed(9)
    for i in range(26):
        z=random.uniform(.35,1.95); y=random.uniform(.1,.9); h=random.uniform(-.12,.28); dy=random.uniform(-.5,.1)
        path_uv([(lerp(-.62,.62,u/30),y+dy*math.sin(math.pi*u/30),z+h*math.sin(math.pi*u/30)) for u in range(31)],random.choice((.0016,.0026,.0032)),random.choice((f1,f1,f2)),.62)
    IR=emis('ired',RED,4); IW=mat('isilver',(.80,.81,.84),1,.2); 
    def bev(o,w=.008,s=3):
        m=o.modifiers.new('b','BEVEL'); m.width=w; m.segments=s; m.limit_method='ANGLE'
        for p in o.data.polygons: p.use_smooth=True
    def grp(objs):
        e=D.objects.new('g',None); sc.collection.objects.link(e)
        for o in objs: o.parent=e
        return e
    def rr(w,h,r,d,m,hole=0,y=0):    # rounded-rect plate/frame (faces -Y)
        c=D.curves.new('rr','CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=d; c.bevel_depth=.006; c.bevel_resolution=3
        def ring(w,h,r):
            s=c.splines.new('POLY'); P=[]
            for cx,cy,a0 in((w-r,h-r,0),(-w+r,h-r,90),(-w+r,-h+r,180),(w-r,-h+r,270)):
                for k in range(9): a=math.radians(a0+k*11.25); P.append((cx+r*math.cos(a),cy+r*math.sin(a),0,1))
            s.points.add(len(P)-1); s.use_cyclic_u=True
            for p,q in zip(s.points,P): p.co=q
        ring(w,h,r)
        if hole: ring(w-hole,h-hole,max(r-hole,.01))
        c.materials.append(m); o=D.objects.new('rr',c); o.rotation_euler=(math.radians(90),0,0); o.location=(0,y,0); sc.collection.objects.link(o); return o
    def poly(P,d,m,y=0,x=0,z=0):
        c=D.curves.new('pl','CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=d; c.bevel_depth=.008; c.bevel_resolution=3
        s=c.splines.new('POLY'); s.points.add(len(P)-1); s.use_cyclic_u=True
        for p,q in zip(s.points,P): p.co=(*q,0,1)
        c.materials.append(m); o=D.objects.new('pl',c); o.rotation_euler=(math.radians(90),0,0); o.location=(x,y,z); sc.collection.objects.link(o); return o
    def sph(r,m,z=0,x=0,y=0,s=(1,1,1)):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r,segments=48,ring_count=24,location=(x,y,z)); o=bpy.context.object; o.scale=s; o.data.materials.append(m)
        for p in o.data.polygons: p.use_smooth=True
        return o
    def arc(R,a0,a1,r,m,x=0,z=0,y=0):
        c=cable([(x+R*math.cos(math.radians(lerp(a0,a1,i/12))),y,z+R*math.sin(math.radians(lerp(a0,a1,i/12)))) for i in range(13)],r,m); c.data.use_fill_caps=True; c.data.bevel_resolution=6; return c
    def tor(R,r,m,x=0,z=0,y=0):
        bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,major_segments=72,minor_segments=18,location=(x,y,z),rotation=(math.radians(90),0,0)); o=bpy.context.object; o.data.materials.append(m)
        for p in o.data.polygons: p.use_smooth=True
        return o
    def cyl(R,h,m,z):
        bpy.ops.mesh.primitive_cylinder_add(radius=R,depth=h,vertices=72,location=(0,0,z)); o=bpy.context.object; o.data.materials.append(m); bev(o,.012); return o
    # neutral symbols: services (gear), features (star), variety (cluster of forms)
    def gear(R,r,n):
        P=[]
        for i in range(n):
            for q,rad in((0,r),(.22,r),(.32,R),(.68,R),(.78,r)): a=2*math.pi*(i+q)/n; P.append((rad*math.cos(a),rad*math.sin(a)))
        return P
    def holed(P,rh,d,m):
        o=poly(P,d,m); c=o.data; s=c.splines.new('POLY'); s.points.add(47); s.use_cyclic_u=True
        for i,p in enumerate(s.points): a=2*math.pi*i/48; p.co=(rh*math.cos(a),rh*math.sin(a),0,1)
        return o
    serv=grp([holed(gear(.175,.135,10),.07,.026,IW),tor(.07,.007,IR,y=-.03),sph(.034,IR)])
    star=lambda R,r:[((R if i%2==0 else r)*math.sin(math.pi*i/5),(R if i%2==0 else r)*math.cos(math.pi*i/5)) for i in range(10)]
    feat=grp([holed(star(.185,.088),.045,.026,IW),sph(.034,IR)])
    def cube(x,z,h,m):
        bpy.ops.mesh.primitive_cube_add(size=h,location=(x,0,z),rotation=(.35,.2,.6)); o=bpy.context.object; o.data.materials.append(m); bev(o,.014); return o
    def cone(x,z,m):
        bpy.ops.mesh.primitive_cone_add(vertices=4,radius1=.075,depth=.12,location=(x,0,z),rotation=(-.2,0,.5)); o=bpy.context.object; o.data.materials.append(m); bev(o,.01); return o
    div=grp([cube(-.095,.09,.11,IW),sph(.066,IW,.09,.095),tor(.052,.017,IW,-.095,-.095),cone(.095,-.095,IW),sph(.024,IR)])
    icons=[serv,feat,div]
    area((0,-1.6,2.3),(math.radians(48),0,0),1.6,.5,(.85,.92,1),40); area((-.9,-.8,1.4),(math.radians(90),0,math.radians(-45)),.3,1.4,(.8,.9,1),9); area((.8,-.5,1.),(math.radians(90),0,math.radians(50)),.2,1.2,RED,9)
    WIN=[(-4,36),(31,66),(61,98)]
    def update(f):
        t=f/LEN; setg(front=99,time=f/FPS+2,flow=f/FPS*1.05,flowpow=1,gain=1)
        for i,o in enumerate(icons):
            a,b=WIN[i]; u=(f-a)/(b-a)          # small overlap between icons
            vis=0<u<1; o.hide_render=not vis
            for c in o.children: c.hide_render=not vis
            u=min(max(u,0),1)
            # dwell in the centre: fast-slow-fast
            c=2*u-1; x=.62*(.16*c+.84*c**5)
            s=1.18*min(1,ease(u/.16),ease((1-u)/.16))+.001
            o.location=(x,-.12-.25*(1-c*c),1.30+.10*(1-c*c)); o.rotation_euler=(0,0,lerp(-.75,.75,.5+.5*(.4*c+.6*c**3))); o.scale=(s,s,s)
        look((lerp(-.10,.10,t),lerp(-2.6,-2.3,t),1.30),(0,.3,1.20),0,30,2.25,2.8)

elif SHOT=='s5':
    plane(-30,30,-4,60,0,floor_mat()); random.seed(4)
    fr=emis('fr',RED,45,'flow'); fw=emis('fw',(1,.55,.5),40,'flow')
    for i in range(22):
        s=random.choice((-1,1)); a=random.uniform(.95,3.4); z=random.choice((.008,.008,random.uniform(.05,.5))); k=random.uniform(.1,1.)
        path_uv([(s*(a+k*(1+math.sin(y*.05+i))*(y/14)),y*.7-2,z+.10*math.sin(y*.3+i)*(z>.01)) for y in range(60)],random.choice((.003,.005,.008)),fr if i%6 else fw,random.uniform(.05,.09))
    area((0,14,2.2),(math.radians(-90),0,0),14,.12,RED,22)
    def update(f):
        t=f/LEN; b=ease((f-98)/14)
        setg(front=99,time=1,flow=f/FPS*.42,flowpow=ease(f/16),gain=1+.7*b)
        look((lerp(-.12,.12,t),lerp(-1.6,.4,t),.62),(0,8,1.35),0,24)
# ---------- render
r=sc.render; r.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.samples=SPP; cy.use_adaptive_sampling=False; cy.adaptive_threshold=.03
cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.denoising_input_passes='RGB_ALBEDO_NORMAL'
cy.max_bounces=3; cy.diffuse_bounces=1; cy.glossy_bounces=3; cy.sample_clamp_indirect=4; cy.sample_clamp_direct=0; cy.caustics_reflective=False
cy.use_light_tree=True
r.resolution_x=1080; r.resolution_y=1920; r.resolution_percentage=SCALE; r.use_persistent_data=True; r.fps=FPS
r.image_settings.file_format='OPEN_EXR_MULTILAYER' if False else 'OPEN_EXR'; r.image_settings.color_depth='16'
try: r.image_settings.exr_codec='DWAA'
except Exception: pass
sc.view_settings.view_transform='Raw' if False else sc.view_settings.view_transform
os.makedirs(OUT,exist_ok=True)
import time
for f in range(F0,min(F1,LEN),STEP):
    p=f'{OUT}/{SHOT}_{f:03d}.exr'
    if os.path.exists(p): continue
    T0=time.time(); update(f); bpy.context.view_layer.update(); r.filepath=p; bpy.ops.render.render(write_still=True); print('FRAME',f,round(time.time()-T0,1),flush=True)
