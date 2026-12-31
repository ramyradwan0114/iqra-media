import {ctx,model,Lines,pr,eo,eio,ss,lerp,cl,rnd,back} from './lib/main.js';
const {T,S,C,R,GOLD}=ctx;
const A0=.6,SEG=window.SEG,AYAH=window.AYAH,REF=window.REF,FR=window.FR,FREF=window.FREF;
const D=window.DUR,B=window.BASE||D;const ST=D.reduce((a,d)=>(a.push(a[a.length-1]+d),a),[0]);window.ST=ST;
const ar=n=>String(n).replace(/\d/g,d=>'٠١٢٣٤٥٦٧٨٩'[d]);
const TT=[null,'دعوةٌ طويلة','صُنِعت بوحيٍ من الله','من كلٍّ زوجين','الطوفان','موجٌ كالجبال','على الجوديّ'];
const BLUE=[.45,.80,1],PALE=[.75,.92,1];
{const s=document.createElement('style');s.textContent=`body.sea{background:radial-gradient(900px 860px at 50% 54%,#0f3b55,#0a2638 48%,#04121c 82%,#020a10)}body.sea #sh{background:linear-gradient(#020a10ee 10%,#020a1000 32%,#020a1000 62%,#020a10ee 82%,#020a10)}
.hd .fr{font:64px/1.75 AQ;color:#fff8e4;padding:0 90px;text-wrap:balance;margin-top:6px;text-shadow:0 0 16px #031610,0 3px 12px #031610}.hd .tt{font:700 80px/1.3 C}.ayah{font-size:76px!important;line-height:1.8!important;padding:0 110px!important}.ref{top:650px!important}`;document.head.append(s)}
// شبكة خطوط (أرض/ميّه/جبل) بلون محدد وأرضية غامقة تحتها
class Grid{constructor(x0,x1,z0,z1,nz,nx,w,col,floor){Object.assign(this,{x0,x1,z0,z1,nz,nx,col});this.l=new Lines(nz*nx,w,4);const g=this.g=new T.PlaneGeometry(1,1,nx,nz-1);this.m=new T.Mesh(g,new T.MeshBasicMaterial({color:floor,toneMapped:false,side:2,transparent:true}));this.m.frustumCulled=false;S.add(this.m)}
 show(b){this.l.a.visible=this.l.b.visible=this.m.visible=b}
 draw(hf,br,o=1,fo=1){const {x0,x1,z0,z1,nz,nx}=this,p=this.g.attributes.position.array;let k=0,q=0;const a=[0,0,0],b=[0,0,0];for(let i=0;i<nz;i++){const z=lerp(z0,z1,i/(nz-1));for(let j=0;j<=nx;j++){const x=lerp(x0,x1,j/nx),y=hf(x,z);p[q++]=x;p[q++]=y-.006;p[q++]=z;b[0]=x;b[1]=y;b[2]=z;if(j)this.l.seg(k++,a,b,this.col,br(x,z,y));a[0]=x;a[1]=y;a[2]=z}}this.g.attributes.position.needsUpdate=true;this.l.up();this.l.set(o);this.m.visible=o>.02;this.m.material.opacity=fo}}
let cm,rp,land,sea,mtn,rain,jet,pairs;
const inst=(g,m,n)=>{const o=new T.InstancedMesh(g,m,n);o.frustumCulled=false;S.add(o);return o};const M4=new T.Matrix4(),Q=new T.Quaternion(),V=new T.Vector3(),SC=new T.Vector3();
const put=(o,i,x,y,z,s)=>{M4.compose(V.set(x,y,z),Q.identity(),SC.set(s,s,s));o.setMatrixAt(i,M4)};
const NP=16;
window.boot=async()=>{
 cm=await model('c',(x,y,z)=>y>.84?2:1,2.0);rp=await model('r',()=>1,1.6);
 land=new Grid(-4.2,4.2,-3.2,2.6,44,110,1.5,GOLD,0x07261c);
 sea=new Grid(-4.6,4.6,-3.4,2.8,46,120,1.6,BLUE,0x05202e);
 mtn=new Grid(-4.4,4.4,-3.4,2.8,52,120,1.6,GOLD,0x07261c);
 rain=new Lines(560,1.6,6);jet=new Lines(420,2.0,6);
 pairs=inst(new T.SphereGeometry(1,20,14),new T.MeshPhysicalMaterial({color:0xffe08a,roughness:.25,metalness:.2,clearcoat:1,emissive:0xd8a030,emissiveIntensity:.9}),NP*2);
 return 1};
const xf=(m,x,y,z,rz=0,rx=0)=>{for(const o of[m.gold,m.dark,m.ln.a,m.ln.b]){o.position.set(x,y,z);o.rotation.set(rx,0,rz)}};
const cam=(tx,ty,tz,d,yaw,el=0)=>({t:[tx,ty,tz],d,yaw,el});
const POSE=[
 u=>cam(0,1.15,0,lerp(12.2,11.4,pr(u,0,14)),lerp(.75,.42,ss(pr(u,0,14))),.10),
 u=>cam(0,1.05,0,lerp(13.4,12.6,pr(u,0,7)),lerp(.35,-.25,ss(pr(u,0,7))),.12),
 u=>cam(.05,1.0,0,lerp(13.2,12.2,pr(u,0,7)),lerp(-.6,-.2,ss(pr(u,0,7))),lerp(.05,.18,ss(pr(u,0,7)))),
 u=>cam(-.2,1.0,.6,lerp(12.8,12,pr(u,0,7)),lerp(.10,.35,ss(pr(u,0,7))),.14),
 u=>cam(0,.75,0,lerp(10.6,11.6,pr(u,0,7)),lerp(.55,.75,pr(u,0,7)),lerp(.10,.16,pr(u,0,7))),
 u=>cam(0,1.0,0,12.4,lerp(.9,.6,pr(u,0,7)),.13),
 u=>cam(0,lerp(.9,.45,eio(pr(u,.8,5.5))),0,lerp(11.8,15.2,eio(pr(u,.8,5.5))),lerp(.55,.35,pr(u,0,7)),lerp(.12,.20,pr(u,0,7)))];
const TR=1.1;
function setCam(i,u){let p=POSE[i](u);if(i>=1&&u<TR){const q=POSE[i-1](B[i-1]+u),e=eio(u/TR);p={t:p.t.map((x,k)=>lerp(q.t[k],x,e)),d:Math.exp(lerp(Math.log(q.d),Math.log(p.d),e)),yaw:lerp(q.yaw,p.yaw,e),el:lerp(q.el,p.el,e)}}
 const {t,d,yaw,el}=p;C.near=d*.05;C.far=d+30;C.updateProjectionMatrix();C.position.set(t[0]+Math.sin(yaw)*Math.cos(el)*d,t[1]+Math.sin(el)*d,t[2]+Math.cos(yaw)*Math.cos(el)*d);C.lookAt(...t);C.updateMatrixWorld()}
const fade=(x,z,r1=3.6,r2=2.6)=>cl(1.25-Math.hypot(x/r1,(z+.2)/r2));
const flat=(x,z)=>.006*Math.sin(x*3.1+z*2)+.004*Math.sin(x*7-z*3);
const W5=(x,z,t,A)=>A*(Math.sin(x*1.25-t*1.6)*.75+Math.sin(x*.6+z*.9-t*1.05)*.45+Math.sin(z*1.7+x*.3-t*1.3)*.2);
const MT=(x,z)=>{const r=Math.hypot(x/2.4,(z+.1)/1.5);return .03-2.1*Math.pow(Math.max(0,r-.52),1.3)+.04*Math.sin(x*4.1+z*3)*cl(r*2-1)};
const goldOn=(m,s=9)=>{m.show(true);m.dark.visible=false;const z=m.gm.u;z.uS.value=s;z.uF.value=0;z.uG.value=0;z.uZ.value=9;z.uT.value=0;z.uB.value=-9;m.gold.visible=true};
window.render=t=>{let i=ST.findIndex((s,k)=>t>=s&&t<ST[k+1]);if(i<0)i=D.length-1;const u=(t-ST[i])*B[i]/D[i];
 for(const o of[cm,rp,land,sea,mtn])o.show(false);pairs.visible=false;rain.set(0);jet.set(0);xf(cm,0,0,0);xf(rp,0,0,0);
 const z=cm.gm.u;if(i<7)setCam(i,u);
 if(i==0){cm.show(true);const g=pr(u,-.9,5);cm.draw(g,u,{mv:pr(u,5,6)});cm.dark.visible=u>3;cm.dark.material.opacity=.92*pr(u,3,5);const gs=eio(pr(u,5,8.6));cm.gold.visible=gs>0;z.uS.value=lerp(-.2,2.7,gs);z.uF.value=0;z.uG.value=0;z.uZ.value=9;cm.ln.set(lerp(1,.25,pr(u,6.4,8.6)),2.0);
  land.show(true);land.draw(flat,(x,zz)=>.8*fade(x,zz),pr(u,2.5,4.5))}
 if(i==1){goldOn(cm);const dz=eio(pr(u,.3,1.6));z.uG.value=dz;cm.draw(1,t,{dim:lerp(.5,1,dz),mv:dz*1.2});cm.ln.set(lerp(.25,.9,dz),2.0);land.show(true);land.draw(flat,(x,zz)=>.8*fade(x,zz),1)}
 if(i==2){goldOn(cm);const b=eio(pr(u,.7,5.6));z.uS.value=lerp(-.25,2.7,b);cm.gold.visible=b>0;cm.draw(1,t,{dim:lerp(.9,.25,pr(u,4.5,6.2)),hot:1});cm.ln.set(lerp(.9,.35,pr(u,5,6.5)),2.0);land.show(true);land.draw(flat,(x,zz)=>.8*fade(x,zz),1)}
 if(i==3){goldOn(cm);cm.draw(1,t,{dim:.25});cm.ln.set(.3,2);const ro=eio(pr(u,.2,1.3));goldOn(rp,lerp(-.1,.7,ro));rp.ln.set(0);land.show(true);land.draw(flat,(x,zz)=>.8*fade(x,zz),1);
  pairs.visible=true;const path=q=>{// من بعيد على الأرض ← المنحدر ← الباب
    const P=[[-2.7,.03,2.3],[-1.3,.03,1.9],[.32,.03,1.25],[.32,.66,.62],[.32,.98,.30]];const s=q*4,k=Math.min(3,Math.floor(s)),f=s-k,a=P[k],b=P[k+1];return [lerp(a[0],b[0],f),lerp(a[1],b[1],f),lerp(a[2],b[2],f),b[0]-a[0],b[2]-a[2]]};
  for(let k=0;k<NP;k++){const q=pr(u,.4+k*.25,3.2+k*.25);const [x,y,zz,dx,dz2]=path(eio(q)*.5+q*.5),l=Math.hypot(dx,dz2)||1,ox=-dz2/l*.11,oz=dx/l*.11,s=(.065+.015*rnd(k))*Math.sin(Math.min(1,q*1.15)*3.1416)*(q>0&&q<1?1:0),bob=Math.abs(Math.sin(t*9+k))*.025*(q<.75?1:0);
   put(pairs,k*2,x+ox,y+.05+bob,zz+oz,Math.max(1e-6,s));put(pairs,k*2+1,x-ox,y+.05+Math.abs(Math.sin(t*9+k+1.4))*.025*(q<.75?1:0),zz-oz,Math.max(1e-6,s))}pairs.instanceMatrix.needsUpdate=true}
 if(i==4){goldOn(cm);cm.draw(1,t,{dim:.22});cm.ln.set(.25,2);const L=lerp(-.08,.56,eio(pr(u,1.2,6.4)));const fl=Math.max(0,L-.26);xf(cm,0,fl,0,.02*Math.sin(t*1.3)*cl(fl*8));
  land.show(true);land.draw(flat,(x,zz)=>.8*fade(x,zz),1-pr(u,2.2,3.6));
  sea.show(true);sea.draw((x,zz)=>L+.02*Math.sin(x*2.2-t*1.4+zz)+.012*Math.sin(zz*3+t),(x,zz)=>.85*fade(x,zz,3.9,2.8),pr(u,1.0,2.2),.9);
  const ro=pr(u,.3,.9)*(1-pr(u,B[4]-.5,B[4]));let k=0;for(let r=0;r<560;r++){const ph=(t*1.3*(.8+.5*rnd(r))+rnd(r+7))%1,x=(rnd(r+3)-.5)*7.5,zz=(rnd(r+5)-.65)*5.5,y=lerp(2.5,L,ph);rain.seg(k++,[x,y,zz],[x-.03,y-.26,zz],PALE,ro*(.35+.5*rnd(r+9)))}rain.up();rain.set(ro?1:0);
  const jo=pr(u,.8,1.4)*(1-pr(u,3.6,4.4));k=0;if(jo>0){for(let s=0;s<14;s++){const sx=(rnd(s+40)-.5)*6.4,sz=(rnd(s+41)-.6)*4,base=Math.max(.02,L);for(let j=0;j<30;j++){const ph=(t*1.7+j/30+rnd(s))%1,a=rnd(s*31+j)*6.283,sp=.06+.10*rnd(j+s),h=.55*Math.sin(ph*3.1416),r0=sp*ph;jet.seg(k++,[sx+Math.cos(a)*r0,base+h,sz+Math.sin(a)*r0],[sx+Math.cos(a)*r0*1.1,base+h+.07,sz+Math.sin(a)*r0*1.1],BLUE,jo*(1-ph))}}}for(;k<jet.n;k++)jet.seg(k,[0,-99,0],[0,-99,0],BLUE,0);jet.up();jet.set(jo?1:0)}
 if(i==5){goldOn(cm);cm.draw(1,t,{dim:.22});cm.ln.set(.25,2);const A=lerp(.10,.34,eio(pr(u,0,2.4)));const h=(x,zz)=>.56+W5(x,zz,t,A);const e=.25,y0=h(0,0),sx=(h(e,0)-h(-e,0))/(2*e),sz=(h(0,e)-h(0,-e))/(2*e);xf(cm,0,y0-.26,0,Math.atan(sx)*.5,-Math.atan(sz)*.45);
  sea.show(true);sea.draw(h,(x,zz,y)=>(.55+.9*cl((y-.4)/.6))*fade(x,zz,4.2,3),1,.92)}
 if(i==6){goldOn(cm);cm.draw(1,t,{dim:.22});cm.ln.set(.25,2);const L=lerp(.56,-1.9,eio(pr(u,.6,5.2))),fl=Math.max(.02,L-.26);xf(cm,0,fl,0);
  const mo=pr(u,.3,1.6);mtn.show(true);mtn.draw(MT,(x,zz,y)=>(y>L+.01?1:.18)*.85*fade(x,zz,4.6,3.2),mo);
  sea.show(true);sea.draw((x,zz)=>L+.015*Math.sin(x*2-t*1.2+zz),(x,zz)=>.7*fade(x,zz,4.2,3)*(1-pr(u,4.6,5.6)),1-pr(u,5,6),.85)}
 if(i<7)R.render(S,C);
 const cv=R.domElement;cv.style.opacity=i==7?0:i==6?1-pr(u,B[6]-.4,B[6]):1;
 document.body.className=(i==4&&u>1.2)||i==5||(i==6&&u<3.5)?'sea':'';
 // النصوص
 let h='';
 if(i==0){const o=1-pr(u,B[0]-.5,B[0]-.1);h=`<div class="ayah" style="opacity:${o}">${AYAH.split(' ').map((w,j)=>{const on=u>=A0+SEG[j][0]/1000,cur=on&&u<A0+(SEG[j+1]?SEG[j+1][0]:SEG[j][1]+500)/1000;return `<span style="color:${cur?'#ffd976':on?'#fff8e4':'#cdbf98'};text-shadow:${cur?'0 0 34px #f0cf7a,':''}0 2px 12px #020c09">${w}</span>`}).join(' ')}</div><div class="ref" style="opacity:${o}">${REF}</div>`}
 else if(i<=6){const out=pr(u,B[i]-.35,B[i]);let wi=0;h=`<div class="hd" style="opacity:${1-out}"><div class="tt" style="opacity:${pr(u,.35,.7)};transform:translateY(${26*(1-eo(pr(u,.35,.85)))}px)">${TT[i]}</div><div class="fr"><span style="opacity:${pr(u,.7,1)}">﴿</span>${FR[i].split(' ').map(w=>{const s=.75+(wi++)*.16;return `<span style="opacity:${pr(u,s,s+.3)}">${w}</span>`}).join(' ')}<span style="opacity:${pr(u,.75+wi*.16,1.05+wi*.16)}">﴾</span></div></div><div class="dots" style="opacity:${1-out}">${[1,2,3,4,5,6].map(k=>`<i class="${k==i?'on':k<i?'dn':''}"></i>`).join('')}</div><div class="src" style="opacity:${.85*pr(u,1.2,1.7)*(1-out)}">سورة <bdi>${FREF[i]}</bdi></div>`;
  if(i==1)h+=`<div class="num" style="opacity:${pr(u,1.4,1.8)*(1-out)}">${ar(Math.round(950*eio(pr(u,1.6,4.4))))} عامًا</div>`}
 else h=`<div class="cta" style="opacity:${pr(u,0,.5)};transform:scale(${lerp(.85,1,back(pr(u,0,.7)))})"><img src="f/icon-512.png"><b>اقرأ</b><p>اقرأ قصص القرآن واستمع إليها</p><p class="fr">مجاني وبلا إعلانات</p><p class="ln">الرابط في الوصف</p></div>`;
 document.getElementById('h').innerHTML=window.NOTEXT?'':h};
