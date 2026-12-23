const W=1080,H=1920,CX=540,CY=960,RED='#F3121A',DRED='#A8050C',INK='#08080B',WH='#F6F6F8';
let GL,LOGO;const out=document.getElementById('o'),octx=out.getContext('2d');
const mk=(w=W,h=H)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c.getContext('2d')};
const S=mk(),T=mk(),Q=mk(270,480),Q2=mk(270,480),P=mk(),PX=mk();
// ---------- math
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),p=(t,a,b)=>cl((t-a)/(b-a)),mix=(a,b,k)=>a+(b-a)*k;
const eo=x=>1-Math.pow(1-x,4),ex=x=>x>=1?1:1-Math.pow(2,-10*x),ei=x=>x*x*x,eix=x=>x<=0?0:Math.pow(2,10*x-10),io=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2;
const back=(x,s=2)=>1+(s+1)*Math.pow(x-1,3)+s*Math.pow(x-1,2);
const el=(x,f=3,d=6)=>x<=0?0:1-Math.exp(-d*x)*Math.cos(x*f*Math.PI*2);
const rnd=i=>{const x=Math.sin(i*127.1+311.7)*43758.5453;return x-Math.floor(x)};
const dec=(t,a,k=8)=>t<a?0:Math.exp(-(t-a)*k);
// ---------- type
function wordPath(key,st=0,per){const w=GL[key],P0=new Path2D();let add=0;
  w.g.forEach((g,i)=>{ // visual order left->right
    let m=new DOMMatrix();let o=per?per(i,w.g.length,g):null;
    const x=g.x+(g.t?0:0)+add*(g.n==='uni064B'&&0||1);
    if(o){const cx=x+(g.b[0]+g.b[2])/2,cy=-(g.b[1]+g.b[3])/2;m=m.translate(cx+(o.x||0),cy+(o.y||0)).rotate(o.r||0).scale(o.sx??o.s??1,o.sy??o.s??1).translate(-cx,-cy)}
    if(g.t){const b0=g.b[0],w=g.b[2]-b0;m=m.translate(x+b0,0).scale((w+st)/w,1).translate(-b0,0);add+=st}
    else m=m.translate(x,-g.y);
    m=m.scale(g.s,-g.s);P0.addPath(new Path2D(g.d),m)});
  return{path:P0,w:w.w+st}}
function tat(key,st){const g=GL[key].g.find(g=>g.t);return[g.x,g.a+st]}
function withWord(c,key,x,y,s,st,per,fn,rot=0,sx=1,sy=1){const q=wordPath(key,st,per);c.save();c.translate(x,y);c.rotate(rot);c.scale(s*sx,s*sy);c.translate(-q.w/2,300);fn(c,q.path,q.w);c.restore()}
function word(c,key,x,y,s,{st=0,per,fill=WH,rot=0,sx=1,sy=1}={}){withWord(c,key,x,y,s,st,per,(c,q)=>{c.fillStyle=fill;c.fill(q)},rot,sx,sy)}
function extrude(c,key,x,y,s,n,dx,dy,col,o={}){for(let i=n;i>0;i--)word(c,key,x+dx*i,y+dy*i,s,{...o,fill:col})}
// ---------- fx
function glow(c,draw,blur=10,al=1){Q.setTransform(1,0,0,1,0,0);Q.clearRect(0,0,270,480);Q.setTransform(new DOMMatrix([.25,0,0,.25,0,0]).multiply(c.getTransform()));draw(Q);
  Q2.clearRect(0,0,270,480);Q2.filter=`blur(${blur}px)`;Q2.drawImage(Q.canvas,0,0);Q2.filter='none';
  c.save();c.setTransform(1,0,0,1,0,0);c.globalCompositeOperation='lighter';c.globalAlpha=al;c.imageSmoothingQuality='high';c.drawImage(Q2.canvas,0,0,W,H);c.restore()}
function rad(c,x,y,r,a,b){const g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,a);g.addColorStop(1,b);c.fillStyle=g;c.fillRect(-300,-300,W+600,H+600)}
function tri(c,x,y,r,rot=0,sx=1){c.save();c.translate(x,y);c.rotate(rot);c.scale(sx*r,r);c.beginPath();
  c.moveTo(-.62,0);c.arcTo(-.62,-1.02,1.08,0,.16);c.arcTo(1.08,0,-.62,1.02,.16);c.arcTo(-.62,1.02,-.62,-1,.16);c.closePath();c.restore()}
function star(c,x,y,r,rot=0,q=.16){c.save();c.translate(x,y);c.rotate(rot);c.beginPath();for(let i=0;i<4;i++){const a=i*Math.PI/2,b=a+Math.PI/4,n=a+Math.PI/2;if(!i)c.moveTo(r*Math.cos(a),r*Math.sin(a));c.quadraticCurveTo(r*q*Math.cos(b),r*q*Math.sin(b),r*Math.cos(n),r*Math.sin(n))}c.closePath();c.restore()}
function rays(c,x,y,n,rot,col){c.fillStyle=col;c.beginPath();for(let i=0;i<n;i++){const a=rot+i*2*Math.PI/n,b=a+Math.PI/n;c.moveTo(x,y);c.lineTo(x+2400*Math.cos(a),y+2400*Math.sin(a));c.lineTo(x+2400*Math.cos(b),y+2400*Math.sin(b))}c.fill()}
function ticks(c,x,y,r0,len,a0,a1,n,k,col,lw=16){c.strokeStyle=col;c.lineWidth=lw;c.lineCap='round';if(k<=0||k>=1)return;const h=eo(cl(k*1.4)),tl=ei(cl(k*1.6-.6));if(h-tl<.02)return;c.beginPath();for(let i=0;i<n;i++){const a=mix(a0,a1,n>1?i/(n-1):0),l=len*(i%2?.7:1);c.moveTo(x+Math.cos(a)*(r0+l*tl),y+Math.sin(a)*(r0+l*tl));c.lineTo(x+Math.cos(a)*(r0+l*h),y+Math.sin(a)*(r0+l*h))}c.stroke()}
function brushLoop(c,x,y,rx,ry,k,col,lw){if(k<=0)return;c.strokeStyle=col;c.lineCap='round';c.lineJoin='round';const N=90,m=Math.floor(N*k*1.12);let px,py;for(let i=0;i<=m;i++){const u=i/N,a=-.6-u*Math.PI*2,g=1+.05*u;const X=x+Math.cos(a)*rx*g,Y=y+Math.sin(a)*ry*g+u*14;if(i){c.lineWidth=lw*(.55+.45*Math.sin(Math.PI*cl(u*.9+.06)));c.beginPath();c.moveTo(px,py);c.lineTo(X,Y);c.stroke()}px=X;py=Y}}
function dust(c,t,n,seed,col,sp){c.fillStyle=col;for(let i=0;i<n;i++){const z=.3+rnd(seed+i)*1.2,x=(rnd(seed+i*3.1)*W+Math.sin(t*.7+i)*30),y=((rnd(seed+i*7.7)*H-t*sp*z)%H+H)%H;c.globalAlpha=(.15+.5*rnd(i+seed*2))*(.6+.4*Math.sin(t*5+i*2));c.beginPath();c.arc(x,y,2.2*z+.6,0,7);c.fill()}c.globalAlpha=1}
function ring(c,x,y,r,lw,col,a){if(a<=0||r<=0||lw<=0)return;c.globalAlpha=a;c.strokeStyle=col;c.lineWidth=lw;c.beginPath();c.arc(x,y,r,0,7);c.stroke();c.globalAlpha=1}
