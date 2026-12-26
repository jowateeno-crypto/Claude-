// renders every word of every caption as its own transparent 4K layer (same layout => exact registration)
const {chromium}=require('playwright');const fs=require('fs');
const f=w=>'data:font/woff2;base64,'+fs.readFileSync(`f/node_modules/@fontsource/alexandria/files/alexandria-arabic-${w}-normal.woff2`).toString('base64');
const T={ // id:[y centre %, lines[[text,size,weight,color]]]
 q:[70,[["قد تتساءل...",58,400,'#c9ccd3'],["لماذا توقف *وتينو* مؤقتاً؟",76,700]]],
 r:[70,[["السبب هو انتقال *وتينو*",76,700],["إلى *سيرفر جديد*",100,800]]],
 m1:[72,[["ننقل التطبيق",80,700],["*بالكامل*",124,800]]],
 m2:[77,[["بكل *خدماته*",112,800]]],
 m3:[77,[["وكل *مميزاته*",112,800]]],
 m4:[77,[["وكل *تنوّعه*",112,800]]],
 lo:[15.5,[["السيرفر القديم",40,500,'#aab0ba']]], ln:[15.5,[["السيرفر الجديد",40,600,'#ff4a4a']]],
 p:[70,[["نعمل على تجهيز كل شيء",72,700],["في *السيرفر الجديد*",96,800]]],
 a1:[70,[["نعمل على إعادة تشغيل *وتينو*",64,700],["في أقرب وقت ممكن",76,700]]],
 a2:[70.5,[["نعتذر لكم عن هذا",62,500],["*التوقف المؤقت*",96,800],["ونشكركم على صبركم وتفهمكم",60,500,'#e3e5ea']]],
 z1:[71,[["*وتينو* يعود قريباً",100,800],["بإذن الله",76,600]]],
 z2:[80.5,[["نلتقي بكم قريباً... في مرحلة جديدة",52,400,'#c9ccd3']]],
};
const X={lo:[4,46],ln:[54,96]};
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:2});const meta={};
for(const id in T){const[y,L]=T[id];let n=0;const[x0,x1]=X[id]||[5,95];
 const h=L.map(([t,s,w,c])=>{let red=false;const ws=t.split(' ').map(k=>{const st=k.startsWith('*');if(st)red=true;const cl=red?'r':'';if(k.endsWith('*'))red=false;return `<span class="${cl}" data-i="${n++}">${k.replace(/\*/g,'')}</span>`}).join(' ');
  return `<div style="font-size:${s}px;font-weight:${w};${c?`--c:${c}`:''}">${ws}</div>`}).join('');
 await p.setContent(`<style>${[400,500,600,700,800].map(w=>`@font-face{font-family:A;font-weight:${w};src:url(${f(w)})}`).join('')}
 body{margin:0;background:transparent}#b{position:absolute;left:${x0}%;width:${x1-x0}%;top:${y}%;transform:translateY(-50%);direction:rtl;text-align:center;font-family:A;line-height:1.42;white-space:nowrap}
 span{display:inline-block;padding:.12em .04em;margin:-.12em -.04em;color:var(--c,#fff)} .r{color:#ff2a2e}</style><div id=b>${h}</div>`);
 await p.evaluate(()=>document.fonts.ready);
 const ov=await p.evaluate(()=>[...document.querySelectorAll('#b div')].map(d=>{const r=[...d.children].map(s=>s.getBoundingClientRect());return [Math.round(Math.min(...r.map(q=>q.left))),Math.round(Math.max(...r.map(q=>q.right)))]}));
 meta[id]=n;console.log(id,n,JSON.stringify(ov));
 for(let i=0;i<n;i++){await p.evaluate(i=>document.querySelectorAll('span').forEach(s=>s.style.visibility=s.dataset.i==i?'visible':'hidden'),i);await p.screenshot({path:`tx/${id}_${i}.png`,omitBackground:true})}
}fs.writeFileSync('tx/meta.json',JSON.stringify(meta));await b.close()})();
