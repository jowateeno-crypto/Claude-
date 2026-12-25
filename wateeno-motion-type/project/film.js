const E=require('./eng.js'),{cl,lerp,seg,eo,ei,eio,sm,spr,rnd,draw,fit,lay,loadImage}=E;const fs=require('fs');
const BK='#0b0b0d',WH='#f3f1ed',RD='#e30f1a',GR='#d6d2ca';const W=1080,H=1920;const DUR=25;
const I={};async function load(){for(const[n,c]of[['pp',150],['sv',130]])for(let i=0;i<c;i++){const p=`${__dirname}/../OB/${n}_${String(i).padStart(3,'0')}.png`;if(fs.existsSync(p))I[n+i]=await loadImage(p);const w=p.replace('/OB/','/OW/');if(fs.existsSync(w)){I[n+i]=await loadImage(w);I[n+i].wide=1}}
 I.logo=await loadImage(process.env.LOGO||__dirname+'/../logo.png')}
const img=(n,f,m)=>{f=Math.round(cl(f,0,m));return I[n+f]};
const di=(c,m,x,y,z)=>m.wide?(c.drawImage(m,x-z/2,y-z/2,z*2,z*2),y+z*1.5<H&&c.drawImage(m,0,1994,2000,3,x-z/2,y+z*1.5-2,z*2,H-y-z*1.5+4)):c.drawImage(m,x,y,z,z);
const bg=(c,k)=>{c.fillStyle=k;c.fillRect(-2,-2,W+4,H+4)};
const clip=(c,fn,f)=>{c.save();c.beginPath();fn(c);c.clip();f();c.restore()};
const at=(c,x,y,s,f,r=0,sy=s)=>{c.save();c.translate(x,y);c.rotate(r);c.scale(s,sy);c.translate(-x,-y);f();c.restore()};
// line rising from behind a mask; per word delay
function rise(c,p,x,y,size,col,t,o={}){const d=o.d??.045,u0=o.out??99,h=size*1.25;clip(c,k=>k.rect(-W,y-size*1.12,W*3,size*1.55),()=>draw(c,p,{x,y,size,fill:col,w:o.w??1,align:o.align,only:o.only,L:(i,n,wd)=>{const q=o.word?wd*2.2:i;const a=eo((t-q*d)/.55),b=ei((t-u0-q*d*.5)/.3);return{dy:(1-a)*h*1.35-b*h*1.5,r:(1-a)*.18,hide:t<q*d}}}))}
const F=(p,w,W=1)=>fit(p,w,W);
/* A — motion, then pause */
function A(c,t){bg(c,WH);const tf=.98,fr=t<tf?0:eo((t-tf)/.18);const pos=t<tf?t:tf+.03*fr;const s=250;const col=fr?mix('#0b0b0d',GR,fr):BK;
 const wd=lay('وتينو',{size:s}).W+70;for(let r=0;r<8;r++){const dir=r%2?1:-1,y=150+r*252,sp=900+240*rnd(r),off=((dir*pos*sp+r*170)%wd+wd)%wd,ap=eo((t+.12-r*.035)/.5);for(let k=-1;k<4;k++)draw(c,'وتينو',{x:off+k*wd-wd*.3+(1-ap)*dir*-900,y:y+60,size:s,w:.35+.65*(r%2),fill:r===3&&!fr?RD:col})}
 if(t>tf-.02){const q=(t-tf)*60;const im=img('pp',q,59);const shake=t<tf+.25?Math.sin(t*140)*14*(1-(t-tf)/.25):0;
  if(im)di(c,im,540-560+shake,640-560,1120)}
 const b=t-1.4;if(b>0){const y0=1195;const h=eo(b/.4);c.fillStyle=BK;c.fillRect(W*(1-h),y0,W,310);clip(c,k=>k.rect(W*(1-h),y0,W,310),()=>draw(c,'متوقف',{x:540,y:y0+214,size:205,fill:WH,L:(i)=>({dx:(1-eo((b-.06-i*.03)/.5))*500})}))}
 const d=t-1.8;if(d>0){const y0=1505;const h=eo(d/.4);clip(c,k=>k.rect(0,y0,W*h,250),()=>{c.fillStyle=RD;c.fillRect(0,y0,W,250);draw(c,'مؤقتاً فقط',{x:540,y:y0+186,size:134,fill:WH,L:(i)=>({dx:-(1-eo((d-.06-i*.02)/.5))*500})})})}}
function hx(h){return[1,3,5].map(i=>parseInt(h.substr(i,2),16))}function mix(a,b,t){a=hx(a);b=hx(b);return`rgb(${a.map((v,i)=>Math.round(lerp(v,b[i],t))).join()})`}
/* B — malfunction? no */
function B(c,t){bg(c,RD);const s=F('عطل؟',900),k=t<.75;const j=n=>k&&t>.25?(rnd(Math.floor(t*18)*7+n)-.5)*70*(rnd(Math.floor(t*18)+3)>.45?1:0):0;
 if(t<.8){for(let b=0;b<7;b++){const y0=1100-s*1.0+b*s*.2;clip(c,q=>q.rect(0,y0,W,s*.2+1),()=>draw(c,'عطل؟',{x:540+j(b),y:1060,size:s,fill:WH,L:i=>{const a=spr(t-i*.05,2,8);return{s:a}}}))}}
 else{const u=t-.8,z=lerp(1.5,1,eo(u/.35));at(c,540,960,z,()=>{const s1=F('ليس',760),s2=F('عطلاً',760);draw(c,'ليس',{x:540,y:880,size:s1,fill:BK});draw(c,'عطلاً',{x:540,y:1330,size:s2,fill:WH});},(1-eo(u/.35))*-.12);
  if(u>.3){const g=eo((u-.3)/.35);c.save();c.lineCap='butt';c.strokeStyle=BK;c.lineWidth=46;c.beginPath();c.moveTo(1000,1010);c.lineTo(1000-920*g,1010+320*g);c.stroke();c.restore()}}}
/* C — it's a move */
function C(c,t){bg(c,BK);
 if(t<1.35){rise(c,'بل',540,640,190,RD,t-.05,{out:1.15});
  const q=spr(t-.35,1.6,5.5),mv=ei((t-1.02)/.33);const base=F('انتقال',560);draw(c,'انتقال',{x:540,y:1060,size:base,fill:WH,st:{after:2,len:Math.max(0,q)*330+mv*2600},L:i=>({dy:(1-eo((t-.12-i*.03)/.5))*0,sy:t<.12+i*.03?0:Math.max(.001,spr(t-.12-i*.03,2,8))})});}
 else{const u=t-1.35;const s1=F('ننقل التطبيق',900);rise(c,'ننقل التطبيق',540,820,s1,WH,u,{d:.025});
  const s=F('بالكامل',830),v=u-.28;if(v>0){const st=v>1.15?ei((v-1.15)/.35)*2700:0;const a=draw(c,'بالكامل',{x:540,y:1200,size:s,fill:v>1.15?mix(RD,WH,seg(v,1.15,1.45)):RD,st:{after:5,len:st},w:(i)=>cl(spr(v-i*.045,1.5,6),0,1),L:i=>({s:Math.max(0.001,spr(v-i*.045,1.8,7)),hide:v<i*.045})});
   if(v>1.42){const h=eio((v-1.42)/.42);c.fillStyle=WH;const y=1200-s*.1125;c.fillRect(0,y-(y+10)*h-s*.11,W,s*.22+(H+20)*h)}}}}
/* D — new server */
function D(c,t){bg(c,WH);const im=img('sv',t*60,129);if(im)di(c,im,540-560,150,1120);
 rise(c,'إلى سيرفر',540,1390,150,BK,t-.2,{d:.03});const s=F('جديد',860),v=t-.5;if(v>0)draw(c,'جديد',{x:540,y:1700,size:s*.72,fill:RD,w:i=>cl(eo((v-i*.07)/.8)),L:i=>{const a=spr(v-i*.07,1.9,7);return{sy:Math.max(.001,a),dy:(1-eo((v-i*.07)/.4))*120}}})}
/* E — why */
const Qs=F('لماذا؟',900);let qd;function dot(){if(qd)return qd;const A=lay('لماذا؟',{size:Qs}),last=A.R.filter(r=>r.li===A.n-1)[0];const cs=[];let cur;for(const o of last.g.d[1]){if(o[0]==='M'){cur=[];cs.push(cur)}for(let j=1;j<o.length;j+=2)cur.push([o[j],o[j+1]])}
 const b=cs.map(p=>{const x=p.map(q=>q[0]),y=p.map(q=>q[1]);return[Math.min(...x),Math.max(...x),Math.min(...y),Math.max(...y)]}).sort((a,b)=>a[2]-b[2])[0];return qd={x:540-A.W/2+(last.x+(b[0]+b[1])/2)*A.S,y:1040-(b[2]+b[3])/2*A.S,r:(b[1]-b[0])/2*A.S}}
function Eq(c,t){bg(c,BK);const q=dot(),z=t<.75?1+.06*t:1.045+Math.pow(cl((t-.75)/.55),4)*62;c.save();const fx=lerp(540,q.x,eio((t-.55)/.4)),fy=lerp(960,q.y,eio((t-.55)/.4));c.translate(fx,fy);c.scale(z,z);c.translate(-q.x,-q.y);if(t<.55){c.translate(0,0)}
 c.translate(t<.95?(q.x-540)*(1-eio((t-.55)/.4))*0:0,0);const off=1-eio((t-.55)/.4);c.translate((q.x-540)*off,(q.y-960)*off);
 draw(c,'لماذا؟',{x:540,y:1040,size:Qs,fill:WH,L:i=>{const a=spr(t-i*.05,2,7);return{dy:(1-a)*500*(i%2?1:-1),hide:t<i*.05}}});const p=spr(t-.38,2.4,7),qo=(1-spr(t-5*.05,2,7))*500;c.fillStyle=RD;c.beginPath();c.arc(q.x,q.y+qo,q.r*1.25*Math.max(0,p),0,7);c.fill();c.restore()}
/* F — reasons */
function tag(c,t,n,col,dim){rise(c,'لنكون',540,430,120,col,t,{d:.03});for(let i=0;i<3;i++){const a=eo((t-.05*i)/.5);c.fillStyle=i===n?col:dim;const w=i===n?150:46,x=[540+[0,0,0][i]];let X=540-(150+46*2+36)/2;for(let j=2;j>i;j--)X+=(j===n?150:46)+18;c.fillRect(X+w*(1-a),1560,w*a,12)}}
function F1(c,t){bg(c,RD);const T=.0;for(let i=0;i<26;i++){const y=80+i*72+rnd(i)*30,l=200+rnd(i+9)*700,sp=2600+rnd(i+4)*2600,x=W+l-((t*sp+rnd(i+2)*2600)%(W+l*2));c.fillStyle=i%3?'#c40a14':'#f4545c';c.globalAlpha=eo(t/.3);c.fillRect(x,y,l,i%4===0?10:4);c.globalAlpha=1}
 tag(c,t-.05,0,WH,'#a80912');const s=F('أسرع',880),o=ei((t-1.28)/.3);draw(c,'أسرع',{x:540,y:1090,size:s,fill:WH,L:i=>{const a=eo((t-.08-i*.05)/.55),b=cl(spr(t-.08-i*.05,2.2,8),0,1.4);return{dx:(1-a)*1500-o*1900,k:(1-b)*1.1-o*.9,sx:1+(1-a)*.8+o*.8}}});
 rise(c,'استجابة أخف',540,1420,110,WH,t-.4,{d:.025})}
function F2(c,t){bg(c,BK);tag(c,t-.1,1,WH,'#3a3a3f');const a=spr(t-.3,1.5,5),e=ei((t-1.3)/.3);const s=F('أوسع',470);
 for(let i=1;i<7;i++){const r=eo((t-.3-i*.04)/.9);c.strokeStyle='#2b2b30';c.lineWidth=3;const w=(300+i*150)*r,h=(220+i*110)*r;c.strokeRect(540-w/2,960-h/2,w,h)}
 draw(c,'أوسع',{x:540,y:1090,size:s,fill:RD,w:cl(eo((t-.05)/.6)),st:{after:2,len:Math.max(0,a)*400+e*1500},L:i=>({dx:(i<2?1:0)*Math.max(0,a)*0,s:Math.max(.001,spr(t-.05-i*.03,2,8))})});
 rise(c,'مساحة أكبر للنمو',540,1420,110,WH,t-.45,{d:.02})}
function F3(c,t){bg(c,WH);tag(c,t-.25,2,BK,GR);const s=F('أثبت',880),T0=.26,hit=t-T0;const sq=hit>0?Math.exp(-9*hit)*Math.cos(hit*30):0;const y=1090;
 const yy=hit<0?lerp(-300,y,Math.pow(cl((t)/T0),2)):y;const g=eo(hit/.5);if(hit>0){c.fillStyle=BK;c.fillRect(540-430*g,1232,860*g,20);for(let i=0;i<14;i++){const d=rnd(i)*2-1,v=hit*2.2;if(v<1){c.fillStyle=i%2?RD:BK;const z=26*(1-v)*(.5+rnd(i+5));c.fillRect(540+d*(300+v*420),1222-Math.sin(v*3.1)*170*rnd(i+3),z,z)}}}
 c.save();c.translate(540,y);c.scale(1+sq*.10,1-sq*.22);c.translate(-540,-y);draw(c,'أثبت',{x:540,y:yy,size:s,fill:BK});c.restore();
 rise(c,'استقرار أعلى',540,1440,110,RD,t-.5,{d:.025})}
/* Gd — the door opens */
const ROLL=['أفكار','مميزات','تجارب'];
function Gd(c,t){bg(c,RD);for(let i=0;i<9;i++){const r=((i/9+t*.22)%1),z=Math.pow(r,2.2);c.strokeStyle=`rgba(255,255,255,${.22*sm(r*3)*(1-r*.4)})`;c.lineWidth=2+z*10;const w=120+z*1500,h=230+z*2600;c.strokeRect(540-w/2,960-h/2,w,h)}
 rise(c,'ويفتح لنا الباب',540,520,104,WH,t-.25,{d:.02});const s=250,y=1010,st=.45,step=.62;const pos=(()=>{let p=0;for(let i=1;i<3;i++)p+=spr(t-st-i*step,1.7,8);return p})();
 clip(c,q=>q.rect(0,y-330,W,430),()=>{for(let i=0;i<3;i++){const ap=eo((t-st+.1)/.5);const d=i-pos;draw(c,ROLL[i],{x:540,y:y+d*400+(1-ap)*400,size:s,fill:WH,L:()=>({sy:Math.max(.2,1-Math.abs(d)*.6)})})}});
 const v=t-st-.05;if(v>0){const ps=ROLL.reduce((m,_,i)=>m+(t>st+i*step?Math.exp(-10*(t-st-i*step))*.06:0),0);at(c,540,1350,1+ps,()=>draw(c,'جديدة',{x:540,y:1430,size:330,fill:BK,w:i=>cl(eo((v-i*.04)/.6)),L:i=>({s:Math.max(.001,spr(v-i*.04,2,8))})}))}}
function Gm(c,t){ // everything multiplies
 const cols=[[BK,WH],[WH,RD],[BK,RD],[RD,WH],[WH,BK],[BK,WH],[RD,BK]];const w=['أفكار','مميزات','تجارب'];const h=H/7;for(let r=0;r<7;r++){const k=Math.abs(r-3),a=eio((t-k*.05)/.38);if(a<=0)continue;const y=r*h,[b,f]=cols[r];clip(c,q=>q.rect(r%2?0:W*(1-a),y,W*a,h+1),()=>{bg(c,b);if(r===3)draw(c,'وأشياء أكثر',{x:540,y:y+190,size:F('وأشياء أكثر',930),fill:f,L:i=>({s:Math.max(.001,spr(t-.12-i*.025,2,8))})});else{const p=w[r%3],wd=lay(p,{size:200}).W+70,dir=r%2?1:-1,o=((dir*t*520)%wd+wd)%wd;for(let j=-1;j<4;j++)draw(c,p,{x:o+j*wd,y:y+190,size:200,fill:f,w:.9})}})}}
/* Hs — sorry & thanks */
function Hs(c,t){bg(c,WH);const x=960;c.fillStyle=RD;const g=eo((t-.15)/.6);c.fillRect(996,560,14,800*g);
 rise(c,'نعتذر',x,730,190,BK,t-.12,{align:1,d:.035});rise(c,'عن التوقف',x,900,F('عن التوقف',640),BK,t-.24,{align:1,d:.025,w:.2});
 rise(c,'ونشكركم',x,1150,190,RD,t-.75,{align:1,d:.03});rise(c,'على صبركم',x,1320,F('على صبركم',640),BK,t-.9,{align:1,d:.025,w:.2})}
/* Z — play */
const LW=800,LH=LW*1297/1213,LX=140,LY=250,TX=LX+LW*(646/1213),TY=LY+LH*(530/1297);
function Z(c,t){bg(c,BK);const f=60+t*60*1.05,k=eio((t-1.22)/.5);const im=img('pp',f,149);
 if(t>1.5){const r=eo((t-1.5)/.9)*1300;clip(c,q=>q.arc(TX,TY,r,0,7),()=>{at(c,TX,TY,lerp(1.12,1,eo((t-1.5)/1.1)),()=>c.drawImage(I.logo,LX,LY,LW,LH))});
  const rr=eo((t-1.5)/1.0);c.strokeStyle=RD;c.lineWidth=26*(1-rr);if(rr<1){c.beginPath();c.arc(TX,TY,rr*1100,0,7);c.stroke()}}
 if(im&&t<1.62){const z=lerp(1300,285,k);c.globalAlpha=1-seg(t,1.52,1.62);const cx=lerp(540,TX,k),cy=lerp(900,TY,k),ox=lerp(.5,.565,k);c.drawImage(im,cx-z*ox,cy-z*.5,z,z);c.globalAlpha=1}
 const v=t-1.8;if(v>0){const s=F('يعود قريباً',860);draw(c,'يعود قريباً',{x:540,y:1390,size:s,fill:WH,w:i=>cl(eo((v-i*.035)/.8)),L:i=>({s:Math.max(.001,cl(spr(v-i*.035,1.6,7.5),0,1.3)),hide:v<i*.035})});rise(c,'بإذن الله',540,1580,120,RD,v-.45,{d:.035})}}
/* ===== timeline ===== */
const T={B:3.0,C:4.75,D:7.75,E:9.75,F1:11,F2:12.5,F3:14,G:15.75,M:18.25,H:19.25,Z:21.5};
function render(c,t){
 if(t<T.B)A(c,t);
 else if(t<T.C+.45){ // pause bars open into the red scene
  const u=t-T.B;if(t<T.C){if(u<.45){A(c,T.B);const h=eio(u/.42);clip(c,q=>{for(const[x,w]of[[296,232],[560,238]]){const L=x<540;const x0=lerp(x,L?-5:540,h),x1=lerp(x+w,L?541:W+5,h);q.rect(x0,lerp(330,-5,h),x1-x0,lerp(640,H+10,h))}},()=>B(c,u-.18))}else B(c,u-.18)}
  else{C(c,t-T.C);const v=t-T.C,g=eio(v/.42);for(const s of[-1,1]){c.save();c.translate(s*g*300,s*g*1500);c.beginPath();if(s<0){c.moveTo(-500,-900);c.lineTo(1600,-900);c.lineTo(1600,801);c.lineTo(-500,1532)}else{c.moveTo(-500,1530);c.lineTo(1600,799);c.lineTo(1600,2900);c.lineTo(-500,2900)}c.closePath();c.clip();c.rotate(0);B(c,1.75-.18);c.restore()}}}
 else if(t<T.D)C(c,t-T.C);
 else if(t<T.E+.4){D(c,t-T.D);const v=t-T.E;if(v>0){clip(c,q=>{for(let i=0;i<6;i++){const a=eio((v-Math.abs(i-2.5)*.03)/.32);const h=(H+4)*a;q.rect(i*180-1,i%2?H-h+2:-2,182,h)}},()=>Eq(c,Math.max(0,v-.1)))}}
 else if(t<T.F1+.05)Eq(c,t-T.E-.1);
 else if(t<T.F2)F1(c,t-T.F1);
 else if(t<T.F3){const v=t-T.F2;if(v<.4){F1(c,1.5+v);clip(c,q=>{for(let i=0;i<8;i++){const a=eio((v-i*.012+.02)/.3),x=W+300-(W+600)*a;q.moveTo(x,i*240-1);q.lineTo(W+900,i*240-1);q.lineTo(W+900,i*240+241);q.lineTo(x+110,i*240+241);q.closePath()}},()=>F2(c,v-.05))}else F2(c,v-.05)}
 else if(t<T.G){const v=t-T.F3;if(v<.27){F2(c,1.45+v);const h=Math.pow(cl(v/.26),2)*H;c.save();c.translate(0,h-H);clip(c,q=>q.rect(0,0,W,H),()=>{c.translate(0,H-h);F3(c,v)});c.restore()}else{const k=v-.26,sh=Math.exp(-10*k)*Math.sin(k*70)*34;bg(c,WH);c.save();c.translate(0,sh);F3(c,v);c.restore()}}
 else if(t<T.M){const v=t-T.G,a=eio((v+.02)/.75);if(a<1){at(c,540,960,lerp(.8,1,a),()=>{Gd(c,v)});if(a<.999){c.save();c.restore()}
   // two door leaves in perspective, drawn as thin vertical slices of the previous scene
   const n=60,th=a*Math.PI/2*.985;for(const s of[-1,1])for(let i=0;i<n;i++){const d0=540*i/n,d1=540*(i+1)/n,D0=1500,pr=d=>{const z=D0-d*Math.sin(th);return[d*Math.cos(th)*D0/z,D0/z]};const[p0,k0]=pr(d0),[p1,k1]=pr(d1);const X0=s<0?p0:W-p0,X1=s<0?p1:W-p1,k=(k0+k1)/2,wx=Math.abs(X1-X0);if(wx<.02)continue;c.save();c.beginPath();c.rect(Math.min(X0,X1)-1.6,-3000,wx+3.2,8000);c.clip();const sx=wx/(540/n);c.translate(s<0?X0-d0*sx:X0-(W-d0)*sx,960-960*k);c.scale(sx,k);c.fillStyle=WH;c.beginPath();c.rect(0,0,W,H);c.clip();F3(c,1.75);c.fillStyle=`rgba(0,0,0,${.45*Math.sin(th)})`;c.fillRect(0,0,W,H);c.restore()}}
  else Gd(c,v)}
 else if(t<T.H){Gd(c,t-T.G);Gm(c,t-T.M)}
 else if(t<T.Z){const v=t-T.H;if(v<.6){Gd(c,t-T.G);Gm(c,t-T.M);clip(c,q=>{const h=H/7;for(let r=0;r<7;r++){const a=eio((v-r*.03)/.38);q.rect(-2,r*h+h*(1-a),W+4,h*a+(a>.9?3:0))}},()=>Hs(c,v-.2))}else Hs(c,v-.2)}
 else{const v=t-T.Z;if(v<.45){Hs(c,2.25-.2);clip(c,q=>{const h=eio(v/.42);for(const L of[1,0]){const x0=lerp(L?390:570,L?-5:540,h),x1=lerp(L?510:690,L?541:W+5,h);const y=lerp(960,-5,Math.min(1,h*1.0)),hh=2*(960-y);q.rect(x0,y,x1-x0,hh)}},()=>Z(c,Math.max(0,v-.15)))}else Z(c,v-.15)}
}
module.exports={load,render,DUR,T,W,H};
if(require.main===module)(async()=>{await load();const[,,mode,...a]=process.argv;const S=mode==='s'?.4:2,cv=E.createCanvas(W*S,H*S),c=cv.getContext('2d'),ac=E.createCanvas(W*S,H*S),g=ac.getContext('2d');c.imageSmoothingQuality='high';
 const fr=(t,N)=>{for(let k=0;k<N;k++){c.setTransform(S,0,0,S,0,0);c.globalAlpha=1;render(c,Math.max(0,t+(N>1?(k/N-.5)*.55/60:0)));g.globalAlpha=1/(k+1);g.drawImage(cv,0,0)}};
 if(mode==='s'){const ts=a[1].split(',').map(Number),n=ts.length,o=E.createCanvas(W*S*Math.min(n,8)/1.6,Math.ceil(n/8)*H*S/1.6),q=o.getContext('2d');q.imageSmoothingQuality='high';ts.forEach((t,i)=>{fr(t,1);q.drawImage(ac,(i%8)*W*S/1.6,Math.floor(i/8)*H*S/1.6,W*S/1.6,H*S/1.6)});fs.writeFileSync(a[0],o.toBuffer('image/png'))}
 else{const[f0,f1]=[+a[1],+a[2]];const p=require('child_process').spawn('ffmpeg',`-y -v error -f rawvideo -pix_fmt rgba -s ${W*S}x${H*S} -r 60 -i - -vf scale=out_color_matrix=bt709:out_range=tv -c:v libx264 -preset veryfast -crf 13 -threads 2 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 ${a[0]}`.split(' '),{stdio:['pipe','inherit','inherit']});
  for(let f=f0;f<f1;f++){fr((f+.5)/60,5);const d=Buffer.from(ac.data());if(!p.stdin.write(d))await new Promise(r=>p.stdin.once('drain',r))}p.stdin.end();await new Promise(r=>p.on('close',r))}
})();
