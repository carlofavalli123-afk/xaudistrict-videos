import {slab,T,RoundedBoxGeometry,scene,cam,M,word,label,cl,seg,mix,out,expo,io,inn,rnd,seed,atmosphere,shaft,shoot,loadFont,points,r} from './core.js';
await loadFont();
const S=[];const mk=(a,b,f)=>{const g=new T.Group();scene.add(g);S.push({a,b,g,f:f(g)})};
const add=(g,...o)=>{g.add(...o);return o[0]};
const look=(x,y,z,tx,ty,tz,roll=0)=>{cam.position.set(x,y,z);cam.up.set(Math.sin(roll),Math.cos(roll),0);cam.lookAt(tx,ty,tz)};
// ---------- price engine ----------
const path=(pts,sd,v)=>{seed(sd);const o=[];let p=pts[0][1];for(let j=1;j<pts.length;j++){const[i0,a]=pts[j-1],[i1,b]=pts[j];for(let i=i0;i<i1;i++){const q=a+(b-a)*(i+1-i0)/(i1-i0)+(i+1<i1?(rnd()-.5)*2*v:0);o.push([p,q,Math.max(p,q)+rnd()*v*.8+.02,Math.min(p,q)-rnd()*v*.8-.02]);p=q}}return o};
const bodyG=slab(1,1,1,2,.07),wickG=new T.CylinderGeometry(.022,.022,1,8);
function chart(g,P,{U=1.3,gap=.36,w=.25,y0=0,floor=-4.2,x0=0}={}){const mu=M.gold(),md=M.red(),root=new T.Group(),mir=new T.Group();mir.scale.y=-1;mir.position.y=2*floor;g.add(root,mir);
 const gl=new T.MeshStandardMaterial({color:0x070504,metalness:.6,roughness:.25,transparent:true,opacity:.86,envMapIntensity:.25});const fl=new T.Mesh(new T.PlaneGeometry(60,40),gl);fl.rotation.x=-Math.PI/2;fl.position.set(0,floor,-6);g.add(fl);
 const grid=new T.Group();root.add(grid);const lm=new T.MeshBasicMaterial({color:0x6b4a22,transparent:true,opacity:.28,depthWrite:false});
 for(let i=-6;i<=8;i++){const m=new T.Mesh(new T.PlaneGeometry(40,.012),lm);m.position.set(0,y0+i*.9,-.7);grid.add(m)}for(let i=-18;i<=18;i++){const m=new T.Mesh(new T.PlaneGeometry(.012,18),lm);m.position.set(i*1.44,y0+1,-.72);grid.add(m)}
 const C=P.map((c,i)=>[root,mir].map(G=>{const up=c[1]>=c[0],b=new T.Mesh(bodyG,up?mu:md),k=new T.Mesh(wickG,up?mu:md);G.add(b,k);return{b,k}}));
 return{root,mir,x:i=>x0+i*gap,y:v=>y0+v*U,up(n,dimFrom=1e9){let cur=P[0][0];P.forEach((c,i)=>{const k=cl(n-i),e=out(k),[o,q,h,l]=c,cc=o+(q-o)*e;if(k>0)cur=cc;C[i].forEach(({b,k:wk})=>{b.visible=wk.visible=k>0&&(i<dimFrom);const hh=Math.max(.035,Math.abs(cc-o)*U);b.scale.set(w,hh,w);b.position.set(x0+i*gap,y0+(o+cc)/2*U,0);const hi=(Math.max(o,cc)+(h-Math.max(o,q))*e),lo=(Math.min(o,cc)-(Math.min(o,q)-l)*e);wk.scale.y=Math.max(.01,(hi-lo)*U);wk.position.set(x0+i*gap,y0+(hi+lo)/2*U,0)})});return cur}}}
// glass risk/reward zone with a metal edge
const gc=document.createElement('canvas');gc.width=4;gc.height=256;{const q=gc.getContext('2d'),a=q.createLinearGradient(0,0,0,256);a.addColorStop(0,'#fff');a.addColorStop(.12,'#777');a.addColorStop(1,'#1c1c1c');q.fillStyle=a;q.fillRect(0,0,4,256)}const gT=new T.CanvasTexture(gc);
function zone(g,col,mat,w,x){const gm=M.glass(col,.17);gm.map=gT;const f=new T.Mesh(new T.PlaneGeometry(1,1),gm),e=new T.Mesh(new RoundedBoxGeometry(1,1,1,2,.2),mat);g.add(f,e);return{set(y0,y1,k=1,z=-.35){const h=Math.abs(y1-y0);f.visible=e.visible=h>.01&&k>0;f.scale.set(w*k,y1<y0?-h:h,1);f.position.set(x+w*k/2,(y0+y1)/2,z);e.scale.set(w*k,.045,.09);e.position.set(x+w*k/2,y1,z+.1)},f,e}}
const goldC=0xffa63c,redC=0xc01810;
const tag=(s,col='#f6e3b8',h=.34)=>label(s,64,{font:'Anton',color:col,ls:3,h});
const redT=(i=1)=>M.red({color:new T.Color(.74,.06,.045)});
const noClip=(...m)=>m.forEach(x=>{x.material.clippingPlanes=null});
const bar=(g,w,h,d,m)=>{const o=new T.Mesh(slab(w,h,d,3,Math.min(.07,Math.min(h,d)*.3)),m);g.add(o);return o};
// ---- hero tape: decline, obvious low, bounce, return, sweep, reclaim, rally (units R) ----
const HERO=(()=>{const a=path([[0,1.3],[4,.3],[8,-.92]],21,.12),b=path([[0,-.92],[5,.05],[10,-.72]],8,.13),c=path([[0,-.66],[3,-.1],[11,2.5]],14,.14);a[7][3]=-1.1;[...a.slice(0,7),...b].forEach(k=>k[3]=Math.max(k[3],-.98));b[0][0]=a[7][1];
 return[...a,...b,[-.72,-1.5,-.66,-1.85],[-1.5,-.66,-.6,-1.62],...c]})();
const LV=-1.1,NL=-1.85;
function level(g,c,w,x,tagTxt){const e=bar(g,1,.035,.07,M.gold()),pl=new T.Mesh(new T.PlaneGeometry(1,16),M.glass(0xffa63c,.022));pl.rotation.x=-Math.PI/2;g.add(pl);const l=tagTxt?add(g,tag(tagTxt,'#e9bd68',.24)):null;return k=>{e.visible=pl.visible=k>0;e.scale.x=Math.max(.001,w*k);e.position.set(x-w/2+w*k/2,c.y(LV),.2);pl.scale.x=Math.max(.001,w*k);pl.position.set(x-w/2+w*k/2,c.y(LV),-7.8);if(l){l.position.set(x-w/2+l.w/2+.35,c.y(LV)+.22,.3);l.op(out((k-.5)*2))}}}
// 1 HOOK
mk(0,3.26,g=>{const a=add(g,word('YOUR STOP LOSS',.9,'ivory',{maxW:4.9})),b=add(g,word("ISN'T UNLUCKY.",1.05,'ivory',{maxW:4.9})),d=add(g,word("IT'S",.9,'ivory')),e=add(g,word('OBVIOUS.',2,'gold',{maxW:5,dep:.26}));
 const L=[...Array(9)].map((_,i)=>{const m=bar(g,16,.07,.16,M.red({emissive:new T.Color(.5,.02,.01)}));m.position.set(0,-4.6+i*1.15,-7-i*1.6);return m});
 return t=>{L.forEach((m,i)=>{m.rotation.z=.16;m.position.x=Math.sin(t*.6+i)*1.5;m.material.emissiveIntensity=.35+.5*Math.exp(-Math.pow((t*5-i),2)*.4)});
  a.rise(t,-.2,0,2.25);b.rise(t,.84,0,.85,0,.45);const q=io(seg(t,2.0,2.35));a.position.y+=q*.55;b.position.y+=q*.55;a.material.clippingPlanes=q>0?null:a.material.clippingPlanes;if(q>0)b.material.clippingPlanes=null;d.rise(t,2.1,0,-.35,0,.35);e.rise(t,2.32,0,-2.55,.4,.45);
  const k=t/3.26;look(mix(2.0,-1.1,io(k)),mix(-1,.4,k),mix(17.4,19,out(k)),0,0,0,mix(.03,-.01,k));return{focus:cam.position.length(),range:6,blur:26,sh:.9}}});
// 2 everybody's stops
mk(3.26,7.06,g=>{const c=chart(g,HERO,{U:1.55,x0:-3.35,y0:-.35,floor:-5.4,gap:.3,w:.21}),lv=level(g,c,5.6,0,'LAST LOW');const y=c.y(-1.28);const me=bar(g,1.5,.1,.22,M.red({emissive:new T.Color(.5,.02,.01)})),mt=add(g,tag('YOUR STOP','#ff9a80',.27));seed(44);
 const P=[...Array(70)].map((_,i)=>{const m=bar(g,.95,.085,.22,M.red());m.p=[(rnd()-.5)*9,y-.05-rnd()*.5,-.9-i*.2-rnd()*.3,5.5+i*.016];return m});
 const a=add(g,word('YOU PUT IT',.62,'ivory')),xe=add(g,label('XAUUSD   EXAMPLE',44,{ls:5,h:.19,color:'#a88c5c'})),b=add(g,word('RIGHT UNDER THE LOW.',1.2,'ivory',{maxW:4.9})),d=add(g,word('SO DOES',.8,'ivory')),e=add(g,word('EVERYBODY ELSE.',1.3,'gold',{maxW:4.9}));
 return t=>{xe.position.set(0,-3.6,.3);xe.op(.9);c.up(9+8*seg(t,3.2,7));lv(expo((t-3.75)/.5));const k=expo((t-4.05)/.4);me.visible=k>0;me.position.set(-.8,y,mix(4,.15,k));mt.position.set(-.8,y-.27,.3);mt.op(k*(1-seg(t,5.6,5.9)));
  P.forEach(m=>{const q=expo((t-m.p[3])/.4);m.visible=q>0;m.position.set(m.p[0],m.p[1]-(1-q)*1.2,m.p[2]);m.scale.setScalar(Math.max(.01,q))});
  a.rise(t,3.34,0,3.35,0,.4);b.rise(t,3.84,0,2.3,0,.45);const q=inn(seg(t,5.3,5.52));a.position.y+=q*4;b.position.y+=q*4;if(q>0)noClip(a,b);if(q>=1)a.visible=b.visible=false;d.rise(t,5.52,0,3.3,0,.4);e.rise(t,5.84,0,2.0,0,.45);
  const w=io(seg(t,5.25,6.6));look(mix(mix(-1.6,0,seg(t,3.26,5.3)),2.6,w),mix(.5,1.5,w),18.6,0,mix(-.1,.0,w),0);return{focus:cam.position.length(),range:mix(5,11,w),blur:mix(22,14,w),sh:.8}}});
// 3 the sweep, macro
mk(7.06,8.2,g=>{const c=chart(g,HERO,{U:2.3,x0:-7.3,y0:1.9,floor:-5.5,gap:.42,w:.31}),lv=level(g,c,9,0),y=c.y(-1.3);seed(9);const P=[...Array(16)].map((_,i)=>{const m=bar(g,.8,.09,.22,M.red({emissive:new T.Color(.5,.02,.01)}));m.p=[(i%8-3.5)*.75+rnd()*.3,y-.1-rnd()*.75,-.5-rnd()*3.2,rnd()-.5,rnd()-.3,rnd()*9];return m});const a=add(g,word('PRICE DIPS.',1.5,'ivory',{maxW:4.6}));
 return t=>{c.up(18+.999*inn(seg(t,7.1,7.66)));lv(1);P.forEach(m=>{const h=Math.max(0,t-7.6);m.position.set(m.p[0]+m.p[3]*h*13,m.p[1]+m.p[4]*h*9-h*h*9,m.p[2]+h*m.p[5]);m.rotation.set(h*m.p[5]*1.5,h*m.p[3]*14,h*m.p[3]*16);m.material.emissiveIntensity=h>0?Math.exp(-h*5)*3:.5});a.rise(t,7.16,0,2.4,.6,.4);
  const s=t>7.62?Math.exp(-(t-7.62)*8):0;look(mix(-2,.8,seg(t,7.06,8.2))+Math.sin(t*92)*.12*s,mix(.9,-.6,io(seg(t,7.1,7.8)))+Math.cos(t*81)*.1*s,17.4,0,.15,0);return{focus:cam.position.length(),range:5,blur:20,sh:.8,flash:.05*s}}});
// 4 you're out
mk(8.2,9.08,g=>{const a=add(g,word("YOU'RE",1.15,'ivory')),b=add(g,word('OUT.',2.9,redT(),{maxW:4.9,dep:.34}));return t=>{a.rise(t,8.2,0,1.5,0,.3);noClip(b);b.visible=t>8.42;const k=expo((t-8.42)/.28);b.position.set(0,-2.0,mix(14,0,k));b.rotation.x=mix(-.5,0,k);const s=Math.exp(-Math.max(0,t-8.52)*8)*(t>8.52);look(Math.sin(t*90)*.13*s,Math.cos(t*77)*.11*s,19.2-(t-8.2)*.9,0,0,0);return{focus:19,range:7,blur:16,sh:.6}}});
// 5 takes off without you
mk(9.08,11.24,g=>{const c=chart(g,HERO,{U:1.15,x0:-7.55,y0:-1.35,floor:-5.4,gap:.3,w:.21}),lv=level(g,c,7,0);const a=add(g,word('THEN GOLD',.72,'ivory')),b=add(g,word('TAKES OFF',1.5,'gold',{maxW:4.9})),d=add(g,word('WITHOUT YOU.',1.1,'ivory',{maxW:3.1}));const gh=add(g,label('XAUUSD   EXAMPLE',44,{ls:5,h:.19,color:'#a88c5c'})),gx=bar(g,.9,.08,.2,M.red({emissive:new T.Color(.5,.02,.01)}));
 return t=>{c.up(20+11*io(seg(t,9.1,11.0)));lv(1);gx.position.set(-1.75,c.y(-1.35),.2);gh.position.set(0,-4.0,.3);gh.op(1);a.rise(t,9.16,0,3.5,0,.35);b.rise(t,9.8,0,1.9,-1.2,.45);d.rise(t,10.34,.95,-1.95,.5,.45);const k=seg(t,9.08,11.24);look(mix(-3.2,1.4,io(k)),mix(-2.4,.9,io(k)),mix(17.2,19,k),0,mix(-.5,-.1,io(k)),0,mix(-.05,.0,k));return{focus:cam.position.length(),range:5,blur:20,sh:1}}});
// 6 damn
mk(11.24,12.34,g=>{const w=add(g,word('DAMN.',2.2,'gold',{maxW:4.9,dep:.5}));noClip(w);return t=>{const k=out((t-11.24)/.9);w.visible=true;w.position.set(0,-1.0,0);w.rotation.y=mix(1.25,-.28,k);w.rotation.x=mix(.2,.03,k);look(0,0,mix(16.5,18.8,k),0,0,0);return{focus:18.4,range:4,blur:14,sh:.3}}});
// 7 definition
const sweepCurve=new T.CatmullRomCurve3([[-3.6,1.5],[-2.5,.7],[-1.7,.85],[-.95,.05],[-.45,-1.25],[-.05,-1.75],[.4,-1.05],[.95,.35],[1.7,.55],[2.5,1.55],[3.6,2.5]].map(([x,y])=>new T.Vector3(x,y,0)));
function tape(g,s=1){const G=new T.TubeGeometry(sweepCurve,260,.06,14),m=new T.Mesh(G,M.gold({emissive:new T.Color(.25,.13,.03)})),hd=new T.Mesh(new T.SphereGeometry(.14,24,18),M.ivory({emissive:new T.Color(1,.8,.5)}));g.add(m,hd);const n=G.index.count;return k=>{k=cl(k);m.visible=hd.visible=k>0;G.setDrawRange(0,Math.floor(k*260)*14*6);const p=sweepCurve.getPointAt(cl(k,.001,1));hd.position.copy(p);return p}}
mk(12.34,14.02,g=>{const o=new T.Group();o.position.set(0,-2.6,-3);g.add(o);const tp=tape(o),ln=bar(o,7.6,.03,.06,M.ivory());ln.position.y=-.35;const a=add(g,word("THAT'S A",.6,'ivory')),b=add(g,word('LIQUIDITY',1.6,'gold',{maxW:4.9,dep:.22})),d=add(g,word('SWEEP.',1.6,'gold',{maxW:4.9,dep:.22}));
 return t=>{tp(io(seg(t,12.4,13.9)));a.rise(t,12.36,0,3.35,0,.35);b.rise(t,12.7,0,1.7,0,.45);d.rise(t,13.24,0,-.05,0,.45);const k=seg(t,12.34,14.02);look(mix(1.8,-.8,io(k)),mix(.9,.1,k),mix(17.8,18.9,k),0,0,0);return{focus:cam.position.length(),range:6,blur:16,sh:.9}}});
// 8 the pool
mk(14.02,18.68,g=>{const o=new T.Group();o.position.set(0,-.75,0);o.scale.setScalar(.98);g.add(o);const tp=tape(o),ln=bar(o,5.5,.04,.08,M.ivory());ln.position.y=-.35;const lb=add(o,tag('THE OBVIOUS LOW','#e9dcc2',.23));lb.position.set(-1.72,-.13,.2);seed(61);const gm=M.red({emissive:new T.Color(.35,.015,.01)}),sg=new RoundedBoxGeometry(5.2,.75,2.6,2,.2);
 const P=[...Array(230)].map((_,i)=>{const m=new T.Mesh(sg,gm),u=(rnd()+rnd()+rnd()-1.5)*1.7;m.p=[u,-.62-rnd()*rnd()*2.0*(1-Math.abs(u)/3.4),(rnd()-.5)*3.4,.05+rnd()*.055,14.1+rnd()*.9,rnd()*6];o.add(m);return m});
 const a=add(g,word('STOPS CLUSTER',.95,'ivory',{maxW:4.6})),b=add(g,word('UNDER OBVIOUS LOWS.',1.1,'gold',{maxW:4.9})),d=add(g,word('PRICE OFTEN RUNS THEM',.9,'ivory',{maxW:4.9})),e=add(g,word('BEFORE IT TURNS.',1.2,'gold',{maxW:4.9})),ex=add(g,label('ILLUSTRATIVE EXAMPLE',44,{ls:6,h:.17,color:'#8f7a54'}));
 return t=>{const kk=t<16.2?.30*seg(t,14.0,16.2):mix(.30,1,io(seg(t,16.2,18.3))),h=tp(kk);const th=16.2+.5*0;P.forEach(m=>{const q=expo((t-m.p[4])/.5);const dx=h.x-m.p[0]+.25,ate=kk>.38?cl(dx*2.2+(.0)):0;m.scale.setScalar(Math.max(.0001,m.p[3]*q*(1-ate)));m.position.set(m.p[0]+Math.sin(t*1.3+m.p[5])*.03,m.p[1]+Math.cos(t*1.1+m.p[5])*.04+ate*1.3,m.p[2])});
  ex.position.set(0,-3.75,.2);ex.op(.9);a.rise(t,14.06,0,3.3,0,.4);b.rise(t,14.86,0,2.1,0,.45);const q=inn(seg(t,16.05,16.3));a.position.y+=q*4;b.position.y+=q*4;if(q>0)noClip(a,b);if(q>=1)a.visible=b.visible=false;d.rise(t,16.3,0,3.3,0,.4);e.rise(t,17.44,0,2.05,0,.45);
  const k=seg(t,14.02,18.68);look(mix(-4.2,3.2,io(k)),mix(-1.5,1.2,k),mix(17.6,18.4,k),0,.05,0);return{focus:cam.position.length(),range:5,blur:20,sh:.9}}});
// 9 stop guessing
mk(18.68,20.06,g=>{const a=add(g,word('STOP',2.3,'ivory',{dep:.26})),b=add(g,word('GUESSING.',2,'ivory',{maxW:5,dep:.26}));return t=>{a.rise(t,18.72,0,.35,0,.35);b.rise(t,19.1,0,-1.65,0,.45);const k=seg(t,18.68,20.06);look(mix(-1.4,.9,out(k)),mix(-.8,.1,k),mix(17,18.9,out(k)),0,0,0);return{focus:cam.position.length(),range:5,blur:16,sh:.7}}});
// 10 the plan: 1-2-3
mk(20.06,26.84,g=>{const c=chart(g,HERO,{U:1.75,x0:-6.35,y0:.15,floor:-5.6,gap:.33,w:.235}),lv=level(g,c,5.6,0,'LEVEL');const X=c.x(21)-.1,Z=zone(g,redC,M.red({emissive:new T.Color(.4,.02,.01)}),1.55,X);const ok=new T.Mesh(new T.TorusGeometry(.42,.035,14,60),M.gold({emissive:new T.Color(.5,.28,.07)}));g.add(ok);const nl=add(g,tag('NEW LOW','#ff9a80',.24)),cl2=add(g,tag('CLOSE ABOVE','#f0c878',.24)),ex=add(g,label('XAUUSD   EXAMPLE',44,{ls:5,h:.19,color:'#a88c5c'})),rk=add(g,tag('YOUR RISK','#ffb09c',.26));
 const T3=[['1','WAIT FOR','THE SWEEP.',20.1,20.5],['2','WAIT FOR THE CLOSE','BACK ABOVE.',21.5,22.82],['3','RISK BELOW','THE NEW LOW.',24.66,25.5]].map(([n,a,b,t0,t1])=>{const w=[word(n,1.55,'gold',{dep:.24}),word(a,.66,'ivory',{maxW:3.7}),word(b,1.0,'gold',{maxW:3.7})];g.add(...w);return{w,t0,t1}});const E=[21.4,24.3,99];
 return t=>{const n=t<21.5?18+1.0*inn(seg(t,20.15,20.75)):19+1.0*io(seg(t,21.9,23.1));c.up(n+(t>24.2?1.0*seg(t,24.2,26.8):0));lv(1);
  T3.forEach((o,i)=>{const[a,b,d]=o.w,L=-1.18;a.rise(t,o.t0,-2.1,2.35,.3,.4);b.rise(t,o.t0+.06,L+b.w/2-.25,3.3,0,.4);d.rise(t,o.t1,L+d.w/2-.25,2.1,0,.45);const q=inn(seg(t,E[i]-.2,E[i]));if(q>0){o.w.forEach(m=>{m.position.y+=q*4;m.material.clippingPlanes=null;if(q>=1)m.visible=false})}});
  const k=expo((t-23.05)/.5);ok.visible=k>0&&t<24.6;ok.position.set(c.x(19),c.y(-.66),.35);ok.scale.setScalar(Math.max(.01,mix(2.4,1,k)));cl2.position.set(c.x(19)+1.15,c.y(-.66)+.28,.35);cl2.op(k*(1-seg(t,24.3,24.5)));
  const r=expo((t-25.2)/.5);Z.set(c.y(-.66),c.y(-.66)+(c.y(-1.98)-c.y(-.66))*r,r);rk.position.set(X+.78,c.y(-1.62),.3);rk.op(seg(t,25.5,25.8));nl.position.set(c.x(18)-.95,c.y(NL)+.04,.3);nl.op(out((t-25.0)/.4));ex.position.set(0,-3.85,.3);ex.op(.9);
  const a=io(seg(t,21.3,22.3)),b=io(seg(t,24.2,25.2));look(mix(mix(-2.4,1.9,a),-1.4,b)+(t-20)*.06,mix(mix(-.8,1.0,a),-.3,b),18.3,0,-.15,0);return{focus:cam.position.length(),range:5,blur:20,sh:.8}}});
// 11 no close no trade
mk(26.84,28.74,g=>{const a=add(g,word('NO CLOSE.',1.7,'ivory',{maxW:4.9,dep:.24})),b=add(g,word('NO TRADE.',1.7,'gold',{maxW:4.9,dep:.24}));const o=new T.Group();g.add(o);o.position.z=-8;const c1=bar(o,3,7,2.4,M.dark());return t=>{o.rotation.y=-.7+(t-26.8)*.35;a.rise(t,26.84,0,.35,0,.4);b.rise(t,27.82,0,-1.75,0,.45);const k=seg(t,26.84,28.74);look(mix(1.3,-1,io(k)),mix(.7,-.2,k),mix(17.6,18.9,k),0,0,0);return{focus:cam.position.length(),range:4,blur:24,sh:.9}}});
// logo lockup
function logo(w=4.9,h=1.22){const x=word('XAU',h,'gold',{dep:.3}),y=word('DISTRICT',h,'ivory',{dep:.3}),tw=x.w+y.w+.2,o=new T.Group();o.add(x,y);o.s=w/tw;o.scale.setScalar(o.s);noClip(x,y);x.position.x=-tw/2+x.w/2;y.position.x=tw/2-y.w/2;x.material.envMap=y.material.envMap=scene.environment;o.sw=v=>{x.material.envMapIntensity=1.1+v*1.6;y.material.envMapIntensity=.7+v};o.sw(0);return o}
mk(28.74,33,g=>{const lg=add(g,logo(4.9)),ln=bar(g,1,.035,.05,M.gold()),c=add(g,label('FOLLOW FOR MORE GOLD LESSONS',60,{font:'Anton',ls:7,h:.34,color:'#eac276'})),d=add(g,label('Trading involves a high risk of loss. Not financial advice.',50,{h:.22,color:'#a89672'}));
 return t=>{const q=t-28.74,k=out(q/1.1);lg.rotation.y=mix(1.1,0,k)+Math.sin(q*.6)*.03;lg.position.set(0,mix(.1,.2,k),mix(5,0,k));lg.sw(Math.exp(-Math.pow((q-1.1)*3,2)));ln.scale.x=Math.max(.001,4.9*io(seg(q,.6,1.3)));ln.position.set(0,-.32,0);c.position.set(0,-.95,0);c.op(out((q-.85)/.5));d.position.set(0,-1.55,0);d.op(out((q-1.1)/.5));look(mix(.8,0,k),.1,mix(17.5,19,out(q/3)),0,-.1,0);return{focus:cam.position.length()-.1,range:5,blur:18,sh:1,fade:1-seg(t,31.9,32.5)}}});
const BUR=[[2.5,0,-1.5],[7.64,.3,-1],[8.52,0,-.5],[9.9,0,1],[23.1,.9,-1],[29.5,0,0],[39.02,0,-.9]];
// watermark, drawn after depth of field
import {ps} from './core.js';const WMK=label('XAUDISTRICT',60,{font:'Anton',ls:22,h:.26,color:'#f3e2bd'});WMK.material.depthTest=false;WMK.material.alphaTest=0;WMK.op(.13);ps.add(WMK);
function set(t){let F;for(const s of S){const on=t>=s.a&&t<s.b;s.g.visible=on;if(on){F=s.f(t);const d=s.b-t,e=t-s.a;if(s.b<32&&d<.1)cam.translateZ(-Math.pow(1-d/.1,2)*3.2);if(s.a>0&&e<.22)cam.translateZ((1-expo(e/.22))*2.2)}}cam.updateMatrixWorld();WMK.position.set(0,-4.55,-19).applyMatrix4(cam.matrixWorld);WMK.quaternion.copy(cam.quaternion);WMK.visible=t<28.74&&ps.userData.first;atmosphere(t,F.focus,BUR);shaft(t,F.sh??1);return F}
const C=document.querySelector('canvas');
const CUT=S.map(s=>s.b);window.draw=(t,n=0,q=.95)=>{if(!n){const b=BUR.some(([a])=>t>a-.05&&t<a+.45),c=CUT.some(a=>t>a-.12&&t<a+.2);n=b?9:c?6:2}const f=1/30*.5,ts=[...Array(n)].map((_,i)=>Math.max(0,t+(i/n-.5)*f));const s=S.find(s=>t>=s.a&&t<s.b);shoot(ts.map(x=>cl(x,s.a,s.b-1e-4)),set);return C.toDataURL('image/jpeg',q)};
window.ready=1;
