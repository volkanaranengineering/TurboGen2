import puppeteer from 'puppeteer-core';import http from 'http';import fs from 'fs';
const[,,mode,a,b,dir,port]=process.argv;
const srv=http.createServer((q,r)=>{if(q.url=='/'){r.writeHead(200,{'content-type':'text/html'});return r.end('<!doctype html><meta charset=utf8><body style="margin:0"><script src="/v.js"></script>')}const f={'/v.js':'bundle.js','/cut.json':'/home/user/x_cut/built.json'}[q.url];if(!f){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':f.endsWith('js')?'text/javascript;charset=utf-8':'application/json'});fs.createReadStream(f).pipe(r)}).listen(+port);
const br=await puppeteer.launch({executablePath:'/opt/pw-browsers/chromium',headless:true,args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'],protocolTimeout:600000});
const p=await br.newPage();p.on('console',m=>console.log('LOG',m.text().slice(0,300)));p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto(`http://localhost:${port}/`);await p.waitForFunction('window.ready',{timeout:120000});
const ts=mode=='stills'?a.split(',').map(Number):Array.from({length:b-a},(_,i)=>+a+i);
for(const n of ts){const s=Date.now(),t=mode=='stills'?n:n/30,f=`${dir}/${String(n).padStart(5,'0')}.jpg`;if(mode!='stills'&&fs.existsSync(f))continue;const u=await p.evaluate(t=>frame(t),t);fs.writeFileSync(f+'.t',Buffer.from(u.split(',')[1],'base64'));fs.renameSync(f+'.t',f);if(mode=='stills'||n%60==0)console.log(n,Date.now()-s,'ms')}
await br.close();srv.close();
