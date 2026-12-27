import * as T from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
const W=1920,H=1080,q=new URLSearchParams(location.search);
const b64=(s,C)=>{const b=atob(s),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return new C(u.buffer)};
const R=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});R.setSize(W,H);R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;R.localClippingEnabled=true;
R.toneMapping=T.ACESFilmicToneMapping;R.toneMappingExposure=1.0;
const env=new T.PMREMGenerator(R).fromScene(new RoomEnvironment(),.03).texture;
const METAL={'MAR-M 247 LC directionally solidified':[.8,.36],'HAYNES 230':[.85,.38],'HASTELLOY X':[.85,.38],'Waspaloy':[.85,.35],'A-286':[.9,.3],'2219-T87':[.75,.42],'MAR-M 247':[.8,.36],'6061-T6':[.75,.42],'Ti-6Al-4V':[.8,.42],'Inconel 718':[.85,.38],'AISI 4340':[.9,.3],'Stainless steel 321':[.9,.3],'Copper':[1,.3],'Bearing steel M50':[1,.15],'NdFeB':[.6,.5],'Electrical steel':[.7,.5]};
const PAINT=/rectifier_box|controller|oil_|fuel_|vent_|flow_meter|extinguisher|fire_(bottle|loops)|coolant|radiator|fan_|exciter|overspeed|contactor|converter|brake|air_lines|valve|leads|sensors|pressure_tubes|buffer|pilot_rail|pipe_clamps|line_clamps|battery_plug|shroud_name|mount|coupling|box_struts|power_mod/;
const ROT=/^(core_shaft|angle_magnets|angle_ring_rim|impeller|tunnel_shaft|turbine_drum|flange_bolts|stretch_bolts|blade[123]|coupling|coupling_bolts|pma_shaft|magnets|sleeve|bearing_nuts|(core|pma)_brg_[fa]_inner)$/, BALL=/_(balls|cage)$/;
const sc=new T.Scene();sc.background=new T.Color('#1a2128');sc.environment=env;sc.environmentIntensity=.7;
const spin=[],balls=[],BD=[];
const pCut=new T.Plane(new T.Vector3(-1,0,0),2000),pClosed=new T.Plane(new T.Vector3(1,0,0),2000);
async function build(url,plane){const d=await(await fetch(url)).json(),G={},S=new T.Group();
 for(const[k,s]of Object.entries(d.shapes)){const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(b64(s.positions,Float32Array),3));g.setAttribute('normal',new T.BufferAttribute(b64(s.normals,Float32Array),3));const idx=b64(s.indices,Uint32Array),pl=[],rd=[];
  for(const f of s.faces){const t=f.color?rd:pl;for(let i=f.first*3;i<(f.first+f.count)*3;i++)t.push(idx[i])}
  g.setIndex(pl.concat(rd));g.addGroup(0,pl.length,0);if(rd.length)g.addGroup(pl.length,rd.length,1);G[k]=[g,new T.EdgesGeometry(g,35)]}
 const cp=[plane];const cut=new T.MeshStandardMaterial({color:'#c4472b',roughness:.6,side:T.DoubleSide,clippingPlanes:cp});const line=new T.LineBasicMaterial({color:'#12171b',transparent:true,opacity:.35,clippingPlanes:cp});
 for(const b of d.bodies){const nm=b.id.split('#')[1].replace(/\[.*/,'');const[m,r]=METAL[b.material]||[0,.55],p=PAINT.test(nm);
  const mt=new T.MeshStandardMaterial({color:b.color,metalness:p?.15:m*.85,roughness:p?.45:r,side:T.DoubleSide,envMapIntensity:1.15,clippingPlanes:cp});
  const ln=line.clone();ln.clippingPlanes=cp;const o=new T.Mesh(G[b.shape][0],[mt,cut]);o.matrixAutoUpdate=false;o.matrix.fromArray(b.matrix);o.castShadow=o.receiveShadow=true;
  const e=new T.LineSegments(G[b.shape][1],ln);e.matrixAutoUpdate=false;e.matrix.fromArray(b.matrix);
  const h=new T.Group();h.add(o,e);S.add(h);BD.push({nm,mt,ln,o,h,cut:plane===pCut});if(ROT.test(nm))spin.push(h);else if(BALL.test(nm))balls.push(h)}
 sc.add(S);return S}
const key=new T.DirectionalLight('#fff',2.6);key.castShadow=true;key.shadow.mapSize.set(2048,2048);key.shadow.bias=-.0004;key.shadow.normalBias=.6;key.shadow.radius=3;
const fill=new T.DirectionalLight('#cfe0ff',.8);const head=new T.PointLight('#fff3e0',0,0,1);const fire=new T.PointLight('#ff8a30',0,95,1);sc.add(key,key.target,fill,fill.target,head,fire);
// flow marks: drawn for illustration, following the gas path radius
const COLD=[[330,102],[345,92],[360,71],[372,55],[390,45],[418,58],[436,84],[444,118],[445,160],[452,176],[484,179]],HOT=[[504,134],[540,132],[590,128],[630,105],[660,86],[700,87],[750,89],[803,92],[850,100],[900,115],[1000,122],[1100,128],[1400,140]];
const mkPath=P=>{const c=new T.CatmullRomCurve3(P.map(([x,r])=>new T.Vector3(x,r,0)),false,'centripetal');c.arcLengthDivisions=600;return c};
const rnd=(s=>()=>((s=Math.imul(s^s>>>15,2246822519)+0x9e3779b9|0)>>>0)/4294967296)(7);
function flow(P,n,len,wid,col,spr){const c=mkPath(P),g=new T.CapsuleGeometry(wid,len,3,6);g.rotateZ(-Math.PI/2);const m=new T.InstancedMesh(g,new T.MeshBasicMaterial({transparent:true,opacity:.9,toneMapped:false}),n);m.frustumCulled=false;const s=[];for(let i=0;i<n;i++)s.push([rnd(),rnd()*2*Math.PI,(rnd()-.5)*2]);
 const M=new T.Matrix4(),Q=new T.Quaternion(),X=new T.Vector3(1,0,0),v=new T.Vector3(),d=new T.Vector3(),C=new T.Color(),L=c.getLength();sc.add(m);
 return(t,sp,op)=>{m.visible=op>.01;if(!m.visible)return;m.material.opacity=op;for(let i=0;i<n;i++){const u=(s[i][0]+t*sp/L)%1,p=c.getPointAt(u),k=c.getTangentAt(u),a=s[i][1],r=p.y+s[i][2]*spr(p.x);v.set(p.x,r*Math.cos(a),r*Math.sin(a));d.set(k.x,k.y*Math.cos(a),k.y*Math.sin(a)).normalize();Q.setFromUnitVectors(X,d);const cd=v.distanceTo(c3.position),e=Math.min(1,u*12,(1-u)*12)*Math.min(1,Math.max(0,(cd-45)/260));M.compose(v,Q,new T.Vector3(e,e,e));m.setMatrixAt(i,M);m.setColorAt(i,col(u,C))}m.instanceMatrix.needsUpdate=true;m.instanceColor.needsUpdate=true}}
const ramp=(cs)=>{const A=cs.map(c=>new T.Color(c));return(u,C)=>{const f=u*(A.length-1),i=Math.min(A.length-2,f|0);return C.copy(A[i]).lerp(A[i+1],f-i)}};
const cold=flow(COLD,420,9,.9,ramp(['#8fd0ff','#5db6ff','#8fd0ff']),x=>x>395&&x<470?3:8),hot=flow(HOT,480,10,1,ramp(['#fff2c0','#ffc04d','#ff8a35','#e0683a','#b98a78']),x=>x<600?16:x<640?9:x<820?9:14);
// inlet air: straight past the nose, along the ring-shaped duct and round the cone into the impeller eye
const DUCT=[[-420,0,205],[-150,20,182],[-60,2,165],[-40,76,165],[0,102,165],[140,102,165],[273,102,165],[285,98.8,164.4],[300,86.8,161.5],[315,71.5,155.5],[330,60.2,145],[345,56.5,127.6],[360,41.5,101.6],[372,29.7,80.7],[384,23.4,69.4],[394,22,67]];
const inflow=(n=>{const S=[];for(let i=0;i<n;i++){const k=Math.floor(rnd()*5),a=(54+72*k+9+54*rnd())*Math.PI/180,f=.1+.8*rnd(),P=DUCT.map(([x,h,o])=>{const R1=o,r=x<-100?Math.sqrt(f)*R1:h+(R1-h)*f;return new T.Vector3(x,r*Math.cos(a),r*Math.sin(a))}),c=new T.CatmullRomCurve3(P,false,'centripetal');S.push([c,c.getLength(),rnd()])}
 const g=new T.CapsuleGeometry(1.9,17,3,6);g.rotateZ(-Math.PI/2);const m=new T.InstancedMesh(g,new T.MeshBasicMaterial({color:'#8fd0ff',transparent:true,depthWrite:false,toneMapped:false}),n);m.frustumCulled=false;m.renderOrder=3;sc.add(m);const M=new T.Matrix4(),Q=new T.Quaternion(),X1=new T.Vector3(1,0,0);
 return(t,op)=>{m.visible=op>.01;if(!m.visible)return;m.material.opacity=op;S.forEach(([c,L,o],i)=>{const u=(o+t*210/L)%1,p=c.getPointAt(u),cd=p.distanceTo(c3.position),e=Math.min(1,u*10,(1-u)*12)*Math.min(1,Math.max(0,(cd-60)/260));Q.setFromUnitVectors(X1,c.getTangentAt(u).normalize());M.compose(p,Q,new T.Vector3(e,e,e));m.setMatrixAt(i,M)});m.instanceMatrix.needsUpdate=true}})(480);
// flame glow
const gc=document.createElement('canvas');gc.width=gc.height=64;{const x=gc.getContext('2d'),g=x.createRadialGradient(32,32,0,32,32,32);g.addColorStop(0,'rgba(255,225,150,1)');g.addColorStop(.35,'rgba(255,150,50,.5)');g.addColorStop(1,'rgba(255,90,20,0)');x.fillStyle=g;x.fillRect(0,0,64,64)}
const FT=new T.CanvasTexture(gc),flames=[];for(let j=0;j<16;j++)for(let k=0;k<6;k++){const s=new T.Sprite(new T.SpriteMaterial({map:FT,blending:T.AdditiveBlending,depthWrite:false,transparent:true}));s.userData=[(j+.5)*Math.PI/8+Math.PI/16*0,k/6,rnd()];sc.add(s);flames.push(s)}
const ss=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)};
const band=(a,b,t,f=.5)=>ss(a,a+f,t)*(1-ss(b-f,b,t));
const D=window.D=DATA();for(const f of D.focus)f[2]=new RegExp(f[2]);for(const f of D.fade)f[2]=new RegExp(f[2]);
// see-through engine while one system is shown
function ghost(t){const x=band(D.xray[0],D.xray[1],t,.9);for(const b of BD){let w;if(b.cut){w=0;for(const[a,c,re]of D.fade)if(re.test(b.nm))w=Math.max(w,band(a,c,t,.8))}else{let m=0;for(const[a,c,re,,cp]of D.focus)if(re.test(b.nm))m=Math.max(m,(cp??1)*ss(a-.4,a+.4,t)*(1-ss(c-.4,c+.4,t)));w=x*(1-m)}
 const op=1-w;b.h.visible=!(b.cut&&op<.02);const g=op<.995;if(b.mt.transparent!==g){b.mt.transparent=g;b.mt.needsUpdate=true}b.mt.opacity=b.cut?op:Math.max(.045,op);b.mt.depthWrite=op>.6;b.o.castShadow=op>.6;b.o.renderOrder=g?2:0;b.ln.opacity=.35*(b.cut?op:Math.max(.16,op))}}
// marks that run along the pipes, drawn for illustration
const PC={fuel:'#fff3a0',oil:'#ffd27a',cool:'#d8f4ff'},pm=[];
function pipes(){for(const[g,od,Q]of D.pipes){if(!PC[g])continue;const pts=Q.map(p=>new T.Vector3(...p)),c=new T.CurvePath();let a=pts[0];for(let i=1;i<pts.length-1;i++){const u=pts[i-1].clone().sub(pts[i]),v=pts[i+1].clone().sub(pts[i]),k=Math.min(1.1*od,.45*u.length(),.45*v.length()),s=pts[i].clone().addScaledVector(u.normalize(),k),e=pts[i].clone().addScaledVector(v.normalize(),k);c.add(new T.LineCurve3(a,s));c.add(new T.QuadraticBezierCurve3(s,pts[i],e));a=e}c.add(new T.LineCurve3(a,pts[pts.length-1]));
 const L=c.getLength();if(L<60)continue;const n=Math.floor(L/70)+1,G=new T.CylinderGeometry(od*.6,od*.6,11,14,1,true);G.rotateX(Math.PI/2);const m=new T.InstancedMesh(G,new T.MeshBasicMaterial({color:PC[g],transparent:true,toneMapped:false}),n);m.frustumCulled=false;sc.add(m);pm.push({g,c,L,n,m})}}
const mM=new T.Matrix4(),mQ=new T.Quaternion(),mZ=new T.Vector3(0,0,1),m1=new T.Vector3(1,1,1);
function run(t){for(const{g,c,L,n,m}of pm){const f=D.focus.find(q=>q[3]===g),o=band(f[0]+.3,f[1]+.1,t,.6);m.visible=o>.01;if(!m.visible)continue;m.material.opacity=o*.95;for(let i=0;i<n;i++){const u=((i/n)+t*75/L)%1,e=Math.min(1,u*L/12,(1-u)*L/12);mQ.setFromUnitVectors(mZ,c.getTangentAt(u).normalize());mM.compose(c.getPointAt(u),mQ,m1.clone().multiplyScalar(Math.max(.01,e)));m.setMatrixAt(i,mM)}m.instanceMatrix.needsUpdate=true}}
function cam(t){const K=D.keys;let i=0;while(i<K.length-2&&t>K[i+1][0])i++;const a=K[i],b=K[i+1],p=K[Math.max(0,i-1)],n=K[Math.min(K.length-1,i+2)],h=b[0]-a[0],u=Math.min(1,Math.max(0,(t-a[0])/h));
 const f=(g)=>{const A=g(a),B=g(b);const sl=(x,y,z,l,r)=>{const m1=(y-x)/l,m2=(z-y)/r;return m1*m2<=0?0:2*m1*m2/(m1+m2)*1};
  const ma=i?sl(g(p),A,B,a[0]-p[0],h):0,mb=i<K.length-2?sl(A,B,g(n),h,n[0]-b[0]):0;const u2=u*u,u3=u2*u;return(2*u3-3*u2+1)*A+(u3-2*u2+u)*h*ma+(-2*u3+3*u2)*B+(u3-u2)*h*mb};
 return{p:[0,1,2].map(j=>f(k=>k[1][j])),a:[0,1,2].map(j=>f(k=>k[2][j])),fov:f(k=>k[3])}}
const cv=document.createElement('canvas');cv.width=W;cv.height=H;document.body.appendChild(cv);const X=cv.getContext('2d');
const c3=new T.PerspectiveCamera(35,W/H,1.5,9000);c3.up.set(0,0,1);
function rr(x,y,w,h,r){X.beginPath();X.roundRect(x,y,w,h,r)}
function overlay(t){
 for(const[a,b,txt,p,dx,dy]of D.labels){const o=band(a,b,t,.4);if(o<.01)continue;const v=new T.Vector3(...p).project(c3);if(v.z>1)continue;const x=(v.x+1)/2*W,y=(1-v.y)/2*H,x2=x+dx,y2=y+dy;X.globalAlpha=o;X.lineWidth=5;X.strokeStyle='rgba(10,15,20,.75)';X.beginPath();X.moveTo(x,y);X.lineTo(x2,y2);X.stroke();X.lineWidth=2.2;X.strokeStyle='#fff';X.stroke();X.fillStyle='#fff';X.beginPath();X.arc(x,y,6,0,7);X.fill();X.lineWidth=2;X.strokeStyle='#10161b';X.stroke();
  X.font='600 30px Inter';const w=X.measureText(txt).width+36;const bx=dx<0?x2-w:x2;X.fillStyle='#fff';rr(bx,y2-26,w,52,10);X.fill();X.fillStyle='#10202c';X.textBaseline='middle';X.fillText(txt,bx+18,y2+2)}
 X.globalAlpha=1;
 for(const[a,b,h,s]of D.caps){const o=band(a,b,t,.45);if(o<.01)continue;X.globalAlpha=o;X.font='500 32px Inter';const ls=s.split('\n');let w=Math.max(...ls.map(l=>X.measureText(l).width));X.font='700 50px Inter';w=Math.max(w,X.measureText(h).width);const hh=104+ls.length*44;X.fillStyle='rgba(12,18,24,.82)';rr(70,H-70-hh,w+80,hh,16);X.fill();X.fillStyle='#ff7a4d';X.fillRect(70,H-70-hh+24,6,hh-48);X.textBaseline='alphabetic';X.fillStyle='#fff';X.fillText(h,110,H-70-hh+66);X.font='500 32px Inter';X.fillStyle='#d3dde5';ls.forEach((l,i)=>X.fillText(l,110,H-70-hh+116+i*44))}
 for(const[a,b]of D.stats?[D.stats.t]:[]){const o=band(a,b,t,.6);if(o<.01)break;X.globalAlpha=o;const n=D.stats.v.length,w=400,x0=(W-n*w-(n-1)*20)/2;D.stats.v.forEach(([v,l],i)=>{const x=x0+i*(w+20);X.fillStyle='rgba(12,18,24,.82)';rr(x,60,w,140,14);X.fill();X.textAlign='center';X.textBaseline='alphabetic';X.fillStyle='#fff';X.font='700 50px Inter';X.fillText(v,x+w/2,126);X.fillStyle='#d3dde5';X.font='500 27px Inter';X.fillText(l,x+w/2,172);X.textAlign='left'})}
 X.globalAlpha=1;const fo=ss(0,.6,t)*(1-ss(D.end-.7,D.end-.05,t));if(fo<1){X.fillStyle=`rgba(12,16,20,${1-fo})`;X.fillRect(0,0,W,H)}}
// side watermark on every frame
function mark(){X.save();X.globalAlpha=1;X.translate(W-34,H/2);X.rotate(-Math.PI/2);X.font='500 21px Inter';X.letterSpacing='4px';X.textAlign='center';X.textBaseline='middle';const w=X.measureText('volkanaranengineering').width/2+22;X.lineJoin='round';X.lineWidth=5;X.strokeStyle='rgba(12,18,24,.55)';X.strokeText('volkanaranengineering',0,0);X.shadowColor='rgba(0,0,0,.7)';X.shadowBlur=4;X.fillStyle='rgba(255,255,255,.85)';X.fillText('volkanaranengineering',0,0);X.fillRect(w,-.75,110,1.5);X.fillRect(-w-110,-.75,110,1.5);X.restore()}
let cutS,closedS,O=null;
window.shot=(o)=>{O=o;o.k={p:o.p,a:o.a,fov:o.f};const keep=o.keep&&new RegExp(o.keep),hide=o.hide&&new RegExp(o.hide);
 const u=window.frame(o.t,.95);O=null;return u};
window.frame=(t,qual=.94)=>{const k=O?O.k:cam(t);c3.position.set(...k.p);c3.fov=k.fov;{const z=band(D.shift[0],D.shift[1],t,2.5);c3.setViewOffset(W,H,-190*z,95*z,W,H)}c3.updateProjectionMatrix();const at=new T.Vector3(...k.a);c3.lookAt(at);c3.updateMatrixWorld();
 const th=t*D.spin;for(const h of spin)h.rotation.x=th;for(const h of balls)h.rotation.x=th*.42;
 const s=-80+1700*ss(...D.open,t)-170*0;closedS.visible=s<1290;cutS.visible=s>-79;pCut.constant=s;pClosed.constant=-s;
 ghost(t);run(t);if(O){closedS.visible=!O.cut;cutS.visible=!!O.cut;pCut.constant=pClosed.constant=5000;const kp=O.keep&&new RegExp(O.keep),hd=O.hide&&new RegExp(O.hide);for(const b of BD){b.h.visible=(!kp||kp.test(b.nm))&&!(hd&&hd.test(b.nm));b.mt.opacity=1;b.mt.transparent=false;b.mt.needsUpdate=true;b.mt.depthWrite=true;b.ln.opacity=.35;b.o.castShadow=true;b.o.renderOrder=0}for(const f of flames)f.visible=false;for(const q of pm)q.m.visible=false}
 const dir=c3.position.clone().sub(at),dist=dir.length();dir.normalize();const f=ss(1100,350,dist)?1:0;const near=1-ss(300,1000,dist),ext=900-600*near;
 key.position.copy(at).addScaledVector(dir,900).add(new T.Vector3(-500,-100,1000));key.target.position.copy(at);Object.assign(key.shadow.camera,{left:-ext,right:ext,top:ext,bottom:-ext,near:50,far:4000});key.shadow.camera.updateProjectionMatrix();
 fill.position.copy(at).add(new T.Vector3(900,-600,-200));fill.target.position.copy(at);
 const ins=band(...D.inside,t,1.2);head.position.copy(c3.position);head.intensity=30+190*ins;sc.environmentIntensity=.7-.25*ins;
 const fl=band(...D.flame,t,1);fire.position.set(530,70,115);fire.intensity=fl*(260+25*Math.sin(t*23)+18*Math.sin(t*37));
 for(const s of flames){const[a,u,r]=s.userData,v=(u+t*.9+r*.1)%1,rad=134+6*Math.sin(t*5+r*20),z=(10+26*Math.sin(Math.PI*Math.min(1,v*1.1)))*(1+.15*Math.sin(t*17+r*40));s.position.set(508+v*62,rad*Math.cos(a),rad*Math.sin(a));s.scale.set(z,z,1);s.material.opacity=fl*.55*Math.sin(Math.PI*v);s.visible=fl>.01}
 cold(t,190,.9*band(...D.cold,t,1));inflow(t,.95*Math.max(band(...D.inflow,t,.8),band(D.cold[0]-1.5,D.cold[1],t,1)));hot(t,230,.9*band(...D.hot,t,1));
 R.render(sc,c3);X.drawImage(R.domElement,0,0);mark();return cv.toDataURL('image/jpeg',qual)};
(async()=>{closedS=await build('/closed.json',pClosed);cutS=await build('/cut.json',pCut);pipes();await document.fonts.load('500 21px Inter');window.ready=1})();
