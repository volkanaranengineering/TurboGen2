import * as T from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import S from './run.json';
const W=1920,H=1080,VH=650,V0=S.V0,END=S.END;
const b64=(s,C)=>{const b=atob(s),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return new C(u.buffer)};
const R=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});R.setSize(W,VH);R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;
R.toneMapping=T.ACESFilmicToneMapping;
const env=new T.PMREMGenerator(R).fromScene(new RoomEnvironment(),.03).texture;
const METAL={'MAR-M 247 LC directionally solidified':[.8,.36],'HAYNES 230':[.85,.38],'Waspaloy':[.85,.35],'A-286':[.9,.3],'2219-T87':[.75,.42],'MAR-M 247':[.8,.36],'6061-T6':[.75,.42],'Ti-6Al-4V':[.8,.42],'Inconel 718':[.85,.38],'AISI 4340':[.9,.3],'Stainless steel 321':[.9,.3],'Copper':[1,.3],'Bearing steel M50':[1,.15],'NdFeB':[.6,.5],'Electrical steel':[.7,.5]};
const PAINT=/rectifier_box|controller|oil_|fuel_|vent_|flow_meter|extinguisher|fire_(bottle|loops)|coolant|radiator|fan_|exciter|overspeed|contactor|converter|brake|air_lines|valve|leads|sensors|pressure_tubes|buffer|pilot_rail|pipe_clamps|line_clamps|battery_plug|mount|coupling|box_struts|power_mod/;
const ROT=/^(core_shaft|angle_magnets|angle_ring_rim|impeller|tunnel_shaft|turbine_drum|flange_bolts|stretch_bolts|blade[123]|coupling|coupling_bolts|pma_shaft|magnets|sleeve|bearing_nuts|(core|pma)_brg_[fa]_inner)$/,BALL=/_(balls|cage)$/;
// parts in front of the cut that would hide the inside from this side
const DROP=/shroud_name|^(coolant_(pump|tank|lines|adapters)|fire_bottle|extinguisher_line|leads|radiator|fan_)/;
const GLOW=/^(nozzle_ring1|blade1)$/,GLOW2=/^(nozzle_ring2|blade2)$/;
const sc=new T.Scene();sc.background=new T.Color('#1a2128');sc.environment=env;
const spin=[],balls=[],gl=[];
async function build(url){const d=await(await fetch(url)).json(),G={};
 for(const[k,s]of Object.entries(d.shapes)){const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(b64(s.positions,Float32Array),3));g.setAttribute('normal',new T.BufferAttribute(b64(s.normals,Float32Array),3));const idx=b64(s.indices,Uint32Array),pl=[],rd=[];
  for(const f of s.faces){const t=f.color?rd:pl;for(let i=f.first*3;i<(f.first+f.count)*3;i++)t.push(idx[i])}
  g.setIndex(pl.concat(rd));g.addGroup(0,pl.length,0);if(rd.length)g.addGroup(pl.length,rd.length,1);G[k]=[g,new T.EdgesGeometry(g,35)]}
 const cut=new T.MeshStandardMaterial({color:'#c4472b',roughness:.6,side:T.DoubleSide}),line=new T.LineBasicMaterial({color:'#12171b',transparent:true,opacity:.35});
 for(const b of d.bodies){const nm=b.id.split('#')[1].replace(/\[.*/,'');if(DROP.test(nm))continue;const[m,r]=METAL[b.material]||[0,.55],p=PAINT.test(nm);
  const mt=new T.MeshStandardMaterial({color:b.color,metalness:p?.15:m*.85,roughness:p?.45:r,side:T.DoubleSide,envMapIntensity:1.15});
  const o=new T.Mesh(G[b.shape][0],[mt,cut]);o.matrixAutoUpdate=false;o.matrix.fromArray(b.matrix);o.castShadow=o.receiveShadow=true;
  const e=new T.LineSegments(G[b.shape][1],line);e.matrixAutoUpdate=false;e.matrix.fromArray(b.matrix);
  const h=new T.Group();h.add(o,e);sc.add(h);if(GLOW.test(nm)||GLOW2.test(nm)){mt.emissive=new T.Color('#ff3c0a');gl.push([mt,GLOW.test(nm)?1:.4])}if(ROT.test(nm))spin.push(h);else if(BALL.test(nm))balls.push(h)}}
const key=new T.DirectionalLight('#fff',2.6);key.castShadow=true;key.shadow.mapSize.set(2048,2048);key.shadow.bias=-.0004;key.shadow.normalBias=.6;key.shadow.radius=3;
const fill=new T.DirectionalLight('#cfe0ff',.8),head=new T.PointLight('#fff3e0',0,0,1),fire=new T.PointLight('#ff8a30',0,95,1);sc.add(key,key.target,fill,fill.target,head,fire);
const c3=new T.PerspectiveCamera(30,W/VH,1.5,9000);c3.up.set(0,0,1);
// flow marks follow the gas path; drawn for illustration, their speed follows the calculated shaft speed
const COLD=[[330,102],[345,92],[360,71],[372,55],[390,45],[418,58],[436,84],[444,118],[445,160],[452,176],[484,179]],HOT=[[504,134],[540,132],[590,128],[630,105],[660,86],[700,87],[750,89],[803,92],[850,100],[900,115],[1000,122],[1100,128],[1400,140]];
const rnd=(s=>()=>((s=Math.imul(s^s>>>15,2246822519)+0x9e3779b9|0)>>>0)/4294967296)(7);
function flow(P,n,len,wid,col,spr){const c=new T.CatmullRomCurve3(P.map(([x,r])=>new T.Vector3(x,r,0)),false,'centripetal');c.arcLengthDivisions=600;const g=new T.CapsuleGeometry(wid,len,3,6);g.rotateZ(-Math.PI/2);const m=new T.InstancedMesh(g,new T.MeshBasicMaterial({transparent:true,toneMapped:false}),n);m.frustumCulled=false;const s=[];for(let i=0;i<n;i++)s.push([rnd(),rnd()*2*Math.PI,(rnd()-.5)*2]);
 const M=new T.Matrix4(),Q=new T.Quaternion(),X=new T.Vector3(1,0,0),v=new T.Vector3(),d=new T.Vector3(),C=new T.Color(),L=c.getLength();sc.add(m);
 return(dist,op,k)=>{m.visible=op>.01;if(!m.visible)return;m.material.opacity=op;for(let i=0;i<n;i++){const u=(s[i][0]+dist/L)%1,p=c.getPointAt(u),q=c.getTangentAt(u),a=s[i][1],r=p.y+s[i][2]*spr(p.x);v.set(p.x,r*Math.cos(a),r*Math.sin(a));d.set(q.x,q.y*Math.cos(a),q.y*Math.sin(a)).normalize();Q.setFromUnitVectors(X,d);const cd=v.distanceTo(c3.position),e=Math.min(1,u*12,(1-u)*12)*Math.min(1,Math.max(0,(cd-45)/260));M.compose(v,Q,new T.Vector3(e,e,e));m.setMatrixAt(i,M);m.setColorAt(i,col(u,C,k))}m.instanceMatrix.needsUpdate=true;m.instanceColor.needsUpdate=true}}
const ramp=cs=>{const A=cs.map(c=>new T.Color(c));return(u,C)=>{const f=u*(A.length-1),i=Math.min(A.length-2,f|0);return C.copy(A[i]).lerp(A[i+1],f-i)}};
const cR=ramp(['#8fd0ff','#5db6ff','#8fd0ff']),hR=ramp(['#fff2c0','#ffc04d','#ff8a35','#e0683a','#b98a78']),grey=new T.Color('#8fb4cc');
const cold=flow(COLD,420,9,.9,cR,x=>x>395&&x<470?3:8),hot=flow(HOT,480,10,1,(u,C,k)=>hR(u,C).lerp(grey,1-k),x=>x<600?16:x<820?9:14);
const DUCT=[[-420,0,205],[-150,20,182],[-60,2,165],[-40,76,165],[0,102,165],[140,102,165],[273,102,165],[285,98.8,164.4],[300,86.8,161.5],[315,71.5,155.5],[330,60.2,145],[345,56.5,127.6],[360,41.5,101.6],[372,29.7,80.7],[384,23.4,69.4],[394,22,67]];
const inflow=(n=>{const Z=[];for(let i=0;i<n;i++){const k=Math.floor(rnd()*5),a=(54+72*k+9+54*rnd())*Math.PI/180,f=.1+.8*rnd(),P=DUCT.map(([x,h,o])=>{const r=x<-100?Math.sqrt(f)*o:h+(o-h)*f;return new T.Vector3(x,r*Math.cos(a),r*Math.sin(a))}),c=new T.CatmullRomCurve3(P,false,'centripetal');Z.push([c,c.getLength(),rnd()])}
 const g=new T.CapsuleGeometry(1.7,15,3,6);g.rotateZ(-Math.PI/2);const m=new T.InstancedMesh(g,new T.MeshBasicMaterial({color:'#8fd0ff',transparent:true,depthWrite:false,toneMapped:false}),n);m.frustumCulled=false;m.renderOrder=3;sc.add(m);const M=new T.Matrix4(),Q=new T.Quaternion(),X1=new T.Vector3(1,0,0);
 return(dist,op)=>{m.visible=op>.01;if(!m.visible)return;m.material.opacity=op;Z.forEach(([c,L,o],i)=>{const u=(o+dist/L)%1,p=c.getPointAt(u),cd=p.distanceTo(c3.position),e=Math.min(1,u*10,(1-u)*12)*Math.min(1,Math.max(0,(cd-60)/260));Q.setFromUnitVectors(X1,c.getTangentAt(u).normalize());M.compose(p,Q,new T.Vector3(e,e,e));m.setMatrixAt(i,M)});m.instanceMatrix.needsUpdate=true}})(300);
const glowTex=(a,b,c)=>{const q=document.createElement('canvas');q.width=q.height=64;const x=q.getContext('2d'),g=x.createRadialGradient(32,32,0,32,32,32);g.addColorStop(0,a);g.addColorStop(.35,b);g.addColorStop(1,c);x.fillStyle=g;x.fillRect(0,0,64,64);return new T.CanvasTexture(q)};
const FT=glowTex('rgba(255,190,90,1)','rgba(255,120,30,.55)','rgba(255,70,10,0)'),flames=[];
for(let j=0;j<16;j++)for(let k=0;k<6;k++){if((j+.5)*22.5>95&&(j+.5)*22.5<205)continue;const s=new T.Sprite(new T.SpriteMaterial({map:FT,blending:T.AdditiveBlending,depthWrite:false,transparent:true}));s.userData=[(j+.5)*Math.PI/8,k/6,rnd()];sc.add(s);flames.push(s)}
// power marks: winding -> power bars -> rectifier; they run backwards while the alternator works as starter
const ET=glowTex('rgba(235,255,245,1)','rgba(70,235,150,.75)','rgba(20,180,100,0)'),el=[],EP=[new T.CatmullRomCurve3([[90,-6,66],[150,-4,70],[200,24,78],[208,70,112],[208,98,150],[208,98,222],[190,70,262],[120,0,285],[20,-30,285]].map(p=>new T.Vector3(...p)),false,'centripetal')];
for(let i=0;i<26;i++){const s=new T.Sprite(new T.SpriteMaterial({map:ET,blending:T.AdditiveBlending,depthWrite:false,depthTest:false,transparent:true}));s.renderOrder=9;s.userData=i/26;sc.add(s);el.push(s)}
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)};
// camera: video time, position, aim, field of view
const E=x=>V0+x,K=[[0,[60,-1750,470],[415,0,45],24],[15,[130,-1700,450],[415,0,45],23.5],[E(5.4),[140,-1690,440],[415,0,45],23.5],[E(7.4),[60,-620,250],[190,0,70],32],[E(9),[80,-610,240],[200,0,70],32],[E(10.8),[590,-560,260],[585,0,70],31],[E(16.6),[620,-540,240],[600,0,68],31],[E(18.6),[800,-520,210],[735,0,45],31],[E(23.5),[830,-510,200],[740,0,45],31],[E(27),[380,-1650,430],[420,0,45],24],[E(50),[150,-1680,450],[415,0,45],23.5],[E(57),[330,-620,230],[440,0,55],31],[E(68),[390,-610,210],[450,0,55],31],[E(72.5),[40,-840,420],[190,0,130],33],[E(88),[90,-820,390],[200,0,130],33],[E(94),[280,-1680,430],[415,0,45],23.5],[E(108.5),[400,-1660,400],[415,0,45],23.5],[E(111.5),[380,-620,220],[450,0,55],31],[E(115),[430,-610,210],[480,0,55],31],[E(119),[760,-560,210],[710,0,50],31],[E(123),[780,-560,210],[715,0,50],31],[E(127),[200,-1690,430],[415,0,45],23.5],[E(150),[300,-1660,410],[415,0,45],23.5],[E(154),[650,-640,250],[650,0,62],33],[E(164),[690,-630,240],[660,0,62],33],[E(168.5),[320,-1670,420],[415,0,45],23.5],[E(186),[180,-1690,440],[415,0,45],23.5],[E(215),[520,-1660,410],[415,0,45],23.5],[E(221),[1060,-1010,360],[690,0,40],31],[E(238),[1120,-980,350],[690,0,40],31],[E(246),[460,-1660,420],[415,0,45],23.5],[E(300),[90,-1720,460],[415,0,45],23.5],[END,[60,-1750,470],[415,0,45],24]];
function cam(t){let i=0;while(i<K.length-2&&t>K[i+1][0])i++;const a=K[i],b=K[i+1],p=K[Math.max(0,i-1)],n=K[Math.min(K.length-1,i+2)],h=b[0]-a[0],u=cl((t-a[0])/h);
 const sl=(x,y,z,l,r)=>{const m1=(y-x)/l,m2=(z-y)/r;return m1*m2<=0?0:2*m1*m2/(m1+m2)};
 const f=g=>{const A=g(a),B=g(b),ma=i?sl(g(p),A,B,a[0]-p[0],h):0,mb=i<K.length-2?sl(A,B,g(n),h,n[0]-b[0]):0,u2=u*u,u3=u2*u;return(2*u3-3*u2+1)*A+(u3-2*u2+u)*h*ma+(-2*u3+3*u2)*B+(u3-u2)*h*mb};
 return{p:[0,1,2].map(j=>f(k=>k[1][j])),a:[0,1,2].map(j=>f(k=>k[2][j])),fov:f(k=>k[3])}}
// ---- instruments
const cv=document.createElement('canvas');cv.width=W;cv.height=H;document.body.appendChild(cv);const X=cv.getContext('2d');
const INK='#f2f6f9',MUT='#a9b7c2',CARD='#212b34',LINE='#33414d',F=(w,s)=>{X.font=`${w} ${s}px Inter`;X.fontVariantNumeric='tabular-nums'};
const at=(k,e)=>{const A=S[k],f=cl(e*30,0,9000),i=Math.min(8999,f|0);return A[i]+(A[i+1]-A[i])*(f-i)};
const nf=(v,d=0)=>{const s=Math.abs(v).toFixed(d).split('.');s[0]=s[0].replace(/\B(?=(\d{3})+$)/g,'.');const z=s.join(',');return(v<0&&/[1-9]/.test(z)?'−':'')+z};
const G=[{k:'fuel',t:'Yakıt debisi',u:'kg/sa',c:'#f2c230',a:0,b:150,st:30,d:1},{k:'T',t:'Türbin giriş sıcaklığı',u:'°C',c:'#ff7a45',a:0,b:1200,st:200,d:0,red:1077},{k:'rpm',t:'Mil devri',u:'dev/dak',c:'#4db3ff',a:0,b:50000,st:10000,d:0,red:47250,lab:v=>v/1000,mul:'× 1.000'},{k:'kW',t:'Elektrik gücü',u:'kW',c:'#3ecf8e',a:-40,b:240,st:40,d:0}];
const rr=(x,y,w,h,r)=>{X.beginPath();X.roundRect(x,y,w,h,r)};
const A0=.75*Math.PI,A1=2.25*Math.PI;
function gauge(g,i,e){const w=430,h=272,x=70+i*(w+20),y=VH+14,cx=x+132,cy=y+160,r=92,v=at(g.k,e),ang=q=>A0+(A1-A0)*cl((q-g.a)/(g.b-g.a));
 X.fillStyle=CARD;rr(x,y,w,h,14);X.fill();X.textBaseline='alphabetic';X.textAlign='left';F(600,25);X.fillStyle=INK;X.fillText(g.t,x+22,y+38);
 X.lineCap='butt';X.lineWidth=15;X.strokeStyle=LINE;X.beginPath();X.arc(cx,cy,r,A0,A1);X.stroke();
 if(g.red){X.strokeStyle='#8f2f2a';X.beginPath();X.arc(cx,cy,r,ang(g.red),A1);X.stroke()}
 const z=ang(Math.max(0,g.a)),q=ang(v);X.strokeStyle=g.c;X.beginPath();X.arc(cx,cy,r,Math.min(z,q),Math.max(z,q)+.001);X.stroke();
 F(500,15);X.fillStyle=MUT;X.textAlign='center';X.textBaseline='middle';for(let s=g.a;s<=g.b+1e-6;s+=g.st){const b=ang(s),c=Math.cos(b),n=Math.sin(b);X.strokeStyle=CARD;X.lineWidth=2;X.beginPath();X.moveTo(cx+c*(r-8),cy+n*(r-8));X.lineTo(cx+c*(r+8),cy+n*(r+8));X.stroke();X.fillText(g.lab?g.lab(s):nf(s),cx+c*(r-26),cy+n*(r-26)+1)}
 const c=Math.cos(q),n=Math.sin(q);X.strokeStyle=INK;X.lineWidth=4;X.lineCap='round';X.beginPath();X.moveTo(cx-c*12,cy-n*12);X.lineTo(cx+c*(r+4),cy+n*(r+4));X.stroke();X.fillStyle=INK;X.beginPath();X.arc(cx,cy,7,0,7);X.fill();
 if(g.mul){F(500,15);X.fillStyle=MUT;X.textBaseline='alphabetic';X.fillText(g.mul,cx,cy+66)}
 X.textAlign='right';X.textBaseline='alphabetic';F(700,46);X.fillStyle=INK;X.fillText(nf(v,g.d),x+w-22,y+112);F(500,21);X.fillStyle=MUT;X.fillText(g.u,x+w-22,y+140);
 // last 40 seconds
 const sx=x+258,sw=150,sy=y+162,sh=72;X.strokeStyle=LINE;X.lineWidth=1.5;X.beginPath();X.moveTo(sx,sy+sh);X.lineTo(sx+sw,sy+sh);X.stroke();X.strokeStyle=g.c;X.lineWidth=3;X.lineJoin='round';X.beginPath();let f=0;for(let j=0;j<=100;j++){const t=e-40+j*.4;if(t<0)continue;const yy=sy+sh-sh*cl((at(g.k,t)-g.a)/(g.b-g.a)),xx=sx+sw*j/100;f?X.lineTo(xx,yy):X.moveTo(xx,yy);f=1}X.stroke();F(500,15);X.fillStyle=MUT;X.fillText('son 40 saniye',sx+sw,sy+sh+20);X.textAlign='left'}
const PH=[[-99,'TG200 · 5 dakikalık çalışma','Başlangıç: motor duruyor, yakıt kapalı'],[0,'Çalıştırma öncesi deneme','Yakıt kesme valfleri ve koruma anahtarları sınanıyor'],[6,'Marş','Alternatör, marş motoru olarak mili döndürüyor'],[9.1,'Ateşleme','Yakıt açıldı, karışım tutuşuyor'],[17,'Hızlanma','Türbin mile güç veriyor, marş %55 devirde kesiliyor'],[30.5,'Rölanti','33.000 dev/dak: bu örnek için seçilen değer'],[56,'Çalışma devrine çıkış','42.883 dev/dak: deniz seviyesi, standart gün'],[72,'İlk yük: 50 kW','Kontaktörler kapandı, 400 V doğru akım barası besleniyor'],[92,'Kararlı çalışma: 120 kW','Devir sabit, güç yakıtla ayarlanıyor'],[131,'Yük artışı: 120 → 200 kW','Yük 1 saniyede artıyor'],[136,'Tam güç: 200 kW','En yüksek sürekli elektrik gücü'],[170,'Yük azalışı: 200 → 90 kW','Yakıt kısılıyor, fren direnci fazla gücü alıyor'],[184,'Değişken yük','Manevralarda güç isteği 60 ile 180 kW arasında değişiyor'],[217,'Kararlı çalışma: 140 kW','Devir sabit'],[252,'Yükün kaldırılması','Güç kademesiz olarak sıfıra iniyor'],[264,'Rölantide soğuma','Motor durdurulmadan önce sıcak parçalar yavaşça soğur'],[300.5,'Sayıların kaynağı','Yüklü çalışma: çevrim modeli. Çalıştırma ve rölanti: varsayımlı kestirim']];
const chips=e=>[['Marş',at('st',e)>.05],['Ateşleyiciler',e>=6&&e<16],['Yakıt valfleri',at('fuel',e)>.5],['Ana memeler',S.main[Math.round(cl(e*30,0,9000))]>0],['Tahliye valfi',at('bleed',e)>.05&&e>=0],['Kontaktörler',e>=72&&e<264],['Fren direnci',at('brake',e)>.3]];
function hud(t){const e=t-V0,ec=cl(e,0,300);
 const g=X.createLinearGradient(0,0,0,96);g.addColorStop(0,'rgba(14,20,26,.9)');g.addColorStop(1,'rgba(14,20,26,0)');X.fillStyle=g;X.fillRect(0,0,W,96);
 X.textBaseline='middle';X.textAlign='left';F(700,46);X.fillStyle=INK;const m=Math.floor(ec/60),s=Math.floor(ec%60);X.fillText(`${String(m).padStart(2,'0')}:${String(s).padStart(2,'0')}`,70,46);
 F(600,20);let x=W-70;for(const[n,on]of chips(ec).reverse()){const w=X.measureText(n).width+52;x-=w;X.fillStyle=on?'#eef4f8':'rgba(33,43,52,.9)';rr(x,26,w,40,20);X.fill();X.beginPath();X.arc(x+22,46,7,0,7);X.fillStyle=on?'#12a566':'#55636f';X.fill();X.fillStyle=on?'#10202c':MUT;X.fillText(n,x+37,47);x-=10}
 let i=PH.length-1;while(e<PH[i][0])i--;const o=i?ss(0,.5,e-PH[i][0]):1;X.globalAlpha=o;F(500,23);const w2=X.measureText(PH[i][2]).width;F(700,36);const w=Math.max(w2,X.measureText(PH[i][1]).width)+66;X.fillStyle='rgba(12,18,24,.84)';rr(70,VH-122,w,104,12);X.fill();X.fillStyle='#ff7a4d';X.fillRect(70,VH-106,5,72);X.textBaseline='alphabetic';X.fillStyle=INK;X.fillText(PH[i][1],98,VH-72);F(500,23);X.fillStyle='#d3dde5';X.fillText(PH[i][2],98,VH-38);X.globalAlpha=1;
 F(500,17);const nt=['Benzetim, ölçüm değildir. Deniz seviyesi, 15 °C, yeni motor','Dönüş yavaşlatılmıştır; akış, alev ve ışık gösterim içindir'],nw=Math.max(...nt.map(q=>X.measureText(q).width))+28;X.fillStyle='rgba(12,18,24,.72)';rr(W-70-nw,VH-78,nw,60,10);X.fill();X.textAlign='right';X.textBaseline='alphabetic';X.fillStyle='#c3ced7';X.fillText(nt[0],W-84,VH-53);X.fillText(nt[1],W-84,VH-29);X.textAlign='left';
 X.fillStyle='#141b21';X.fillRect(0,VH,W,H-VH);G.forEach((g,i)=>gauge(g,i,ec));
 // whole run: electrical power against time
 const x0=70,x1=1850,y0=1040,hh=62,px=q=>x0+(x1-x0)*q/300,py=v=>y0-hh*Math.max(0,v)/210;X.textAlign='left';X.textBaseline='alphabetic';F(500,16);X.fillStyle=MUT;X.fillText('Elektrik gücü, 5 dakikanın tümü',x0,966);X.textAlign='right';X.fillText('Kırmızı bölgeler: çevrim modelinin sıcaklık sınırı 1.077 °C, aşırı hız koruması 47.250 dev/dak',x1,966);X.textAlign='left';
 const tr=(a,b)=>{X.beginPath();X.moveTo(px(a),y0);for(let q=a;q<=b;q+=.2)X.lineTo(px(q),py(at('kW',q)));X.lineTo(px(b),y0);X.closePath()};X.fillStyle='#2a3742';tr(0,300);X.fill();if(ec>0){X.fillStyle='#3ecf8e';tr(0,ec);X.fill()}
 X.strokeStyle='#4a5a67';X.lineWidth=1.5;X.beginPath();X.moveTo(x0,y0);X.lineTo(x1,y0);X.stroke();X.fillStyle=MUT;X.textAlign='center';for(let q=0;q<=300;q+=30){X.beginPath();X.moveTo(px(q),y0);X.lineTo(px(q),y0+6);X.stroke();X.fillText(`${Math.floor(q/60)}:${String(q%60).padStart(2,'0')}`,px(q),y0+25)}
 X.fillStyle=INK;X.fillRect(px(ec)-1.5,y0-hh-6,3,hh+6);X.textAlign='left';
 const f=Math.min(ss(0,.7,t),1-ss(END-.9,END-.1,t));if(f<1){X.fillStyle=`rgba(12,16,20,${1-f})`;X.fillRect(0,0,W,H)}}
window.frame=(t,q=.93)=>{const e=cl(t-V0,0,300),k=cam(t),ex=Math.max(0,t-V0-300),n=at('rpm',e)/45000,ph=at('ph',e)+ex*n,fuel=at('fuel',e),Tt=at('T',e),kW=at('kW',e),lit=ss(9.9,10.9,e);
 c3.position.set(...k.p);c3.fov=k.fov;c3.updateProjectionMatrix();const tg=new T.Vector3(...k.a);c3.lookAt(tg);c3.updateMatrixWorld();
 const th=ph*2;for(const h of spin)h.rotation.x=th;for(const h of balls)h.rotation.x=th*.42;
 const dir=c3.position.clone().sub(tg),dist=dir.length();dir.normalize();const near=1-ss(400,1300,dist),ext=850-450*near;
 key.position.copy(tg).addScaledVector(dir,900).add(new T.Vector3(-500,-100,1000));key.target.position.copy(tg);Object.assign(key.shadow.camera,{left:-ext,right:ext,top:ext,bottom:-ext,near:50,far:4000});key.shadow.camera.updateProjectionMatrix();fill.position.copy(tg).add(new T.Vector3(900,-600,-200));fill.target.position.copy(tg);
 head.position.copy(c3.position);head.intensity=30;sc.environmentIntensity=.62;
 const fl=lit*(.6+.4*cl(fuel/100));fire.position.set(545,30,135);fire.intensity=fl*(170+9*Math.sin(t*23)+6*Math.sin(t*37));
 for(const s of flames){const[a,u,r]=s.userData,v=(u+t*.9+r*.1)%1,rad=134+6*Math.sin(t*5+r*20),z=(18+(20+26*cl(fuel/100))*Math.sin(Math.PI*Math.min(1,v*1.1)))*(1+.15*Math.sin(t*17+r*40));s.position.set(508+v*(38+34*cl(fuel/100)),rad*Math.cos(a),rad*Math.sin(a));s.scale.set(z,z,1);s.material.opacity=Math.min(1,fl*1.5)*.62*Math.sin(Math.PI*v);s.visible=fl>.01}
 const g=cl((Tt-380)/450)*lit;for(const[m,w]of gl)m.emissiveIntensity=g*w*.55;
 const o=cl(n*6);cold(ph*330,.9*o);inflow(ph*330,.8*o);hot(ph*400,.9*o,lit*cl((Tt-50)/400));
 const a=cl(Math.abs(kW)/200),dr=Math.sign(kW);for(const s of el){const u=((s.userData+dr*(t*.22))%1+1)%1,z=(8+12*Math.sqrt(a))*Math.min(1,u*8,(1-u)*8);s.visible=a>.002;if(!s.visible)continue;s.position.copy(EP[0].getPointAt(u));s.scale.set(z,z,1);s.material.opacity=.45+.5*a}
 R.render(sc,c3);X.drawImage(R.domElement,0,0);hud(t);return cv.toDataURL('image/jpeg',q)};
(async()=>{await build('/cut.json');for(const w of[500,600,700])await document.fonts.load(w+' 30px Inter').catch(()=>{});window.ready=1})();
