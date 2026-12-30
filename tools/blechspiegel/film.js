{
const $=i=>document.getElementById(i),T=THREE,V=(x,y,z)=>new T.Vector3(x,y,z);
// Schritte: Start (s), Titel, Text
const S=[
[0,'Schale vorbereiten','Gewindebuchsen einschmelzen. Oben kommt die Auflage dran, sie stützt das Blech dort, wo später der Kühlkörper sitzt.'],
[8,'Blech einlegen','0,1 mm Aluminium mit Schutzfolie, 179 × 124 mm. Es liegt zuerst nur unten am Rand und oben an den zwei Ecken auf.'],
[12.5,'Niederhalter aufsetzen','Er biegt das Blech in die Mulde und klemmt den Rand. Acht Schrauben M3 nur leicht anziehen, das Blech muss nachrutschen können.'],
[23,'Pressen','Der Stempel drückt alle Facetten in einem Hub. Der Rand zieht dabei nach innen. Noch ist kein Kleber im Spiel.'],
[32,'Öffnen','Schrauben lösen, Stempel und Niederhalter abheben. Das geformte Blech bleibt in der Schale liegen.'],
[39,'Rand schneiden','Die Schneidschablone hat die Form der Pressung und sitzt von selbst richtig. Das Skalpell läuft an ihrer Wand entlang, die Spitze in einer Rille der Schale. Die Aussparung für den LED-Anschluss ist mit drin.'],
[48,'Kleber auftragen','Blech herausnehmen, Auflage abschrauben und den Kleber dünn auf den Sitz in der Schale streichen.'],
[54,'Einkleben','Blech mit dem Stempel andrücken und aushärten lassen. Danach Stempel ab und Schutzfolie abziehen.'],
[65.5,'Frontrahmen aufsetzen','Die Rundschnur 2,5 mm liegt in der Nut hinten am Rahmen. Er sitzt außen direkt auf der Schale auf, nicht auf dem Blech.'],
[74.5,'Scheibe verschrauben','Dichtschnur, Scheibe, Klemmrahmen. Sechs lange Schrauben gehen durch den Rahmen bis in die Schale, vier kurze oben in den Rahmen.'],
[85,'LED und Kühlkörper','LED mit Wärmeleitpaste unter den Kühlkörper schrauben, Dichtschnur einlegen, Kühlkörper mit vier Schrauben aufsetzen. Vorher einmal ohne LED mit Wasser auf Dichtheit prüfen.'],
[98,'Licht an','Lichtstrahlen und Lichtbild sind mit den echten Facetten gerechnet: Abblendlicht auf eine Wand in 10 m Abstand. Gemessen ist es noch nicht.']];
const ENDE=120;
const gl=x=>x*x*(3-2*x);
// k(t, t0,v0, t1,v1, ...): weiche Übergänge zwischen Stützwerten
const k=(t,...a)=>{if(t<=a[0])return a[1];for(let i=2;i<a.length;i+=2)if(t<a[i])return a[i-1]+(a[i+1]-a[i-1])*gl((t-a[i-2])/(a[i]-a[i-2]));return a[a.length-1]};
const lin=(t,a,b)=>Math.min(1,Math.max(0,(t-a)/(b-a)));

const ren=new T.WebGLRenderer({canvas:$('c'),antialias:true});ren.setPixelRatio(Math.min(devicePixelRatio,2));ren.outputEncoding=T.sRGBEncoding;ren.toneMapping=T.ACESFilmicToneMapping;ren.toneMappingExposure=.95;ren.shadowMap.enabled=true;ren.shadowMap.type=T.PCFSoftShadowMap;
const sc=new T.Scene(),HELL=new T.Color(0xd3d4cf),DUNKEL=new T.Color(0x060708);sc.background=HELL.clone();
const cam=new T.PerspectiveCamera(32,1,8,40000),oc=new T.OrbitControls(cam,$('c'));oc.enableDamping=false;
{const e=document.createElement('canvas');e.width=1024;e.height=512;const g=e.getContext('2d'),b=g.createLinearGradient(0,0,0,512);b.addColorStop(0,'#b9bcbd');b.addColorStop(.5,'#74787a');b.addColorStop(1,'#55585a');g.fillStyle=b;g.fillRect(0,0,1024,512);
 g.fillStyle='#fff';[[80,50,170,100],[330,110,60,170],[520,30,220,80],[800,120,80,160],[640,220,50,120]].forEach(r=>g.fillRect(...r));g.fillStyle='#2a2c2e';[[420,150,60,200],[900,60,40,260],[250,190,40,150]].forEach(r=>g.fillRect(...r));
 const t=new T.CanvasTexture(e);t.mapping=T.EquirectangularReflectionMapping;t.encoding=T.sRGBEncoding;sc.environment=new T.PMREMGenerator(ren).fromEquirectangular(t).texture}
const sonne=new T.DirectionalLight(0xffffff,1.1);sonne.position.set(-170,420,240);sonne.castShadow=true;sonne.shadow.mapSize.set(2048,2048);Object.assign(sonne.shadow.camera,{left:-260,right:260,top:260,bottom:-260,near:50,far:1100});sonne.shadow.bias=-.0006;sonne.shadow.normalBias=.6;sc.add(sonne,sonne.target);

const mats=[],mat=(c,m,r,o={})=>{const q=new T.MeshStandardMaterial({color:c,metalness:m,roughness:r,side:T.DoubleSide,...o});q.userData.e=m?1:.42;q.envMapIntensity=q.userData.e;mats.push(q);return q};
const M={werk:mat(0xf0c400,0,.55),halter:mat(0xf0c400,0,.55),werk2:mat(0xd9a900,0,.6),lampe:mat(0x343a40,0,.55),rahmen:mat(0x4c545c,0,.5),alu:mat(0xc2c6c9,1,.38),kk:mat(0xaeb3b6,1,.42),led:mat(0xf1e7b0,0,.5),stahl:mat(0xb4b8bc,1,.28),messing:mat(0xd8a441,1,.35),schnur:mat(0xd8352a,0,.5),schwarz:mat(0x111111,0,.8),
 glas:mat(0xffffff,0,.04,{transparent:true,opacity:.13,depthWrite:false}),kleber:mat(0xe08a1e,0,.35,{transparent:true,opacity:0,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-300}),chip:new T.MeshStandardMaterial({color:0xf5d63c,roughness:.6,emissive:0xfff3d6,emissiveIntensity:0})};

// Welt: beim Pressen y oben, später dreht sich alles in Einbaulage (z oben, Licht nach hinten weg)
const welt=new T.Group();sc.add(welt);const G=n=>{const g=new T.Group();g.name=n;welt.add(g);return g};
const tisch=new T.Mesh(new T.CircleGeometry(1400,64),new T.ShadowMaterial({opacity:.28}));tisch.rotation.x=-Math.PI/2;tisch.position.y=-41.6;tisch.receiveShadow=true;sc.add(tisch);

const b64=(s,A)=>{const q=atob(s),u=new Uint8Array(q.length);for(let i=0;i<q.length;i++)u[i]=q.charCodeAt(i);return new A(u.buffer)};
const DAT=['schale','auflage','niederhalter','stempel','schneidschablone','f_teil','f_rand2','umform','linien','frontrahmen','scheibe','klemmrahmen','kuehler','led','licht'],D={};
const geo=m=>{const q=b64(m.v,Uint16Array),v=new Float32Array(q.length);for(let i=0;i<q.length;i++)v[i]=q[i]*m.s+m.lo[i%3];const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(v,3));g.setAttribute('normal',new T.BufferAttribute(b64(m.n,m.k===2?Int16Array:Int8Array),3,true));g.setIndex(new T.BufferAttribute(b64(m.f,Uint32Array),1));return g};

// Blech: Schlüsselbilder der gerechneten Umformung, im Shader überblendet; Spiegelbild der LED je Bildpunkt
const uni={lam:{value:1},f:{value:0},led:{value:0},auge:{value:V(0,0,0)},schael:{value:-99}};
const blechMat=(o)=>{const q=mat(0xf4f5f6,1,.07,{polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-400,...o});q.onBeforeCompile=s=>{Object.assign(s.uniforms,uni);
 s.vertexShader='attribute float yA,yB;attribute vec3 nA,nB;attribute vec2 xz0;uniform float lam,f,schael;varying vec3 oP,oN;\n'+s.vertexShader.replace('#include <beginnormal_vertex>','vec3 objectNormal=normalize(mix(nA,nB,f));oN=objectNormal;').replace('#include <begin_vertex>','vec2 h=mix(xz0,position.xz,lam);vec3 transformed=vec3(h.x,mix(yA,yB,f),h.y);\n#ifdef FOLIE\nfloat w=max(0.,schael-(position.x-position.z*.35));transformed.y+=.3+w*w*.02;transformed.x+=w*.9;\n#endif\noP=transformed;');
 s.fragmentShader='uniform float led;uniform vec3 auge;varying vec3 oP,oN;\n'+s.fragmentShader.replace('#include <emissivemap_fragment>','if(led>0.){vec3 r=reflect(normalize(oP-auge),normalize(oN));if(r.z>0.){vec3 q=oP-r*(oP.z/r.z);vec2 e=smoothstep(vec2(4.6,4.6),vec2(3.8,3.8),abs(q.xy-vec2(0.,-4.4)));totalEmissiveRadiance+=vec3(1.,.95,.84)*led*e.x*e.y*40.;}}')};if(o&&o.defines)q.customProgramCacheKey=()=>'folie';return q};
const machBlech=(n)=>{const g=geo(D[n]),u=D.umform.netze[n],p=g.attributes.position.array,ix=g.index.array,N=p.length/3,xz=b64(u.xz,Float32Array),K=u.y.length,ys=[],ns=[];
 for(let q=0;q<K;q++){const r=b64(u.y[q],Uint16Array),y=new Float32Array(N);for(let i=0;i<N;i++)y[i]=r[i]*u.s+u.lo;ys.push(new T.BufferAttribute(y,1));
  if(q===K-1){ns.push(g.attributes.normal);break}
  const l=D.umform.lam[q],a=new Float32Array(N*3),X=i=>xz[2*i]+(p[3*i]-xz[2*i])*l,Z=i=>xz[2*i+1]+(p[3*i+2]-xz[2*i+1])*l;
  for(let t=0;t<ix.length;t+=3){const A=ix[t],B=ix[t+1],C=ix[t+2],ax=X(A),az=Z(A),ay=y[A],bx=X(B)-ax,by=y[B]-ay,bz=Z(B)-az,cx=X(C)-ax,cy=y[C]-ay,cz=Z(C)-az;let nx=by*cz-bz*cy,ny=bz*cx-bx*cz,nz=bx*cy-by*cx;if(ny<0){nx=-nx;ny=-ny;nz=-nz}for(const i of[A,B,C]){a[3*i]+=nx;a[3*i+1]+=ny;a[3*i+2]+=nz}}
  const s=new Int16Array(N*3);for(let i=0;i<N;i++){const e=32767/Math.hypot(a[3*i],a[3*i+1],a[3*i+2]);for(let j=0;j<3;j++)s[3*i+j]=a[3*i+j]*e}ns.push(new T.BufferAttribute(s,3,true))}
 g.setAttribute('xz0',new T.BufferAttribute(xz,2));g.userData={ys,ns};return g};
const stelle=(g,q)=>{const u=g.userData;if(u.q===q)return;u.q=q;const b=Math.min(q+1,u.ys.length-1);g.setAttribute('yA',u.ys[q]);g.setAttribute('yB',u.ys[b]);g.setAttribute('nA',u.ns[q]);g.setAttribute('nB',u.ns[b])};

const mesh=(g,m,o,s=true)=>{const q=new T.Mesh(g,m);q.castShadow=s;q.receiveShadow=s;o.add(q);return q};
const kopf=new T.CylinderGeometry(2.0,2.85,1.65,28),sechs=new T.CylinderGeometry(1.15,1.15,.1,6);
// Schraube: Ursprung = Kopfauflage, Schaft nach -y
const schraube=(L,o)=>{const g=new T.Group();mesh(kopf,M.stahl,g).position.y=.83;mesh(sechs,M.schwarz,g,false).position.y=1.65;mesh(new T.CylinderGeometry(1.47,1.47,L,20),M.stahl,g).position.y=-L/2;o.add(g);return g};
const buchse=o=>{const g=new T.Group();mesh(new T.CylinderGeometry(2.25,2.25,5.7,24,1,true),M.messing,g).position.y=-2.85;const r=mesh(new T.RingGeometry(1.5,2.25,24),M.messing,g);r.rotation.x=-Math.PI/2;const l=mesh(new T.CircleGeometry(1.5,20),M.schwarz,g,false);l.rotation.x=-Math.PI/2;l.position.y=-.4;o.add(g);return g};
const achse=(o,x,y,z)=>{const a=new T.Group();a.position.set(x,y,z);o.add(a);return a};            // Achse längs y
const achseZ=(o,x,y,z)=>{const a=achse(o,x,y,z);a.rotation.x=Math.PI/2;return a};                 // lokales +y zeigt nach +z
const rohr=(P,r,zu,m,o)=>{const c=new T.CatmullRomCurve3(P.map(p=>V(...p)),zu);return mesh(new T.TubeGeometry(c,Math.min(700,P.length*2),r,10,zu),m,o)};

let O={},akt=[];
const bau=()=>{const L=D.linien,yF=L.yF;
 const schale=O.schale=G('schale');mesh(geo(D.schale),M.lampe,schale);
 O.buchsen=L.schrauben.map(([x,z,y])=>buchse(achse(schale,x,y,z)));for(const i of[0,2])O.buchsen.push(buchse(achseZ(schale,L.tpos[i][0],L.tpos[i][1],2.6)));
 O.auflage=G('auflage');mesh(geo(D.auflage),M.werk2,O.auflage);O.aS=[-1,1].map(s=>schraube(13,achseZ(welt,s*62.315,-10.219,10)));
 for(const s of[-1,1])buchse(achse(O.auflage,s*75,15.7,8.5));
 O.nieder=G('niederhalter');mesh(geo(D.niederhalter),M.halter,O.nieder);O.nS=[...L.schrauben.map(([x,z,y])=>schraube(52-y+5.5,achse(welt,x,52,z))),...[-1,1].map(s=>schraube(41,achse(welt,s*75,52,8.5)))];
 O.stempel=G('stempel');mesh(geo(D.stempel),M.werk,O.stempel);
 O.schab=G('schablone');mesh(geo(D.schneidschablone),M.werk2,O.schab);const gT=machBlech('f_teil'),gR=machBlech('f_rand2');O.gT=gT;O.gR=gR;const bm=blechMat();O.blechMat=bm;
 O.teil=G('blech');O.rand=G('rand');O.mT=mesh(gT,bm,O.teil,false);O.mR=mesh(gR,bm,O.rand,false);O.mT.frustumCulled=O.mR.frustumCulled=false;
 O.folieM=blechMat({color:0x3f9be0,metalness:0,roughness:.25,transparent:true,opacity:.45,defines:{STANDARD:'',FOLIE:''}});O.folie=mesh(gT,O.folieM,O.teil,false);O.folie.frustumCulled=false;
 const kg=geo(D.f_teil);O.kleber=mesh(kg,M.kleber,G('kleber'),false);
 O.schnitt=rohr(L.schnitt,.8,true,new T.MeshBasicMaterial({color:0xff2a12,toneMapped:false}),welt);O.schnittN=O.schnitt.geometry.index.count;O.schnitt.receiveShadow=O.schnitt.castShadow=false;
 O.messer=new T.Group();welt.add(O.messer);{const kl=new T.Shape();kl.moveTo(0,0);kl.lineTo(3.2,9);kl.lineTo(3.2,22);kl.lineTo(-3.2,22);kl.lineTo(-3.2,14);mesh(new T.ExtrudeGeometry(kl,{depth:.5,bevelEnabled:false}),M.stahl,O.messer);const h=mesh(new T.CylinderGeometry(4.2,4.2,80,24),M.schwarz,O.messer);h.position.y=60}
 O.rahmen=G('rahmen');O.rahmen.position.set(0,30,-40);const ri=new T.Group();ri.position.set(0,-30,40);O.rahmen.add(ri);O.ri=ri;mesh(geo(D.frontrahmen),M.rahmen,ri);
 for(const q of L.tpos.filter(p=>p[1]>0))buchse(achseZ(ri,q[0],q[1],2.6));const oben=[[64.824,11.75],[21.608,11.75],[-21.608,11.75],[-64.824,11.75]];oben.forEach(([x,z])=>buchse(achse(ri,x,yF,z)));
 O.nut=new T.Group();ri.add(O.nut);rohr(L.nut,1.2,false,M.schnur,O.nut);
 O.glasS=G('glasschnur');rohr(L.glas.slice(0,-1),1.2,true,M.schnur,O.glasS);O.glas=G('scheibe');mesh(geo(D.scheibe),M.glas,O.glas,false);O.klemm=G('klemmrahmen');mesh(geo(D.klemmrahmen),M.alu,O.klemm);
 const len={21:16,56:25,74:35};O.fS=[...L.schrauben.map(([x,z])=>schraube(len[Math.round(Math.abs(x))],achse(welt,x,yF+2,z))),...oben.map(([x,z])=>schraube(7.5,achse(welt,x,yF+2,z)))];
 O.kkS=G('kkschnur');rohr(L.kk.slice(0,-1),1.2,true,M.schnur,O.kkS);
 O.kk=G('kuehler');mesh(geo(D.kuehler),M.kk,O.kk);O.led=new T.Group();O.kk.add(O.led);mesh(geo(D.led),M.led,O.led);O.chip=mesh(new T.PlaneGeometry(8.4,8.4),M.chip,O.led,false);O.chip.position.set(0,-4.4,-.06);O.chip.rotation.x=Math.PI;
 O.lS=[-1,1].map(s=>{const a=achse(O.kk,s*9,-4.4,.6);a.rotation.x=-Math.PI/2;return schraube(6,a)});
 O.kS=L.tpos.map(([x,y])=>schraube(20,achseZ(welt,x,y,17.6)));
 // gerechnete Strahlen
 const P=[],C=[],w=[1,.93,.8],s=(p,h)=>{P.push(...p);C.push(...w.map(q=>q*h))};L.strahl.forEach(r=>{const o=r.slice(0,3),p=r.slice(3,6),d=r.slice(6);s(o,.5);s(p,.5);let a=p;[60,130,240,420,700].forEach((l,i)=>{const e=p.map((q,j)=>q+d[j]*l),h=[.5,.42,.3,.16,.06,0];s(a,h[i]);s(e,h[i+1]);a=e})});
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setAttribute('color',new T.Float32BufferAttribute(C,3));O.strahl=new T.LineSegments(g,new T.LineBasicMaterial({vertexColors:true,transparent:true,opacity:0,blending:T.AdditiveBlending,depthWrite:false,toneMapped:false}));O.strahl.frustumCulled=false;welt.add(O.strahl);
 {const e=document.createElement('canvas');e.width=e.height=256;const c=e.getContext('2d'),v=c.createRadialGradient(128,128,0,128,128,128);v.addColorStop(0,'rgba(255,246,226,1)');v.addColorStop(.12,'rgba(255,240,212,.5)');v.addColorStop(.4,'rgba(255,232,200,.13)');v.addColorStop(1,'rgba(255,232,200,0)');c.fillStyle=v;c.fillRect(0,0,256,256);O.schein=new T.Sprite(new T.SpriteMaterial({map:new T.CanvasTexture(e),blending:T.AdditiveBlending,depthTest:false,depthWrite:false,transparent:true,toneMapped:false}));O.schein.scale.setScalar(520);O.schein.position.set(0,30,-32);O.schein.renderOrder=9;welt.add(O.schein)}
 // Lichtbild: Beleuchtungsstärke = Lichtstärke(Richtung) · cos / Abstand²
 const li=D.licht,q=b64(li.i,Uint16Array),hf=new Uint16Array(q.length);for(let i=0;i<q.length;i++)hf[i]=T.DataUtils.toHalfFloat(q[i]/65535);const tx=new T.DataTexture(hf,li.nh,li.nv,T.RedFormat,T.HalfFloatType);tx.minFilter=tx.magFilter=T.LinearFilter;tx.needsUpdate=true;
 O.bild=new T.ShaderMaterial({uniforms:{I:{value:tx},an:{value:0},g:{value:new T.Vector4(li.h0,li.v0,li.dh*li.nh,li.dv*li.nv)}},vertexShader:'varying vec3 p,n;void main(){vec4 w=modelMatrix*vec4(position,1.);p=w.xyz;n=normalize(mat3(modelMatrix)*normal);gl_Position=projectionMatrix*viewMatrix*w;}',
  fragmentShader:'uniform sampler2D I;uniform float an;uniform vec4 g;varying vec3 p,n;float r(vec2 q){return fract(sin(dot(floor(q),vec2(12.99,78.23)))*43758.5);}void main(){vec3 d=vec3(p.x,p.y-56.,p.z);float R=length(d);d/=R;float h=degrees(atan(d.x,-d.z)),v=degrees(asin(d.y));vec2 t=vec2(h-g.x+.25,v-g.y+.125)/g.zw;float i=0.;if(t.x>0.&&t.x<1.&&t.y>0.&&t.y<1.)i=texture2D(I,t).r;i*=i*smoothstep(-29.,-20.,v);float a;if(n.y>.5){a=.32+.1*r(p.xz/14.)+.06*r(p.xz/45.);float l=abs(abs(p.x)-1500.);if(l<60.)a=1.1;}else{a=.95;vec2 m=abs(fract(p.xy/vec2(1000.,1000.)+vec2(.5,.344))-.5);if(min(m.x,m.y)<.006)a=.6;}float E=i*abs(dot(d,n))*1e8/(R*R)*a*an;vec3 c=vec3(1.,.95,.86)*(1.-exp(-E*3.4));gl_FragColor=vec4(pow(c,vec3(1./1.7))+vec3(.0235,.0275,.0314),1.);}'});
 O.boden=new T.Mesh(new T.PlaneGeometry(80000,11000),O.bild);O.boden.rotation.x=-Math.PI/2;O.boden.position.set(0,-600,-4500);O.wand=new T.Mesh(new T.PlaneGeometry(80000,20000),O.bild);O.wand.position.set(0,9400,-10000);O.boden.frustumCulled=O.wand.frustumCulled=false;sc.add(O.boden,O.wand);
};

// Schraube i von n im Zeitfenster a..b eindrehen (weg = Anfahrhöhe), ab c..d wieder heraus
const dreh=(s,t,i,n,a,b,weg,c,d)=>{const w=(b-a)/(n+2),t0=a+i*w,x=gl(lin(t,t0,t0+w*3));let y=(1-x)*weg;if(c!==undefined&&t>c){const w2=(d-c)/(n+2),z=gl(lin(t,c+i*w2,c+i*w2+w2*3));y=z*weg;s.visible=z<1}else s.visible=t>t0;s.position.y=y;s.rotation.y=-y*2.2};
const setz=t=>{
 const L=O,zeig=(o,a,b=999)=>o.visible=t>=a&&t<b;
 // 1 Schale, Buchsen, Auflage
 L.buchsen.forEach((s,i)=>{const x=k(t,.8+i*.28,1,1.7+i*.28,0);s.position.y=x*70;s.visible=t>.8+i*.28});
 zeig(L.auflage,3.6,51.5);L.auflage.position.set(0,k(t,3.6,60,5.2,0),k(t,3.6,170,5.2,0,49.6,0,51.4,240));
 L.aS.forEach((s,i)=>dreh(s,t,i,2,5,6.8,70,48.2,49.6));
 // 2-4 Blech, Niederhalter, Stempel
 const K=D.umform.keys;let sh=k(t,12.6,190,15,47.5,19.2,0),st=k(t,23,210,25.3,20,26,15);if(t>26)st=15*(1-gl(lin(t,26,30.6)));
 let q=0,f=0;if(t>=15){q=K.length-2;for(let i=0;i<K.length-1;i++){const s=i<8?0:1,a=i===0?47.5:i===8?15:K[i][s],b=K[i+1][s],w=s?(t>23?st:99):sh;if(w>b||(s&&t<=25)){q=i;f=lin(-w,-a,-b);break}if(i===K.length-2)f=1}}
 stelle(L.gT,q);stelle(L.gR,q);uni.f.value=f;const la=D.umform.lam;uni.lam.value=la[q]+(la[Math.min(q+1,la.length-1)]-la[q])*f;
 zeig(L.nieder,12.6,37.4);L.nieder.position.y=t<32?sh:k(t,35.2,0,37.3,260);
 L.nS.forEach((s,i)=>dreh(s,t,i,8,19.3,22.6,90,32,33.7));
 const hub=k(t,33.7,0,36,240,54.8,240,57,0,59.4,0,61.4,240);L.stempel.visible=(t>=23&&t<36)||(t>=54.6&&t<61.4);L.stempel.position.set(0,t<32?st:hub,0);
 const bl=t<12?k(t,8.2,150,11,0):k(t,48.3,0,49.5,130,54,130,55.6,0);zeig(L.teil,8.2);const luft=t>24&&t<31?-.7*Math.min(1,st/2.5):0;L.teil.position.y=bl+luft;      // nur fürs Bild: sonst sticht das grob gerechnete Blech durch den durchsichtigen Stempel
 zeig(L.rand,8.2,48);L.rand.position.set(k(t,46.5,0,47.8,-420),(t<12?bl:0)+luft+k(t,45.6,0,46.8,75),0);
 zeig(L.schab,39,48.5);L.schab.position.set(k(t,47.3,0,48.5,120),k(t,39,190,40.6,0,47.1,0,48.5,230),0);
 // Durchsichtiges Werkzeug, damit man das Blech beim Formen sieht
 const durch=(m,o)=>{const d=o<.995;if(m.transparent!==d){m.transparent=d;m.side=d?T.FrontSide:T.DoubleSide;m.polygonOffset=d;m.polygonOffsetFactor=-4;m.polygonOffsetUnits=-1200;m.needsUpdate=true}m.opacity=o};
 durch(M.halter,k(t,14.6,1,15.4,.3,31.6,.3,33,1));durch(M.werk,k(t,23.8,1,24.8,.2,31.6,.2,33,1));
 // 5 Schnitt
 const c=lin(t,41.2,45.2);L.schnitt.visible=t>41.2&&t<46.6;L.schnitt.geometry.setDrawRange(0,Math.floor(L.schnittN/6*c)*6);L.messer.visible=t>40.4&&t<46;{const P=D.linien.schnitt,i=Math.min(P.length-1,c*(P.length-1)),a=P[Math.floor(i)],b=P[Math.ceil(i)],e=i%1,p=a.map((v,j)=>v+(b[j]-v)*e),r=Math.hypot(p[0],p[2]+30)||1,aus=k(t,40.4,90,41.2,0,45.2,0,46,90);L.messer.position.set(p[0]+aus*.6*p[0]/r,p[1]+aus,p[2]+aus*.6*(p[2]+30)/r);L.messer.rotation.set(.45*(p[2]+30)/r,0,-.45*p[0]/r)}
 // 6-7 Kleber, Folie
 M.kleber.opacity=k(t,51.6,0,53.4,.85);L.kleber.visible=t>51.6&&t<58;L.kleber.position.y=-.1;L.kleber.geometry.setDrawRange(0,Infinity);
 const roh=t<61.6;L.blechMat.color.set(roh?0xb9dcf5:0xf4f5f6);L.blechMat.roughness=roh?.2:.07;L.folie.visible=t>=61.6&&t<65.2;uni.schael.value=k(t,61.6,-95,64.6,150);L.folieM.opacity=.45*(1-lin(t,64.2,65.2));
 // 8 Rahmen: Nut zeigt erst nach oben, Schnur hinein, wenden, aufsetzen
 zeig(L.rahmen,65.5);L.rahmen.position.set(k(t,65.5,260,67,0),30+k(t,65.5,150,70.5,150,73.6,0),-40);L.rahmen.rotation.x=k(t,68.9,Math.PI,70.6,0);L.nut.visible=t>67;L.nut.position.y=-k(t,67,70,68.7,0);
 // 9 Scheibe
 zeig(L.glasS,74.6);L.glasS.position.y=k(t,74.6,90,76.1,0);zeig(L.glas,75.9);L.glas.position.y=k(t,75.9,110,77.6,0);zeig(L.klemm,77.4);L.klemm.position.y=k(t,77.4,120,79,0);
 L.fS.forEach((s,i)=>dreh(s,t,i,10,79,84.2,75));
 // 10 Aufrichten, LED, Kühlkörper
 const auf=k(t,85,0,87.2,1);welt.rotation.x=-Math.PI/2*auf;welt.position.set(0,56*auf+30*Math.sin(Math.PI*auf),0);
 zeig(L.kk,86.6);L.kk.position.set(k(t,86.6,-260,88.2,0),0,k(t,86.6,115,92.6,115,94.6,0));L.led.position.z=-k(t,88,60,89.3,0);L.led.visible=t>88;L.lS.forEach((s,i)=>dreh(s,t,i,2,89.2,90.8,40));
 zeig(L.kkS,90.8);L.kkS.position.z=k(t,90.8,70,92.2,0);L.kS.forEach((s,i)=>dreh(s,t,i,4,94.5,97.4,80));
 // 11 Licht
 const nacht=k(t,98.2,0,100,1),an=k(t,100,0,100.7,1);sc.background.copy(HELL).lerp(DUNKEL,nacht);sonne.intensity=1.1*(1-nacht);mats.forEach(m=>m.envMapIntensity=m.userData.e*(1-.8*nacht));L.blechMat.envMapIntensity=1-.96*nacht;L.schein.material.opacity=k(t,100,0,100.7,.55,104.4,.55,106.5,.18,110,.18,112,0);L.schein.visible=t>100&&t<112;tisch.visible=nacht<1;tisch.material.opacity=.28*(1-nacht);
 M.chip.emissiveIntensity=an*6;uni.led.value=an;const st2=k(t,104.4,0,106,.16,110,.16,112.5,.04);L.strahl.visible=st2>0;L.strahl.material.opacity=st2;L.boden.visible=L.wand.visible=t>108.6;L.bild.uniforms.an.value=k(t,108.6,0,111.5,1);
 $('farben').style.opacity=nacht>.2?0:1;
};
// Kamera: Zeit, Ziel xyz, Abstand, Drehung (0 = von vorn auf die Oberkante), Höhe in Grad
const CAM=[[0,0,-10,-40,430,-28,42],[3.4,0,-10,-40,430,-28,42],[5,0,0,-20,460,20,34],[7.6,0,0,-20,460,20,34],[9.5,0,25,-35,520,24,30],[12.5,0,15,-35,470,24,28],[15,0,30,-35,540,24,24],[19,0,15,-35,470,28,36],[22.5,0,20,-35,470,30,38],[25,0,22,-35,500,24,44],[30.5,0,5,-35,430,-10,48],[32,0,25,-35,520,10,34],[36,0,50,-35,640,40,28],[39,0,40,-35,540,40,34],[41,0,5,-35,430,40,42],[43.2,0,5,-35,430,180,46],[45.4,0,5,-35,430,320,42],[47.8,0,40,-35,580,335,30],[49.5,0,20,-20,560,350,34],[53.5,0,-10,-35,430,346,48],[57,0,35,-35,600,340,28],[59.5,0,40,-35,600,340,28],[61.8,0,-5,-35,430,346,50],[65,0,-5,-35,410,374,52],[67,0,110,-40,620,380,32],[69,0,120,-40,540,380,32],[74,0,20,-40,520,390,38],[79,0,40,-40,540,380,42],[84.6,0,20,-40,470,344,46],[87.2,0,85,-10,720,510,12],[89.5,0,125,0,600,500,-10],[91.4,0,95,0,720,506,26],[94.5,0,70,0,640,510,20],[98,0,50,0,520,518,14],[100,0,40,0,480,536,1],[103,0,40,0,480,548,-5],[104.4,0,40,0,480,548,-5],[107.5,0,20,-90,800,470,9],[109.5,0,20,-90,800,460,9],[113,0,150,-300,1500,366,6],[ENDE,0,150,-300,1400,356,6]];
const cz=V(0,0,0),kamera=t=>{const w=j=>k(t,...CAM.flatMap(c=>[c[0],c[j]])),a=w(5)*Math.PI/180,e=w(6)*Math.PI/180,r=w(4)*.9*Math.max(1,1.2/cam.aspect);cz.set(w(1),w(2),w(3));cam.position.set(cz.x+r*Math.sin(a)*Math.cos(e),cz.y+r*Math.sin(e),cz.z+r*Math.cos(a)*Math.cos(e));cam.lookAt(cz);oc.target.copy(cz)};

let t=0,laeuft=false,frei=false,tempo=1,alt=0,dirty=true,fertig=false,schritt=-1;const inv=new T.Matrix4();
const ende=i=>S[i+1]?S[i+1][0]:ENDE,bal=[];S.forEach((s,i)=>{const b=document.createElement('b'),f=document.createElement('i');b.style.flex=(ende(i)-s[0])+' 1 0';b.append(f);$('zeit').append(b);bal.push(f)});$('zeit').setAttribute('aria-valuemax',ENDE);
const zeichne=()=>{setz(t);if(!frei)kamera(t);welt.updateMatrixWorld(true);cam.updateMatrixWorld();uni.auge.value.copy(cam.position).applyMatrix4(inv.copy(O.teil.matrixWorld).invert());ren.render(sc,cam);
 let i=S.length-1;while(i&&t<S[i][0]-1e-6)i--;if(i!==schritt){schritt=i;$('titel').textContent=S[i][1];$('txt').textContent=S[i][2];$('nr').textContent=`Schritt ${i+1} von ${S.length}`}
 bal.forEach((b,j)=>b.style.width=100*lin(t,S[j][0],ende(j))+'%');$('zeit').setAttribute('aria-valuenow',t.toFixed(1));$('zeit').setAttribute('aria-valuetext',S[i][1])};
const spiel=a=>{if(a&&t>=ENDE)t=0;laeuft=a;$('an').textContent=a?'Anhalten':t>=ENDE?'Nochmal':'Abspielen';dirty=true},geh=x=>{t=Math.min(ENDE,Math.max(0,x));frei=false;$('folgen').hidden=true;if(!laeuft)$('an').textContent=t>=ENDE?'Nochmal':'Abspielen';dirty=true};
const bild=n=>{requestAnimationFrame(bild);const dt=Math.min(.1,(n-alt)/1000);alt=n;if(!fertig)return;if(laeuft){t+=dt*tempo;if(t>=ENDE){t=ENDE;spiel(false)}dirty=true}if(dirty){dirty=false;zeichne()}};
$('an').onclick=()=>spiel(!laeuft);$('nach').onclick=()=>geh(schritt<S.length-1?S[schritt+1][0]:ENDE);$('vor').onclick=()=>geh(t-S[schritt][0]>1.2||!schritt?S[schritt][0]:S[schritt-1][0]);
$('tempo').onclick=()=>{tempo=tempo===1?2:tempo===2?.5:1;$('tempo').textContent=String(tempo).replace('.',',')+'×'};
$('folgen').onclick=()=>{frei=false;$('folgen').hidden=true;dirty=true};oc.addEventListener('start',()=>{if(!fertig)return;frei=true;$('folgen').hidden=false});oc.addEventListener('change',()=>{if(frei)dirty=true});
{let zieh=false;const z=$('zeit'),p=e=>{const x=e.clientX;let i=[...z.children].findIndex(b=>x<=b.getBoundingClientRect().right+1.5);if(i<0)i=S.length-1;const r=z.children[i].getBoundingClientRect();geh(S[i][0]+(ende(i)-S[i][0])*Math.min(.999,Math.max(0,(x-r.left)/r.width)))};z.onpointerdown=e=>{zieh=true;z.setPointerCapture(e.pointerId);p(e)};z.onpointermove=e=>zieh&&p(e);z.onpointerup=z.onpointercancel=()=>zieh=false}
addEventListener('keydown',e=>{if(e.key===' '&&e.target.tagName!=='BUTTON'){e.preventDefault();spiel(!laeuft)}else if(e.key==='ArrowRight')geh(t+1);else if(e.key==='ArrowLeft')geh(t-1)});
const mass=()=>{const w=$('v').clientWidth,h=$('v').clientHeight;if(!w||!h)return;ren.setSize(w,h,false);cam.aspect=w/h;cam.updateProjectionMatrix();dirty=true};const ro=new ResizeObserver(mass);ro.observe($('v'));mass();
(async()=>{let n=0;try{await Promise.all(DAT.map(async f=>{const r=await fetch(f+'.json');if(!r.ok)throw Error(f);D[f]=await r.json();$('lade').textContent=`${++n} von ${DAT.length} Dateien geladen`}))}catch(e){$('lade').textContent='Ein Teil ließ sich nicht laden. Bitte neu laden.';return}
 $('lade').textContent='Bereite Umformung vor …';await new Promise(r=>setTimeout(r,30));bau();$('lade').hidden=true;fertig=true;window.film={geh,spiel,zeichne};spiel(!matchMedia('(prefers-reduced-motion:reduce)').matches&&!location.hash.startsWith('#halt'))})();
requestAnimationFrame(bild);
}
