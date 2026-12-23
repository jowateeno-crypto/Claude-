const{chromium}=require('playwright'),fs=require('fs');(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:220}});
const f=fs.readFileSync('p500.ttf').toString('base64');
for(const[k,t]of Object.entries({a:'شيء كبير في الطريق',b:'نجهّزه لكم الآن',c:'أسرع وأسلس من قبل',d:'شكل أجمل وتجربة أحلى',e:'استعدّوا للتحدي',f:'ما راح نكشفها الآن',g:'ترقّبوا التحديث الجديد'})){
await p.setContent(`<style>@font-face{font-family:P;src:url(data:font/ttf;base64,${f})}body{margin:0;height:220px;display:grid;place-items:center;font:500 80px P;color:#fff;text-shadow:0 2px 22px #000c,0 0 5px #0009}</style><div dir=rtl>${t}</div>`);await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:`sub_${k}.png`,omitBackground:true})}
await b.close()})()
