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
    if(g.t){const L=g.a+st;m=m.translate(x-20,0).scale((L+40)/(g.a+40),1).translate(20,0);add+=st}
    else m=m.translate(x,-g.y);
    m=m.scale(g.s,-g.s);P0.addPath(new Path2D(g.d),m)});
  return{path:P0,w:w.w+st}}
function tat(key,st){const g=GL[key].g.find(g=>g.t);return[g.x-20,g.a+st+40]}
function withWord(c,key,x,y,s,st,per,fn,rot=0,sx=1,sy=1){const q=wordPath(key,st,per);c.save();c.translate(x,y);c.rotate(rot);c.scale(s*sx,s*sy);c.translate(-q.w/2,300);fn(c,q.path,q.w);c.restore()}
function word(c,key,x,y,s,{st=0,per,fill=WH,rot=0,sx=1,sy=1}={}){withWord(c,key,x,y,s,st,per,(c,q)=>{c.fillStyle=fill;c.fill(q)},rot,sx,sy)}
function extrude(c,key,x,y,s,n,dx,dy,col,o={}){for(let i=n;i>0;i--)word(c,key,x+dx*i,y+dy*i,s,{...o,fill:col})}
function outline(c,list,col,lw){T.clearRect(0,0,W,H);T.globalCompositeOperation='source-over';
  for(const a of list)withWord(T,a.k,a.x,a.y,a.s,a.st||0,a.per,(t,q)=>{t.globalAlpha=a.a??1;t.strokeStyle=col;t.lineJoin='round';t.lineWidth=lw*2/a.s;t.stroke(q)},a.rot||0);
  T.globalCompositeOperation='destination-out';
  for(const a of list)withWord(T,a.k,a.x,a.y,a.s,a.st||0,a.per,(t,q)=>{t.fill(q)},a.rot||0);
  T.globalCompositeOperation='source-over';c.drawImage(T.canvas,0,0)}
// ---------- fx
function glow(c,draw,blur=10,al=1){Q.setTransform(1,0,0,1,0,0);Q.clearRect(0,0,270,480);Q.setTransform(.25,0,0,.25,0,0);draw(Q);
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
// ---------- A: play -> soon, kashida stretch
function flick(t){if(t<.62){const s=[.55,.9,.12,1,.2,.85,1,.35,1,1,.6,1,1];return s[Math.min(12,Math.floor(t/.05))]}return 1}
function soonWord(c,t,L=t){ // returns geometry
  const s1=ex(p(L,1.95,2.4)),s2=ex(p(L,2.45,2.9)),s3=ex(p(L,2.95,3.75));
  const st=900*s1+1200*s2+1700*s3+120*Math.max(0,L-1.95);
  const fit=mix(900,975,s1),s=fit/(2659+st)*(1+.0*L);return{st,s}}
function sceneA(c,t){
  c.fillStyle=INK;c.fillRect(0,0,W,H);
  const beat=dec(t,.5,5)+dec(t,1.05,4)+dec(t,1.95,4)+dec(t,2.45,4)+dec(t,2.95,3);
  rad(c,CX,CY,1100,`rgba(190,8,16,${.2+.3*beat+.35*p(t,2.9,3.9)})`,'rgba(8,8,11,0)');
  dust(c,t,60,5,'#ff5a5a',90+500*ei(p(t,2,4)));
  const E=p(t,.84,1.12);
  if(t<1.12){const f=flick(t),sq=1-.22*Math.sin(Math.PI*p(t,.68,.86)),r=190*sq*(1+.06*t);
    ring(c,CX,CY,250+900*eo(p(t,.5,1.1)),10*(1-p(t,.5,1.1)),RED,(1-p(t,.5,1.05))*(t>.5));
    glow(c,g=>{tri(g,CX,CY,r);g.strokeStyle=RED;g.lineWidth=44;g.stroke()},13,f*1.3);
    tri(c,CX,CY,r);c.globalAlpha=f;c.strokeStyle='#ff3038';c.lineWidth=20;c.lineJoin='round';c.stroke();c.strokeStyle='#ffe3e3';c.lineWidth=7;c.stroke();c.globalAlpha=1;
    tri(c,CX,CY,r*.62);c.globalAlpha=.9*p(t,.45,.7);c.fillStyle=WH;c.fill();c.globalAlpha=1;
    if(E>0){tri(c,CX,CY,mix(190,3300,eix(cl(E*1.25))));c.fillStyle=RED;c.fill()}}
  if(t>.9){c.save();if(t<1.25){tri(c,CX,CY,mix(1,4200,Math.pow(p(t,.95,1.22),3)));c.clip();c.fillStyle=INK;c.fillRect(0,0,W,H);rad(c,CX,CY,1000,`rgba(210,8,16,.55)`,'rgba(8,8,11,0)')}
    const{st,s}=soonWord(c,t),land=mix(1.5,1,ex(p(t,1.0,1.4))),X=p(t,3.72,4.0);
    const sh=t>2.9?(rnd(Math.floor(t*60))-.5)*14*p(t,2.9,3.8):0;
    // echo rows
    if(t>1.9){const L=[];for(let r=1;r<=4;r++)for(const d of[-1,1]){const q=soonWord(c,t,t-.07*r);const a=(t-.07*r>1.95)?ex(p(t-.07*r,1.95,2.3)):0;if(a>0)L.push({k:'soon',x:CX,y:CY+d*r*Math.max(205,1290*q.s)*mix(.7,1,a)+sh,s:q.s,st:q.st,a:a*(.85-.15*r)})}
      if(L.length)outline(c,L,'#ff2a33',3)}
    const g=c.createLinearGradient(-0,0,2659+st,0),[tx,tw]=tat('soon',st),W0=2659+st,k=cl(p(t,1.95,2.3));
    const red=`rgb(${mix(246,255,k)},${mix(246,24,k)},${mix(248,34,k)})`;
    g.addColorStop(0,WH);g.addColorStop(cl(tx/W0-.0),WH);g.addColorStop(cl((tx+tw*.12)/W0),red);g.addColorStop(cl((tx+tw*.88)/W0),red);g.addColorStop(cl((tx+tw)/W0),WH);g.addColorStop(1,WH);
    glow(c,q=>word(q,'soon',CX,CY+sh,s*land,{st,fill:k>.02?'#c00c14':'#701015'}),12,.9+.7*beat*.5);
    word(c,'soon',CX,CY+sh,s*land,{st,fill:g});
    // sparks at the ends of the kashida
    if(t>1.95&&t<3.8){for(const[i,b]of[1.95,2.45,2.95].entries()){const k=p(t,b,b+.45);if(k>0&&k<1){ticks(c,CX-400,CY-1000*s,30,100,Math.PI*1.08,Math.PI*1.42,3,k,WH,9);ticks(c,CX+400,CY-1000*s,30,100,-.08*Math.PI,-.42*Math.PI,3,k,WH,9)}}}
    if(X>0){const h=mix(225*s,H*1.2,eix(X)),x0=CX-(W0/2-tx)*s,x1=x0+tw*s;c.fillStyle=RED;const e=ex(X);c.fillRect(mix(x0,-20,e),CY+sh*0+ (300-112)*s*(1-X)-h/2,mix(x1-x0,W+40,e),h)}
    c.restore()}
}
// ---------- B: update bar -> NEW
function sceneB(c,t){const n=t>=5;
  if(!n){c.fillStyle=RED;c.fillRect(0,0,W,H);rad(c,CX,CY,1200,'rgba(255,70,60,.55)','rgba(150,0,10,.55)');
    const pr=t<4.12?0:io(p(t,4.12,4.88)),out=eix(p(t,4.84,5));
    // giant refresh ring
    c.save();c.translate(CX,CY);c.rotate(-pr*Math.PI*2.2-t*.4);c.strokeStyle='rgba(120,0,8,.34)';c.fillStyle='rgba(120,0,8,.34)';c.lineWidth=92;c.lineCap='butt';const R=690*mix(.6,1,ex(p(t,4,4.4)));
    for(const o of[0,Math.PI]){c.beginPath();c.arc(0,0,R,o+.45,o+Math.PI-.12);c.stroke();c.save();c.rotate(o+.45);c.beginPath();c.moveTo(R-125,6);c.lineTo(R+125,6);c.lineTo(R,-190);c.fill();c.restore()}c.restore();
    const st=1500*ex(p(t,4.1,4.5)),s=970/(3580+st)*mix(1.9,1,ex(p(t,3.98,4.28)))*(1+out*1.4)*mix(1,1.05,p(t,4.2,4.9)),y=CY+20;
    extrude(c,'update',CX,y,s,9,0,2,'#7a0309',{st});
    withWord(c,'update',CX,y,s,st,null,(q,pa,w)=>{const[tx,tw]=tat('update',st);const x0=tx-40,ww=tw+80;q.fillStyle=WH;q.fill(pa);
      q.save();q.clip(pa);const k=p(t,4.12,4.3);q.globalAlpha=k;q.fillStyle='#5b0207';q.fillRect(tx+20,-226,tw-40,227);q.globalAlpha=1;q.fillStyle=WH;const L=(tw-40)*pr;q.fillRect(tx+20+(tw-40)-L,-226,L,227);
      q.restore()});
    // counter
    c.save();c.globalAlpha=p(t,4.1,4.2)*(1-out);c.fillStyle=WH;c.font='900 190px Alex';c.textAlign='center';c.fillText(Math.round(100*io(p(Math.floor(t*30+1e-4)/30,4.12,4.86)))+'%',CX,y-300+30*(1-ex(p(t,4.1,4.4))));c.restore();
    c.fillStyle=WH;c.globalAlpha=eix(p(t,4.86,5));c.fillRect(0,0,W,H);c.globalAlpha=1;
  }else{c.fillStyle=INK;c.fillRect(0,0,W,H);
    rays(c,CX,CY,14,t*.55,'#1b1b21');rad(c,CX,CY,900,'rgba(235,12,20,.75)','rgba(8,8,11,0)');
    const u=t-5,s=.385*mix(2.6,1,ex(p(t,5,5.3)))*(1+.07*u),rot=mix(.12,-.055,back(p(t,5,5.35),1.4));
    for(let i=0;i<3;i++)ring(c,CX,CY,120+1100*eo(p(t,5+i*.06,5.7+i*.06)),40*(1-p(t,5,5.6)),i%2?WH:RED,.8*(1-p(t,5,5.7)));
    // echo zoom outlines
    const L=[];for(let i=1;i<=3;i++){const k=p(t,5.04+i*.05,5.6);if(k>0&&k<1)L.push({k:'new',x:CX,y:CY,s:s*(1+i*.34*eo(k)),rot,a:.7*(1-k)})}if(L.length)outline(c,L,WH,3);
    extrude(c,'new',CX,CY,s,16,1.6,2.6,DRED,{rot});word(c,'new',CX,CY,s,{rot});
    brushLoop(c,CX,CY+10,500,310,io(p(t,5.18,5.5)),RED,30);
    for(const b of[5.12,5.5]){const k=p(t,b,b+.42);ticks(c,CX+300,CY-330,70,170,-.95,-.05-.35,3,k,WH,20);ticks(c,CX-300,CY+350,70,170,Math.PI-.95,Math.PI-.4,3,k,WH,20)}
    const f=dec(t,5,16);c.fillStyle=WH;c.globalAlpha=f;c.fillRect(0,0,W,H);c.globalAlpha=1}
}
// ---------- C: changes (font swaps) -> special
const CH=[['changes',WH,INK,.235,0],['changesL',RED,WH,.345,-.05],['changesC',INK,WH,.25,.04],['changesR',WH,RED,.275,-.03]];
function sceneC(c,t){
  if(t<7){const i=cl(Math.floor((t-5.999)/.25),0,3),[k,bg,fg,s0,r]=CH[i],a=6+i*.25,u=t-a;c.fillStyle=bg;c.fillRect(0,0,W,H);
    // repeating rows, each swap scrolls the other way
    const L=[];for(let j=-4;j<=4;j++)if(j)L.push({k,x:CX+(j%2?1:-1)*(40+u*420)*(i%2?1:-1),y:CY+j*235,s:s0*.98,a:.5-.08*Math.abs(j)});outline(c,L,fg,2.5);
    const s=s0*mix(1.22,1,ex(p(t,a,a+.2)));
    c.fillStyle=bg;c.fillRect(0,CY-150,W,0);
    word(c,k,CX+10,CY+10,s,{fill:bg===WH?'#d9d9de':'rgba(0,0,0,.35)',rot:r});
    word(c,k,CX,CY,s,{fill:fg,rot:r});
    // corner crop marks jump with each swap
    c.strokeStyle=fg;c.lineWidth=8;c.lineCap='butt';const m=mix(150,96,ex(p(t,a,a+.2)))-30,hh=210;c.beginPath();for(const sx of[-1,1])for(const sy of[-1,1]){const x=CX+sx*(W/2-m),y=CY+sy*(hh+60-m*.4);c.moveTo(x-sx*70,y);c.lineTo(x,y);c.lineTo(x,y-sy*70)}c.stroke();
  }else{c.fillStyle=WH;c.fillRect(0,0,W,H);
    const fl=back(p(t,7,7.24),1.8),st=1500*el(p(t,7.25,7.95),1.6,5)*(t>7.25),s=975/(3461+st);
    // dots field
    c.fillStyle='#e2e2e7';for(let y=0;y<=24;y++)for(let x=0;x<=13;x++){const d=Math.hypot(x*84-CX,y*84-CY),w=Math.max(0,1-Math.abs(d-(t-7)*2100)/260);c.beginPath();c.arc(x*84-6,y*84-40,5+20*w,0,7);c.fillStyle=w>.05?`rgba(243,18,26,${.25+.75*w})`:'#dcdce2';c.fill()}
    // highlighter
    const h=io(p(t,7.12,7.4));if(h>0){c.save();c.translate(CX,CY+30);c.rotate(-.035);c.fillStyle=RED;const x1=515,x0=x1-1030*h;c.beginPath();c.moveTo(x1,-190);c.lineTo(x0+18,-198);c.lineTo(x0-6,-80);c.lineTo(x0+22,10);c.lineTo(x0-10,88);c.lineTo(x0+14,146);c.lineTo(x1-8,136);c.lineTo(x1+12,60);c.lineTo(x1-10,0);c.closePath();c.fill();c.restore()}
    const col=h>.5?WH:INK;
    withWord(c,'special',CX,CY,s,st,null,(q,pa,w)=>{q.fillStyle=INK;q.fill(pa);if(h>0){q.save();q.beginPath();q.rect(w-w*1.02*h,-1400,w*1.1,2400);q.clip();q.fillStyle=WH;q.fill(pa);q.restore()}},0,1,Math.max(.02,fl));
    const ST=[[190,640,120,7.3],[900,590,170,7.36],[860,1330,110,7.42],[230,1320,150,7.48],[560,520,70,7.5]];
    for(const[x,y,r,b]of ST){const k=p(t,b,b+.35);if(k>0){star(c,x,y,r*back(k,2.6),(1-k)*2+(t-7)*.5);c.fillStyle=r>115?RED:INK;c.fill()}}
    const X=p(t,7.72,8.02);if(X>0){star(c,900,590,mix(170,9000,Math.pow(X,4)),(1.2)*X+(t-7)*.5,.16+.6*X);c.fillStyle=X<.5?RED:RED;c.fill();const Y=p(t,7.8,8.02);if(Y>0){star(c,900,590,mix(0,9000,Math.pow(Y,3)),1.2*Y,.16+.6*Y);c.fillStyle=INK;c.fill()}}
  }
}
// ---------- D: games
function rr(c,x,y,w,h,r){c.beginPath();c.roundRect(x,y,w,h,r)}
function gamepad(c,t){c.save();c.lineJoin='round';
  c.beginPath();c.moveTo(-230,-150);c.bezierCurveTo(-330,-150,-370,-60,-400,80);c.bezierCurveTo(-430,220,-330,270,-240,180);c.lineTo(-150,90);c.lineTo(150,90);c.lineTo(240,180);c.bezierCurveTo(330,270,430,220,400,80);c.bezierCurveTo(370,-60,330,-150,230,-150);c.closePath();
  const g=c.createLinearGradient(0,-150,0,230);g.addColorStop(0,'#2c2c35');g.addColorStop(1,'#121217');c.fillStyle=g;c.fill();c.strokeStyle=RED;c.lineWidth=9;c.stroke();
  c.fillStyle=WH;const w=62;rr(c,-215-w/2,-20-95,w,190,14);c.fill();rr(c,-215-95,-20-w/2,190,w,14);c.fill();
  const on=Math.floor((t-8)/.125)%4;[[0,-68],[68,0],[0,68],[-68,0]].forEach(([x,y],i)=>{c.beginPath();c.arc(215+x,-20+y,i===on?40:34,0,7);c.fillStyle=i===on?WH:RED;c.fill()});
  tri(c,0,-30,40);c.fillStyle=WH;c.fill();c.restore()}
const TET=[[[0,0],[1,0],[2,0],[1,1]],[[0,0],[0,1],[1,1],[1,2]],[[0,0],[1,0],[0,1],[1,1]],[[0,0],[0,1],[0,2],[1,2]],[[0,0],[1,0],[2,0],[3,0]]];
function block(c,x,y,z,col,hi,lo){c.fillStyle=col;c.fillRect(x,y,z,z);c.fillStyle=hi;c.fillRect(x,y,z,z*.1);c.fillRect(x,y,z*.1,z);c.fillStyle=lo;c.fillRect(x,y+z*.9,z,z*.1);c.fillRect(x+z*.9,y,z*.1,z)}
function sceneD(c,t){c.fillStyle=INK;c.fillRect(0,0,W,H);const u=t-8;
  rad(c,CX,1250,900,'rgba(200,8,16,.42)','rgba(8,8,11,0)');
  // floor grid
  const hz=1240;c.strokeStyle='rgba(243,18,26,.55)';c.lineWidth=3;c.beginPath();for(let i=-14;i<=14;i++){c.moveTo(CX+i*46,hz);c.lineTo(CX+i*330,H)}for(let i=0;i<14;i++){const z=((i+u*3.2)%14)/14,y=hz+(H-hz)*Math.pow(z,2.6);c.moveTo(0,y);c.lineTo(W,y)}c.stroke();
  const fg=c.createLinearGradient(0,hz-10,0,hz+200);fg.addColorStop(0,INK);fg.addColorStop(1,'rgba(8,8,11,0)');c.fillStyle=fg;c.fillRect(0,hz-6,W,210);
  // falling pieces
  for(let i=0;i<9;i++){const z=i%3===0?46:34,x=[40,950,10,900,60,980,930,20,890][i],y=((rnd(i+3)*1500+Math.floor(u*16+i*3)*42)%1700)-240;c.globalAlpha=.85-.35*(i%3===1);const w=i%2;for(const[a,b]of TET[i%5])block(c,x+a*z,y+b*z,z-2,w?WH:RED,w?'#fff':'#ff6a6a',w?'#b9b9c4':DRED)}c.globalAlpha=1;
  // gamepad
  const gy=mix(2300,1480,back(p(t,8.05,8.5),1.3))+Math.sin(u*6)*10,gs=1.02;
  c.save();c.translate(CX,gy);c.rotate(Math.sin(u*Math.PI*4)*.05);c.scale(gs,gs);glow(c,q=>{q.translate(CX,gy);rr(q,-380,-140,760,320,150);q.fillStyle='#b00a12';q.fill();},14,.7);gamepad(c,t);c.restore();
  const y1=mix(900,690,ex(p(t,8.96,9.12))),s1=mix(.33,.27,ex(p(t,8.96,9.12)));
  // letters drop as blocks (right->left)
  const per=(i,n)=>{const b=8.0+(n-1-i)*.075,k=p(t,b,b+.17),q=t-b-.17;return{y:-4200*(1-k*k),sy:q>0?1-.32*Math.exp(-q*11)*Math.cos(q*26):1.12,sx:q>0?1+.16*Math.exp(-q*11)*Math.cos(q*26):.95}};
  const wig=t>8.62?undefined:per;
  extrude(c,'games',CX,y1,s1,14,0,2.4,DRED,{per:wig});word(c,'games',CX,y1,s1,{per:wig});
  if(t>=9){const k=p(t,9,9.34),px=Math.max(1,Math.round(mix(72,1,eo(k)))),y2=1010,s2=.3*mix(1.15,1,ex(k));
    PX.setTransform(1,0,0,1,0,0);PX.clearRect(0,0,W,H);const w=Math.ceil(W/px),h=Math.ceil(H/px);PX.setTransform(1/px,0,0,1/px,0,0);
    extrude(PX,'newf',CX,y2,s2,px>4?1:14,0,2.4,'#8d8d99');word(PX,'newf',CX,y2,s2,{fill:RED});
    c.imageSmoothingEnabled=false;
    if(px>1||t<9.45){const gl=(1-p(t,9,9.45));for(let j=0;j<16;j++){const yy=760+j*32,dx=(rnd(j+Math.floor(t*30)*7)-.5)*180*gl*(rnd(j*3+Math.floor(t*30))>.45);c.drawImage(PX.canvas,0,yy/px,w,32/px,dx,yy,w*px,32)}}else c.drawImage(PX.canvas,0,0,w,h,0,0,w*px,h*px);
    c.imageSmoothingEnabled=true;
    ticks(c,CX+330,500,40,130,-1.2,-.45,3,p(t,9.25,9.7),WH,18);ticks(c,CX-330,560,40,130,Math.PI+.45,Math.PI+1.2,3,p(t,9.25,9.7),WH,18)}
  // tetris fill transition
  const X=p(t,9.6,9.97);if(X>0){const z=135;for(let x=0;x<8;x++)for(let y=0;y<15;y++){const b=(14-y)/15*.62+rnd(x*3+1)*.14+rnd(x*9+y)*.05,k=p(X,b,b+.2);if(k>0){const yy=mix(-200,y*z-52,k*k);const w=rnd(x*5+y*11)>.86;block(c,x*z,yy,z,RED,'#ff5a5a','#c00a12')}}}
}
// ---------- E: surprises
function confetti(c,t,t0,x0,y0,n,seed,pow=1){const u=t-t0;if(u<0)return;const cols=[WH,'#ffffff',INK,'#ff8a8a','#7a0309'];for(let i=0;i<n;i++){const a=-Math.PI/2+(rnd(seed+i)-.5)*2.3,v=(900+2100*rnd(seed+i*2.3))*pow,d=1.9,x=x0+Math.cos(a)*v*(1-Math.exp(-d*u))/d*1.1,y=y0+Math.sin(a)*v*(1-Math.exp(-d*u))/d*1.25+520*u*u,z=10+18*rnd(i*5+seed);c.save();c.translate(x,y);c.rotate(rnd(i)*6+u*(rnd(i+9)-.5)*14);c.scale(1,Math.cos(u*(6+9*rnd(i+4))+i));c.fillStyle=cols[i%5];if(i%4===0){c.beginPath();c.arc(0,0,z*.6,0,7);c.fill()}else c.fillRect(-z,-z*.4,z*2,z*.8);c.restore()}}
function sceneE(c,t){const u=t-10,X=Math.pow(p(t,11.55,11.92),3);
  c.fillStyle=RED;c.fillRect(0,0,W,H);rays(c,CX,1360,16,-t*.35,'rgba(150,0,10,.38)');rad(c,CX,1330,1200,`rgba(255,${40*dec(t,10.5,2)+60|0},70,.6)`,'rgba(150,0,10,.35)');
  if(t<10.25){ // blocks line-clear flash
    const k=p(t,10,10.2);c.fillStyle=WH;for(let y=0;y<15;y++){const h=135*(1-ex(cl(k*1.4-y*.02)));c.fillRect(0,y*135-52+(135-h)/2,W,h)}}
  c.save();c.translate(CX,CY);c.rotate(X*2.6);c.scale(1-X,1-X);c.translate(-CX,-CY);
  const by=mix(-500,1500,ei(p(t,9.98,10.16))),q=t-10.16,sq=q>0?Math.exp(-q*9)*Math.cos(q*28)*.3:0,shk=t>10.28&&t<10.5?Math.sin(t*110)*.05:0,op=p(t,10.5,10.62),pre=.16*Math.sin(Math.PI*p(t,10.4,10.52));
  // light beam
  if(op>0){const g=c.createLinearGradient(0,1380,0,250);g.addColorStop(0,`rgba(255,240,235,${.75*op*(1-.5*p(t,11,11.5))})`);g.addColorStop(1,'rgba(255,240,235,0)');c.fillStyle=g;c.beginPath();c.moveTo(CX-170,1400);c.lineTo(CX+170,1400);c.lineTo(CX+640,200);c.lineTo(CX-640,200);c.fill()}
  confetti(c,t,10.5,CX,1380,80,11);
  // words
  const k1=p(t,10.5,10.82);if(k1>0){const y=mix(1340,560,back(ex(k1),1.1)),s=mix(.02,.232,back(k1,1.6))*(1+.02*Math.sin(u*9));const r=(1-k1)*.5;extrude(c,'surp',CX,y,s,12,0,2.4,'#7a0309',{rot:r});word(c,'surp',CX,y,s,{rot:r})}
  if(t>=11){const st=2100*el(p(t,11.06,11.85),1.9,4.6),k=p(t,11,11.16),s=Math.min(.32,970/(2741+st))*back(k,1.6),wv=(i,n,g)=>({y:0}),y=930;
    extrude(c,'sweet',CX,y,s,12,0,2.4,'#7a0309',{st});word(c,'sweet',CX,y,s,{st,fill:INK});
    // smile underline follows the stretch
    const w=440*cl(st/2100,0,1.2),h=io(p(t,11.2,11.5));if(h>0){c.strokeStyle=WH;c.lineWidth=20;c.lineCap='round';c.beginPath();for(let i=0;i<=40*h;i++){const a=1-i/20,x=CX+a*w*.72,yy=y+175+70*(1-a*a);i?c.lineTo(x,yy):c.moveTo(x,yy)}c.stroke()}
    ticks(c,CX+400,790,50,140,-1.1,-.4,3,p(t,11.1,11.55),WH,18);ticks(c,CX-400,790,50,140,Math.PI+.4,Math.PI+1.1,3,p(t,11.1,11.55),WH,18)}
  confetti(c,t,11.0,140,1250,34,71,.8);confetti(c,t,11.0,940,1250,34,133,.8);
  // box
  c.save();c.translate(CX,by+190);c.scale(1+sq+pre*.6,1-sq-pre);c.rotate(shk);const bw=440,bh=330;
  c.fillStyle='rgba(90,0,6,.45)';c.beginPath();c.ellipse(0,6,290,30,0,0,7);c.fill();
  let g=c.createLinearGradient(-bw/2,0,bw/2,0);g.addColorStop(0,'#26262e');g.addColorStop(.5,'#15151a');g.addColorStop(1,'#0a0a0d');c.fillStyle=g;rr(c,-bw/2,-bh,bw,bh,18);c.fill();c.fillStyle=WH;c.fillRect(-42,-bh,84,bh);
  if(op>0){c.fillStyle='#fff';c.beginPath();c.ellipse(0,-bh,bw/2-8,16,0,0,7);c.fill()}
  const v=Math.max(0,t-10.5);c.save();c.translate(v*1500,-bh-v*2000+1500*v*v);c.rotate(v*7);if(v<1){c.fillStyle='#2e2e37';rr(c,-bw/2-26,-78,bw+52,86,16);c.fill();c.fillStyle=WH;c.fillRect(-46,-78,92,86);c.strokeStyle=WH;c.lineWidth=26;c.lineJoin='round';for(const d of[-1,1]){c.beginPath();c.moveTo(0,-84);c.bezierCurveTo(d*50,-200,d*190,-190,d*150,-110);c.bezierCurveTo(d*130,-76,d*50,-80,0,-84);c.stroke()}}c.restore();
  c.restore();c.restore();
  if(X>0){ // implosion
    c.strokeStyle=WH;c.lineCap='round';for(let i=0;i<46;i++){const a=rnd(i)*6.283,r=1500*Math.pow(1-p(t,11.55+rnd(i+2)*.12,11.95),1.6)*(.4+rnd(i+7)),l=60+240*(1-X);c.lineWidth=3+5*rnd(i+3);c.globalAlpha=p(t,11.55,11.7);c.beginPath();c.moveTo(CX+Math.cos(a)*r,CY+Math.sin(a)*r);c.lineTo(CX+Math.cos(a)*(r+l),CY+Math.sin(a)*(r+l));c.stroke()}c.globalAlpha=1;
    c.fillStyle=INK;const R=mix(1300,0,p(t,11.62,11.93));c.beginPath();c.rect(-90,-90,W+180,H+180);c.moveTo(CX+Math.max(0,R),CY);c.arc(CX,CY,Math.max(0,R),0,Math.PI*2,true);c.fill();
    tri(c,CX,CY,60*back(p(t,11.88,11.98),2));c.fillStyle=WH;c.fill()}
}
// ---------- F: logo
function sceneF(c,t){const u=t-12;c.fillStyle=INK;c.fillRect(0,0,W,H);
  const LW=1060/1213,k=ex(p(t,12.02,12.75)),z=mix(16,1,k)*(1+.018*u),fx=643,fy=533; // triangle anchor
  const ty=mix(CY,730+(533-620)*LW,k),tx=mix(CX,540+(643-618)*LW,k);
  rad(c,CX,760,1150,`rgba(200,8,16,${.35*p(t,12.1,12.5)+.45*dec(t,12.05,2.5)+.05*Math.sin(u*Math.PI*4)*p(t,12.6,13)})`,'rgba(8,8,11,0)');
  rays(c,CX,740,18,t*.12,`rgba(243,18,26,${.05+.12*dec(t,12.05,2)})`);
  for(let i=0;i<3;i++)ring(c,CX,740,1300*eo(p(t,12.08+i*.09,13+i*.12)),(46-12*i)*(1-p(t,12.08+i*.09,13)),i===1?WH:RED,.8*(1-p(t,12.08+i*.09,13)));
  dust(c,t,70,40,'#ff5a5a',130);
  // spark burst
  c.lineCap='round';for(let i=0;i<60;i++){const a=rnd(i+50)*6.283,v=500+1500*rnd(i+80),q=t-12.06;if(q>0&&q<1){const r=v*(1-Math.exp(-3*q))/2+200,l=90*Math.exp(-4*q);c.globalAlpha=1-q;c.strokeStyle=i%3?RED:WH;c.lineWidth=5;c.beginPath();c.moveTo(CX+Math.cos(a)*r,740+Math.sin(a)*r);c.lineTo(CX+Math.cos(a)*(r+l),740+Math.sin(a)*(r+l));c.stroke()}}c.globalAlpha=1;
  const s=LW*z;const dl=q=>{q.save();q.translate(tx,ty);q.scale(s,s);q.translate(-fx,-fy);q.drawImage(LOGO,0,0);q.restore()};
  if(z<1.6)glow(c,dl,16,.4+.7*dec(t,12.6,2)+.12*Math.sin(u*Math.PI*4));
  dl(c);
  // light sweep clipped to the logo alpha
  for(const b of[12.8,14.1]){const w=p(t,b,b+.6);if(w>0&&w<1){T.clearRect(0,0,W,H);dl(T);T.globalCompositeOperation='source-in';const x=mix(-300,1500,io(w)),g=T.createLinearGradient(x-150,0,x+150,110);g.addColorStop(0,'rgba(255,255,255,0)');g.addColorStop(.5,'rgba(255,255,255,.6)');g.addColorStop(1,'rgba(255,255,255,0)');T.fillStyle=g;T.fillRect(0,0,W,H);T.globalCompositeOperation='source-over';c.save();c.globalCompositeOperation='lighter';c.drawImage(T.canvas,0,0);c.restore()}}
  // tagline
  const a=p(t,12.95,13.3);if(a>0){const n=GL.wait.g.length;word(c,'wait',CX,1325,.115,{per:i=>{const k=ex(p(t,12.95+(n-1-i)*.022,13.3+(n-1-i)*.022));return{y:700*(1-k),s:k}},fill:WH})}
  if(t>=13.5){const st=5200*ex(p(t,13.55,14.5))+60*(t-13.5),k=p(t,13.5,13.68),s=mix(.2,.118,ex(p(t,13.55,14.4)))*mix(1.7,1,ex(k)),y=1520;c.globalAlpha=cl(k*3);
    glow(c,q=>word(q,'soon2',CX,y,s,{st,fill:'#d00c14'}),9,.9);word(c,'soon2',CX,y,s,{st,fill:'#ff232c'});c.globalAlpha=1;
    ticks(c,CX+380,y-60,40,90,-1.1,-.4,3,p(t,13.6,14.1),WH,12);ticks(c,CX-380,y-60,40,90,Math.PI+.4,Math.PI+1.1,3,p(t,13.6,14.1),WH,12)}
  c.fillStyle=WH;c.globalAlpha=.9*dec(t,12.03,12)*(t>12.03);c.fillRect(0,0,W,H);c.globalAlpha=1;
}
// ---------- master
const HITS=[[1.05,16],[1.95,14],[2.45,16],[2.95,18],[4,34],[5,38],[6,14],[6.25,14],[6.5,14],[6.75,14],[7,18],[8.17,14],[8.55,18],[9,24],[10.16,30],[10.5,30],[11,24],[12.05,46],[13.5,16]];
function scene(t){const c=S;let sx=0,sy=0,r=0,ab=0;for(const[h,a]of HITS)if(t>=h&&t<h+.6){const e=Math.exp(-(t-h)*11)*a;sx+=e*Math.sin((t-h)*95+h);sy+=e*Math.cos((t-h)*83+h*2);r+=e*.00035*Math.sin((t-h)*70);ab+=e*.55}
  c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.globalCompositeOperation='source-over';
  const zz=1+Math.min(.05,(Math.abs(sx)+Math.abs(sy))*.0011+Math.abs(r)*2);c.translate(CX+sx,CY+sy);c.rotate(r);c.scale(zz,zz);c.translate(-CX,-CY);
  // slice transition B -> C
  if(t>=5.74&&t<6){sceneB(c,t);const k=p(t,5.74,6);P.setTransform(1,0,0,1,0,0);P.fillStyle=WH;P.fillRect(0,0,W,H);
    for(let i=0;i<8;i++){const q=Math.pow(p(k,i%2*.1+(i*.05),.62+i*.05),3),d=i%2?1:-1;c.save();c.beginPath();c.moveTo(-60,i*240-60);c.lineTo(W+60,i*240-160+100);c.lineTo(W+60,(i+1)*240-60);c.lineTo(-60,(i+1)*240-60);c.clip();c.fillStyle=i%2?RED:WH;const x=d>0?-W-120+ (W+120)*q*1.0:W+120-(W+120)*q;c.fillRect(x-60,i*240-80,W+180,260);if(i%2){const q2=Math.pow(p(k,.35+i*.03,.98),3);c.fillStyle=WH;c.fillRect((d>0?-W-120+(W+120)*q2:0)-60,i*240-80,W+180,260)}c.restore()}}
  else if(t<4)sceneA(c,t);else if(t<6)sceneB(c,t);else if(t<8)sceneC(c,t);else if(t<9.98)sceneD(c,t);else if(t<12)sceneE(c,t);else sceneF(c,t);
  return ab}
let noise;function mkNoise(){noise=[];for(let k=0;k<6;k++){const n=mk(540,960),d=n.createImageData(540,960);for(let i=0;i<d.data.length;i+=4){const v=128+(rnd(i*.37+k*991.3)-.5)*70;d.data[i]=d.data[i+1]=d.data[i+2]=v;d.data[i+3]=255}n.putImageData(d,0,0);noise.push(n.canvas)}}
const CA=mk(),CB=mk();
function render(f,fps=60,N=4){const o=octx;o.setTransform(1,0,0,1,0,0);let ab=0;for(let i=0;i<N;i++){ab=scene((f+i/N*.6)/fps);o.globalCompositeOperation='source-over';o.globalAlpha=1/(i+1);o.drawImage(S.canvas,0,0)}o.globalAlpha=1;
  if(ab>1.2){const mkc=(q,col)=>{q.globalCompositeOperation='copy';q.drawImage(out,0,0);q.globalCompositeOperation='multiply';q.fillStyle=col;q.fillRect(0,0,W,H)};mkc(CA,'#f00');mkc(CB,'#0ff');o.globalCompositeOperation='copy';o.fillStyle='#000';o.fillRect(0,0,W,H);o.globalCompositeOperation='lighter';o.drawImage(CA.canvas,-ab*2,0,W+ab*2,H);o.drawImage(CB.canvas,0,0,W+ab*2,H);o.globalCompositeOperation='source-over'}
  const t=f/fps;if(t<4||(t>=5&&t<5.74)||(t>=8&&t<9.7)||t>=11.95){const g=o.createRadialGradient(CX,CY,650,CX,CY,1250);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,'rgba(0,0,0,.6)');o.fillStyle=g;o.fillRect(0,0,W,H)}
  o.globalCompositeOperation='overlay';o.globalAlpha=.16;o.drawImage(noise[f%6],0,0,W,H);o.globalAlpha=1;o.globalCompositeOperation='source-over'}
window.init=async(gl,logo,font)=>{GL=gl;const ff=new FontFace('Alex',`url(${font})`,{weight:'900'});await ff.load();document.fonts.add(ff);LOGO=new Image();LOGO.src=logo;await LOGO.decode();mkNoise()};
window.shot=(f,N,q)=>{render(f,60,N);return out.toDataURL('image/jpeg',q||.96)};
