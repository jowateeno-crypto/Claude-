const E=require('./eng.js'),{cl,lerp,seg,eo,ei,eio,sm,spr,rnd,draw,fit,lay,loadImage}=E;const fs=require('fs');
const BK='#0c0b0d',WH='#f6f2ec',RD='#e30f1a',DR='#8f0710',GD='#ffb514',DG='#b86f00';const W=1080,H=1920,DUR=20;let S=2;
const I={},CNT={tg:115,bx:125,st:78,pl:78,gp:100};
async function load(need){for(const n in CNT)for(let i=0;i<CNT[n];i++){if(need&&!need(n,i))continue;const p=`${__dirname}/../OC/${n}_${String(i).padStart(3,'0')}.png`;if(fs.existsSync(p))I[n+i]=await loadImage(p)}I.logo=await loadImage(__dirname+'/../logo.png')}
let FT=0; // un-jittered frame time: plates carry their own motion blur
const obj=(c,n,t0,x,y,z)=>{const f=Math.floor((FT-t0)*60+.01);if(f<0)return;const m=I[n+Math.min(f,CNT[n]-1)];if(m)c.drawImage(m,x-z/2,y-z/2,z,z)};
const bg=(c,k)=>{c.fillStyle=k;c.fillRect(-4,-4,W+8,H+8)};
const clip=(c,fn,f)=>{c.save();c.beginPath();fn(c);c.clip();f();c.restore()};
const at=(c,x,y,s,f,r=0)=>{c.save();c.translate(x,y);c.rotate(r);c.scale(s,s);c.translate(-x,-y);f();c.restore()};
const F=(p,w,W_=1)=>fit(p,w,W_);
function glow(c,x,y,r,a,b){const g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,a);g.addColorStop(1,b);bg(c,g)}
// solid extruded lettering
function X(c,p,o,d,side,ang=1.05){const A=draw(c,p,{...o,fill:null});c.fillStyle=side;const n=Math.max(1,Math.ceil(d/2.2));for(let i=n;i>0;i--){c.save();c.translate(Math.cos(ang)*d*i/n,Math.sin(ang)*d*i/n);c.fill(A.path);c.restore()}c.fillStyle=o.fill;c.fill(A.path);return A}
function rise(c,p,x,y,size,col,t,o={}){const d=o.d??.03,h=size*1.25,u0=o.out??99;clip(c,k=>k.rect(-W,y-size*1.42,W*3,size*1.89),()=>draw(c,p,{x,y,size,fill:col,w:o.w??1,L:i=>{const a=eo((t-i*d)/.55),b=ei((t-u0-i*.012)/.28);return{dy:(1-a)*h*1.5-b*h*1.7,r:(1-a)*.16,hide:t<i*d}}}))}
function rays(c,x,y,t,a,b,n=14){bg(c,a);c.fillStyle=b;for(let i=0;i<n;i++){const q=i*2*Math.PI/n+t*.22;c.beginPath();c.moveTo(x,y);c.lineTo(x+2600*Math.cos(q),y+2600*Math.sin(q));c.lineTo(x+2600*Math.cos(q+Math.PI/n),y+2600*Math.sin(q+Math.PI/n));c.fill()}}
function conf(c,t,sd,x,y,n,dir,spread,pow,cols){if(t<=0)return;for(let i=0;i<n;i++){const r=k=>rnd(sd*977+i*13.7+k),a=dir+(r(1)-.5)*spread,v=pow*(.35+.65*r(2)),k=2.4,q=(1-Math.exp(-k*t))/k,px=x+Math.cos(a)*v*q+Math.sin(t*3+i)*18,py=y+Math.sin(a)*v*q+ (r(3)*.5+.75)*620*t*t*.55;if(py>H+60||px<-60||px>W+60)continue;const w=16+r(4)*22,h=w*(.4+r(5)*.7);c.save();c.translate(px,py);c.rotate(r(6)*6+t*(r(7)-.5)*9);c.scale(1,Math.cos(t*(5+r(8)*9)+r(9)*6));c.fillStyle=cols[i%cols.length];if(i%4===0){c.beginPath();c.arc(0,0,w*.45,0,7);c.fill()}else c.fillRect(-w/2,-h/2,w,h);c.restore()}}
function capsule(c,x,y,w,h){const r=Math.min(w,h)/2;c.roundRect(x-w/2,y-h/2,w,h,r)}
function starP(c,x,y,R,rot){for(let i=0;i<10;i++){const r=i%2?R*.52:R,a=rot-Math.PI/2+i*Math.PI/5;c[i?'lineTo':'moveTo'](x+r*Math.cos(a),y+r*Math.sin(a))}c.closePath()}
// rotating prism between two full scenes, in perspective
let B1,B2;const buf=(cv,f)=>{const q=cv.getContext('2d');q.setTransform(S,0,0,S,0,0);q.globalAlpha=1;f(q)};
function prism(c,fa,fb,p,vert,sgn=1){if(!B1){B1=E.createCanvas(W*S,H*S);B2=E.createCanvas(W*S,H*S)}buf(B1,fa);buf(B2,fb);bg(c,BK);const L=vert?H:W,M=vert?W:H,hf=L/2,D=vert?3400:1900,th=p*Math.PI/2,zoom=1-.16*Math.sin(p*Math.PI);
 const faces=[[B1,-th*sgn],[B2,(Math.PI/2-th)*sgn]].filter(f=>Math.abs(f[1])<Math.PI/2-.004).sort((a,b)=>Math.abs(b[1])-Math.abs(a[1]));const N=108;
 for(const[im,a]of faces){const pr=u=>{const X_=u*Math.cos(a)+hf*Math.sin(a),Z=hf-(hf*Math.cos(a)-u*Math.sin(a)),k=D/(D+Z)*zoom;return[X_*k,k]};
  for(let i=0;i<N;i++){const u0=-hf+L*i/N,u1=u0+L/N,[x0,k0]=pr(u0),[x1,k1]=pr(u1),k=(k0+k1)/2;if(x1-x0<.01)continue;const w=x1-x0+1,m=M*k;if(vert)c.drawImage(im,0,(u0+hf)*S,W*S,L/N*S,W/2-m/2,H/2+x0,m,w);else c.drawImage(im,(u0+hf)*S,0,L/N*S,H*S,W/2+x0,H/2-m/2,w,m)}
  c.save();c.beginPath();const[a0,ka]=pr(-hf),[a1,kb]=pr(hf);if(vert){c.moveTo(W/2-M/2*ka,H/2+a0);c.lineTo(W/2+M/2*ka,H/2+a0);c.lineTo(W/2+M/2*kb,H/2+a1+1);c.lineTo(W/2-M/2*kb,H/2+a1+1)}else{c.moveTo(W/2+a0,H/2-M/2*ka);c.lineTo(W/2+a0,H/2+M/2*ka);c.lineTo(W/2+a1+1,H/2+M/2*kb);c.lineTo(W/2+a1+1,H/2-M/2*kb)}c.closePath();c.fillStyle=`rgba(0,0,0,${.5*Math.sin(Math.abs(a))})`;c.fill();c.restore()}}
const T={s1:1.5,s2:4,s3:6.5,s4:8.5,s5:11.5,s6:13.5,s6b:14.5,s6c:15.5,s7:16.75};
function S0(c,t){const on=t>1.45;glow(c,540,1010,1100,'#2a2226',BK);rise(c,'وتينو',540,600,230,WH,t-.1,{d:.05,w:.55});obj(c,'tg',.2,540,1010,1240)}
function S1(c,t){rays(c,540,860,t+1,RD,'#cf0b16',16);const s=F('عدنا',960),y=960;const p=.04*Math.exp(-6*((t+.02)%.5))*(t>.5?1:0);
 at(c,540,820,1+p,()=>X(c,'عدنا',{x:528,y,size:s,fill:WH,L:i=>{const a=spr(t-.12-i*.07,1.9,6);return{s:Math.max(.001,a),dy:(1-cl(a))*300,r:(1-a)*.5*(i%2?1:-1),hide:t<.12+i*.07}}},54*eo((t-.2)/.6),DR),-.03);
 const v=t-.75;if(v>0){const a=spr(v,1.9,7),w=F('لكم من جديد',760);at(c,540,1340,Math.max(.001,a),()=>{c.fillStyle=BK;c.beginPath();capsule(c,540,1340,920,230);c.fill();draw(c,'لكم من جديد',{x:540,y:1382,size:w,fill:WH})},-.03+(1-a)*.4)}
 const C=[WH,GD,BK,'#ff6a70',WH];conf(c,t-.12,1,-20,1500,70,-1.05,1.0,3600,C);conf(c,t-.12,2,1100,1500,70,-2.09,1.0,3600,C)}
function ring(c,p,n,x,y,R,size,rot,col,w,k=1){const wd=lay(p,{size,w}).W;for(let j=0;j<n;j++){const off=j*2*Math.PI/n+rot;draw(c,p,{x:0,y:0,size,fill:col,w,warp:(X_,Y)=>{const a=X_/R*k+off,r=(R-Y);return[x+r*Math.sin(a),y-r*Math.cos(a)]}})}return wd/R}
const CY=800;
function S2(c,t){glow(c,540,CY,1100,'#3a0a10',BK);const g=eo((t-.1)/.9);at(c,540,CY,lerp(.55,1,g),()=>{ring(c,'وتينو يعمل الآن',3,540,CY,448,98,t*.42+(1-g)*2.5,WH,1);for(let i=0;i<3;i++){const a=(i+.5)*2*Math.PI/3+t*.42+(1-g)*2.5;c.fillStyle=RD;c.beginPath();c.arc(540+480*Math.sin(a),CY-480*Math.cos(a),15,0,7);c.fill()}c.strokeStyle=RD;c.lineWidth=5;c.beginPath();c.arc(540,CY,548,t*.3,t*.3+6.283*g);c.stroke();for(let i=0;i<60;i++){const a=i*Math.PI/30-t*.25,l=i%5?14:34;c.strokeStyle=i%5?'#5b3036':RD;c.lineWidth=5;c.beginPath();c.moveTo(540+576*Math.cos(a),CY+576*Math.sin(a));c.lineTo(540+(576+l)*Math.cos(a),CY+(576+l)*Math.sin(a));c.stroke()}});
 const z=spr(t-.1,1.7,6.5);if(z>0){const w=490*z,h=w*1297/1213;c.drawImage(I.logo,540-w/2,CY-h/2,w,h)}
 const v=t-.6,s=F('يعمل الآن',800);if(v>0){X(c,'يعمل الآن',{x:532,y:1640,size:s,fill:WH,L:i=>{const a=spr(v-i*.04,1.9,7);return{sy:Math.max(.001,a),hide:v<i*.04}}},30*eo((v-.1)/.5),RD)}}
function S3(c,t){bg(c,WH);for(const[cx,cy,sg]of[[0,0,1],[W,H,-1]])for(let i=0;i<13;i++)for(let j=0;j<13;j++){const x=cx+sg*(i*62+(j%2)*31),y=cy+sg*j*54,d=Math.hypot(i*62,j*54),r=24*cl(1-d/690)*eo((t-d/2600)/.5)*(1+.18*Math.sin(t*5-d/90));if(r>.6){c.fillStyle=RD;c.beginPath();c.arc(x,y,r,0,7);c.fill()}}
 const s=F('حيّاكم الله',940);X(c,'حيّاكم الله',{x:530,y:850,size:s,fill:RD,L:i=>{const a=spr(t-.18-i*.045,1.8,6.2);return{dy:(1-a)*-420+Math.sin(t*4.2-i*.55)*10*sm((t-.8)/.4),sy:1,hide:t<.18+i*.045}}},34*eo((t-.35)/.5),DR);
 const st=(p,x,y,col,tx,r,d,w)=>{const v=t-d;if(v<=0)return;const a=spr(v,2.1,8),z=lerp(2.1,1,Math.min(1.08,a)),fs_=w;at(c,x,y,z,()=>{const L=lay(p,{size:fs_}).W;c.fillStyle='rgba(60,10,10,.18)';c.beginPath();capsule(c,x+8,y+16,L+130,fs_*1.72);c.fill();c.fillStyle=col;c.beginPath();capsule(c,x,y,L+130,fs_*1.72);c.fill();draw(c,p,{x,y:y+fs_*.27,size:fs_,fill:tx})},r+(1-cl(a))*.4)};
 st('نوّرتونا',600,1175,BK,WH,-.055,.6,178);st('من جديد',430,1420,GD,BK,.045,.85,140)}
function heart(c,x,y,s){c.beginPath();c.moveTo(x,y+s*.9);c.bezierCurveTo(x-s*1.5,y-s*.1,x-s*.95,y-s*1.05,x,y-s*.35);c.bezierCurveTo(x+s*.95,y-s*1.05,x+s*1.5,y-s*.1,x,y+s*.9);c.closePath()}
function S4(c,t){glow(c,540,900,1300,'#c20c17','#6d050d');const b=(t%.5),p=1+.11*Math.exp(-9*b)*(t>.4?1:0),a=spr(t-.1,1.8,7),hy=500;for(let i=1;i<4;i++){const q=((t*.9+i/3)%1);c.strokeStyle=`rgba(255,255,255,${.16*(1-q)*cl(t*2)})`;c.lineWidth=5;heart(c,540,hy,130+q*330);c.stroke()}
 c.fillStyle=WH;heart(c,540,hy,Math.max(.01,130*a*p));c.fill();
 rise(c,'نعتذر',540,1080,F('نعتذر',620),WH,t-.12,{d:.045,out:1.38});rise(c,'عن التأخير',540,1330,F('عن التأخير',720),'#ffc9cc',t-.3,{out:1.28});
 rise(c,'وشكراً',540,1080,F('وشكراً',640),WH,t-1.62,{d:.04});rise(c,'لانتظاركم',540,1340,F('لانتظاركم',800),GD,t-1.74)}
function S5(c,t){rays(c,540,1010,t,WH,'#eee6da',18);const s=F('ترقّبوا',760);X(c,'ترقّبوا',{x:532,y:470,size:s,fill:BK,L:i=>{const a=spr(t-.1-i*.05,1.9,7);return{s:Math.max(.001,a),hide:t<.1+i*.05}}},26*eo((t-.2)/.5),GD);
 const q=t-.5;if(q>0&&q<.5){const r=eo(q/.5);c.strokeStyle=`rgba(143,7,16,${.35*(1-r)})`;c.lineWidth=14*(1-r)+1;c.beginPath();c.ellipse(540,1345,250+r*330,60+r*80,0,0,7);c.stroke()}
 {const b=t-.28;if(b>0){if(FT-T.s5-.28<.235){const m=I['bx14'];if(m)c.drawImage(m,540-750,250-1375*(1-Math.pow(cl(b/.22),2)),1500,1500)}else obj(c,'bx',T.s5+.28,540,1000,1500)}}rise(c,'التحديث القادم',540,1600,F('التحديث القادم',900),RD,t-.55,{d:.02});rise(c,'إن شاء الله',540,1760,104,BK,t-.85,{d:.02})}
function item(c,t,n,t0,p,a,b,face,side,z,cf){rays(c,540,820,t+t0,a,b,16);const y=820;for(let i=0;i<2;i++){const r=eo((t-.05-i*.08)/.6);if(r>0&&r<1){c.strokeStyle=face;c.globalAlpha=1-r;c.lineWidth=16*(1-r)+1;c.beginPath();c.arc(540,y,r*(560+i*140),0,7);c.stroke();c.globalAlpha=1}}
 obj(c,n,t0+.04,540,y,z);const s=Math.min(F(p,900),330);X(c,p,{x:530,y:1560,size:s,fill:face,L:i=>{const q=spr(t-.12-i*.035,2,7);return{dy:(1-q)*380,s:Math.max(.001,cl(q,0,1.3)),hide:t<.12+i*.035}}},32*eo((t-.2)/.4),side);if(cf)cf()}
const S6a=(c,t)=>item(c,t,'st',T.s6,'مميزات',BK,'#1b181b',GD,DG,1300,()=>conf(c,t+.12,5,540,1000,110,-1.57,6.28,3000,[RD,GD,WH,'#ff6a70']));
const S6b=(c,t)=>item(c,t,'pl',T.s6b,'إضافات',WH,'#efe7db',RD,DR,1300);
const S6c=(c,t)=>item(c,t,'gp',T.s6c,'ألعاب',RD,'#cf0b16',WH,DR,1370,()=>conf(c,t-.1,7,540,900,60,-1.57,6.28,2600,[WH,GD,BK]));
function S7(c,t){glow(c,540,720,1200,'#360a10',BK);for(let i=0;i<34;i++){const y=((rnd(i)*H-t*(40+90*rnd(i+3)))%H+H)%H,r=2+5*rnd(i+5);c.fillStyle=i%3?RD:GD;c.globalAlpha=.55*cl(t*2)*(.4+.6*Math.abs(Math.sin(t*2+i)));c.beginPath();c.arc(rnd(i+8)*W,y,r,0,7);c.fill();c.globalAlpha=1}
 const a=spr(t-.12,1.6,6.5),w=Math.max(1,720*a),h=w*1297/1213;c.drawImage(I.logo,540-w/2,640-h/2,w,h);
 const v=t-.45,s=F('أهلاً بكم من جديد',930);if(v>0)X(c,'أهلاً بكم من جديد',{x:534,y:1330,size:s,fill:WH,L:i=>{const q=spr(v-i*.025,1.9,7);return{s:Math.max(.001,cl(q,0,1.25)),hide:v<i*.025}}},18*eo((v-.1)/.5),RD);
 rise(c,'والقادم أجمل',540,1540,F('والقادم أجمل',640),GD,t-.95,{d:.025})}
function render(c,t){
 if(t<T.s2+.5){const u=t-T.s1;if(t<T.s1+.55){S0(c,t);if(u>0){const kx=700,ky=1000;[[GD,0],[WH,.05],[null,.1]].forEach(([k,d])=>{const r=Math.pow(eio((u-d+.12)/.5),1)*1500;if(r>2)clip(c,q=>q.arc(kx,ky,r,0,7),()=>k?bg(c,k):S1(c,u))})}}else S1(c,u);
  const v=t-T.s2;if(v>0)[[BK,0],[GD,.035],[WH,.07],[RD,.105],[0,.14]].forEach(([k,d])=>{const r=eio((v-d+.08)/.42)*1350;if(r>1)clip(c,q=>q.arc(540,CY,r,0,7),()=>k?bg(c,k):S2(c,v))})}
 else if(t<T.s3+.5){S2(c,t-T.s2);const v=t-T.s3;if(v>0)[[RD,0],[GD,.05],[0,.1]].forEach(([k,d])=>{const e=eio((v-d+.08)/.44);if(e>.001)clip(c,q=>starP(q,540,CY,e*3000,(1-e)*-2.2),()=>k?bg(c,k):S3(c,v))})}
 else if(t<T.s4)S3(c,t-T.s3);
 else if(t<T.s4+.5)prism(c,q=>S3(q,t-T.s3),q=>S4(q,t-T.s4-.1),eio((t-T.s4)/.5),false,-1);
 else if(t<T.s5+.5){S4(c,t-T.s4-.1);const v=t-T.s5;if(v>0)[[BK,0],[RD,.04],[GD,.08],[0,.12]].forEach(([k,d])=>{const e=eio((v-d+.08)/.42),x=lerp(-900,W+60,e);clip(c,q=>{q.moveTo(-1000,-10);q.lineTo(x+760*(1-e)+0,-10);q.lineTo(x,H+10);q.lineTo(-1000,H+10);q.closePath()},()=>k?bg(c,k):S5(c,v))})}
 else if(t<T.s6+.4){const v=t-T.s6;S5(c,t-T.s5);if(v>-.22)[[GD,0],[WH,.05],[0,.1]].forEach(([k,d])=>{const r=eio((v-d+.23)/.4)*1500;if(r>1)clip(c,q=>q.arc(540,900,r,0,7),()=>k?bg(c,k):S6a(c,v))})}
 else if(t<T.s6b-.06)S6a(c,t-T.s6);
 else if(t<T.s6b+.3)prism(c,q=>S6a(q,t-T.s6),q=>S6b(q,t-T.s6b),eio((t-T.s6b+.06)/.36),true,1);
 else if(t<T.s6c-.06)S6b(c,t-T.s6b);
 else if(t<T.s6c+.3)prism(c,q=>S6b(q,t-T.s6b),q=>S6c(q,t-T.s6c),eio((t-T.s6c+.06)/.36),true,1);
 else if(t<T.s7+.5){S6c(c,t-T.s6c);const v=t-T.s7;if(v>-.05)[[WH,0],[GD,.05],[0,.1]].forEach(([k,d])=>{const e=eio((v-d+.05)/.45),e2=eio((v-d-.05)/.45);if(e>.002)clip(c,q=>{const w=lerp(0,1500,Math.min(1,e*1.4)),h=lerp(0,150,Math.min(1,e*3))+2800*e2;q.roundRect(540-w/2,960-h/2,w,h,Math.min(w,h)/2*(1-e2)+.01)},()=>k?bg(c,k):S7(c,v))})}
 else S7(c,t-T.s7)}
if(require.main===module)(async()=>{const[,,mode,...a]=process.argv;S=mode==='s'?.4:2;const ST={tg:.2,bx:T.s5+.28,st:T.s6+.04,pl:T.s6b+.04,gp:T.s6c+.04},EN={tg:T.s1+.6,bx:T.s6+.45,st:T.s6b+.35,pl:T.s6c+.35,gp:T.s7+.55};const R_=mode==='s'?a[1].split(',').map(v=>[+v-.02,+v+.02]):[[a[1]/60-.03,a[2]/60+.03]];await load((n,i)=>R_.some(([x,y])=>x<=EN[n]&&y>=ST[n]&&(n==='bx'&&i===14||i>=Math.min(CNT[n]-1,(x-ST[n])*60-1)&&i<=(y-ST[n])*60+1)));const cv=E.createCanvas(W*S,H*S),c=cv.getContext('2d'),ac=E.createCanvas(W*S,H*S),g=ac.getContext('2d');c.imageSmoothingQuality='high';
 const fr=(t,N)=>{FT=t;for(let k=0;k<N;k++){c.setTransform(S,0,0,S,0,0);c.globalAlpha=1;render(c,Math.max(0,t+(N>1?((k+.5)/N-.5)*.5/60:0)));g.globalAlpha=1/(k+1);g.drawImage(cv,0,0)}};
 if(mode==='s'){const ts=a[1].split(',').map(Number),n=ts.length,z=W*S/1.6,y=H*S/1.6,o=E.createCanvas(z*Math.min(n,8),Math.ceil(n/8)*y),q=o.getContext('2d');q.imageSmoothingQuality='high';ts.forEach((t,i)=>{fr(t,1);q.drawImage(ac,(i%8)*z,Math.floor(i/8)*y,z,y)});fs.writeFileSync(a[0],o.toBuffer('image/png'))}
 else{const f0=+a[1],f1=+a[2];const p=require('child_process').spawn('ffmpeg',`-y -v error -f rawvideo -pix_fmt rgba -s ${W*S}x${H*S} -r 60 -i - -vf scale=out_color_matrix=bt709:out_range=tv -c:v libx264 -preset veryfast -crf 13 -threads 2 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 ${a[0]}`.split(' '),{stdio:['pipe','inherit','inherit']});
  for(let f=f0;f<f1;f++){fr((f+.5)/60,5);if(!p.stdin.write(Buffer.from(ac.data())))await new Promise(r=>p.stdin.once('drain',r))}p.stdin.end();await new Promise(r=>p.on('close',r))}
})();
