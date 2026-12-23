// One continuous world: the logo's play triangle pulls a thread from word to word; the camera follows it.
const DUR=20,TH=15;
const CELLS=[[0,0,'ink'],[1,0,'red'],[1,-1,'ink'],[2,-1,'white'],[2,0,'ink'],[3,0,'red'],[3,1,'ink']];
const COL={ink:INK,red:'#E90F18',white:'#F4F4F6'},THC={ink:'#ff2029',red:'#ffffff',white:'#E90F18'},HEADC={ink:'#ffffff',red:'#ffffff',white:'#0a0a0d'};
const LW=1060/1213,LOX=540-618*LW,LOY=720-620*LW,lx=x=>LOX+x*LW,ly=y=>LOY+y*LW;
// ---------- path
const pts=[],marks=[];let cell=0;
const org=i=>[CELLS[i][0]*W,CELLS[i][1]*H];
function to(x,y){const[ox,oy]=org(cell);const X=ox+x,Y=oy+y,l=pts[pts.length-1];if(!l){pts.push({x:X,y:Y,s:0});return}
  const d=Math.hypot(X-l.x,Y-l.y),n=Math.max(1,Math.ceil(d/6));for(let i=1;i<=n;i++)pts.push({x:mix(l.x,X,i/n),y:mix(l.y,Y,i/n),s:l.s+d*i/n})}
function cur(){const[ox,oy]=org(cell),l=pts[pts.length-1];return[l.x-ox,l.y-oy]}
function bz(x1,y1,x2,y2,x,y){const[x0,y0]=cur();for(let i=1;i<=40;i++){const k=i/40,q=1-k;to(q*q*q*x0+3*q*q*k*x1+3*q*k*k*x2+k*k*k*x,q*q*q*y0+3*q*q*k*y1+3*q*k*k*y2+k*k*k*y)}}
function arc(cx,cy,r,a0,a1){const n=Math.ceil(Math.abs(a1-a0)*r/8);for(let i=0;i<=n;i++){const a=mix(a0,a1,i/n);to(cx+r*Math.cos(a),cy+r*Math.sin(a))}}
function seg(L,r){ // rounded polyline
  for(let i=0;i<L.length;i++){const p=L[i];if(i===L.length-1||!r){to(...p);continue}const a=i?L[i-1]:cur(),b=L[i+1],da=Math.hypot(a[0]-p[0],a[1]-p[1]),db=Math.hypot(b[0]-p[0],b[1]-p[1]),k=Math.min(r,da/2,db/2);
    const A=[p[0]+(a[0]-p[0])*k/da,p[1]+(a[1]-p[1])*k/da],B=[p[0]+(b[0]-p[0])*k/db,p[1]+(b[1]-p[1])*k/db];to(...A);bz(mix(A[0],p[0],.56),mix(A[1],p[1],.56),mix(B[0],p[0],.56),mix(B[1],p[1],.56),...B)}}
const mark=t=>marks.push([t,pts[pts.length-1].s]);
const PI=Math.PI;
// S1: from the centre, loop left, underline to the right
to(540,960);mark(.95);bz(700,960,760,700,540,690);bz(250,680,60,900,110,1130);bz(140,1230,240,1236,330,1222);mark(1.5);bz(520,1190,760,1190,930,1206);mark(2.05);to(1080,1206);
// S2: refresh ring
cell=1;to(0,1206);bz(150,1206,620,1240,860,1206);bz(1010,1180,1010,900,960,760);bz(930,680,790,640,760,560);mark(2.78);
arc(540,560,220,0,-PI*2.16);mark(3.95);arc(540,560,220,-PI*2.16,-PI*2.62);mark(4.32);bz(330,300,50,330,50,160);to(50,0);
// S3: gauge
cell=2;to(50,1920);to(50,1000);bz(50,820,250,880,262,700);mark(5.05);arc(540,700,278,PI,2*PI);mark(6.5);bz(818,790,860,840,930,840);mark(6.85);to(1080,840);
// S4: star
cell=3;to(0,840);bz(120,840,190,760,250,640);const ST5=[];for(let i=0;i<=10;i++){const a=-PI/2-PI*2*(i-1.0)/10-PI*.0,r=i%2?235:112;ST5.push([540+r*Math.cos(a-PI*.4),560+r*Math.sin(a-PI*.4)])}
{const s0=ST5[1];bz(270,600,290,520,...s0);mark(7.55);seg(ST5.slice(2).concat([ST5[1]]),26);mark(8.7);bz(330,250,700,170,860,260);mark(9.25);bz(1035,330,1035,520,1035,760);to(1035,1920)}
// S5: gamepad (counter-clockwise from the right shoulder)
cell=4;to(1035,0);bz(1035,220,900,330,790,400);mark(10.05);
const gp=(x,y)=>[540+x*.92,600+y*.92];
{const B=(a,b,c,d,e,f)=>{const p=gp(a,b),q=gp(c,d),r=gp(e,f);bz(...p,...q,...r)};bz(760,430,745,455,...gp(230,-150));to(...gp(-230,-150));B(-330,-150,-370,-60,-400,80);B(-430,220,-330,270,-240,180);to(...gp(-150,90));to(...gp(150,90));to(...gp(240,180));B(330,270,430,220,400,80);B(370,-60,330,-150,230,-150);mark(11.2);B(130,-260,300,-300,420,-190)}
mark(11.7);{const[x,y]=cur();bz(x+60,y+50,1000,560,1080,560)}
// S6: gift
cell=5;to(0,560);bz(120,560,200,560,330,560);mark(12.62);seg([[330,790],[750,790],[750,560],[540,560]],22);bz(500,470,360,360,370,470);bz(380,560,480,556,540,560);bz(600,556,700,560,710,470);bz(720,360,580,470,540,560);mark(13.7);bz(560,600,700,640,860,600);mark(14.15);bz(1035,560,1035,760,1035,960);to(1035,1920);
// S7: trace the logo frame, dock into its play button
cell=6;to(1035,0);bz(1035,90,900,ly(166),lx(760),ly(166));mark(15.02);
{const L=lx(229),R=lx(1017),T0=ly(166),B0=ly(904),q=.62,rx=300*LW,ry=285*LW,C=(x1,y1,x2,y2,x,y)=>bz(x1,y1,x2,y2,x,y);
to(L+rx,T0);C(L+rx*(1-q),T0,L,T0+ry*(1-q),L,T0+ry);to(L,B0-ry);C(L,B0-ry*(1-q),L+rx*(1-q),B0,L+rx,B0);to(R-rx,B0);C(R-rx*(1-q),B0,R,B0-ry*(1-q),R,B0-ry);to(R,T0+ry);C(R,T0+ry*(1-q),R-rx*(1-q),T0,R-rx,T0);mark(15.95);
to(L+rx,T0);C(L+rx*(1-q),T0,L,T0+ry*(1-q),L,T0+ry);C(L,ly(560),lx(400),ly(535),lx(560),ly(535));to(lx(627),ly(535))}
mark(16.25);
const LEN=pts[pts.length-1].s;
// monotone cubic t -> s
const mt=marks.map(m=>m[0]),ms=marks.map(m=>m[1]),dl=mt.map((_,i)=>i<mt.length-1?(ms[i+1]-ms[i])/(mt[i+1]-mt[i]):0);
const tg=mt.map((_,i)=>i===0||i===mt.length-1?0:2*dl[i-1]*dl[i]/(dl[i-1]+dl[i]));
function sAt(t){if(t<=mt[0])return 0;const n=mt.length;if(t>=mt[n-1])return LEN;let i=0;while(t>mt[i+1])i++;const h=mt[i+1]-mt[i],u=(t-mt[i])/h,u2=u*u,u3=u2*u;return(2*u3-3*u2+1)*ms[i]+(u3-2*u2+u)*h*tg[i]+(-2*u3+3*u2)*ms[i+1]+(u3-u2)*h*tg[i+1]}
{let t=mt[0];for(const q of pts){while(sAt(t)<q.s&&t<17)t+=1/480;q.t=t}} // time the head passes each point
const N_=pts.length;for(let i=0;i<N_;i++){const a=pts[Math.max(0,i-3)],b=pts[Math.min(N_-1,i+3)],d=Math.hypot(b.x-a.x,b.y-a.y)||1;pts[i].nx=-(b.y-a.y)/d;pts[i].ny=(b.x-a.x)/d}
const TAIL=pts.find(q=>q.x<150&&q.y>1100).s;
const idx=s=>{let a=0,b=N_-1;while(a<b){const m=(a+b)>>1;pts[m].s<s?a=m+1:b=m}return a};
// border crossing times
const TC=[];for(let k=1;k<CELLS.length;k++){const[ox,oy]=org(k-1);const q=pts.find((p,i)=>p.t>[0,1.5,3.9,6.4,9,11.5,14][k]&&(p.x>ox+W+1||p.y<oy-1||p.y>oy+H+1));TC.push(q.t)}
window.__info={TC,LEN,marks};
function head(t){const s=sAt(t),i=idx(s),a=pts[Math.max(0,idx(s-46))],b=pts[Math.min(N_-1,idx(s+22))];return{x:pts[i].x,y:pts[i].y,a:s<30||s>LEN-60?0:Math.atan2(b.y-a.y,b.x-a.x),i,s}}
function cam(t){let x=CX,y=CY,z=1;for(let k=1;k<CELLS.length;k++){const a=TC[k-1]-.36,b=TC[k-1]+.40,u=p(t,a,b);if(u<=0)break;const e=u<.5?8*u**4:1-Math.pow(-2*u+2,4)/2;const A=org(k-1),B=org(k);x=mix(A[0],B[0],e)+CX;y=mix(A[1],B[1],e)+CY;z=1-.13*Math.sin(PI*u)}
  let k=TC.filter(q=>t>q).length;const t0=k?TC[k-1]+.4:0,t1=k<TC.length?TC[k]-.36:DUR;const push=.045*Math.sin(PI/2*p(t,t0,t1))*(k<TC.length?1-p(t,t1,t1+.3):1)*(k===6?.5:1);z*=1+push;
  const h=head(t),w=.045;x+=cl(h.x-x,-700,700)*w*(1-p(t,16,16.3));y+=cl(h.y-y,-900,900)*w*(1-p(t,16,16.3));return{x,y,z}}
// ---------- thread
function threadPath(t,o){const i1=idx(sAt(t));const P0=new Path2D();let first=true;const i0=idx(TAIL*io(p(t,1.2,1.75)));for(let i=i0;i<=i1;i+=2){const q=pts[i];if(q.x<o[0]-260||q.x>o[0]+W+260||q.y<o[1]-260||q.y>o[1]+H+260){first=true;continue}
    const age=t-q.t,am=15*Math.exp(-age*3.4)*Math.min(1,age*9),w=am*Math.sin(q.s*.017-t*21);const x=q.x-o[0]+q.nx*w,y=q.y-o[1]+q.ny*w;first?P0.moveTo(x,y):P0.lineTo(x,y);first=false}
  const q=pts[i1];if(!first)P0.lineTo(q.x-o[0],q.y-o[1]);return P0}
function drawThread(c,t,k,al=1){const o=org(k),kind=CELLS[k][2],P0=threadPath(t,o);c.save();c.globalAlpha=al;c.lineCap='round';c.lineJoin='round';
  if(kind==='ink')glow(c,g=>{g.lineCap='round';g.strokeStyle='#c40812';g.lineWidth=26;g.globalAlpha=al;g.stroke(P0)},9,.85);
  else{c.save();c.translate(0,9);c.strokeStyle=kind==='red'?'rgba(90,0,6,.35)':'rgba(20,0,4,.13)';c.lineWidth=TH;c.stroke(P0);c.restore()}
  c.strokeStyle=THC[kind];c.lineWidth=TH;c.stroke(P0);
  c.strokeStyle=kind==='red'?'rgba(233,15,24,.28)':'rgba(255,255,255,.5)';c.lineWidth=3;c.setLineDash([13,11]);c.stroke(P0);c.setLineDash([]);c.restore()}
function drawHead(c,t,k){const h=head(t),o=org(k),kind=CELLS[k][2];if(t>16.33)return;const idle=1-p(t,.9,1.15),r=mix(mix(46,64*LW*1.0,p(t,16,16.25)),185*(1+.05*Math.sin(t*9))*mix(.6,1,back(p(t,0,.3),2)),idle),sq=t<1?1:1+.18*Math.sin(PI*p(t,TC[Math.max(0,TC.findIndex(q=>q>t-.4))]-.36,TC[Math.max(0,TC.findIndex(q=>q>t-.4))]+.4));
  const x=h.x-o[0],y=h.y-o[1];if(x<-200||x>W+200||y<-200||y>H+200)return;
  if(kind==='ink')glow(c,g=>{tri(g,x,y,r*1.25,h.a,sq);g.fillStyle='#e00d17';g.fill()},12,1.05);
  tri(c,x,y,r*1.32,h.a,sq);c.fillStyle=kind==='ink'?'#ff1f29':kind==='red'?'#7d0208':'#E90F18';c.fill();tri(c,x,y,r,h.a,sq);c.fillStyle=kind==='white'?'#fff':'#fff';c.fill()}
// ---------- words: masked rise, right to left
function rise(c,key,x,y,s,t,b,{fill=WH,st=0,gap=.035,dur=.42,sh}={}){const n=GL[key].g.length;if(t<b)return;const done=t>b+dur+gap*n+.05;c.save();if(!done){c.beginPath();c.rect(0,y-900*s,W,1420*s);c.clip()}
  const per=done?undefined:i=>{const k=eo(p(t,b+(n-1-i)*gap,b+(n-1-i)*gap+dur));return{y:1500*(1-k)}};
  if(sh)word(c,key,x,y+6,s,{st,per,fill:sh});word(c,key,x,y,s,{st,per,fill});c.restore()}
function sub(c,key,y,t,b,fill,s=.09){if(t<b)return;const wd=GL[key].w*s,k=eo(p(t,b,b+.5));c.save();c.beginPath();const x1=CX+wd/2+30;c.rect(x1-(wd+60)*k,y-90,(wd+60)*k,170);c.clip();c.globalAlpha=cl(k*1.4);word(c,key,CX+26*(1-k),y,s,{fill});c.restore()}
function bg(c,k,t){const kind=CELLS[k][2];c.fillStyle=COL[kind];c.fillRect(-900,-900,W+1800,H+1800);
  if(kind==='ink'){const g=c.createRadialGradient(CX,k===6?700:760,0,CX,k===6?700:760,1000);g.addColorStop(0,'rgba(150,8,16,.42)');g.addColorStop(1,'rgba(150,8,16,0)');c.fillStyle=g;c.fillRect(-900,-900,W+1800,H+1800)}
  if(kind==='red'){const g=c.createRadialGradient(CX,700,0,CX,700,1300);g.addColorStop(0,'rgba(255,64,58,.7)');g.addColorStop(1,'rgba(150,0,10,.6)');c.fillStyle=g;c.fillRect(-900,-900,W+1800,H+1800)}
  // quiet dot grid, ripples outward from the station when the head arrives
  const t0=k?TC[k-1]+.1:.95;c.fillStyle=kind==='white'?'#d3d3da':kind==='red'?'rgba(255,255,255,.16)':'rgba(255,255,255,.075)';c.beginPath();for(let y=-3;y<19;y++)for(let x=-3;x<12;x++){const X=60+x*120,Y=60+y*120,w=Math.max(0,1-Math.abs(Math.hypot(X-CX,Y-700)-(t-t0)*1700)/240)*(t>t0);c.moveTo(X+9,Y);c.arc(X,Y,3.4+9*w,0,7)}c.fill()}
// ---------- stations (local coordinates 1080x1920)
const SC=[
function(c,t){const f=1-p(t,.95,1.1);ring(c,CX,CY,250+700*eo(p(t,.1,.9)),9*(1-p(t,.1,.9)),'#ff2029',(1-p(t,.1,.9))*f);ring(c,CX,CY,250+700*eo(p(t,.62,1.3)),9*(1-p(t,.62,1.3)),'#fff',.7*(1-p(t,.62,1.3))*(t>.62));
  const st=1050*el(p(t,1.875,2.6),1.3,5)*(t>1.875),s=Math.min(.42,900/(1967+st));
  rise(c,'soon',CX,960,s,t,1.25,{st});sub(c,'s1',1370,t,1.7,'#ffb9bb')},
function(c,t){const pr=io(p(t,2.78,3.95));
  c.strokeStyle='rgba(255,255,255,.18)';c.lineWidth=TH;c.beginPath();c.arc(CX,560,220,0,7);c.stroke();
  if(t>2.6){const b=back(p(t,3.9,4.12),3);c.save();c.translate(CX,560);const q=t>3.9?1+.18*Math.sin(PI*p(t,3.9,4.15)):1;c.scale(q,q);c.globalAlpha=p(t,2.65,2.8);c.fillStyle=WH;c.font='700 106px Alex';c.textAlign='center';c.fillText(Math.round(100*io(p(Math.floor(t*30+1e-4)/30,2.78,3.93)))+'%',0,38);c.restore()}
  rise(c,'upd',CX,985,.265,t,2.5,{sh:'rgba(90,0,6,.4)'});rise(c,'new',CX,1365,.355,t,3.125,{sh:'rgba(90,0,6,.4)'});
  sub(c,'s2',1660,t,3.6,'#ffe3e4')},
function(c,t){const v=cl((head(t).s-ms[mt.indexOf(5.05)])/(ms[mt.indexOf(6.5)]-ms[mt.indexOf(5.05)])),a=PI+PI*v,sk=v>.97?Math.sin(t*70)*.02:0;
  c.strokeStyle='rgba(255,255,255,.12)';c.lineWidth=TH;c.lineCap='round';c.beginPath();c.arc(CX,700,278,PI,2*PI);c.stroke();
  for(let i=0;i<=16;i++){const u=i/16,q=PI+PI*u,on=u<=v+.01,L=i%4?20:38,g=p(t,4.95+i*.012,5.2+i*.012);c.strokeStyle=on?(u>.7?'#ff2029':WH):'rgba(255,255,255,.25)';c.lineWidth=i%4?6:9;c.beginPath();c.moveTo(CX+Math.cos(q)*(232),700+Math.sin(q)*232);c.lineTo(CX+Math.cos(q)*(232-L*g),700+Math.sin(q)*(232-L*g));if(g>0)c.stroke()}
  const g=back(p(t,5,5.3),1.6);if(g>0){c.save();c.translate(CX,700);c.rotate(a+sk);c.scale(g,g);c.fillStyle=WH;c.beginPath();c.moveTo(-34,-13);c.lineTo(176,-3);c.lineTo(176,3);c.lineTo(-34,13);c.fill();c.fillStyle='#ff2029';c.beginPath();c.arc(0,0,27,0,7);c.fill();c.fillStyle=INK;c.beginPath();c.arc(0,0,10,0,7);c.fill();c.restore()}
  // speed streaks
  for(let i=0;i<16;i++){const y=150+rnd(i+4)*680,q=((t*(1.5+rnd(i)*1.6)+rnd(i*3))%1),l=140+260*rnd(i+8);c.globalAlpha=.34*v*Math.sin(PI*q);c.strokeStyle=i%3?'#fff':'#ff2029';c.lineWidth=4;c.beginPath();c.moveTo(-300+q*1700,y);c.lineTo(-300+q*1700-l,y);c.stroke()}c.globalAlpha=1;
  rise(c,'imp',CX+22,965,.235,t,5.0,{gap:.028});rise(c,'perf',CX+22,1275,.28,t,5.625,{fill:'#ff2a33'});sub(c,'s3',1600,t,6.1,WH)},
function(c,t){const f=p(t,8.7,8.95);if(f>0){c.save();c.beginPath();ST5.slice(1).forEach((q,i)=>i?c.lineTo(...q):c.moveTo(...q));c.closePath();c.clip();c.fillStyle='#E90F18';c.beginPath();c.arc(CX,560,260*eo(f),0,7);c.fill();c.restore();
    for(const[x,y,r,b]of[[215,330,58,8.74],[880,420,74,8.8],[250,760,46,8.86],[830,730,54,8.9],[560,215,38,8.94]]){const k=p(t,b,b+.35);if(k>0){star(c,x,y,r*back(k,2.6),(1-k)*2+t*.6);c.fillStyle=r>50?INK:'#E90F18';c.fill()}}}
  rise(c,'chg',CX,1000,.275,t,7.5,{fill:INK});
  const h=io(p(t,8.2,8.5)),st=720*el(p(t,8.75,9.5),1.5,5)*(t>8.75),s=Math.min(.35,810/(2371+st));
  if(h>0){c.save();c.translate(CX-6,1345);c.rotate(-.025);c.fillStyle='#E90F18';const w=920*h;c.beginPath();c.roundRect(460-w,-165,w,330,38);c.fill();c.restore()}
  rise(c,'spec',CX-6,1337,s,t,8.125,{fill:h>.75?WH:'#E90F18',st});sub(c,'s4',1660,t,8.75,INK,.088)},
function(c,t){ // falling blocks at the edges
  for(let i=0;i<8;i++){const z=34,x=[30,960,70,900,20,985,60,930][i],y=((rnd(i+3)*1700+Math.floor(t*14+i*3)*36)%2100)-160;c.globalAlpha=.5;const w=i%2;for(const[a,b]of TET[i%5])block(c,x+a*z,y+b*z,z-2,w?WH:'#ff2029',w?'#fff':'#ff6a6a',w?'#b9b9c4':DRED)}c.globalAlpha=1;
  const T0=10.65,d=(k)=>back(p(t,T0+k*.08,T0+k*.08+.25),2.4);c.save();c.translate(CX,600);const wb=t>11.25?Math.sin((t-11.25)*24)*.05*Math.exp(-(t-11.25)*3):0;c.rotate(wb);c.scale(.92,.92);
  let k=d(0);if(k>0){c.save();c.translate(-215,-20);c.scale(k,k);c.fillStyle=WH;c.beginPath();c.roundRect(-31,-92,62,184,14);c.fill();c.beginPath();c.roundRect(-92,-31,184,62,14);c.fill();c.restore()}
  const on=t>11.2?Math.floor((t-11.2)/.15625)%4:-1;[[0,-66],[66,0],[0,66],[-66,0]].forEach(([x,y],i)=>{const k=d(1+i);if(k>0){c.beginPath();c.arc(215+x,-20+y,(i===on?38:32)*k,0,7);c.fillStyle=i===on?WH:'#ff2029';c.fill()}});
  k=d(5);if(k>0){tri(c,0,-34,36*k);c.fillStyle=WH;c.fill()}c.restore();
  rise(c,'gam',CX,1020,.37,t,10.0);rise(c,'newf',CX,1360,.33,t,10.625,{fill:'#ff2a33'});
  ticks(c,CX+425,1215,20,95,-1.25,-.35,3,p(t,10.8,11.35),WH,14);ticks(c,CX-425,1215,20,95,PI+.35,PI+1.25,3,p(t,10.8,11.35),WH,14);sub(c,'s5',1665,t,11.25,WH)},
function(c,t){const o=p(t,13.75,13.95);
  if(o>0){const g=c.createLinearGradient(0,560,0,60);g.addColorStop(0,`rgba(255,245,240,${.6*o})`);g.addColorStop(1,'rgba(255,245,240,0)');c.fillStyle=g;c.beginPath();c.moveTo(345,556);c.lineTo(735,556);c.lineTo(1010,40);c.lineTo(70,40);c.fill()}
  const q=p(t,13.3,13.6);if(q>0){c.globalAlpha=q;c.fillStyle='rgba(120,0,8,.45)';c.beginPath();c.roundRect(338,568,404,214,14);c.fill();c.fillStyle=WH;c.fillRect(518,568,44,214*eo(q));c.globalAlpha=1}
  confetti(c,t,13.75,CX,560,90,11,.95);
  rise(c,'surp',CX-8,1005,.265,t,12.5,{sh:'rgba(90,0,6,.4)'});const st=1100*el(p(t,13.75,14.5),1.6,5)*(t>13.75),s=Math.min(.42,850/(2059+st));rise(c,'swt',CX-14,1345,s,t,13.125,{st,sh:'rgba(90,0,6,.4)'});sub(c,'s6',1660,t,13.6,'#fff')},
function(c,t){const T0=16.25,k=p(t,T0,T0+.05);dust(c,t,50,40,'#ff5a5a',90);
  for(let i=0;i<3;i++)ring(c,CX,ly(535),340+1000*eo(p(t,T0+i*.09,T0+1+i*.1)),(40-11*i)*(1-p(t,T0+i*.09,T0+1)),i===1?WH:'#ff2029',.75*(1-p(t,T0+i*.09,T0+1))*(t>T0));
  if(k>0){const z=1+.09*Math.exp(-(t-T0)*7)*Math.cos((t-T0)*20),dlg=q=>{q.save();q.translate(CX,ly(535));q.scale(z,z);q.translate(-CX,-ly(535));q.globalAlpha=k;q.drawImage(LOGO,LOX,LOY,1213*LW,1297*LW);q.restore()};
    glow(c,dlg,16,.4+.9*dec(t,T0,3)+.08*Math.sin(t*5));dlg(c);
    for(const b of[16.6,18.6]){const w=p(t,b,b+.65);if(w>0&&w<1){const m=c.getTransform();T.setTransform(1,0,0,1,0,0);T.clearRect(0,0,W,H);T.setTransform(m);dlg(T);T.globalCompositeOperation='source-in';const x=mix(-250,1350,io(w)),g=T.createLinearGradient(x-150,0,x+150,110);g.addColorStop(0,'rgba(255,255,255,0)');g.addColorStop(.5,'rgba(255,255,255,.6)');g.addColorStop(1,'rgba(255,255,255,0)');T.fillStyle=g;T.fillRect(-200,-200,W+400,H+400);T.globalCompositeOperation='source-over';T.setTransform(1,0,0,1,0,0);c.save();c.setTransform(1,0,0,1,0,0);c.globalCompositeOperation='lighter';c.drawImage(T.canvas,0,0);c.restore()}}
    c.fillStyle=WH;c.globalAlpha=.3*dec(t,T0,13);c.fillRect(-100,-100,W+200,H+200);c.globalAlpha=1}
  rise(c,'fin',CX,1330,.122,t,16.875,{gap:.022});
  if(t>17.5){const st=2700*ex(p(t,17.62,18.6))+22*(t-17.5),s=Math.min(.24,760/(1967+st));glow(c,g=>rise(g,'soon',CX,1530,s,t,17.5,{st,fill:'#d00c14'}),9,.8);rise(c,'soon',CX,1530,s,t,17.5,{st,fill:'#ff2a33'})}
  sub(c,'wait',1712,t,18.125,WH)}];
const TET=[[[0,0],[1,0],[2,0],[1,1]],[[0,0],[0,1],[1,1],[1,2]],[[0,0],[1,0],[0,1],[1,1]],[[0,0],[0,1],[0,2],[1,2]],[[0,0],[1,0],[2,0],[3,0]]];
function block(c,x,y,z,col,hi,lo){c.fillStyle=col;c.fillRect(x,y,z,z);c.fillStyle=hi;c.fillRect(x,y,z,z*.1);c.fillRect(x,y,z*.1,z);c.fillStyle=lo;c.fillRect(x,y+z*.9,z,z*.1);c.fillRect(x+z*.9,y,z*.1,z)}
function confetti(c,t,t0,x0,y0,n,seed,pow=1){const u=t-t0;if(u<0)return;const cols=[WH,'#fff',INK,'#ff8a8a','#7a0309'];for(let i=0;i<n;i++){const a=-PI/2+(rnd(seed+i)-.5)*2.3,v=(900+2100*rnd(seed+i*2.3))*pow,d=1.9,x=x0+Math.cos(a)*v*(1-Math.exp(-d*u))/d*1.1,y=y0+Math.sin(a)*v*(1-Math.exp(-d*u))/d+560*u*u,z=9+16*rnd(i*5+seed);if(y>H)continue;c.save();c.translate(x,y);c.rotate(rnd(i)*6+u*(rnd(i+9)-.5)*14);c.scale(1,Math.cos(u*(6+9*rnd(i+4))+i));c.fillStyle=cols[i%5];if(i%4===0){c.beginPath();c.arc(0,0,z*.6,0,7);c.fill()}else c.fillRect(-z,-z*.4,z*2,z*.8);c.restore()}}
// ---------- compose
const HITS=[[1.25,9],[2.5,13],[3.125,9],[5,13],[5.625,9],[7.5,13],[8.125,9],[10,13],[10.625,9],[12.5,13],[13.75,20],[16.25,40],[17.5,9]];
function scene(t){const c=S;let sx=0,sy=0,ab=0;for(const[h,a]of HITS)if(t>=h&&t<h+.6){const e=Math.exp(-(t-h)*11)*a;sx+=e*Math.sin((t-h)*95+h);sy+=e*Math.cos((t-h)*83+h*2);ab+=e*.4}
  c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.globalCompositeOperation='source-over';c.fillStyle=INK;c.fillRect(0,0,W,H);
  const m=cam(t);
  let pair=null,cur_=0;for(let k=1;k<CELLS.length;k++){if(t>=TC[k-1]-.36)cur_=k;if(t>=TC[k-1]-.36&&t<TC[k-1]+.4)pair=k}
  for(const k of(pair?[pair-1,pair]:[cur_])){const[ox,oy]=org(k),L=(ox-m.x)*m.z+CX+sx,U=(oy-m.y)*m.z+CY+sy;
    c.save();c.translate(L,U);c.scale(m.z,m.z);c.beginPath();
    if(pair){const o=org(k===pair?pair-1:pair),dx=Math.sign(o[0]-ox),dy=Math.sign(o[1]-oy);c.rect(dx<0?0:-2000,dy<0?0:-2000,dx?W+2000+(dx>0?1:0):W+4000,dy?H+2000+(dy>0?1:0):H+4000)}else c.rect(-2000,-2000,W+4000,H+4000);
    c.clip();bg(c,k,t);SC[k](c,t);
    const al=k===6?1-p(t,16.25,16.45):1;if(al>0&&t>.95)drawThread(c,t,k,al);drawHead(c,t,k);c.restore()}
  return ab}
let noise;function mkNoise(){noise=[];for(let k=0;k<6;k++){const n=mk(540,960),d=n.createImageData(540,960);for(let i=0;i<d.data.length;i+=4){const v=128+(rnd(i*.37+k*991.3)-.5)*70;d.data[i]=d.data[i+1]=d.data[i+2]=v;d.data[i+3]=255}n.putImageData(d,0,0);noise.push(n.canvas)}}
const CA=mk(),CB=mk();
function render(f,fps=60,N=4){const o=octx;o.setTransform(1,0,0,1,0,0);let ab=0;const t=f/fps,fast=TC.some(q=>Math.abs(t-q)<.42);if(N>3&&!fast)N=4;for(let i=0;i<N;i++){ab=scene((f+i/N*.55)/fps);o.globalCompositeOperation='source-over';o.globalAlpha=1/(i+1);o.drawImage(S.canvas,0,0)}o.globalAlpha=1;
  if(ab>1.2){const mkc=(q,col)=>{q.globalCompositeOperation='copy';q.drawImage(out,0,0);q.globalCompositeOperation='multiply';q.fillStyle=col;q.fillRect(0,0,W,H)};mkc(CA,'#f00');mkc(CB,'#0ff');o.globalCompositeOperation='copy';o.fillStyle='#000';o.fillRect(0,0,W,H);o.globalCompositeOperation='lighter';o.drawImage(CA.canvas,-ab*2,0,W+ab*2,H);o.drawImage(CB.canvas,0,0,W+ab*2,H);o.globalCompositeOperation='source-over'}
  o.globalCompositeOperation='overlay';o.globalAlpha=.13;o.drawImage(noise[f%6],0,0,W,H);o.globalAlpha=1;o.globalCompositeOperation='source-over'}
window.init=async(gl,logo,font)=>{GL=gl;const ff=new FontFace('Alex',`url(${font})`,{weight:'700'});await ff.load();document.fonts.add(ff);LOGO=new Image();LOGO.src=logo;await LOGO.decode();mkNoise();console.log(JSON.stringify(window.__info))};
window.shot=(f,N,q)=>{render(f,60,N);return out.toDataURL('image/jpeg',q||.96)};
