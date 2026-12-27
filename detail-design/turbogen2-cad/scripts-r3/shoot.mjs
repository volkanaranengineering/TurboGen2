import puppeteer from 'puppeteer-core';import http from 'http';import fs from 'fs';
const [,, built, shotsFile, outDir]=process.argv;
const srv=http.createServer((q,r)=>{const f={'/':'index.html','/app.js':'bundle.js','/b.json':built}[q.url];if(!f){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':f.endsWith('js')?'text/javascript':f.endsWith('html')?'text/html':'application/json'});fs.createReadStream(f).pipe(r)}).listen(8123);
const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'],protocolTimeout:600000});
const p=await b.newPage();p.on('console',m=>console.log('LOG',m.text().slice(0,300)));p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('http://localhost:8123/');await p.waitForFunction('window.ready');console.log(await p.evaluate(()=>build('/b.json')));
for(const s of JSON.parse(fs.readFileSync(shotsFile))){const t=Date.now();const r=await p.evaluate(s=>{const pts=shot(s);return{pts,url:document.querySelector('canvas').toDataURL('image/png')}},s);fs.writeFileSync(`${outDir}/${s.name}.png`,Buffer.from(r.url.split(',')[1],'base64'));if(s.pts)fs.writeFileSync(`${outDir}/${s.name}.pts.json`,JSON.stringify(r.pts));console.log(s.name,Date.now()-t)}
await b.close();srv.close();
