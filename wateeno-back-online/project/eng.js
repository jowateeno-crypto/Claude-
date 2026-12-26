const {createCanvas,loadImage,Path2D}=require('@napi-rs/canvas');const fs=require('fs');
const G=JSON.parse(fs.readFileSync(__dirname+'/glyphs.json'));const UPM=1000;
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lerp=(a,b,t)=>a+(b-a)*t,seg=(t,a,b)=>cl((t-a)/(b-a));
const eo=x=>x>=1?1:x<=0?0:1-Math.pow(2,-10*x),ei=x=>x<=0?0:x>=1?1:Math.pow(2,10*x-10),eio=x=>x<=0?0:x>=1?1:x<.5?Math.pow(2,20*x-10)/2:(2-Math.pow(2,-20*x+10))/2,sm=x=>(x=cl(x),x*x*(3-2*x));
const spr=(t,f=2.2,d=7)=>t<=0?0:1-Math.exp(-d*t)*Math.cos(2*Math.PI*f*t);
const rnd=i=>{const v=Math.sin(i*127.1+3.7)*43758.5453;return v-Math.floor(v)};
// layout → glyph polygons. o:{w:0..1|fn(li), size, L:fn(li,n,word)->{dx,dy,s,sx,sy,r,k,hide}, st:{after,len}(px kashida), only:[clusters]}
function lay(p,o){const T=G.t[p];if(!T)throw Error('no '+p);const S=o.size/UPM,cs=[...new Set(T.g.map(g=>g.c))].sort((a,b)=>a-b),n=cs.length;let word=0;const wd={};[...p].forEach((ch,i)=>{if(ch===' ')word++;wd[i]=word});
 // re-accumulate advances visually so the weight can differ per letter
 let x=0;const R=[];const W=o.w===undefined?1:o.w;
 for(const g of T.g){const li=cs.indexOf(g.c),w=typeof W==='function'?W(li,n):W;const idx=T.g.indexOf(g);
  const pre=[0,1].map(q=>T.g.slice(0,idx).reduce((s,h)=>s+h.a[q],0));const off=lerp(g.x[0]-pre[0],g.x[1]-pre[1],w);
  R.push({g,li,w,x:x+off,y:lerp(g.y[0],g.y[1],w),a:lerp(g.a[0],g.a[1],w),wd:wd[g.c]||0});x+=lerp(g.a[0],g.a[1],w)}
 const st=o.st?o.st.len/S:0;let join=null;if(st>0){let mx=1e9;for(const r of R)if(r.li===o.st.after&&r.a>0)mx=Math.min(mx,r.x);join=mx;for(const r of R)if(r.li>o.st.after)r.x-=st;for(const r of R)r.x+=st;join+=st;x+=st}
 return{R,W:x*S,S,n,join,st}}
function draw(c,p,o){const A=lay(p,o),{R,S,n}=A;const al=o.align??.5,ox=o.x-A.W*al,oy=o.y;const f=new Path2D();const boxes=[];
 for(const r of R){if(o.only&&!o.only(r.li,r.wd))continue;const m=o.L?o.L(r.li,n,r.wd)||{}:{};if(m.hide||m.s===0)continue;
  const gx=ox+r.x*S,gy=oy-r.y*S,cx=gx+r.a*S/2,cy=oy-.3*o.size,sx=(m.s??1)*(m.sx??1),sy=(m.s??1)*(m.sy??1),co=Math.cos(m.r||0),si=Math.sin(m.r||0),k=m.k||0;
  const P=(u,v)=>{let X=gx+u*S-cx,Y=gy-v*S-cy;X=(X+Y*-k)*sx;Y*=sy;const q=[cx+X*co-Y*si+(m.dx||0),cy+X*si+Y*co+(m.dy||0)];return o.warp?o.warp(q[0],q[1]):q};
  const[d0,d1]=r.g.d;for(let i=0;i<d0.length;i++){const a=d0[i],b=d1[i],q=[];for(let j=1;j<a.length;j+=2)q.push(...P(lerp(a[j],b[j],r.w),lerp(a[j+1],b[j+1],r.w)));
   const op=a[0];if(op==='M')f.moveTo(...q);else if(op==='L')f.lineTo(...q);else if(op==='Q')f.quadraticCurveTo(...q);else if(op==='C')f.bezierCurveTo(...q);else f.closePath()}}
 if(A.st>0&&!o.noJoin){const w=typeof o.w==='function'?1:(o.w??1),h=lerp(66,225,w)*S,x1=ox+A.join*S+6*S,x0=x1-(A.st+12)*S;f.rect(x0,oy-h,x1-x0,h);A.bar=[x0,oy-h,x1-x0,h]}
 if(o.fill!==null){c.fillStyle=o.fill||'#000';c.fill(f)}if(o.stroke){c.strokeStyle=o.stroke;c.lineWidth=o.lw||2;c.lineJoin='round';c.stroke(f)}A.ox=ox;A.path=f;return A}
const fit=(p,w,W=1)=>w/lay(p,{size:1,w:W}).W;
module.exports={createCanvas,loadImage,G,cl,lerp,seg,eo,ei,eio,sm,spr,rnd,lay,draw,fit};
