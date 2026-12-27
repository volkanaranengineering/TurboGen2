import puppeteer from 'puppeteer-core';import http from 'http';import fs from 'fs';
const [,,mode,a,b,dir,port]=process.argv;const F={'/v.js':'bundle.js','/closed.json':'/home/user/x_closed/built.json','/cut.json':'/home/user/x_cut/built.json'};
const srv=http.createServer((q,r)=>{if(q.url=='/'){r.writeHead(200,{'content-type':'text/html'});return r.end('<!doctype html><body style="margin:0"><script src="/v.js"></script>')}const f=F[q.url];if(!f){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':f.endsWith('js')?'text/javascript':'application/json'});fs.createReadStream(f).pipe(r)}).listen(+port||8130);
const br=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'],protocolTimeout:600000});
const p=await br.newPage();p.on('console',m=>console.log('LOG',m.text().slice(0,300)));p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto(`http://localhost:${+port||8130}/`);await p.waitForFunction('window.ready',{timeout:120000});
const S=JSON.parse(fs.readFileSync('shots.json'));for(const[n,o]of Object.entries(S)){if(a&&!a.split(',').includes(n))continue;const u=await p.evaluate(o=>typeof o=='number'?frame(o):shot(o),o);fs.writeFileSync(`out/${n}.jpg`,Buffer.from(u.split(',')[1],'base64'));console.log(n)}
await br.close();srv.close();