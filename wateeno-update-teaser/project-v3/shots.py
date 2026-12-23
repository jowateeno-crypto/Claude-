LEN=dict(a=54,b=58,c=58,d=56,e=56,f=64,g=104)
LS=.0052 # logo px -> m
def logo(z0=0,letter=None,face=None):
    """real logo as an object, upright, facing -Y. centre of the badge at (0,0,z0)"""
    face=face or mat('glass',(.006,.006,.008),0,.06,coat=1,spec=.7);letter=letter or mat('logoM',(.8,.81,.84),.35,.3,coat=.6)
    hw,hh=395*LS,369*LS;R={}
    e=link(D.objects.new('logo',None));e.location=(0,0,z0)
    body=poly(squircle(hw*.965,hh*.965),.16,.05,face);body.location=(0,0,-.2)
    rimm=mat('rim',(.02,.02,.024),1,.18,coat=1);rim=poly(squircle(hw,hh),0,0,rimm,tube=.052);rim.location=(0,0,.0)
    ne=emis('neon',RED,14);nt=poly(squircle(hw*.965,hh*.965),0,0,ne,tube=.022);nt.location=(0,0,.045)
    w=curve('W',LS,.055,.018,letter,center=False);w.location=(-623*LS,535*LS,.12)
    for o in(body,rim,nt,w):o.parent=e
    e.rotation_euler=(pi/2,0,0);R.update(e=e,neon=ne,w=w,nt=nt,letter=letter);return R
def floor(z,m=None):return mesh('plane',m or wet(),size=60,location=(0,0,z))
# A: something is there. macro along the dark edge of the badge
def shot_a(F):
    L=logo(0);k=es_sock(L['neon']);key(k,'default_value',lambda t:22*flick(t,.35,(.8,0,.5,0,0,0,.9,.2,0,1,.4,1))*(1-.06*math.sin(t*50)),F)
    s=area((-2.6,-2.2,2.6),(0,0,0),.35,4,0);key(s.data,'energy',lambda t:420*sm(P(t,.8,2.0)),F)
    s.keyframe_insert('location',frame=0)
    key(s,'location',lambda t:(-3.4+2.9*t,-2.4,2.2),F)
    area((3,1.5,-2),(0,0,0),1,3,120,(1,.2,.2))
    def q(t):
        a=.12+.36*t;cc,ss=math.cos(a),math.sin(a);n=4.2;return Vector((395*LS*abs(cc)**(2/n),-.05,369*LS*abs(ss)**(2/n)))
    c=cam(62,2.0);shoot(c,lambda t:tuple(q(t)*.86+Vector((-.35+.1*t,-1.75-.12*t,-.25))),lambda t:tuple(q(t)*.9),lambda t:tuple(q(t)),F,lambda t:.3-.12*t,.004)
# B: steel monument on wet ground
def shot_b(F):
    fl=floor(0);st=satin('st')
    a=curve('new',1.75e-3,.2,.02,st);stand(a,0,0,-a['y0']+.01);b=curve('upd',1.42e-3,.2,.02,st);zb=1.95;stand(b,0,.1,zb)
    cb=mat('cable',(.3,.3,.32),1,.35)
    for x in(-1.47,.29,1.76):tubelightless=mesh('cylinder',cb,radius=.011,depth=6,location=(x,.1,zb+3.45),vertices=10)
    wall=mat('wall',(.05,.05,.055),0,.75);bump(wall,noise(wall,3,9,.65),.6,.05);w=mesh('plane',wall,size=30,location=(0,5.2,5),rotation=(pi/2,0,0))
    for i,(x,t0) in enumerate(((-3.0,.35),(-1.8,.55),(-.6,.75),(.6,.75),(1.8,.55),(3.0,.35))):
        o,m=tubelight((x,4.6,.0),(x,4.6,7),.035,RED,0);key(es_sock(m),'default_value',lambda t,t0=t0,i=i:12*flick(t,t0,((1,0,1),(1,0,0,1))[i%2]),F)
    kf=area((-2.6,-3.4,4.6),(0,0,1.4),1.2,3,0,WARM);key(kf.data,'energy',lambda t:620*sm(P(t,.95,1.5)),F)
    r=area((3.6,-1.2,2.6),(0,0,1.3),.4,3.6,0,(1,.18,.16));key(r.data,'energy',lambda t:160*sm(P(t,.6,1.1)),F)
    c=cam(38,2.8);shoot(c,lambda t:(.75-.36*t,-10.6+.5*t,.7+.06*t),lambda t:(0,0,1.95),lambda t:(0,-.2,1.6),F,lambda t:.02-.012*t,.006)
# C: instrument
def shot_c(F):
    pn=mat('panel',(.012,.012,.014),0,.55);bump(pn,noise(pn,160,4,.6),.12,.004);mesh('plane',pn,size=20,location=(0,0,-.1))
    ch=mat('chrome',(.8,.8,.83),1,.1);dial=mat('dial',(.006,.006,.008),0,.45);bump(dial,noise(dial,240,2,.5),.05,.003)
    cy=.95;mesh('cylinder',dial,radius=1.42,depth=.06,location=(0,cy,-.06),vertices=128);mesh('torus',ch,major_radius=1.5,minor_radius=.085,location=(0,cy,.02),major_segments=128,minor_segments=24)
    wt=emis('tick',(1,.95,.92),0);rd=emis('tickr',RED,0);key(es_sock(wt),'default_value',lambda t:4.2*flick(t,.15,(1,0,.7,1)),F);key(es_sock(rd),'default_value',lambda t:11*flick(t,.15,(1,0,.7,1)),F)
    A0,A1=pi*1.22,-pi*.22
    for i in range(41):
        u=i/40;a=A0+(A1-A0)*u;b=i%5==0;l=.2 if b else .1;r=1.27-l/2;o=box(l,.034 if b else .014,.012,(r*math.cos(a),cy+r*math.sin(a),-.022),rd if u>.74 else wt,0);o.rotation_euler=(0,0,a)
    arc=poly([(1.33*math.cos(A0+(A1-A0)*u),cy+1.33*math.sin(A0+(A1-A0)*u),-.02) for u in[.75+.25*i/40 for i in range(41)]],0,0,rd,tube=.012,cyc=False)
    pv=link(D.objects.new('pv',None));pv.location=(0,cy,.09);nm=mat('needle',(.8,.01,.01),0,.3,RED,7);
    n=poly([(-.3,-.034,0),(1.12,-.008,0),(1.12,.008,0),(-.3,.034,0)],.012,.004,nm);n.parent=pv;hub=mesh('cylinder',mat('hub',(.02,.02,.022),.6,.25),radius=.15,depth=.12,location=(0,cy,.1),vertices=64);b=hub.modifiers.new('b','BEVEL');b.width=.03;b.segments=5;mesh('torus',ch,major_radius=.15,minor_radius=.012,location=(0,cy,.155))
    def nd(t):
        u=.62*eo(P(t,.35,.75))-.42*sm(P(t,.75,.95))+.78*sm(P(t,.95,1.75))**1.2;return u+(.006*math.sin(t*90)+.004*math.sin(t*133))*(u>.5)
    key(pv,'rotation_euler',lambda t:(0,0,A0+(A1-A0)*cl(nd(t),0,1.01)),F)
    lt=emis('lt',(1,.96,.93),0);lr=emis('lr',RED,0);key(es_sock(lt),'default_value',lambda t:2.2*flick(t,.55,(1,0,1)),F);key(es_sock(lr),'default_value',lambda t:6*flick(t,1.0,(1,0,1)),F)
    a=curve('imp',.66e-3,.012,.003,lt);a.location=(0,-1.28,-.085);b=curve('perf',.72e-3,.012,.003,lr);b.location=(0,-2.02,-.085)
    g=mesh('cylinder',mat('gl',(1,1,1),0,.0,trans=1,ior=1.12),radius=1.44,depth=.012,location=(0,cy,.24),vertices=128);g.visible_shadow=False
    s=area((-2.5,3.5,3.2),(0,.6,0),.5,4,60);key(s,'location',lambda t:(-3.2+1.5*t,3.4,3.2),F);area((2.8,-3.5,2.5),(0,-1,0),.6,3,34,(1,.3,.28))
    c=cam(50,2.0);shoot(c,lambda t:(-.9+.42*t,-3.9+.28*t,6.9+.12*t),lambda t:(0,-.32,0),lambda t:(0,.2,0),F,lambda t:-.09+.035*t,.004)
# D: neon sign on brick
def shot_d(F):
    m=mat('brick',(.1,.06,.05),0,.8);n=m.node_tree;tc=n.nodes.new('ShaderNodeTexCoord');b=n.nodes.new('ShaderNodeTexBrick');b.inputs['Scale'].default_value=2.1;b.inputs['Color1'].default_value=(.10,.058,.048,1);b.inputs['Color2'].default_value=(.045,.03,.028,1);b.inputs['Mortar'].default_value=(.035,.034,.034,1);b.inputs['Mortar Size'].default_value=.018;b.inputs['Mortar Smooth'].default_value=.3
    mp=n.nodes.new('ShaderNodeMapping');n.links.new(tc.outputs['Object'],mp.inputs[0]);n.links.new(mp.outputs[0],b.inputs[0]);n.links.new(b.outputs[0],bs(m).inputs['Base Color'])
    ad=n.nodes.new('ShaderNodeMath');ad.operation='MULTIPLY_ADD';ad.inputs[1].default_value=-1;n.links.new(b.outputs[1],ad.inputs[0]);n.links.new(ramp(m,noise(m,9,9,.7),0,1,0,.7),ad.inputs[2]);bump(m,ad.outputs[0],1,.045)
    w=mesh('plane',m,size=16,location=(0,.16,2.2),rotation=(pi/2,0,0));floor(-1.15)
    hold=mat('hold',(.03,.03,.03),.4,.4)
    N1=emis('n1',(1,.52,.44),0);N2=emis('n2',RED,0);key(es_sock(N1),'default_value',lambda t:11*flick(t,.2,(1,0,0,.4,0,1,.2,1)),F);key(es_sock(N2),'default_value',lambda t:21*flick(t,.95,(1,0,.6,0,0,0,1,.3,1))*(1 if not 1.72<t<1.8 else .15),F)
    a=curve('chg',1.12e-3,mt=N1,fill=False,tube=.021);stand(a,0,-.06,2.55);b2=curve('spec',1.35e-3,mt=N2,fill=False,tube=.026);stand(b2,0,-.06,1.1)
    for o,s,z in((a,'chg',2.55),(b2,'spec',1.1)):
        q=curve(s,(1.12e-3 if s=='chg' else 1.35e-3),.012,.004,mat('back',(.012,.012,.013),.3,.35));stand(q,0,.05,z)
    fr=poly(squircle(1.93,1.78,6),0,0,N2,tube=.018);fr.rotation_euler=(pi/2,0,0);fr.location=(0,-.05,2.12)
    area((-3,-4,5),(0,0,2),1,2,26,(.6,.7,1))
    c=cam(42,2.4);shoot(c,lambda t:(-2.3+.62*t,-8.9+.35*t,1.35+.1*t),lambda t:(0,0,1.9),lambda t:(0,-.05,1.9),F,lambda t:.015,.012)
# E: arcade
def shot_e(F):
    top=mat('top',(.012,.012,.014),.1,.22,coat=.6);bump(top,noise(top,220,3,.6),.05,.003)
    p=box(5.2,3.2,.3,(0,0,-.15),top,.05);redp=mat('redp',(.62,.004,.008),0,.12,coat=1);blk=mat('blk',(.012,.012,.013),0,.22,coat=.6);ch=mat('ch',(.8,.8,.83),1,.13)
    jx,jy=-.95,-.35;mesh('cylinder',ch,radius=.36,depth=.03,location=(jx,jy,.01),vertices=96);mesh('cylinder',blk,radius=.27,depth=.05,location=(jx,jy,.035),vertices=96)
    pv=link(D.objects.new('pv',None));pv.location=(jx,jy,.02)
    s=mesh('cylinder',ch,radius=.055,depth=1.0,location=(0,0,.5),vertices=48);s.parent=pv;bl=mesh('uv_sphere',redp,radius=.29,location=(0,0,1.1),segments=96,ring_count=48);bl.parent=pv
    def tilt(t):
        k=lambda a,b:sm(P(t,a,a+.09))*(1-sm(P(t,b,b+.12)));return(.05+.3*(k(1.25,1.5)-k(1.75,2.0)),.34*(k(.55,.8)-k(.95,1.15)),0)
    key(pv,'rotation_euler',tilt,F)
    for i in range(6):
        x=.35+(i%3)*.62;y=-.62+(i//3)*.66+(i%3)*.09;t0=[.75,1.0,1.3,1.55,1.8,2.05][[0,4,2,3,1,5][i]]
        mesh('torus',blk,major_radius=.225,minor_radius=.045,location=(x,y,.02),major_segments=64)
        m=mat(f'bt{i}',(.7,.01,.015) if i%2==0 else (.75,.75,.78),0,.18,RED if i%2==0 else (1,.9,.86),0,coat=1);key(es_sock(m),'default_value',lambda t,t0=t0,i=i:(.5+(7 if i%2==0 else 3.4)*math.exp(-max(0,t-t0)*3.2)*(t>=t0))*flick(t,.3,(1,0,1)),F)
        b=mesh('cylinder',m,radius=.19,depth=.12,location=(x,y,.05),vertices=64);q=b.modifiers.new('b','BEVEL');q.width=.035;q.segments=5;key(b,'location',lambda t,x=x,y=y,t0=t0:(x,y,.06-.05*math.exp(-((t-t0-.04)/.05)**2)),F)
    hs=box(4.6,.5,3.0,(0,2.0,1.95),blk,.06);
    a1=emis('m1',(1,.95,.92),0);a2=emis('m2',RED,0);key(es_sock(a1),'default_value',lambda t:2.2*flick(t,.25,(1,0,.5,1)),F);key(es_sock(a2),'default_value',lambda t:6*flick(t,.8,(1,0,.5,0,1)),F)
    a=curve('gam',1.45e-3,.05,.008,a1);stand(a,0,1.7,2.3);b=curve('newf',1.25e-3,.05,.008,a2);stand(b,0,1.7,1.02)
    fr=poly(squircle(2.12,1.36,9),0,0,a2,tube=.022);fr.rotation_euler=(pi/2,0,0);fr.location=(0,1.73,1.98)
    area((-2.6,-2.6,3.6),(-.4,0,.4),.7,2.6,85);area((3.2,-1,1.8),(0,0,.4),.4,2.4,40,(1,.25,.24))
    c=cam(40,1.9);shoot(c,lambda t:(-.85+.36*t,-6.9+.25*t,2.75-.12*t),lambda t:(0,.6,1.42),lambda t:(jx,jy-.2,1.0) if t<.85 else(0,1.7-2.2*(1-sm(P(t,.85,1.25))),1.6),F,lambda t:0,.005)
# F: the box
def shot_f(F):
    floor(0);bk=mat('bk',(.012,.012,.014),0,.3,coat=.5);bump(bk,noise(bk,120,3,.6),.05,.004);sat=mat('sat',(.5,.004,.01),.15,.28,coat=.3);bump(sat,noise(sat,60,2,.5,(1,14,14)),.08,.004)
    w=1.7;h=1.15
    for x,y,sx,sy in((0,-w/2,w,.05),(0,w/2,w,.05),(-w/2,0,.05,w),(w/2,0,.05,w)):box(sx,sy,h,(x,y,h/2),bk,.01)
    [box(.24,.02,h,(0,q*(w/2+.03),h/2),sat,.004) for q in(-1,1)]
    inner=emis('in',(1,.55,.42),0);op=lambda t:sm(P(t,.95,1.3));key(es_sock(inner),'default_value',lambda t:.0+26*op(t)*(1-.45*P(t,1.4,2.6))+2.0*P(t,.3,.95)*(1+.5*math.sin(t*40)),F)
    wl=mat('wall',(.05,.05,.055),0,.72);bump(wl,noise(wl,2.4,9,.65),.7,.06);mesh('plane',wl,size=40,location=(0,4,8),rotation=(pi/2,0,0));bk2=area((0,1.2,2.5),(0,4,2.9),2,2,0,RED);key(bk2.data,'energy',lambda t:60*P(t,.3,.9)+520*op(t),F)
    # ribbon only outside: hollow with glowing core
    core=box(w-.12,w-.12,.05,(0,0,h-.22),inner,0)
    L=link(D.objects.new('lid',None));parts=[box(w+.12,w+.12,.24,(0,0,.1),bk,.02),box(.25,w+.14,.25,(0,0,.1),sat,.01),box(w+.14,.25,.25,(0,0,.1),sat,.01)]
    for s in(-1,1):
        lp=[(s*.66*math.sin(pi*u),0,.27+.14*math.sin(pi*u)-.2*math.sin(2*pi*u)*math.sin(pi*u)) for u in[i/36 for i in range(37)]]
        cu=D.curves.new('bow','CURVE');cu.dimensions='3D';cu.extrude=.13;cu.bevel_depth=.008;sp=cu.splines.new('POLY');sp.points.add(len(lp)-1);sp.use_smooth=True
        for p_,q in zip(sp.points,lp):p_.co=(*q,1);p_.tilt=pi/2
        o=link(D.objects.new('bow',cu));o.rotation_euler=(.12,0,.42);cu.materials.append(sat);parts.append(o)
    kn=mesh('uv_sphere',sat,radius=.1,location=(0,0,.29));kn.scale=(1.1,1.2,.8);parts.append(kn)
    for o in parts:o.parent=L
    key(L,'location',lambda t:(.0+3.4*eo(P(t,1.0,2.0)) ,2.2*eo(P(t,1.0,1.5)),h+.012*abs(math.sin(t*46))*P(t,.4,.6)*(t<.95)+2.6*eo(P(t,.95,1.75))-1.0*P(t,1.5,2.9)**2),F)
    key(L,'rotation_euler',lambda t:(.35*P(t,1,2.4),1.25*eo(P(t,1.0,2.4)),.03*math.sin(t*41)*P(t,.4,.6)*(t<.95)+.5*P(t,1,2.6)),F)
    pl=D.lights.new('p','SPOT');pl.spot_size=1.5;pl.spot_blend=1;pl.shadow_soft_size=.4;pl.color=(1,.6,.5);po=link(D.objects.new('p',pl));po.location=(0,-.1,h-.1);po.rotation_euler=(pi,0,0);key(pl,'energy',lambda t:900*op(t),F)
    st=satin('st');rl=mat('rl',(.7,.003,.006),0,.22,RED,5,coat=1);
    a=curve('surp',1.3e-3,.1,.014,st);b=curve('swt',1.6e-3,.1,.014,rl)
    for o,z1,t0,z in((a,4.0,1.02,0),(b,2.42,1.22,0)):
        o.rotation_euler=(pi/2,0,0);k=lambda t,t0=t0:eo(P(t,t0,t0+.55));key(o,'location',lambda t,k=k,z1=z1:(0,-.05,h-.1+(z1-h+.1)*k(t)+.02*math.sin(t*3)),F);key(o,'scale',lambda t,k=k:(max(.001,k(t)),)*3,F);key(o,'rotation_euler',lambda t,k=k:(pi/2,0,1.6*(1-k(t))),F)
    fo=[mat('foil',(.85,.01,.015),1,.2),mat('foil2',(.85,.85,.88),1,.16)];rn=random.Random(5)
    for i in range(120):
        o=mesh('plane',fo[i%3>0],size=1);o.scale=(.05+.04*rn.random(),.03,1);vx,vy,vz=(rn.random()-.5)*3.6,(rn.random()-.6)*3.2,4.5+4.5*rn.random();rr=[rn.random()*9-4.5 for _ in range(3)];ph=rn.random()*6
        def loc(t,vx=vx,vy=vy,vz=vz,ph=ph):
            u=t-1.0
            if u<0:return(0,0,.3)
            d=(1-math.exp(-1.9*u))/1.9;return(vx*d*1.5+.1*math.sin(3*u+ph),vy*d*1.5,h+vz*d*1.25-1.05*u*u)
        key(o,'location',loc,F);key(o,'rotation_euler',lambda t,rr=rr,ph=ph:tuple(ph+q*t*1.8 for q in rr),F)
    area((-3,-3,4.5),(0,0,1.4),1.6,3,520);area((3.4,1.5,2),(0,0,.8),.6,3.5,420,(1,.1,.1));area((-3.4,2.2,1.5),(0,0,.8),.6,3,300,(1,.1,.1))
    c=cam(38,2.8);shoot(c,lambda t:(.55-.2*t,-6.6-1.75*sm(P(t,.8,1.6)),1.35+.35*sm(P(t,.8,1.6))),lambda t:(0,0,.95+1.32*sm(P(t,.75,1.5))),lambda t:(0,-.7+.6*P(t,1,1.4),1.2),F,lambda t:0,.006)
# G: the reveal
def shot_g(F):
    zc=4.25;zf=0;L=logo(zc);floor(zf,wet('wetg',puddle=(.5,.62)));T0=.75
    key(es_sock(L['neon']),'default_value',lambda t:17*flick(t,T0,(1,.7,1)) *(1+.6*math.exp(-max(0,t-T0)*4)),F)
    cu=L['nt'].data;cu.bevel_factor_mapping_end='SPLINE'
    nm=mat('nameM',(.8,.81,.84),.35,.3,coat=.6);w=curve('name',LS*.8,.05,.016,nm,center=False);w.rotation_euler=(pi/2,0,0);w.location=(-625*LS*.8,-.05,1.72+1035*LS*.8)
    rs=emis('soon',RED,0);s=curve('soon',.88e-3,.05,.008,rs);stand(s,0,-.15,.5);key(es_sock(rs),'default_value',lambda t:13*flick(t,2.35,(1,0,.6,0,0,1,.3,1)),F)
    k=area((-3.2,-5,6.5),(0,0,3.4),2.6,4,0,(1,.97,.94));k.visible_glossy=False;key(k.data,'energy',lambda t:900*sm(P(t,T0,T0+.35)),F)
    sw=area((-4,-3.2,3.4),(0,0,3),.3,5,0);key(sw.data,'energy',lambda t:120*sm(P(t,T0+.1,T0+.5)),F);key(sw,'location',lambda t:(-5+2.1*t,-3.2,3.6),F)
    for x in(-1,1):
        r=area((3.6*x,1.8,3),(0,0,3),.4,6,0,(1,.05,.06));key(r.data,'energy',lambda t:420*P(t,T0,T0+.1),F)
    wall=mat('wall',(.045,.045,.05),0,.7);bump(wall,noise(wall,2.4,9,.65),.7,.06);mesh('plane',wall,size=40,location=(0,4.5,8),rotation=(pi/2,0,0))
    b=area((0,1.0,4.2),(0,4.5,4.2),2.5,2.5,0,RED);key(b.data,'energy',lambda t:520*P(t,T0,T0+.12)*(1-.35*P(t,T0+.1,T0+1.2)),F)
    c=cam(40,3.2);z=lambda t:1-(1-P(t,T0-.05,T0+1.5))**4
    shoot(c,lambda t:(.35-.35*z(t)-.02*t,-3.2-8.9*z(t)+.12*t,4.2-2.0*z(t)),lambda t:(.0,0,4.25-1.35*z(t)),lambda t:(0,-.15,3.9),F,lambda t:.1*(1-z(t)),.004)
