import * as T from 'three';
import {LineSegments2} from 'three/examples/jsm/lines/LineSegments2.js';
import {LineSegmentsGeometry} from 'three/examples/jsm/lines/LineSegmentsGeometry.js';
import {LineMaterial} from 'three/examples/jsm/lines/LineMaterial.js';
const W=1080,H=1920,DPR=window.devicePixelRatio||1;
export const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),pr=(t,a,b)=>cl((t-a)/(b-a)),lerp=(a,b,x)=>a+(b-a)*x;
export const eo=x=>1-Math.pow(1-x,3),eio=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2,ss=x=>x*x*(3-2*x),back=x=>1+2.5*Math.pow(x-1,3)+1.5*Math.pow(x-1,2);
export const rnd=s=>{const x=Math.sin(s*127.1+311.7)*43758.5453;return x-Math.floor(x)};
const R=new T.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});R.setSize(W,H);R.setPixelRatio(window.devicePixelRatio||1);R.toneMapping=T.ACESFilmicToneMapping;R.toneMappingExposure=1.05;document.getElementById('g').append(R.domElement);
const S=new T.Scene(),C=new T.PerspectiveCamera(30,W/H,.02,60);
// استوديو إضاءة: شرايط نور على خلفية غامقة (عشان الدهب يلمع)
{const e=new T.Scene();e.background=new T.Color(0x0b1410);const bx=(x,y,z,w,h,c,i)=>{const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({color:new T.Color(c).multiplyScalar(i),side:2}));m.position.set(x,y,z);m.lookAt(0,0,0);e.add(m)};
 bx(-5,6,4,5,3,0xfff0d0,9);bx(6,3,4,1.6,7,0xffd9a0,5);bx(-7,0,-1,2,6,0xffc070,2.4);bx(0,8,-3,9,2,0xffffff,4);bx(3,-5,4,8,3,0x7a5222,1.0);bx(0,1,-8,10,3,0x4a7a48,.9);bx(0,1.5,9,3,1.2,0xffe6b8,1.6);
 const p=new T.PMREMGenerator(R);S.environment=p.fromScene(e,.03).texture}
const key=new T.DirectionalLight(0xffe7b8,1.6);key.position.set(-3,5,4);S.add(key);
const bin=async(n,A)=>new A(await(await fetch('d/'+n)).arrayBuffer());
const L0=new T.Vector3(-.45,.75,.55).normalize();
// ---------- خطوط سميكة ----------
export class Lines{constructor(n,w=2.2,order=5){this.n=n;this.p=new Float32Array(n*6);this.c=new Float32Array(n*6);const g=this.g=new LineSegmentsGeometry();g.setPositions(this.p);g.setColors(this.c);
  const mk=(lw,op,ad)=>{const m=new LineMaterial({linewidth:lw,vertexColors:true,transparent:true,opacity:op,blending:ad?T.AdditiveBlending:T.NormalBlending,depthWrite:false,toneMapped:false});m.resolution.set(W*DPR,H*DPR);const l=new LineSegments2(g,m);l.frustumCulled=false;l.renderOrder=order;S.add(l);return l};
  this.a=mk(w*DPR,.95,0);this.b=mk(w*4.2*DPR,.13,1);}
 up(){const g=this.g;g.attributes.instanceStart.data.array.set(this.p);g.attributes.instanceStart.data.needsUpdate=true;g.attributes.instanceColorStart.data.array.set(this.c);g.attributes.instanceColorStart.data.needsUpdate=true}
 set(o,w){this.a.visible=this.b.visible=o>.003;this.a.material.opacity=.95*o;this.b.material.opacity=.13*o;if(w){this.a.material.linewidth=w*DPR;this.b.material.linewidth=w*4.2*DPR}}
 seg(i,a,b,c,k=1){const p=this.p,q=this.c,j=i*6;p[j]=a[0];p[j+1]=a[1];p[j+2]=a[2];p[j+3]=b[0];p[j+4]=b[1];p[j+5]=b[2];q[j]=q[j+3]=c[0]*k;q[j+1]=q[j+4]=c[1]*k;q[j+2]=q[j+5]=c[2]*k}}
const GOLD=[1,.72,.30],WARM=[1,.86,.55];
// ---------- دهب بيظهر ويدوب ----------
export function goldMat(o={}){const m=new T.MeshPhysicalMaterial({color:0xe8b04a,metalness:1,roughness:.33,envMapIntensity:1.25,clearcoat:.35,clearcoatRoughness:.3,side:2,...o});
 m.u={uS:{value:9},uF:{value:0},uG:{value:0},uE:{value:1},uL:{value:0},uZ:{value:9},uN:{value:0},uT:{value:0},uB:{value:-9}};
 m.onBeforeCompile=s=>{Object.assign(s.uniforms,m.u);s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute float aS;attribute float aP;uniform float uL,uN;varying float vS;varying float vP;varying vec3 vO;').replace('#include <begin_vertex>','#include <begin_vertex>\nvS=aS;vP=aP;vO=position;if(aP>.5&&aP<1.5)transformed.y+=uL;if(uN>0.){vec3 c=vec3(1.728,2.045,.058*sign(position.z));vec3 q=position-c;float ca=.788,sa=.616;float a=q.x*ca+q.y*sa,b=-q.x*sa+q.y*ca;float w=exp(-pow(a/.046,2.)-pow(b/.026,2.)-pow(q.z/.055,2.));float nb=b*(1.-.96*min(1.,w*1.25)*uN);transformed.xy+=vec2(-sa,ca)*(nb-b);}');
  s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
uniform float uS,uF,uG,uE,uZ,uT,uB;varying float vS;varying float vP;varying vec3 vO;
float h3(vec3 p){return fract(sin(dot(floor(p),vec3(12.9898,78.233,37.719)))*43758.5453);}
float ns(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}`)
  .replace('#include <clipping_planes_fragment>',`#include <clipping_planes_fragment>
float nz=ns(vO*26.)*.6+ns(vO*70.)*.4;float ed=uS+(nz-.5)*.22-vS;if(ed<0.)discard;if(vO.z>uZ)discard;float fz=ns(vO*230.)*.7+nz*.3;if(uT>0.&&fz<smoothstep(uT-.30,uT-.03,vO.y))discard;if(uB>-5.&&fz<smoothstep(uB+.20,uB+.01,vO.y))discard;
float keep=(uF>.5&&abs(vP-uF)<.5)?1.:1.-uG*1.02;if(nz>keep+.0001&&keep<.999)discard;`)
  .replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
totalEmissiveRadiance+=vec3(1.,.72,.3)*(smoothstep(.09,0.,ed)*2.4*uE+(keep<.999?smoothstep(.10,0.,keep-nz)*1.6:0.)+(uZ<5.?smoothstep(.004,0.,uZ-vO.z)*.45:0.));`)};return m}
export function mesh(v,n,f,s,p,m){const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(v,3));g.setAttribute('normal',new T.BufferAttribute(n,3));g.setIndex(new T.BufferAttribute(f,1));g.setAttribute('aS',new T.BufferAttribute(s||new Float32Array(v.length/3),1));g.setAttribute('aP',new T.BufferAttribute(p||new Float32Array(v.length/3),1));const o=new T.Mesh(g,m);S.add(o);return o}
export const ctx={T,S,C,R,W,H,L0,GOLD,WARM};

export async function model(nm,partf,w=2.1,mat={}){const v=await bin(nm+'v.bin',Float32Array),n=await bin(nm+'n.bin',Float32Array),f=await bin(nm+'f.bin',Uint32Array),s=await bin(nm+'s.bin',Float32Array),r=await bin(nm+'r.bin',Float32Array),J=await(await fetch('d/'+nm+'r.json')).json();
 const P=new Float32Array(s.length);for(let i=0;i<s.length;i++)P[i]=partf(v[i*3],v[i*3+1],v[i*3+2]);
 const gm=goldMat(mat),gold=mesh(v,n,f,s,P,gm);gold.frustumCulled=false;
 const dark=new T.Mesh(gold.geometry,new T.MeshBasicMaterial({color:0x06231a,transparent:true,opacity:0,polygonOffset:true,polygonOffsetFactor:2,polygonOffsetUnits:2,toneMapped:false}));dark.renderOrder=1;S.add(dark);
 let N=0;J.len.forEach(l=>N+=l-1);const ln=new Lines(N,w);const off=[];let q=0;J.len.forEach(l=>{off.push(q);q+=l});const rp=new Float32Array(q);for(let i=0;i<q;i++)rp[i]=partf(r[i*6],r[i*6+1],r[i*6+2]);
 return {gold,gm,dark,ln,max:J.max,show(b){gold.visible=dark.visible=b;ln.a.visible=ln.b.visible=b},
  draw(g,tm,{foc=0,dim=1,hot=1.25,lift=0,zc=9,mv=0}={}){let k=0;const a=[0,0,0],b=[0,0,0];for(let i=0;i<J.len.length;i++){const l=J.len[i],o=off[i],u0=J.lv[i]/J.max;const e=ss(pr(g,u0*.38+rnd(i)*.16,u0*.38+rnd(i)*.16+.46)),sw=Math.sin(e*Math.PI);const h=rnd(i+40),h2=rnd(i+80),h3=rnd(i+9);
    for(let j=0;j<l;j++){const m=(o+j)*6,u=j/(l-1),X=r[m],Y=r[m+1],Z=r[m+2],pt=rp[o+j];let x,y,zz;
     if(e>=1){x=X;y=Y;zz=Z}else{const sx=(u-.5)*(4.6+2*h)+.45,ph=u*(5+4*h2)+tm*(.5+h3*.5)+i;const sy=1.0+(h-.5)*3.7+Math.sin(ph)*(.10+.16*h2),sz=-.9+h2*1.7+Math.cos(ph*.8)*.2;
       x=lerp(sx,X,e)+Math.sin(ph*.7)*.25*sw;y=lerp(sy,Y,e)+Math.cos(i+u*3)*.18*sw;zz=lerp(sz,Z,e)+sw*.5*(h3-.5)}
     if(lift&&pt==1)y+=lift;b[0]=x;b[1]=y;b[2]=zz;
     if(j){const nl=Math.max(0,r[m+3]*L0.x+r[m+4]*L0.y+r[m+5]*L0.z);let c=lerp(.34+.3*h,.16+1.05*nl*nl+.12*h,e);if(foc)c*=pt==foc?hot:dim;else c*=dim;if(pt==foc&&Z>zc)c=0;
       if(mv){const s=Math.abs(((u0-tm*.25)%1+1)%1-.5);c*=1+mv*Math.exp(-s*s*400)*4}
       ln.seg(k++,a,b,h>.82?WARM:GOLD,Math.min(1.25,c))}
     a[0]=b[0];a[1]=b[1];a[2]=b[2]}}ln.up()}}}
// رمل: خطوط + أرضية غامقة تحتها
export class Sand{constructor(x0,x1,z0,z1,nz,nx,w=1.6){Object.assign(this,{x0,x1,z0,z1,nz,nx});this.l=new Lines(nz*nx,w,4);const g=new T.PlaneGeometry(1,1,nx,nz-1);this.g=g;this.m=new T.Mesh(g,new T.MeshBasicMaterial({color:0x07261c,toneMapped:false,side:2}));this.m.frustumCulled=false;S.add(this.m)}
 show(b){this.l.a.visible=this.l.b.visible=this.m.visible=b}
 draw(hf,col,o=1){const {x0,x1,z0,z1,nz,nx}=this,p=this.g.attributes.position.array;let k=0,q=0;const a=[0,0,0],b=[0,0,0];for(let i=0;i<nz;i++){const z=lerp(z0,z1,i/(nz-1));for(let j=0;j<=nx;j++){const x=lerp(x0,x1,j/nx),y=hf(x,z);p[q++]=x;p[q++]=y-.004;p[q++]=z;b[0]=x;b[1]=y;b[2]=z;if(j)this.l.seg(k++,a,b,GOLD,col(x,z,y));a[0]=x;a[1]=y;a[2]=z}}this.g.attributes.position.needsUpdate=true;this.l.up();this.l.set(o);this.m.visible=o>.02}}
export {bin};
