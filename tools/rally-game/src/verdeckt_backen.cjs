// Verdeckung vorab berechnen: SPIEL_BROWSER=<Modul, das das Spiel im Browser öffnet und die Seite übergibt> node verdeckt_backen.cjs strecke von bis  -> vd_<strecke>_<von>.json (Positionen in 12-m-Schritten), danach verdeckt_packen.py
const fs=require('fs');require(process.env.SPIEL_BROWSER)(async p=>{const [id,von,bis]=[process.argv[2],+process.argv[3],+process.argv[4]];
await p.evaluate(async id=>{const G=__game,T=G.THREE;Object.assign(G.OPT,{veh:'car',track:id,gfx:2,wx:'clear',tod:'nacht'});G.stelleGrafik();G.startStage();const tr=G.TK.tr,W=G.WORLD(),R=G.renderer,gl=R.getContext();
const mat=(w,f)=>new T.ShaderMaterial({side:2,colorWrite:false,depthWrite:!f,polygonOffset:!!f,polygonOffsetFactor:-2,polygonOffsetUnits:-4,vertexShader:(w?'attribute vec4 aB;':'')+'void main(){vec4 p=vec4('+(w?`aB.xyz+(position-aB.xyz)*${w.toFixed(2)}`:'position')+',1.0);\n#ifdef USE_INSTANCING\np=instanceMatrix*p;\n#endif\ngl_Position=projectionMatrix*viewMatrix*modelMatrix*p;}',fragmentShader:'void main(){gl_FragColor=vec4(1.0);}'});
const M0=mat(0,0),Z0=mat(0,1),Z2=mat(2.0,1),Z1=mat(1.2,1),A=new T.Scene(),B=new T.Scene();
const cl=(o,m,sc)=>{const n=o.isInstancedMesh?new T.InstancedMesh(o.geometry,m,o.count):new T.Mesh(o.geometry,m);if(o.isInstancedMesh){n.instanceMatrix=o.instanceMatrix;if(!o.boundingSphere)o.computeBoundingSphere();n.boundingSphere=o.boundingSphere}n.matrixAutoUpdate=false;n.matrix.copy(o.matrixWorld);n.matrixWorld.copy(o.matrixWorld);sc.add(n);return n};
G.scene.updateMatrixWorld(true);const Q=[],frei=[];let feld=null;const Zi=[];const haken=(n,z)=>{n.onBeforeRender=()=>{if(z.da){n.q=null;return}n.q=frei.pop()||gl.createQuery();gl.beginQuery(gl.ANY_SAMPLES_PASSED,n.q)};n.onAfterRender=()=>{if(n.q){gl.endQuery(gl.ANY_SAMPLES_PASSED);Q.push([n.q,z]);n.q=null}};z.n.push(n)};
const key=(a,c)=>a+Math.round(c.x)+','+Math.round(c.z);
for(const c of W.chunks){c.base.forEach(m=>cl(m,M0,A));const z={k:key('c',c),c,n:[],r:75};c.base.forEach(m=>haken(cl(m,Z0,B),z));Zi.push(z)}
for(const c of W.laubk){const z={k:key('l',c),c,n:[],r:c.r};haken(cl(c.ims[1],Z1,B),z);haken(cl(c.ims[2],Z2,B),z);(c.kern||[]).forEach(m=>{cl(m,M0,A);haken(cl(m,Z0,B),z)});z.laub=1;Zi.push(z)}
for(const c of W.mch||[]){if(c.weit>1500||c.r>160)continue;const z={k:key('m',c)+','+Math.round(c.r),c,n:[],r:c.r};haken(cl(c.im,Z0,B),z);Zi.push(z)}
let bo=0;for(const o of W.group.children)if(o.isMesh&&!o.isInstancedMesh&&o.geometry.attributes.position.count>5000&&!(W.mch||[]).some(c=>c.im===o)&&!o.material.transparent){cl(o,M0,A);bo++}
const N=512,rt=new T.WebGLRenderTarget(N,N),cam=new T.PerspectiveCamera(92,1,0.3,900);
window.__zi=Zi;window.__info=[Zi.length,new Set(Zi.map(z=>z.k)).size,tr.N,bo].join(' ');
window.__pos=async i=>{const s=Math.min(tr.N-1,i*12);for(const z of Zi)z.da=0;const nxx=Math.cos(tr.H[s]),nzz=Math.sin(tr.H[s]);
for(const [q,h] of [[-2.4,1.2],[2.4,2.6],[0,4.2]]){const x=tr.X[s]+nxx*q,z0=tr.Z[s]+nzz*q,y=tr.Y[s]+h;cam.position.set(x,y,z0);
for(const z of Zi){const d=Math.hypot(z.c.x-x,z.c.z-z0);const vis=d-z.r<720;z.n.forEach((n,j)=>n.visible=vis&&!z.da&&(!z.laub||j>1||(d-z.r<140)===(j===0)))}
R.setRenderTarget(rt);for(let k=0;k<4;k++){cam.rotation.set(0,k*Math.PI/2-tr.H[s],0);cam.updateMatrixWorld();R.autoClear=true;R.render(A,cam);R.autoClear=false;R.render(B,cam);R.autoClear=true}R.setRenderTarget(null);gl.flush();
await new Promise(r=>setTimeout(r,0));for(const [q,z] of Q){let w=0;while(!gl.getQueryParameter(q,gl.QUERY_RESULT_AVAILABLE)&&w++<400)await new Promise(r=>setTimeout(r,2));if(w>=400||gl.getQueryParameter(q,gl.QUERY_RESULT))z.da=1;frei.push(q)}Q.length=0}
const b=[];Zi.forEach((z,j)=>{if(z.da)b[j>>3]=(b[j>>3]||0)|1<<(j&7)});return Array.from({length:Math.ceil(Zi.length/8)},(_,j)=>b[j]||0)}},id);
console.log(id,'Ziele/Schlüssel/N/Boden',await p.evaluate(()=>__info));const tr=await p.evaluate(()=>({n:Math.ceil(__game.TK.tr.N/12)+1,k:__zi.map(z=>z.k)}));
const o=[];const t0=Date.now();for(let i=von;i<Math.min(bis,tr.n);i++)o.push(await p.evaluate(i=>__pos(i),i));
fs.writeFileSync(`vd_${id}_${von}.json`,JSON.stringify({n:tr.n,k:tr.k,von,o}));const bits=o.map(b=>b.reduce((a,x)=>a+(x.toString(2).match(/1/g)||[]).length,0));console.log('Positionen',o.length,'von',tr.n,'ms je Position',((Date.now()-t0)/o.length)|0,'sichtbar im Mittel',(bits.reduce((a,b)=>a+b,0)/bits.length)|0,'von',tr.k.length)},{vp:{width:100,height:100}});
