const{chromium}=require('playwright'),fs=require('fs');const[,,dir,N,...fr]=process.argv;
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('console',m=>console.log(m.text()));p.on('pageerror',e=>{console.log('ERR',e);process.exit(1)});
await p.goto('file://'+__dirname+'/index.html');const u=(f,m)=>`data:${m};base64,`+fs.readFileSync(f).toString('base64');
await p.evaluate(([a,b,c])=>init(a,b,c),[JSON.parse(fs.readFileSync('glyphs.json')),u('logo.png','image/png'),u('node_modules/@fontsource/ibm-plex-sans-arabic/files/ibm-plex-sans-arabic-latin-700-normal.woff2','font/woff2')]);
let L=fr;if(fr[0]==='range'){L=[];for(let i=+fr[1];i<1200;i+=+fr[2])L.push(i)}
fs.mkdirSync(dir,{recursive:true});const t0=Date.now();
for(const f of L){const f1=`${dir}/${String(f).padStart(4,'0')}.jpg`;const d=await p.evaluate(([f,N])=>shot(f,N),[+f,+N]);fs.writeFileSync(f1,Buffer.from(d.split(',')[1],'base64'))}
console.log(L.length,'frames',(Date.now()-t0)/L.length,'ms');await b.close()})();
