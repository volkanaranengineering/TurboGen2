import * as T from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
const b64=(s,C)=>{const b=atob(s),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return new C(u.buffer)};
const R=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;
R.toneMapping=T.ACESFilmicToneMapping;R.toneMappingExposure=1.02;document.body.appendChild(R.domElement);
const env=new T.PMREMGenerator(R).fromScene(new RoomEnvironment(),.03).texture;
const METAL={'6061-T6':[.75,.42],'Ti-6Al-4V':[.8,.42],'Inconel 718':[.85,.38],'AISI 4340':[.9,.3],'Stainless steel 321':[.9,.3],'Copper':[1,.3],'Bearing steel M50':[1,.15],'NdFeB':[.6,.5],'Electrical steel':[.7,.5]};
const PAINT=/rectifier_box|controller|oil_|cooler|coolant|mount|coupling|box_struts|power_mod|fuel_|vent|fire_bottle|exting|exciter|overspeed|contactor|converter|brake_unit|valve|radiator|fan_|sleeves|lines|leads/;
window.build=async(url)=>{const d=await(await fetch(url)).json();const G={};
 for(const[k,s]of Object.entries(d.shapes)){const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(b64(s.positions,Float32Array),3));g.setAttribute('normal',new T.BufferAttribute(b64(s.normals,Float32Array),3));g.setIndex(new T.BufferAttribute(b64(s.indices,Uint32Array),1));
  g.addGroup;const pl=[],rd=[],idx=g.index.array;for(const f of s.faces){const t=f.color?rd:pl;for(let i=f.first*3;i<(f.first+f.count)*3;i++)t.push(idx[i])}
  g.setIndex(pl.concat(rd));g.addGroup(0,pl.length,0);if(rd.length)g.addGroup(pl.length,rd.length,1);G[k]=g}
 const S=new T.Group();
 for(const b of d.bodies){const nm=b.id.split('#')[1].replace(/\[.*/,'');const[m,r]=METAL[b.material]||[0,.55];const p=PAINT.test(nm);
  const c=new T.Color(b.color);const mt=new T.MeshStandardMaterial({color:c,metalness:p?.15:m*.85,roughness:p?.45:r,side:T.DoubleSide,envMapIntensity:1.15});
  const cut=new T.MeshStandardMaterial({color:'#c4472b',metalness:0,roughness:.6,side:T.DoubleSide});
  const o=new T.Mesh(G[b.shape],[mt,cut]);o.matrixAutoUpdate=false;o.matrix.fromArray(b.matrix);o.castShadow=o.receiveShadow=true;o.name=nm;
  const h=new T.Group();h.name=nm;h.add(o);const e=new T.LineSegments(E(G[b.shape],b.shape),new T.LineBasicMaterial({color:'#1b2024',transparent:true,opacity:.42}));e.matrixAutoUpdate=false;e.matrix.fromArray(b.matrix);h.add(e);S.add(h)}
 window.S=S;return d.bodies.length};
const EC={};const E=(g,k)=>EC[k]||(EC[k]=new T.EdgesGeometry(g,35));
window.shot=(o)=>{const W=o.w||2000,H=o.h||1250;R.setPixelRatio(1);R.setSize(W,H);const sc=new T.Scene();sc.background=new T.Color(o.bg||'#eef1f3');sc.environment=env;sc.environmentIntensity=.75;
 for(const h of S.children){h.visible=!(o.only&&!new RegExp(o.only).test(h.name))&&!(o.hide&&new RegExp(o.hide).test(h.name));const gh=!!o.focus&&!new RegExp(o.focus).test(h.name);for(const c of h.children){for(const m of [].concat(c.material)){const L=c.isLineSegments;if(m.userData.b===undefined)m.userData.b=[m.opacity,m.transparent,m.color.clone(),m.metalness];m.opacity=gh?(L?.10:.10):m.userData.b[0];m.transparent=gh||m.userData.b[1];m.depthWrite=!gh;m.color.copy(m.userData.b[2]);if(gh&&!L)m.color.lerp(new T.Color('#9fb0bd'),.8);if(!L)m.metalness=gh?0:m.userData.b[3];m.needsUpdate=true}if(!c.isLineSegments)c.castShadow=c.receiveShadow=!gh}h.position.set(0,0,0);for(const[re,v]of o.move||[])if(new RegExp('^('+re+')$').test(h.name)){h.position.set(...v);break}}
 sc.add(S);const t=new T.Vector3(...o.at),az=o.az*Math.PI/180,el=o.el*Math.PI/180,dir=new T.Vector3(Math.sin(az)*Math.cos(el),-Math.cos(az)*Math.cos(el),Math.sin(el));
 const L=new T.DirectionalLight('#fff',2.6);const side=new T.Vector3(-dir.y*-1,-dir.x,0);L.position.copy(t).addScaledVector(dir,1100).addScaledVector(new T.Vector3(0,0,1),1000).add(new T.Vector3(-650,0,0));L.target.position.copy(t);L.castShadow=true;L.shadow.mapSize.set(4096,4096);const q=o.sh||900;Object.assign(L.shadow.camera,{left:-q,right:q,top:q,bottom:-q,near:50,far:5000});L.shadow.bias=-.0004;L.shadow.normalBias=.6;L.shadow.radius=4;sc.add(L,L.target);
 const F=new T.DirectionalLight('#cfe0ff',.7);F.position.copy(t).addScaledVector(dir,1000).add(new T.Vector3(900,0,-200));F.target=L.target;sc.add(F);
 let c;if(o.ortho){const h=o.span/2;c=new T.OrthographicCamera(-h,h,h*H/W,-h*H/W,1,9000);c.position.copy(t).addScaledVector(dir,3000)}else{c=new T.PerspectiveCamera(24,W/H,10,12000);c.position.copy(t).addScaledVector(dir,o.span/2/Math.tan(12*Math.PI/180)/(W/H))}
 c.up.set(0,0,1);c.lookAt(t);c.updateMatrixWorld();R.render(sc,c);
 return(o.pts||[]).map(p=>{const v=new T.Vector3(...p).project(c);return[(v.x+1)/2*W,(1-v.y)/2*H]})};
window.ready=1;
