import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

/* ───────── copy (edit here) ───────── */
const COPY = { // all wording comes from Wateeno's own 2027 greeting; 1 = bold, 0 = thin, k = small line above
  open: { k: 'تهنئة بمناسبة حلول', l: [['العام', 1], [' الجديد', 0]] },
  w: { k: 'باسم', l: [['إدارة تطبيق ', 0], ['Wateeno', 1]] },
  gift: { k: 'نتقدم بأجمل التهاني والتبريكات', l: [['لجميع ', 0], ['مستخدمينا', 1], [' الأعزاء', 0]] },
  star: { k: 'نتمنى لكم عامًا مليئًا', l: [['بالسعادة', 1], [' والنجاح', 0]] },
  heart: { k: 'وأن تبقى أيامكم عامرة', l: [['بالمحبة', 1], [' والاحترام', 0]] },
  crown: { k: 'شكرًا لكونكم جزءًا من', l: [['عائلة', 1], [' وتينو', 0]] },
  newsK: 'ونتطلع معكم إلى عام جديد مليء', news: [[['بالتطورات', 1]], [['والإنجازات', 1]], [['والمفاجآت', 1], [' الجميلة', 0]]],
  wish: [['كل عام', 1], [' وأنتم بخير', 0]], wish2: 'وعام 2027 أجمل بوجودكم معنا', sign: 'إدارة تطبيق Wateeno',
  bgWords: ['السعادة', 'النجاح', 'المحبة', 'الاحترام', 'التواصل', 'الأمنيات'],
};
/* ───────── timeline: 96 BPM, a beat = .625 s ───────── */
const AT = { w: 3.75, gift: 6.25, star: 8.75, heart: 11.25, crown: 13.75, drop: 16.25, end: 21.25 };
const hold = u => u - .5 * eio((u - .6) / 1.1); // scenes are authored on 2 s; this stretches their middle to 2.5 s
const W = 1080, H = 1920, DUR = 26, RED = '#f0101c', FONT = 'Alexandria';

/* ───────── helpers ───────── */
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, k) => a + (b - a) * k;
const ramp = (t, a, b) => cl((t - a) / (b - a));
const eo = (x, p = 4) => 1 - Math.pow(1 - cl(x), p), ei = (x, p = 3) => Math.pow(cl(x), p);
const eio = x => { x = cl(x); return x * x * x * (x * (x * 6 - 15) + 10); };
const back = (x, s = 1.5) => { x = cl(x) - 1; return 1 + (s + 1) * x ** 3 + s * x * x; };
const rng = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const beat = (t, per = .625) => Math.exp(-(((t % per) + per) % per) * 7);
const canvas = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
const tex = (c, srgb = true) => { const t = new THREE.CanvasTexture(c);  t.anisotropy = 8; return t; };
const loadImg = s => new Promise((r, j) => { const i = new Image(); i.onload = () => r(i); i.onerror = j; i.src = s; });

const out = canvas(W, H), sub = canvas(W, H); document.body.append(out);
const X = out.getContext('2d'), G = sub.getContext('2d');
const gl = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true }); gl.setSize(W, H, false); gl.setPixelRatio(1);
gl.toneMapping = THREE.NoToneMapping; gl.outputColorSpace = THREE.LinearSRGBColorSpace;

/* ───────── shared GLSL ───────── */
const ENV = `
vec3 env(vec3 r){ // studio: softboxes + red room
  vec3 c=mix(vec3(.03,.004,.006),vec3(.30,.02,.03),smoothstep(-.9,.5,r.y));
  float a=smoothstep(.10,.0,abs(r.x-.45+r.y*.25)-.10)*smoothstep(-.5,.2,r.y);
  float b=smoothstep(.05,.0,abs(r.y-.62)-.05);
  float d=smoothstep(.06,.0,abs(r.x+.72)-.05);
  return c+vec3(1.5,1.15,1.1)*a+vec3(1.3,.7,.65)*b+vec3(1.2,.16,.14)*d; }`;
const VS = `
attribute vec3 uvw; varying vec3 vUvw,vN,vP; varying vec2 vUv;
void main(){ vUvw=uvw; vUv=uv; vN=normalize(mat3(modelMatrix)*normal); vec4 p=modelMatrix*vec4(position,1.); vP=p.xyz; gl_Position=projectionMatrix*viewMatrix*p; }`;
const neonMat = (len, seed = 0) => new THREE.ShaderMaterial({
  uniforms: { t: { value: 0 }, len: { value: len }, seed: { value: seed }, pow_: { value: 1 }, amb: { value: 1 }, draw: { value: 2 } },
  vertexShader: VS, side: THREE.DoubleSide, fragmentShader: `
varying vec3 vUvw,vN,vP; uniform float t,len,seed,pow_,amb,draw; ${ENV}
void main(){ if(vUvw.x/len>draw) discard;
  vec3 V=normalize(cameraPosition-vP),N=normalize(vN); if(dot(N,V)<0.)N=-N;
  float f=pow(1.-max(dot(N,V),0.),3.); float front=vUvw.z;
  vec3 c=mix(vec3(.17,.006,.010),vec3(.62,.028,.035),front)*amb*(.55+.65*max(dot(N,normalize(vec3(-.3,.6,.8))),0.));
  float e=smoothstep(.70,1.,abs(vUvw.y)); c+=vec3(.95,.10,.08)*e*.55*front*amb;
  float trackSign=vP.z*0.+step(0.,vUvw.y)*.16;
  float P1=len/max(1.,floor(len/5.2+.5)),P2=len/max(1.,floor(len/3.1+.5)); float s=fract(vUvw.x/P1-t*.42+seed+trackSign); float tail=pow(s,3.2)*smoothstep(1.,.84,s)*1.5;
  float s2=fract(vUvw.x/P2+t*.23+seed*1.7); float tail2=pow(s2,7.)*smoothstep(1.,.88,s2)*1.4;
  c+=(vec3(3.6,.50,.20)*tail+vec3(1.8,1.25,.62)*pow(tail,2.5)*1.3+vec3(1.8,.35,.16)*tail2)*pow_*mix(.35,1.,front);
  c+=env(reflect(-V,N))*(.10+.75*f);
  if(draw<1.){ float q=vUvw.x/len; c+=vec3(5.,2.2,1.4)*smoothstep(draw-.03,draw,q); }
  gl_FragColor=vec4(c,1.); }` });

/* ───────── tube-digit builder: turtle path → grooved ribbon profile ───────── */
function turtle(x, y, deg) {
  const P = [[x, y]]; let h = deg * Math.PI / 180;
  const o = {
    P, f(d) { const n = Math.max(2, Math.ceil(d / .08)); for (let i = 1; i <= n; i++) P.push([x + Math.cos(h) * d * i / n, y + Math.sin(h) * d * i / n]); [x, y] = P.at(-1); return o; },
    a(deg, r) { const s = Math.sign(deg), cx = x - Math.sin(h) * r * s, cy = y + Math.cos(h) * r * s, A = deg * Math.PI / 180, n = Math.ceil(Math.abs(deg) / 3); const h0 = h;
      for (let i = 1; i <= n; i++) { h = h0 + A * i / n; P.push([cx + Math.sin(h) * r * s, cy - Math.cos(h) * r * s]); } [x, y] = P.at(-1); return o; } };
  return o;
}
const PATH = {
  0: () => turtle(.68, -.02, 90).f(.84).a(180, .68).f(1.64).a(180, .68).f(.80),
  2: () => turtle(-.70, .62, 90).f(.14).a(-180, .70).f(.02).a(-42, .70).f(1.16).a(132, .32).f(1.0),
  6: () => turtle(.55, 1.52, 236).f(1.16).a(64, .72).a(180, .72).a(64, .72),
  7: () => turtle(-.74, 1.20, 0).f(1.0).a(-126, .34).f(.50).a(36, .6).f(1.22),
  3: () => turtle(-.95, 1.32, 0).f(1.12).a(-136, .42).f(.42).a(136, .42).f(.20).a(-180, .66).f(1.05),
};
const HW = .31, DEP = .62;
const PROF = [[-1, -DEP, 0], [-1, -.05, 0], [-.93, 0, 1], [-.42, 0, 1], [-.36, -.04, 1], [-.33, -.24, 0], [.33, -.24, .25], [.36, -.04, 0], [.42, 0, 1], [.93, 0, 1], [1, -.05, 1], [1, -DEP, 0], [-1, -DEP, 0]];
function sweep(path, hw = HW) {
  const P = path, n = P.length, L = [0]; for (let i = 1; i < n; i++) L.push(L[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]));
  const Nn = P.map((_, i) => { const a = P[Math.max(0, i - 1)], b = P[Math.min(n - 1, i + 1)], d = Math.hypot(b[0] - a[0], b[1] - a[1]); return [-(b[1] - a[1]) / d, (b[0] - a[0]) / d]; });
  const pos = [], nor = [], uvw = [], idx = [];
  for (let k = 0; k < PROF.length - 1; k++) {
    const [v0, z0, f0] = PROF[k], [v1, z1] = PROF[k + 1]; let nv = -(z1 - z0), nz = (v1 - v0) * hw; const m = Math.hypot(nv, nz); nv /= m; nz /= m;
    const front = nz > .5 && k < PROF.length - 2 ? (z0 > -.2 ? 1 : .3) : Math.abs(nz) > .2 && k < PROF.length - 2 ? .9 : 0, base = pos.length / 3;
    for (let i = 0; i < n; i++) for (const [v, z] of [[v0, z0], [v1, z1]]) {
      pos.push(P[i][0] + Nn[i][0] * v * hw, P[i][1] + Nn[i][1] * v * hw, z + DEP / 2); nor.push(Nn[i][0] * nv, Nn[i][1] * nv, nz);
      uvw.push(L[i], front > .5 ? (v > 0 ? (v - .675) / .32 : (v + .675) / .32) : 0, front);
    }
    for (let i = 0; i < n - 1; i++) { const a = base + i * 2; idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); }
  }
  for (const e of [0, n - 1]) { // caps
    const poly = PROF.slice(0, -1).map(([v, z]) => new THREE.Vector2(v * hw, z)), tri = THREE.ShapeUtils.triangulateShape(poly, []), base = pos.length / 3, s = e ? 1 : -1, T = [Nn[e][1] * s, -Nn[e][0] * s];
    poly.forEach(p => { pos.push(P[e][0] + Nn[e][0] * p.x, P[e][1] + Nn[e][1] * p.x, p.y + DEP / 2); nor.push(T[0], T[1], 0); uvw.push(L[e], 0, .5); });
    tri.forEach(f => idx.push(...f.map(i => i + base)));
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute('uvw', new THREE.Float32BufferAttribute(uvw, 3)); g.setIndex(idx);
  g.userData.len = L.at(-1); return g;
}
const geos = {}; const tube = (d, seed) => { const g = geos[d] ??= sweep(PATH[d]().P); return new THREE.Mesh(g, neonMat(g.userData.len, seed)); };
function year(a) { // 2×2 block
  const g = new THREE.Group(); g.digits = [...a].map((c, i) => { const m = tube(c, i * .29); m.scale.setScalar(1.36); m.position.set(i % 2 ? 1.62 : -1.52, i < 2 ? 2.28 : -2.28, 0); m.home = m.position.clone(); g.add(m); return m; }); return g;
}

/* ───────── scene furniture ───────── */
const mkScene = () => { const s = new THREE.Scene(); s.cam = new THREE.PerspectiveCamera(40, W / H, .1, 200); s.cam.position.z = 22; return s; };
const FS = `varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,.9999,1.); }`;
function backdrop(scene, cy = .42, gain = 1) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ depthWrite: false, depthTest: false, uniforms: { c: { value: new THREE.Vector2(.5, cy) }, g: { value: gain }, t: { value: 0 } }, vertexShader: FS, fragmentShader: `
varying vec2 vUv; uniform vec2 c; uniform float g; void main(){ vec2 d=(vUv-c)*vec2(.85,1.25); float r=exp(-dot(d,d)*5.); gl_FragColor=vec4(vec3(.007,.005,.007)+vec3(.135,.006,.012)*r*g,1.);}` }));
  m.frustumCulled = false; m.renderOrder = -10; scene.add(m); return m.material.uniforms;
}
function dust(scene, n, seed, o = {}) { // bokeh + sparks; analytic motion
  const r = rng(seed), p = [], d = [], g = new THREE.BufferGeometry();
  for (let i = 0; i < n; i++) { p.push((r() - .5) * 20, (r() - .5) * 30, -12 + r() * 26); d.push(r(), r(), r(), r()); }
  g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('d', new THREE.Float32BufferAttribute(d, 4));
  const m = new THREE.Points(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { t: { value: 0 }, g: { value: o.gain ?? 1 } }, vertexShader: `
attribute vec4 d; uniform float t; varying vec4 vd; varying float vb; void main(){ vec3 p=position; p.y=mod(p.y+15.+t*(.3+d.x*.9),30.)-15.; p.x+=sin(t*.7+d.y*6.28)*.6; vec4 m=modelViewMatrix*vec4(p,1.);
 float b=abs(p.z)/14.; vb=b; vd=d; gl_Position=projectionMatrix*m; gl_PointSize=(3.+d.z*5.+b*b*46.)*(22./-m.z)*.8; }`, fragmentShader: `
varying vec4 vd; varying float vb; uniform float g,t; void main(){ float r=length(gl_PointCoord-.5)*2.; float a=smoothstep(1.,mix(.1,.8,vb),r)*mix(1.1,.07,smoothstep(0.,.55,vb))*(.5+.5*sin(t*3.+vd.w*6.28)); gl_FragColor=vec4(mix(vec3(1.,.09,.07),vec3(1.,.55,.42),vd.w*vd.w)*a*g,1.);}` }));
  m.frustumCulled = false; scene.add(m); return m.material.uniforms;
}
function ribbon(scene, o) {
  const g = new THREE.PlaneGeometry(1, 1, 260, 24);
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { t: { value: 0 }, a: { value: new THREE.Vector4(...o.a) }, w: { value: o.w }, off: { value: new THREE.Vector3() }, s: { value: o.s ?? 0 }, gain: { value: 1 } }, vertexShader: `
uniform float t,w,s; uniform vec4 a; uniform vec3 off; varying vec2 q; varying vec3 vN,vP;
vec3 f(vec2 u){ float x=u.x*26.; float th=a.w+sin(x*.27+t*.55+s)*1.25+x*.09; float y=a.x+sin(x*a.z+t*.8+s)*a.y+sin(x*a.z*2.1-t*.5+s*2.)*a.y*.25; return vec3(x,y+cos(th)*u.y*w,sin(th)*u.y*w*1.3-2.2+sin(x*.35+s)*1.4); }
void main(){ vec2 u=uv-.5; q=uv; vec3 p=f(u),dx=f(u+vec2(.002,0))-p,dy=f(u+vec2(0,.02))-p; vN=normalize(mat3(modelMatrix)*cross(dx,dy)); vec4 m=modelMatrix*vec4(p+off,1.); vP=m.xyz; gl_Position=projectionMatrix*viewMatrix*m; }`, fragmentShader: `
varying vec2 q; varying vec3 vN,vP; uniform float gain; ${ENV}
void main(){ vec3 V=normalize(cameraPosition-vP),N=normalize(vN); if(dot(N,V)<0.)N=-N; float e=abs(q.y-.5)*2.; float f=1.-max(dot(N,V),0.);
 float aa=fwidth(e); vec3 c=mix(vec3(.022,.003,.004),vec3(.26,.014,.018),smoothstep(.15,.95,f));
 float sh=pow(max(dot(N,normalize(vec3(.25,.55,.8))),0.),14.); c+=vec3(.85,.16,.12)*sh*.8;
 c+=vec3(1.25,.12,.07)*smoothstep(.80,1.,e)*.45+vec3(3.,.55,.28)*smoothstep(1.-max(.035,aa*1.6),1.,e);
 gl_FragColor=vec4(c*gain,1.);}` }));
  m.frustumCulled = false; scene.add(m); return m;
}
function burst(scene, n, seed, o) { // radial firework, analytic ballistic streaks
  const r = rng(seed), g = new THREE.BufferGeometry(), p = [], d = [], e = [];
  for (let i = 0; i < n; i++) { const th = r() * 6.283, ph = Math.acos(2 * r() - 1), v = (o.shell ? .85 + r() * .15 : Math.pow(r(), .6)), k = [Math.sin(ph) * Math.cos(th) * v, Math.sin(ph) * Math.sin(th) * v, Math.cos(ph) * v], q = [r(), r()];
    for (const s of [0, 1]) { p.push(...k); d.push(...q); e.push(s); } }
  g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('d', new THREE.Float32BufferAttribute(d, 2)); g.setAttribute('e', new THREE.Float32BufferAttribute(e, 1));
  const pts = o.shell ? new THREE.Points : null;
  const mat = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { t: { value: 0 }, R: { value: o.R }, life: { value: o.life }, col: { value: new THREE.Color(...o.col) } }, vertexShader: `
attribute vec2 d; attribute float e; uniform float t,R,life; varying float al; varying float vw;
vec3 at(float s){ float k=1.-exp(-s*3.2); return position*R*k+vec3(0.,-.55*s*s,0.); }
void main(){ float s=max(t-e*.07,0.); vec3 p=at(s); float L=life*(.55+.45*d.x); al=(1.-smoothstep(L*.35,L,t))*step(0.,t)*(.55+.45*sin(t*38.+d.y*40.))*(1.-e*.9); vw=d.y; gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.); gl_PointSize=4.; }`, fragmentShader: `
uniform vec3 col; varying float al,vw; void main(){ gl_FragColor=vec4(mix(col,vec3(1.,.8,.7),vw*vw)*al*2.,1.);}` });
  const m = new THREE.LineSegments(g, mat); m.frustumCulled = false; scene.add(m); return m;
}

/* ───────── post ───────── */
const rt = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 });
const comp = new EffectComposer(gl, rt); comp.setPixelRatio(1);
const rp = new RenderPass(new THREE.Scene(), new THREE.PerspectiveCamera()); comp.addPass(rp);
const bloom = new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), .55, .7, .6); bloom.setSize(W / 2, H / 2); comp.addPass(bloom);
const fin = new ShaderPass({ uniforms: { tDiffuse: { value: null }, t: { value: 0 }, fl: { value: new THREE.Vector4(0, 0, 0, 0) }, flash: { value: 0 }, ca: { value: 0 }, zoomC: { value: new THREE.Vector2(.5, .5) } },
  vertexShader: `varying vec2 vUv; void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}`, fragmentShader: `
varying vec2 vUv; uniform sampler2D tDiffuse; uniform float t,flash,ca; uniform vec4 fl; // fl: floor point.xy (uv), angle, on
float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
vec3 S(vec2 u){ vec2 d=(u-.5)*ca; return vec3(texture2D(tDiffuse,u+d).r,texture2D(tDiffuse,u).g,texture2D(tDiffuse,u-d).b); }
void main(){ vec2 u=vUv; vec3 c;
  if(fl.w>.5){ vec2 A=vec2(.5625,1.); vec2 nrm=vec2(-sin(fl.z),cos(fl.z)),tan_=vec2(cos(fl.z),sin(fl.z)); vec2 r=(u-fl.xy)*A; float d=dot(r,nrm);
    if(d<0.){ float dd=-d; float w=(n(vec2(dot(r,tan_)*6.,dd*70./(1.+dd*2.)-t*2.6))-.5)*(.012+dd*.16)+(n(vec2(dot(r,tan_)*22.,dd*160.+t*3.))-.5)*.010;
      vec2 q=r+nrm*dd*2.+tan_*w+nrm*w*.4; c=S(q/A+fl.xy)*vec3(.52,.40,.40)*exp(-dd*4.2)+vec3(.006,.005,.006); c*=smoothstep(0.,.004,dd)*.9+.1; }
    else c=S(u); } else c=S(u);
  c=1.-exp(-c*1.55); c=pow(c,vec3(1./1.32)); c=mix(c,c*c*(3.-2.*c),.25);
  vec2 v=(vUv-.5)*vec2(.9,1.); c*=1.-smoothstep(.25,.85,length(v))*.55;
  c=mix(c,vec3(1.,.93,.90),flash); c+=(h(vUv*vec2(1080.,1920.)+fract(t)*91.)-.5)*.022; gl_FragColor=vec4(c,1.);}` }); comp.addPass(fin);
function renderGL(scene, t, o = {}) {
  rp.scene = scene; rp.camera = scene.cam; bloom.strength = o.bloom ?? .5; fin.uniforms.t.value = t; fin.uniforms.flash.value = o.flash ?? 0; fin.uniforms.ca.value = o.ca ?? .0015;
  const F = fin.uniforms.fl.value; F.set(0, 0, 0, 0);
  if (o.floor !== undefined) { const a = new THREE.Vector3(0, o.floor, 0), b = new THREE.Vector3(1, o.floor, 0); const c = scene.cam; c.updateMatrixWorld(); a.project(c); b.project(c); F.set(a.x / 2 + .5, a.y / 2 + .5, Math.atan2((b.y - a.y) * H, (b.x - a.x) * W), 1); }
  comp.render(); G.drawImage(gl.domElement, 0, 0, W, H);
}

/* ───────── Arabic kinetic type: shaped once, animated as a wave of slices (keeps letters joined) ───────── */
const cache = new Map();
const fit = (runs, size, max = 930) => { const g = X; g.direction = 'rtl'; const w = runs.reduce((a, [s, b]) => (g.font = `${b ? 800 : 250} ${size}px ${FONT}`, a + g.measureText(s).width), 0); return Math.floor(size * Math.min(1, max / w)); };
function line(runs, size, color = '#fff', glow = 'rgba(255,190,185,.75)') {
  const key = JSON.stringify([runs, size, color, glow]); if (cache.has(key)) return cache.get(key);
  const pad = Math.round(size * .5), c = canvas(10, 10); let g = c.getContext('2d'); const f = b => `${b ? 800 : 250} ${size}px ${FONT}`;
  const ws = runs.map(([s, b]) => { g.font = f(b); g.direction = 'rtl'; return g.measureText(s).width; }), w = ws.reduce((a, b) => a + b, 0);
  c.width = Math.ceil(w + pad * 2); c.height = Math.ceil(size * 1.5 + pad * 2); g = c.getContext('2d'); g.direction = 'rtl'; g.textAlign = 'right'; g.textBaseline = 'middle'; g.fillStyle = color;
  let x = pad + w; runs.forEach(([s, b], i) => { g.font = f(b); g.fillText(s, x, c.height / 2); x -= ws[i]; });
  let gc = null; if (glow) { gc = canvas(c.width, c.height); const q = gc.getContext('2d'); q.filter = `blur(${size * .22}px)`; q.globalAlpha = .55; q.drawImage(c, 0, 0); q.globalCompositeOperation = 'source-in'; q.filter = 'none'; q.globalAlpha = 1; q.fillStyle = glow; q.fillRect(0, 0, c.width, c.height); }
  const r = { c, gc, w, pad }; cache.set(key, r); return r;
}
function kinetic(g, L, cx, cy, size, t, tin, tout, { mode = 'drop', outDir = 1, spread = .32, d = .5 } = {}) {
  if (t < tin || t > tout + .6) return; const { c, gc, w, pad } = L, x0 = cx - c.width / 2, y0 = cy - c.height / 2, lh = size * 1.5;
  const all = eo((t - tin) / (d + spread), 2) * (1 - ei((t - tout) / .35, 1));
  if (gc) { g.globalAlpha = all * .8; g.drawImage(gc, x0, y0); g.globalAlpha = 1; }
  g.save();
  if (mode === 'zoom' && t < tin + .7) { // arrives from wide & blurred
    const e = eo((t - tin) / .6, 4); g.globalAlpha = eo((t - tin) / .3, 2); if (e < .97) g.filter = `blur(${(1 - e) * 16}px)`; g.translate(cx, cy); g.scale(1 + (1 - e) * .9, 1 + (1 - e) * .25); g.drawImage(c, -c.width / 2, -c.height / 2); g.restore(); return;
  }
  const still = t > tin + d + spread + .25 && t < tout; if (still) { g.drawImage(c, x0, y0); g.restore(); return; }
  g.beginPath(); g.rect(0, cy - lh * .60, W, lh * 1.24); g.clip(); const sw = 3;
  for (let x = 0; x < c.width; x += sw) { const p = cl((c.width - pad - x) / w); let y = 0;
    const a = (t - tin - p * spread) / d; if (a < 0) continue; if (a < 1.5) y = -(1 - back(a, 1.9)) * lh * 1.15;
    const b = (t - tout - p * .18) / .3; if (b > 0) y += outDir * ei(b, 2) * lh * 1.3;
    if (Math.abs(y) < lh * 1.4) g.drawImage(c, x, 0, sw, c.height, x0 + x, y0 + y, sw, c.height); }
  g.restore();
}
const TY = 1600, TS = 108;
function caption(g, o, t, a, b, opt = {}, color = '#fff', glow) { const s = fit(o.l, TS); kinetic(g, line(o.l, s, color, glow), W / 2, TY, s, t, a, b, opt);
  if (o.k) { g.save(); g.globalAlpha = eo((t - a + .08) / .35) * (1 - ramp(t, b - .05, b + .15)); g.fillStyle = color; g.font = `400 46px ${FONT}`; g.direction = 'rtl'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(o.k, W / 2, TY - 118 + (1 - eo((t - a + .08) / .4)) * 24); g.restore(); } }

/* ───────── small wordmark on top of the greeting scenes ───────── */
function header(g, t) { const a = eo((t - AT.w - .5) / .5) * (1 - ramp(t, AT.drop - .5, AT.drop - .25)) * (1 - ramp(t, 6.1, 6.25) * (1 - ramp(t, 8.8, 9.1))); if (a <= 0) return; g.save(); g.globalAlpha = a; const w = 250, h = w * iWord.height / iWord.width; g.drawImage(iWord, W / 2 - w / 2, 150 - h / 2, w, h); g.restore(); }

/* ═════════ SCENES ═════════ */
const shapes = await (await fetch('assets/shapes.json')).json(), logo = await (await fetch('assets/logo.json')).json();
const fa = [new FontFace(FONT, 'url(assets/alexandria-arabic-wght-normal.woff2)', { weight: '100 900', unicodeRange: 'U+0600-06FF,U+0750-077F,U+FB50-FDFF,U+FE70-FEFC' }), new FontFace(FONT, 'url(assets/alexandria-latin-wght-normal.woff2)', { weight: '100 900' })];
for (const f of fa) document.fonts.add(await f.load());
const [iTile, iW, iLogo, iWord] = await Promise.all(['tile', 'w-face', 'logo-tile', 'wordmark'].map(n => loadImg(`assets/${n}.png`)));
const iIcon = (() => { const c = canvas(400, 400), g = c.getContext('2d'); g.drawImage(iLogo, 0, 0, 400, 400); const d = g.getImageData(0, 0, 400, 400), p = d.data; for (let i = 0; i < p.length; i += 4) { const v = Math.max(p[i], p[i + 1], p[i + 2]) / 255; p[i] = 255 * v ** .9; p[i + 1] = 96 * v ** 1.9; p[i + 2] = 52 * v ** 2.6; } g.putImageData(d, 0, 0); return c; })();
const shapeOf = pts => new THREE.Shape(pts.map(p => new THREE.Vector2(...p)));

/* A — 2026 (0–2) and F — 2027 → logo (14–24) share a set */
function yearSet(txt, seed) {
  const s = mkScene(); s.bg = backdrop(s, .42, 1.1); s.y = year(txt); s.y.position.y = 1.3; s.add(s.y); s.du = dust(s, 260, seed);
  s.rb = [ribbon(s, { a: [3.6, .8, .30, .3], w: 2.4, s: seed }), ribbon(s, { a: [-1.2, 1.4, .33, 1.2], w: 3.1, s: seed + 2 }), ribbon(s, { a: [-6.0, .8, .30, .9], w: 1.9, s: seed + 4 })]; return s;
}
function yearTick(s, t, amp = 1) { s.y.digits.forEach((m, i) => { const u = m.material.uniforms; u.t.value = t; u.pow_.value = amp * (.75 + .65 * beat(t)); }); s.rb.forEach(r => r.material.uniforms.t.value = t); s.du.t.value = t; }
/* B — the Wateeno W built from icon tiles */
const ICONS = (() => { const c = canvas(2048, 1024), g = c.getContext('2d'); g.lineCap = g.lineJoin = 'round';
  const d = { heart(g) { g.beginPath(); g.moveTo(0, 62); g.bezierCurveTo(-110, -10, -72, -92, 0, -42); g.bezierCurveTo(72, -92, 110, -10, 0, 62); g.fill(); }, play(g) { g.beginPath(); g.moveTo(-42, -60); g.lineTo(64, 0); g.lineTo(-42, 60); g.closePath(); g.lineWidth = 16; g.fill(); g.stroke(); },
    mic(g) { g.beginPath(); g.roundRect(-27, -78, 54, 92, 27); g.fill(); g.lineWidth = 14; g.beginPath(); g.arc(0, -12, 48, .15, Math.PI - .15); g.moveTo(0, 36); g.lineTo(0, 70); g.moveTo(-28, 70); g.lineTo(28, 70); g.stroke(); }, note(g) { g.beginPath(); g.ellipse(-38, 48, 27, 21, -.3, 0, 7); g.ellipse(44, 34, 27, 21, -.3, 0, 7); g.fill(); g.lineWidth = 15; g.beginPath(); g.moveTo(-18, 46); g.lineTo(-18, -50); g.lineTo(64, -66); g.lineTo(64, 30); g.stroke(); },
    chat(g) { g.lineWidth = 17; g.beginPath(); g.arc(0, -6, 60, 2.25, 2.25 + 5.75); g.lineTo(-58, 66); g.closePath(); g.stroke(); }, wave(g) { g.lineWidth = 17; g.beginPath();[28, 60, 38, 72, 30].forEach((h, i) => { g.moveTo(-64 + i * 32, -h); g.lineTo(-64 + i * 32, h); }); g.stroke(); }, smile(g) { g.lineWidth = 15; g.beginPath(); g.arc(0, 0, 66, 0, 7); g.stroke(); g.beginPath(); g.arc(-24, -18, 9, 0, 7); g.arc(24, -18, 9, 0, 7); g.fill(); g.beginPath(); g.arc(0, 6, 34, .2, Math.PI - .2); g.stroke(); },
    four(g) { g.fillStyle = '#ff1f2b'; g.beginPath(); for (const k of shapes.gift) { k.forEach((p, i) => g[i ? 'lineTo' : 'moveTo'](p[0] * 310, -p[1] * 310)); g.closePath(); } g.fill('evenodd'); } };
  ['heart', 'play', 'mic', 'note', 'chat', 'wave', 'smile', 'four'].forEach((k, i) => { g.save(); g.translate(256 + (i % 4) * 512, 256 + (i >> 2) * 512); if (k != 'four') g.scale(2, 2); g.fillStyle = g.strokeStyle = '#fff'; d[k](g); g.restore(); }); return tex(c, false); })();
const B = mkScene(); B.bg = backdrop(B, .5, .5); { const nx = 78, ny = 104, st = .315, r = rng(5), g5 = logo.w;
  const mc = canvas(400, 400), mg = mc.getContext('2d', { willReadFrequently: true }); mg.fillStyle = '#fff'; mg.beginPath(); for (const k of g5) { k.forEach((p, i) => mg[i ? 'lineTo' : 'moveTo'](200 + p[0] * 200, 200 - p[1] * 200)); mg.closePath(); } mg.fill(); const md = mg.getImageData(0, 0, 400, 400).data, inside = (x, y) => { const px = Math.round(200 + x / 4.95 * 200), py = Math.round(200 - (y - 0.1) / 4.95 * 200); return px >= 0 && px < 400 && py >= 0 && py < 400 && md[(py * 400 + px) * 4] > 128; };
  let cells = []; for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const x = (i - nx / 2) * st, y = (j - ny / 2) * st; cells.push({ x, y, on: inside(x, y) }); }
  B.target = cells.filter(c => c.on && [[1, 0], [-1, 0], [0, 1], [0, -1]].every(([a, b]) => inside(c.x + st * 2 * a, c.y + st * 2 * b))).sort((a, b) => (a.x ** 2 + (a.y + .6) ** 2) - (b.x ** 2 + (b.y + .6) ** 2))[0];
  const free = 130; for (let i = 0; i < free; i++) cells.push({ x: (r() - .5) * 17, y: (r() - .5) * 26, z: 1 + r() * 9, on: 1, fly: 1 });
  const g = new RoundedBoxGeometry(st * .93, st * .93, .5, 2, .04), I = new THREE.InstancedMesh(g, null, cells.length), a = [], b = [];
  cells.forEach(c => { a.push(c.x, c.y, c.z ?? 0, c.on ? 1 : 0); b.push(c === B.target ? 7 : Math.floor(r() * 7), r(), c.fly ? 1 : 0, r()); });
  g.setAttribute('A', new THREE.InstancedBufferAttribute(new Float32Array(a), 4)); g.setAttribute('B', new THREE.InstancedBufferAttribute(new Float32Array(b), 4)); const m = new THREE.Matrix4(); cells.forEach((_, i) => I.setMatrixAt(i, m));
  I.material = new THREE.ShaderMaterial({ uniforms: { t: { value: 0 }, grow: { value: 0 }, ic: { value: ICONS }, st: { value: st }, dim: { value: 1 }, hot: { value: 1 } }, vertexShader: `
attribute vec4 A,B; uniform float t,grow,st; varying vec3 vN,vP,vL; varying float on,ico,rn; 
mat3 rx(float a){float c=cos(a),s=sin(a);return mat3(1,0,0,0,c,s,0,-s,c);} mat3 ry(float a){float c=cos(a),s=sin(a);return mat3(c,0,-s,0,1,0,s,0,c);}
void main(){ vec3 p=position,n=normal; vL=p; rn=B.y; ico=B.x; vec3 o=A.xyz; on=A.w;
 if(B.z>.5){ mat3 R=rx(t*(1.+B.y*2.)+B.y*6.)*ry(t*1.3+B.w*6.); float k=.35+B.w*.35; p=R*p*k; p.z*=1.; n=R*n; o.y=mod(o.y+13.+t*(1.+B.y*2.),26.)-13.; }
 else { float d=distance(A.xy,vec2(.0,.4)); float w=clamp((grow*9.-d)/1.6,0.,1.); w=w*w*(3.-2.*w); on=A.w*w; float rel=sin(A.x*.55+t*.9)*cos(A.y*.35-t*.5)*.35+(B.y-.5)*.28; rel+=.5*smoothstep(1.2,0.,abs(A.x-A.y*.12+2.5+sin(t*.5)*3.)); o.z=mix(rel-1.1,(B.y-.5)*.16+.5*(1.-w)*3.,on); if(ico>6.5)o.z-=.14*on; }
 vec4 w=modelMatrix*vec4(p+o,1.); vP=w.xyz; vN=mat3(modelMatrix)*n; gl_Position=projectionMatrix*viewMatrix*w; }`, fragmentShader: `
uniform sampler2D ic; uniform float st,dim,hot; varying vec3 vN,vP,vL; varying float on,ico,rn; ${ENV}
void main(){ vec3 N=normalize(vN),V=normalize(cameraPosition-vP); vec2 q=vL.xy/(st*.93)+.5; float fr=step(.24,vL.z); vec2 e=abs(q-.5)*2.; float ed=smoothstep(.72,1.,max(e.x,e.y));
 vec2 iq=vec2(mod(ico,4.),1.-floor(ico/4.)); vec4 tx=texture2D(ic,(iq+clamp(q,.01,.99))*vec2(.25,.5)); float four=step(6.5,ico);
 float li=max(dot(N,normalize(vec3(.3,.7,.6))),0.); vec3 dk=vec3(.030,.018,.020)*(.35+li*1.1)+env(reflect(-V,N))*.035+vec3(.06,.05,.05)*smoothstep(-.9,-.2,vP.z)*fr*li;
 vec3 rd=mix(vec3(.95,.035,.05),vec3(1.05,.10,.07),q.y)*(.55+.6*li)+vec3(1.5,.32,.16)*ed*.8*fr; rd=mix(rd*.55,rd,fr); rd+=vec3(1.9,1.75,1.7)*tx.a*fr;
 vec3 f4=vec3(.05,.004,.007)+vec3(.35,.03,.03)*ed*.5+vec3(1.3,.03,.05)*tx.a*fr; rd=mix(rd,f4,four); rd+=env(reflect(-V,N))*.06;
 gl_FragColor=vec4(mix(dk,rd*hot,on)*mix(1.,dim,1.-four),1.);}` });
  I.frustumCulled = false; B.add(I); B.I = I; B.du = dust(B, 120, 9, { gain: .7 }); }
function drawB(t) { const u = hold(t - AT.w), U = B.I.material.uniforms, z = ei((u - 1.3) / .68, 2.6), T = B.target; U.t.value = t; U.grow.value = .12 + eo(u / .9, 2) * 1.1; U.hot.value = .85 + .25 * beat(t); B.du.t.value = t;
  const sx = Math.sin(u * 1.1) * 1.6, rot = eo(u / .9); B.cam.position.set(mix(mix(-7, sx, rot), T.x, z), mix(mix(-9, -2 + u * .6, rot), T.y, z), Math.exp(mix(Math.log(23), Math.log(.98), z))); B.cam.up.set(mix(mix(-.25, .03, rot), 0, z), 1, 0); B.cam.near = .02; B.cam.updateProjectionMatrix(); B.cam.lookAt(mix(0, T.x, z), mix(-1.5, T.y, z), 0); U.dim.value = 1 - .6 * ramp(u, 1.8, 2);
  renderGL(B, t, { bloom: .42 * (1 - z * .55) }); }

/* C — neon gift tunnel inside the app screen */
const C = mkScene(); C.bg = backdrop(C, .5, 1.5); { const s4 = 6.0, cs = shapes.gift.map(k => k.map(p => [p[0] * s4, p[1] * s4])); const area = k => k.reduce((a, p, i) => { const q = k[(i + 1) % k.length]; return a + p[0] * q[1] - q[0] * p[1]; }, 0); cs.sort((a, b) => Math.abs(area(b)) - Math.abs(area(a)));
  const pw = 6.9, ph = 11.6, sh = new THREE.Shape(), rr = (x, y, w, h, r) => { sh.moveTo(x + r, y); sh.lineTo(x + w - r, y); sh.absarc(x + w - r, y + r, r, -Math.PI / 2, 0); sh.lineTo(x + w, y + h - r); sh.absarc(x + w - r, y + h - r, r, 0, Math.PI / 2); sh.lineTo(x + r, y + h); sh.absarc(x + r, y + h - r, r, Math.PI / 2, Math.PI); sh.lineTo(x, y + r); sh.absarc(x + r, y + r, r, Math.PI, 1.5 * Math.PI); }; rr(-pw / 2, -ph / 2, pw, ph, .75);
  sh.holes.push(new THREE.Path(cs[0].map(p => new THREE.Vector2(...p))));
  const sc = canvas(1024, Math.round(1024 * ph / pw)), g = sc.getContext('2d'), SH = sc.height; g.fillStyle = '#0b0809'; g.fillRect(0, 0, 1024, SH); const gr = g.createRadialGradient(512, SH * .5, 50, 512, SH * .5, 800); gr.addColorStop(0, '#2a0c10'); gr.addColorStop(1, '#0c090a'); g.fillStyle = gr; g.fillRect(0, 0, 1024, SH);
  g.strokeStyle = '#a9a2a4'; g.lineWidth = 4; g.beginPath(); g.roundRect(14, 14, 996, SH - 28, 98); g.stroke(); g.fillStyle = '#000'; g.beginPath(); g.roundRect(392, 44, 240, 52, 26); g.fill(); g.drawImage(iIcon, 66, 118, 110, 110); g.drawImage(iWord, 192, 142, 300, 300 * iWord.height / iWord.width);
  g.lineWidth = 5; g.strokeStyle = '#8d8487'; g.beginPath(); g.arc(900, 168, 24, 0, 7); g.moveTo(918, 186); g.lineTo(938, 206); g.stroke(); g.lineWidth = 3; g.beginPath(); g.roundRect(60, 262, 904, SH - 540, 46); g.stroke(); g.fillStyle = '#6d6366'; [[90, 300], [90, 190]].forEach(([x, w], i) => { g.beginPath(); g.roundRect(x, SH - 240 + i * 34, w, 14, 7); g.fill(); });
  g.fillStyle = '#857b7e'; ['heart'].forEach(() => { }); for (let i = 0; i < 5; i++) { g.beginPath(); if (i == 2) { g.fillStyle = '#ff4a28'; g.roundRect(462, SH - 142, 100, 76, 26); } else { g.fillStyle = '#857b7e'; g.roundRect(120 + i * 184, SH - 126, 48, 44, 15); } g.fill(); } g.strokeStyle = '#fff'; g.lineWidth = 7; g.beginPath(); g.moveTo(512, SH - 122); g.lineTo(512, SH - 86); g.moveTo(494, SH - 104); g.lineTo(530, SH - 104); g.stroke();
  const pt = tex(sc), P = new THREE.Group(); const pg = new THREE.ShapeGeometry([sh, ...cs.slice(1).map(shapeOf)], 24), pa = pg.attributes.position, uv = []; for (let i = 0; i < pa.count; i++) uv.push(pa.getX(i) / pw + .5, pa.getY(i) / ph + .5); pg.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); P.add(new THREE.Mesh(pg, new THREE.MeshBasicMaterial({ map: pt, side: 2 })));
  const rim = new THREE.Mesh(new THREE.ExtrudeGeometry(new THREE.Shape(sh.getPoints(20)), { depth: .35, bevelEnabled: false }), [new THREE.MeshBasicMaterial({ visible: false }), new THREE.MeshBasicMaterial({ color: new THREE.Color(.22, .05, .06), side: THREE.DoubleSide })]); rim.position.z = -.36; rim.scale.set(1.012, 1.007, 1);
  const D = 46, pos = [], u3 = []; for (const k of cs) { let l = 0; for (let i = 0; i < k.length; i++) { const a = k[i], b = k[(i + 1) % k.length]; for (const [q, z] of [[a, 0], [b, 0], [b, 1], [a, 0], [b, 1], [a, 1]]) { pos.push(q[0], q[1], -z * D); u3.push(0, 0, z * D); } } }
  const tg = new THREE.BufferGeometry(); tg.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); tg.setAttribute('uvw', new THREE.Float32BufferAttribute(u3, 3)); tg.setAttribute('uv', new THREE.Float32BufferAttribute(new Array(pos.length / 3 * 2).fill(0), 2)); tg.computeVertexNormals();
  C.tm = new THREE.ShaderMaterial({ side: 2, uniforms: { t: { value: 0 }, flat_: { value: 0 }, step_: { value: .8 }, inv: { value: new THREE.Matrix4() }, p: { value: 1 } }, vertexShader: VS, fragmentShader: `
varying vec3 vUvw,vP,vN; uniform float t,flat_,step_,p; uniform mat4 inv; void main(){ vec3 lc=(inv*vec4(cameraPosition,1.)).xyz,lp=(inv*vec4(vP,1.)).xyz; if(lc.z>0.){ vec2 h=mix(lc,lp,lc.z/(lc.z-lp.z)).xy; if(length(max(abs(h)-vec2(2.68,5.03),0.))>.72) discard; } float z=vUvw.z; float k=z/step_; float f=fract(k); float aa=fwidth(k); float w=.07; float ln=1.-smoothstep(w,w+max(aa*1.2,.03),f); ln=mix(ln,w*2.,smoothstep(.5,1.6,aa)); float far=exp(-z*.07); float pulse=.75+.6*pow(.5+.5*sin(k*.9-t*9.),4.);
 vec3 c=mix(vec3(.62,.012,.028),vec3(.16,.003,.010),f)*(.6+.4*abs(normalize(vN).y)); c+=vec3(2.6,.50,.22)*ln*pulse*p; c=mix(vec3(.90,.012,.03),c,far); c=mix(c,vec3(1.62,.030,.055),flat_); gl_FragColor=vec4(c,1.);}` });
  P.add(new THREE.Mesh(tg, C.tm), rim); const end = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), new THREE.ShaderMaterial({ vertexShader: VS, uniforms: { inv: C.tm.uniforms.inv }, fragmentShader: `varying vec3 vP; uniform mat4 inv; void main(){ vec3 lc=(inv*vec4(cameraPosition,1.)).xyz,lp=(inv*vec4(vP,1.)).xyz; if(lc.z>0.){ vec2 h=mix(lc,lp,lc.z/(lc.z-lp.z)).xy; if(length(max(abs(h)-vec2(2.68,5.03),0.))>.72) discard; } gl_FragColor=vec4(1.62,.030,.055,1.); }` })); end.position.z = -D; 
  const lp = []; for (const k of cs) { const v = k.map(p => new THREE.Vector3(p[0], p[1], .02)); const t = new THREE.CurvePath(); v.forEach((a, i) => t.add(new THREE.LineCurve3(a, v[(i + 1) % v.length]))); const pts = []; v.forEach((a, i) => { const b = v[(i + 1) % v.length], n = Math.max(1, Math.round(a.distanceTo(b) / .12)); for (let j = 0; j < n; j++) pts.push(a.clone().lerp(b, j / n)); }); P.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts, true, 'catmullrom', 0), pts.length * 2, .055, 8, true), C.lm = new THREE.MeshBasicMaterial({ color: new THREE.Color(3.4, .95, .5) }))); }
  P.add(end); C.end = end; P.position.y = 1.35; C.add(P); C.P = P; C.du = dust(C, 90, 12, { gain: .6 }); }
function drawC(t) { const u = hold(t - AT.gift), e = eo(u / .55), z = ei((u - 1.05) / .95, 2.2); C.tm.uniforms.t.value = t; C.tm.uniforms.p.value = .8 + .5 * beat(t); C.tm.uniforms.flat_.value = ramp(u, 1.72, 1.97); C.du.t.value = t;
  C.P.scale.setScalar(mix(.45, .86, back(u / .6, 1.2))); C.P.rotation.y = mix(-.05, mix(-.28, .42, eio((u - .1) / 1.2)), e) * (1 - eio((u - 1.0) / .5)); C.P.rotation.x = .05 * Math.sin(u * 2) * (1 - z);
  C.P.updateMatrixWorld(); C.tm.uniforms.inv.value.copy(C.P.matrixWorld).invert(); const tx = 1.22, ty = .05; C.cam.near = .02; C.cam.updateProjectionMatrix(); C.cam.position.set(tx * eio((u - .95) / .5), ty * eio((u - .95) / .5), mix(22, -36, z)); C.cam.rotation.set(0, 0, -ei((u - 1.2) / .8, 2) * .9); renderGL(C, t, { bloom: .5 * (1 - ramp(u, 1.6, 1.95)) }); }

/* D — flat star drawn by a waveform, pure 2D */
const P3 = (() => { const k = shapes.star[0], i0 = k.reduce((b, v, i) => v[1] > k[b][1] ? i : b, 0), loop = [...k.slice(i0), ...k.slice(0, i0)], s = 735, p = []; loop.forEach((a, i) => { const b = loop[(i + 1) % loop.length], n = Math.max(1, Math.round(Math.hypot(b[0] - a[0], b[1] - a[1]) / .012)); for (let j = 0; j < n; j++) p.push([mix(a[0], b[0], j / n), mix(a[1], b[1], j / n)]); }); p.push(p[0], p[1], p[2]); const q = p.map(([x, y]) => [x * s, -y * s]), L = [0]; for (let i = 1; i < q.length; i++) L.push(L[i - 1] + Math.hypot(q[i][0] - q[i - 1][0], q[i][1] - q[i - 1][1])); return { q, L, len: L.at(-1), at(d) { let i = 1; while (i < L.length - 1 && L[i] < d) i++; const k = cl((d - L[i - 1]) / (L[i] - L[i - 1])); const a = q[i - 1], b = q[i], m = Math.hypot(b[0] - a[0], b[1] - a[1]); return [mix(a[0], b[0], k), mix(a[1], b[1], k), (b[0] - a[0]) / m, (b[1] - a[1]) / m]; } }; })();
const BGW = (() => { const c = canvas(1600, 2400), g = c.getContext('2d'); g.strokeStyle = '#ff1a28'; g.lineWidth = 2; g.direction = 'rtl'; g.textAlign = 'right'; const r = rng(4); for (let j = 0; j < 10; j++) { let x = 1600 + r() * 200; g.font = `900 ${150}px ${FONT}`; for (let i = 0; i < 5; i++) { const w = COPY.bgWords[(i + j * 2) % 6]; g.strokeText(w, x, 190 + j * 240); x -= g.measureText(w).width + 70; } } return c; })();
function drawD(t) { const u = hold(t - AT.star), g = G, red = '#ee0d1c'; const inv = ei((u - 1.0) / .38, 1.6), z = ei((u - 1.42) / .58, 2.4), pd = eio((u - .08) / .85) * P3.len; const cam = () => { g.translate(W / 2, 815); g.rotate(-.05 * (1 - eo(u / .9)) + z * .30); const k = mix(1, 7.5, z) * mix(1.05, 1, eo(u / 1.2)); g.scale(k, k); g.translate(0, z * -20); };
  const look = (bg, fg, line, dark) => { g.fillStyle = bg; g.fillRect(0, 0, W, H); if (!dark) { g.save(); g.globalAlpha = .55; g.translate(W / 2, H / 2); const k = 1 + z * 2; g.scale(k, k); g.rotate(-.06); g.globalAlpha = .26; g.drawImage(BGW, -800 + (u - 1) * 90, -1200); g.restore(); } else { g.fillStyle = 'rgba(0,0,0,.07)'; for (let i = 0; i < 9; i++) g.fillRect(i * 135, 0, 2, H); for (let i = 0; i < 15; i++) g.fillRect(0, i * 135, W, 2); }
    g.save(); cam(); const trace = d => { g.beginPath(); P3.q.forEach((p, i) => { if (P3.L[i] <= d || i < 1) g[i ? 'lineTo' : 'moveTo'](...p); }); const e = P3.at(d); if (d > 0) g.lineTo(e[0], e[1]); };
    if (dark) { const o = eo(u / .5) * .22; g.strokeStyle = '#000'; g.globalAlpha = o; g.lineWidth = 2; for (const off of [-75, -27, 27, 75]) { g.beginPath(); P3.q.forEach((p, i) => { const a = P3.q[Math.max(0, i - 1)], b = P3.q[Math.min(P3.q.length - 1, i + 1)], m = Math.hypot(b[0] - a[0], b[1] - a[1]); g[i ? 'lineTo' : 'moveTo'](p[0] - (b[1] - a[1]) / m * off, p[1] + (b[0] - a[0]) / m * off); }); g.stroke(); } g.globalAlpha = 1; }
    g.lineJoin = 'round'; g.lineCap = 'butt'; if (pd > 2) { trace(pd); g.strokeStyle = fg; g.lineWidth = 150; g.stroke(); g.strokeStyle = bg; g.lineWidth = 54; g.stroke(); }
    // audio waveform riding the groove
    const wa = 1 - ramp(u, 1.45, 1.6); g.strokeStyle = line; g.lineWidth = 7; g.lineCap = 'round'; g.globalAlpha = wa; for (let d = 22; d < Math.min(pd, P3.len - 14) - 10; d += 19) { const p = P3.at(d), a = (5 + 19 * Math.abs(Math.sin(d * .031 + t * 9) * Math.sin(d * .011 - t * 5))) * eo((pd - d) / 160); g.beginPath(); g.moveTo(p[0] - p[3] * a, p[1] + p[2] * a); g.lineTo(p[0] + p[3] * a, p[1] - p[2] * a); g.stroke(); } g.globalAlpha = 1;
    if (u < 1.05) { const p = P3.at(pd), s = 1 + .25 * beat(t, .25); g.fillStyle = 'rgba(255,255,255,.28)'; g.beginPath(); g.arc(p[0], p[1], 52 * s, 0, 7); g.fill(); g.strokeStyle = '#fff'; g.lineWidth = 4; g.stroke(); g.fillStyle = '#fff'; g.beginPath(); g.arc(p[0], p[1], 22 * (1 - ramp(u, .95, 1.03) * .9), 0, 7); g.fill(); } g.restore();
    caption(g, COPY.star, t, AT.star + .15, AT.star + 1.98, {}, dark ? '#000' : '#fff', dark ? null : 'rgba(255,190,185,.5)'); header(g, t); };
  look(red, '#000', '#fff', true);
  if (inv > 0) { const e = P3.at(P3.len); g.save(); g.beginPath(); g.arc(W / 2 + e[0], 815 + e[1], inv * 2000, 0, 7); g.clip(); look('#050304', red, '#fff', false); g.restore(); } }

/* E — liquid heart: 2-D distance field inflated to chrome */
const sdf = new THREE.DataTexture(new Float32Array(await (await fetch('assets/sdf-heart.bin')).arrayBuffer()), 320, 480, THREE.RedFormat, THREE.FloatType); sdf.minFilter = sdf.magFilter = THREE.LinearFilter; sdf.needsUpdate = true; gl.getContext().getExtension('OES_texture_float_linear');
const E = mkScene(); E.bg = backdrop(E, .55, 1.25); E.du = dust(E, 220, 21); const ND = 9; E.m = new THREE.ShaderMaterial({ transparent: true, depthTest: false, uniforms: { s: { value: sdf }, t: { value: 0 }, form: { value: 0 }, wob: { value: 1 }, d: { value: Array.from({ length: ND }, () => new THREE.Vector3()) }, pz: { value: 1 } }, vertexShader: `varying vec2 vUv; void main(){vUv=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`, fragmentShader: `
varying vec2 vUv; uniform sampler2D s; uniform float t,form,wob,pz; uniform vec3 d[${ND}]; ${ENV}
float smin(float a,float b,float k){float h=max(k-abs(a-b),0.)/k;return min(a,b)-h*h*k*.25;}
float F(vec2 p){ vec2 q=p+wob*.05*vec2(sin(p.y*7.+t*5.),cos(p.x*8.-t*4.)); vec2 uv=vec2(q.x/1.3333+.5,q.y*.5+.5); float g=texture2D(s,clamp(uv,.003,.997)).r; vec2 o=max(abs(uv-.5)-.497,0.); g+=length(o)*1.3; g+=(1.-form)*.22+wob*.035*sin(p.x*9.+p.y*6.+t*6.); g=mix(.6,g,step(.001,form));
 for(int i=0;i<${ND};i++) if(d[i].z>.001) g=smin(g,length(p-d[i].xy)-d[i].z,.11); return g; }
float Z(float g){ float w=.085; float x=clamp(-g/w,0.,1.); return sqrt(1.-(1.-x)*(1.-x))*w; }
void main(){ vec2 p=(vUv-.5)*vec2(2.,2.9); float g=F(p); float aa=fwidth(g); float glow=exp(-max(g,0.)*9.); float a=smoothstep(aa,-aa,g); vec3 c=vec3(0);
 if(a>0.){ float e=.006; float hx=Z(F(p+vec2(e,0)))-Z(F(p-vec2(e,0))),hy=Z(F(p+vec2(0,e)))-Z(F(p-vec2(0,e))); 
  vec2 rp=.012*vec2(sin(p.y*11.+t*3.)+sin(p.x*7.-t*2.),cos(p.x*9.+t*2.5)+cos(p.y*6.+t*3.)); vec3 N=normalize(vec3(-hx/(2.*e)*1.0+rp.x*6.,-hy/(2.*e)*1.0+rp.y*6.,1.)); vec3 R=reflect(vec3(0,0,-1),N); float f=pow(1.-N.z,1.6);
  float sw=smoothstep(.12,.0,abs(N.x*1.5+N.y*.9+p.x*.5+p.y*.45-1.1+fract(t*.5)*2.6-.9)-.10);
  c=mix(vec3(.10,.006,.010),vec3(.36,.016,.022),p.y*.5+.5)+env(R)*(.35+.9*f); c+=vec3(1.25,1.05,1.02)*sw*.85; c+=vec3(2.2,.22,.14)*pow(f,2.)*.9*smoothstep(-.2,.7,N.x-N.y*.4); c+=vec3(.9,.10,.07)*smoothstep(-.03,0.,g)*.6; }
 gl_FragColor=vec4(c*a+vec3(.55,.014,.022)*glow*(1.-a)*.75*(pz),max(a,glow*(1.-a)*.5)); }` }); E.q = new THREE.Mesh(new THREE.PlaneGeometry(13.3 * .92, 19.3 * .92), E.m); E.q.position.y = 1.6; E.add(E.q);
function drawE(t) { const u = hold(t - AT.heart), U = E.m.uniforms, o = ei((u - 1.72) / .3, 2); U.t.value = t; U.form.value = eo((u - .28) / .75, 3) * (1 - o * .95) * (u > .28 ? 1 : 0); U.wob.value = mix(1.1, .07, eo((u - .3) / .9, 2)) + o * 2; U.pz.value = .8 + .5 * beat(t); E.du.t.value = t;
  const home = [[-.34, .28], [.34, .28], [0, .1], [-.2, -.02], [.2, -.02], [0, -.3], [-.38, .1], [.6, -.25], [-.6, -.3]]; U.d.value.forEach((v, i) => { const [hx, hy] = home[i], a = i * 2.4, orbit = i > 6, far = (1 - eo((u - i * .02) / .7, 2)) * .55; const r = back((u - .02 - i * .025) / .35) * (.055 + .03 * Math.sin(i * 5)) * (orbit ? .55 : 1 - .75 * eo((u - .55) / .4)); v.set(hx + Math.cos(a) * far + (orbit ? Math.sin(t * 2.3 + i) * .06 : 0), hy + Math.sin(a) * far + (orbit ? Math.cos(t * 1.9 + i) * .08 : 0), Math.max(0, r) * (1 - ramp(u, 1.85, 2))); });
  E.q.rotation.y = .25 * Math.sin(u * 1.6 - .6); E.q.scale.setScalar(1 + o * .3); renderGL(E, t, { bloom: .42 });
}

/* K — crown on a wet stage, then the flash back to 2027 */
const K = mkScene(); K.bg = backdrop(K, .62, 1.0); K.du = dust(K, 240, 31); const FL = -2.75; {
  const c = canvas(2048, 256), g = c.getContext('2d'); g.fillStyle = '#d80a18'; g.fillRect(0, 0, 2048, 256); g.font = `900 176px ${FONT}`; g.textBaseline = 'middle'; g.textAlign = 'left'; g.direction = 'ltr'; g.fillStyle = '#fff'; 
  let x = 20; for (const s of ['وتينو', '•', 'WATEENO', '•']) { g.direction = s == 'وتينو' ? 'rtl' : 'ltr'; g.textAlign = 'left'; g.fillText(s, x, 134); x += g.measureText(s).width + 46; } const used = x; const c2 = canvas(2048, 256); c2.getContext('2d').drawImage(c, 0, 0, used, 256, 0, 0, 2048, 256); const T1 = tex(c2, false); T1.wrapS = T1.wrapT = THREE.RepeatWrapping; T1.generateMipmaps = true;
  const S = 5.1, geo = new THREE.ExtrudeGeometry(shapeOf(shapes.crown[0].map(p => [p[0] * S, p[1] * S])), { depth: 1.5, bevelEnabled: true, bevelSize: .05, bevelThickness: .05, bevelSegments: 3 }); geo.translate(0, 0, -.75); geo.setAttribute('uvw', new THREE.Float32BufferAttribute(new Float32Array(geo.attributes.position.array), 3));
  K.m1 = new THREE.ShaderMaterial({ uniforms: { t: { value: 0 }, m: { value: T1 }, asp: { value: used / 256 }, p: { value: 1 } }, vertexShader: VS, fragmentShader: `
varying vec3 vUvw,vN,vP; uniform sampler2D m; uniform float t,asp,p; ${ENV} void main(){ vec3 N=normalize(vN),V=normalize(cameraPosition-vP); float fr=step(.74,vUvw.z); vec2 q=mix(vec2(vUvw.x-vUvw.z,vUvw.y),vUvw.xy,fr); float row=floor(q.y/1.16+.5); float fy=q.y/1.16+.5-row; 
 float a=texture2D(m,vec2(q.x/(1.16*asp)+t*.22*(mod(row,2.)<.5?1.:-1.)+row*.37,fy)).g; vec3 c=mix(vec3(.50,.010,.020),vec3(1.5,.62,.52)*p,smoothstep(.15,.8,a)); c*=.35+.75*max(dot(N,normalize(vec3(-.5,.5,.9))),0.); float f=pow(1.-max(dot(N,V),0.),3.); c+=env(reflect(-V,N))*(.07+.5*f); gl_FragColor=vec4(c,1.);}` });
  K.one = new THREE.Mesh(geo, K.m1); K.one.position.y = FL + S / 2 + .05; K.zc = K.one.position.y; K.add(K.one);
  K.beams = new THREE.Group(); const r = rng(8); for (let i = 0; i < 9; i++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 17).translate(0, 8.5, 0), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: 2, uniforms: { a: { value: 1 } }, vertexShader: `varying vec2 vUv;void main(){vUv=uv;vec3 p=position;p.x*=.10+uv.y*.9;gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);}`, fragmentShader: `varying vec2 vUv;uniform float a;void main(){float x=abs(vUv.x-.5)*2.;float k=pow(1.-x,1.5)*exp(-vUv.y*2.6);gl_FragColor=vec4((vec3(.75,.085,.06)*k+vec3(3.,1.1,.8)*exp(-vUv.y*45.)*(1.-x))*a,1.);}` })); const sd = i % 2 ? 1 : -1; m.position.set(sd * (1.9 + (i >> 1) * 1.15 + r() * .4), FL, -2.5 - r() * 3); m.sw = r() * 6; m.k = r(); K.beams.add(m); } K.add(K.beams);
  const r2 = rng(77), sp = [], se = []; for (let i = 0; i < 1500; i++) { const a = r2(), b = r2(), d = r2(); for (const s of [0, 1]) { sp.push(a, b, d); se.push(s); } } const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.Float32BufferAttribute(sp, 3)); sg.setAttribute('e', new THREE.Float32BufferAttribute(se, 1));
  K.sw = new THREE.LineSegments(sg, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { p: { value: 0 }, t: { value: 0 } }, vertexShader: `attribute float e;uniform float p,t;varying float a;void main(){float pp=p-e*.018*(1.+p);float r=mix(4.2+position.y*9.,.15+position.y*2.,pow(max(pp,0.),2.4));float th=position.x*6.283+pp*pp*5.5+t*.25;a=smoothstep(.0,.35,p)*(1.-e)*(.35+.65*position.z);gl_Position=projectionMatrix*modelViewMatrix*vec4(cos(th)*r,sin(th)*r,(position.z-.5)*5.*(1.-p),1.);}`, fragmentShader: `varying float a;void main(){gl_FragColor=vec4(vec3(1.5,.42,.24)*a,1.);}` })); K.sw.frustumCulled = false; K.sw.position.y = K.zc; K.add(K.sw);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, depthTest: false, blending: THREE.AdditiveBlending, uniforms: { a: { value: 0 }, t: { value: 0 } }, vertexShader: `varying vec2 vUv;void main(){vUv=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`, fragmentShader: `varying vec2 vUv;uniform float a,t;void main(){vec2 p=vUv-.5;float r=length(p)*2.;float an=atan(p.y,p.x);float ry=pow(.5+.5*sin(an*31.+sin(an*7.)*4.),6.);float k=exp(-r*9.)*2.+exp(-r*26.)*9.+ry*exp(-r*5.)*.7;k*=smoothstep(1.,.6,r);gl_FragColor=vec4(vec3(2.4,.95,.55)*k*a,1.);}` })); fl.position.set(0, K.zc, -1.4); K.fl = fl; K.add(fl); }
function drawK(t) { const u = t - AT.crown, v = u - .25; K.du.t.value = t; K.m1.uniforms.t.value = u * .8; K.m1.uniforms.p.value = .85 + .4 * beat(t); const z = ei((v - 1.45) / .8, 3.2);
  K.one.rotation.y = mix(-2.2, -.30, eo(u / .9)) + u * .24; K.one.scale.set(1, mix(.02, 1, back(u / .55, 1.1)), 1);
  const bi = eo(u / .5); K.beams.children.forEach((m, i) => { m.rotation.z = -Math.sign(m.position.x) * .10 + Math.sin(t * 1.5 + m.sw) * .28; m.material.uniforms.a.value = bi * (1 - z) * (.55 + .6 * beat(t + m.k * .3)); });
  const f = ei((v - 1.1) / 1.1, 2.5); K.sw.material.uniforms.p.value = ramp(v, .5, 2.2); K.sw.material.uniforms.t.value = t; K.fl.material.uniforms.a.value = f * 1.2; K.fl.scale.setScalar(.5 + f * 15);
  const c = K.cam; c.position.set(Math.sin(u * 1.1) * .5 * (1 - z), mix(.2, K.zc, eio((v - 1.3) / .7)), mix(22, 3.4, z)); c.rotation.set(0, 0, -ei((v - 1.3) / .95, 2) * .5); c.near = .05; c.updateProjectionMatrix();
  renderGL(K, t, { floor: FL, bloom: .46, flash: .8 * ei((u - 2.3) / .2, 2) }); }

/* G — 2027, then the logo */
const Y = yearSet('2027', 6); Y.b1 = burst(Y, 1500, 3, { R: 9, life: 2.6, col: [1.3, .35, .25] }); Y.b1.position.set(0, 1.3, -1); 
{ const L = new THREE.Group(), tl = shapeOf(logo.tile), mapUV = g => { const p = g.attributes.position, uv = []; for (let i = 0; i < p.count; i++) uv.push(p.getX(i) / 2 + .5, p.getY(i) / 2 + .5); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); return g; };
  const uvz = g => (g.setAttribute('uvw', new THREE.Float32BufferAttribute(new Float32Array(g.attributes.position.count * 3), 3)), g);
  const it = i => { const t = new THREE.Texture(i); t.needsUpdate = true; t.anisotropy = 8; return t; }, flat = (i, body) => new THREE.ShaderMaterial({ uniforms: { m: { value: it(i) }, g: { value: 1 }, t: { value: 0 } }, vertexShader: VS, fragmentShader: `varying vec2 vUv; varying vec3 vN,vP; uniform sampler2D m; uniform float g,t; ${ENV} void main(){ vec3 x=texture2D(m,vUv).rgb,V=normalize(cameraPosition-vP),N=normalize(vN); float v=max(x.r,max(x.g,x.b)),sat=x.r-max(x.g,x.b); ${body} }` }),
    // the logo wears the same neon as the 2027 digits: every pixel of its light is remapped to the film's own ramp
    mt = flat(iTile, `float k=clamp(sat*1.15+pow(min(x.r,min(x.g,x.b)),1.4)*.9,0.,1.); float sw=.75+.7*pow(.5+.5*sin(atan(vUv.y-.5,vUv.x-.5)*2.-t*2.6),3.);
      vec3 c=vec3(.016,.005,.006)+vec3(.05,.010,.010)*v+(vec3(.80,.045,.035)*k+vec3(2.5,.55,.22)*pow(k,2.4))*sw*g; gl_FragColor=vec4(c,1.);`),
    mw = flat(iW, `float d=vUv.x*.8+vUv.y*.6, s=fract(d*.75-t*.42), tail=pow(s,3.2)*smoothstep(1.,.84,s)*1.5; float bev=smoothstep(.90,1.,v),sh=smoothstep(.45,.88,v);
      vec3 c=mix(vec3(.20,.008,.010),vec3(.95,.085,.050),sh)*(.8+.5*vUv.y)+vec3(1.1,.28,.12)*bev*.5; c+=(vec3(2.9,.50,.20)*tail+vec3(1.8,1.25,.62)*pow(tail,2.5)*.9)*mix(.5,1.,sh)*g; c+=env(reflect(-V,N))*.10; gl_FragColor=vec4(c,1.);`);L.mt = mt; L.mw = mw;
  const side = (a, b) => new THREE.ShaderMaterial({ vertexShader: VS, uniforms: { a: { value: new THREE.Color(...a) }, k: { value: b } }, fragmentShader: `varying vec3 vN,vP;uniform vec3 a;uniform float k;${ENV}void main(){vec3 N=normalize(vN),V=normalize(cameraPosition-vP);gl_FragColor=vec4(a*(.3+.7*max(dot(N,normalize(vec3(-.3,.8,.6))),0.))+env(reflect(-V,N))*k,1.);}` });
  const gt = new THREE.ExtrudeGeometry(tl, { depth: .28, bevelEnabled: false }); gt.translate(0, 0, -.28); gt.setAttribute('uvw', new THREE.Float32BufferAttribute(new Float32Array(gt.attributes.position.count * 3), 3)); const sm = side([.62, .035, .03], .3), sw = side([.42, .018, .018], .3); const body = new THREE.Mesh(gt, sm); body.position.z = -.002; L.add(body, new THREE.Mesh(uvz(mapUV(new THREE.ShapeGeometry(tl))), mt));
  for (const p of logo.w) { const s = shapeOf(p), g = new THREE.ExtrudeGeometry(s, { depth: .10, bevelEnabled: false }); g.setAttribute('uvw', new THREE.Float32BufferAttribute(new Float32Array(g.attributes.position.count * 3), 3)); const f = new THREE.Mesh(uvz(mapUV(new THREE.ShapeGeometry(s))), mw); f.position.z = .102; L.add(new THREE.Mesh(g, sw), f); }
  Y.add(L); Y.L = L; Y.fw = [[20.02, -2.3, 7.4, 1.9], [20.5, 2.4, 7.9, 2.1], [21.0, -.4, 8.6, 2.3], [21.5, 2.9, 6.6, 1.7], [21.9, -2.7, 8.1, 2.1], [22.5, 1.1, 8.6, 2.2], [23, -1.9, 7.2, 1.9]].map(([t0, x, y, R], i) => { const m = burst(Y, 260, 40 + i, { R, life: 1.7, shell: 1, col: i % 2 ? [1.5, .18, .15] : [1.2, .75, .65] }); m.position.set(x, y, -3); m.t0 = t0; return m; }); }
function drawY(t) { const fin_ = t >= AT.drop, u = fin_ ? t - AT.drop : t + .1, T0 = t; const e = eo(u / 1.25, 4); t = fin_ ? t - 1.25 : t; // logo part is authored against AT.end = 20
  const sp = eio((t - 18.15) / 1.1), sw = t > 18.7; Y.bg.g.value = 1.15 + .25 * beat(T0) * (t < 20 ? 1 : .3);
  yearTick(Y, t, 1.15); Y.y.visible = !sw; Y.L.visible = sw; Y.b1.visible = u < 3; Y.b1.material.uniforms.t.value = u + .05;
  const push = ramp(u, .9, 4); Y.cam.position.set(mix(3, 0, e), mix(2.5, 0, e), mix(8, 22 - push * 1.2, e) - Math.sin(Math.PI * sp) * 4); Y.cam.rotation.set(0, 0, mix(-.75, 0, e));
  Y.y.digits.forEach((m, i) => { const k = (1 - e) * 1.2; m.position.set(m.home.x * (1 + k * .7), m.home.y * (1 + k * .5), (i % 2 ? 2 : -1) * k); m.rotation.set(k * .5 * (i % 2 ? 1 : -1), k * .9 * (i < 2 ? 1 : -1), -k * .3); });
  Y.y.rotation.y = .10 * Math.sin(u * 1.5) * (1 - sp) + sp * Math.PI; Y.y.scale.setScalar(1);
  // logo enters facing away-to-front on the second half of the same spin
  const dn = eio((t - 19.72) / .5), br = 1 + .012 * beat(T0); Y.L.rotation.y = (sp - 1) * Math.PI + (.16 * Math.sin((t - 19.2) * 1.7)) * ramp(t, 19.1, 19.5) ; Y.L.rotation.x = -.05 * Math.sin(t * 1.3) * ramp(t, 19.1, 19.6); const s = mix(3.55, 1.95, dn) * mix(.75, 1, eo((t - 18.7) / .5)) * br; Y.L.scale.set(s, s, s); Y.L.position.set(0, mix(1.4, 3.55, dn), 0); for (const m of [Y.L.mt, Y.L.mw]) { m.uniforms.g.value = .85 + .35 * beat(T0); m.uniforms.t.value = T0; }
  Y.rb.forEach((r, i) => { const U = r.material.uniforms; U.off.value.set(0, [mix(0, 8.5, dn), mix(0, -7.6, dn), mix(0, -1.6, dn)][i] , (i == 0 ? -1 : 0)); r.rotation.y = sp * .5 * Math.sin(Math.PI * sp) * 3; }); Y.fw.forEach(m => { m.visible = t > m.t0 && t < m.t0 + 1.8; m.material.uniforms.t.value = t - m.t0; }); Y.du.t.value = t;
  renderGL(Y, t, { bloom: sw ? .38 : .42, flash: .8 * (1 - eo(u / .3, 2)) + .16 * (1 - eo((t - 20) / .35)) * (t >= 20 ? 1 : 0) });
  const g = G; if (!fin_) caption(g, COPY.open, T0, .5, 3.4); else if (t < 18.6) { const at = [16.75, 17.6, 18.35, 19.4]; COPY.news.forEach((l, n) => { const z = fit(l, TS); kinetic(g, line(l, z), W / 2, TY, z, T0, at[n], at[n + 1] - .06, { spread: .2, d: .36 }); }); caption(g, { k: COPY.newsK, l: [[' ', 0]] }, T0, 16.7, 19.34); }
  if (t > 19.95) { const a = eo((t - 20.0) / .7), ww = 690, wh = ww * iWord.height / iWord.width; g.save(); const y = 928; for (let x = 0, n = 138; x < n; x++) { const p = x / n, k = (t - 20.0 - p * .35) / .5; if (k < 0) continue; const yy = (1 - back(k, 1.8)) * 90; g.globalAlpha = eo(k); const sx = x * iWord.width / n; g.drawImage(iWord, sx, 0, iWord.width / n + .5, iWord.height, W / 2 - ww / 2 + x * ww / n, y + yy - wh / 2, ww / n + .4, wh); } g.restore();
    const shp = ((t - 21.2) / 1.1); if (shp > 0 && shp < 1) { const c = canvas(ww, Math.ceil(wh)), q = c.getContext('2d'); q.drawImage(iWord, 0, 0, ww, wh); q.globalCompositeOperation = 'source-in'; const x = mix(-200, ww + 200, shp), gr = q.createLinearGradient(x - 110, 0, x + 110, 60); gr.addColorStop(0, 'rgba(255,120,60,0)'); gr.addColorStop(.5, 'rgba(255,132,64,.9)'); gr.addColorStop(1, 'rgba(255,120,60,0)'); q.fillStyle = gr; q.fillRect(0, 0, ww, wh); g.drawImage(c, W / 2 - ww / 2, y - wh / 2); }
    kinetic(g, line(COPY.wish, 112), W / 2, 1185, 112, t, 20.55, 99);
    g.save(); g.direction = 'rtl'; g.textAlign = 'center'; g.textBaseline = 'middle'; const k1 = eo((t - 21.15) / .6), k2 = eo((t - 21.7) / .6); g.globalAlpha = k1; g.fillStyle = '#fff'; g.font = `400 52px ${FONT}`; g.fillText(COPY.wish2, W / 2, 1312 + (1 - k1) * 30);
    g.globalAlpha = k2; g.fillStyle = '#ff7a48'; g.font = `500 38px ${FONT}`; g.fillText(COPY.sign, W / 2, 1428 + (1 - k2) * 24); g.fillRect(W / 2 - 330 * k2, 1426, 90 * k2, 2); g.fillRect(W / 2 + 330 * k2 - 90 * k2, 1426, 90 * k2, 2); g.restore(); void a; }
}

/* wipe 2026→5: a satin sheet sweeps over the cut */
function sheet(g, t) { const a = (t - AT.w + .36) / .62; if (a < 0 || a > 1) return; const lo = mix(-500, H + 700, eio(a * 1.35)), hi = mix(-900, H + 500, eio((a - .28) * 1.45)); const edge = (y0, ph) => { const p = []; for (let x = -40; x <= W + 40; x += 20) p.push([x, y0 + Math.sin(x * .0042 + ph + t * 3) * 190 + (x - W / 2) * .28 * (ph ? -1 : 1)]); return p; }; const L = edge(lo, 0), U = edge(hi, 1.7); g.save(); g.beginPath(); U.forEach((p, i) => g[i ? 'lineTo' : 'moveTo'](...p)); L.slice().reverse().forEach(p => g.lineTo(...p)); g.closePath(); const gr = g.createLinearGradient(W * .25, hi - 100, W * .75, lo + 150); gr.addColorStop(0, '#ff2a2a'); gr.addColorStop(.25, '#a80612'); gr.addColorStop(.45, '#3a040a'); gr.addColorStop(.55, '#c20c18'); gr.addColorStop(.66, '#1c0104'); gr.addColorStop(.88, '#8c0710'); gr.addColorStop(1, '#ff3a30'); g.fillStyle = gr; g.fill(); g.shadowColor = '#ff2020'; g.shadowBlur = 40; g.strokeStyle = '#ffb09a'; g.lineWidth = 7; for (const E of [L, U]) { g.beginPath(); E.forEach((p, i) => g[i ? 'lineTo' : 'moveTo'](...p)); g.stroke(); } g.restore(); }

function drawSub(t) { G.globalAlpha = 1; G.filter = 'none'; const c = (k, a, b, o) => caption(G, COPY[k], t, AT[k] + a, AT[k] + b, o);
  if (t < AT.w || t >= AT.drop) drawY(t); else if (t < AT.gift) { drawB(t); c('w', .25, 1.85); } else if (t < AT.star) { drawC(t); c('gift', .15, 1.85, { mode: 'zoom' }); } else if (t < AT.heart) drawD(t); else if (t < AT.crown) { drawE(t); c('heart', .25, 2.1, { mode: 'zoom' }); } else { drawK(t); c('crown', .25, 1.95); }
  sheet(G, t); if (t < AT.star || t >= AT.heart) header(G, t); }
const FAST = [[0, .7, 5], [3.35, 4.05, 7], [5.5, 6.25, 6], [6.25, 6.6, 3], [7.7, 8.75, 5], [10.4, 11.25, 5], [13.3, 14.1, 3], [15.4, 16.95, 5], [19.55, 20.5, 5], [20.95, 21.5, 4]];
window.DUR = DUR; window.seek = (t, q = 1) => { const f = FAST.find(([a, b]) => t >= a && t < b), n = q && f ? f[2] : 1; for (let i = 0; i < n; i++) { let s = t + i / n * .55 / 30; const cut = [...Object.values(AT), 19.95].find(c => t < c && s >= c); if (cut) s = cut - 1e-4; drawSub(s); X.globalAlpha = 1 / (i + 1); X.drawImage(sub, 0, 0); } X.globalAlpha = 1; };
window.ready = true;
