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
// ---------- FOMO / chasing the candle ----------
const clampR=(a,hi,lo)=>a.forEach(k=>{k[2]=Math.min(k[2],hi);k[3]=Math.max(k[3],lo)});
const RNG=(()=>{const a=path([[0,-.3],[3,-.08],[6,-.5],[9,-.14]],31,.1);clampR(a,-.03,-.75);return a})();
const BIG=[-.14,2.6,2.74,-.18];
const PB=(()=>{const b=path([[0,2.6],[5,.22]],12,.12);clampR(b,2.68,.08);return b})();
const RT=[.22,.44,.52,-.06];
const RL=(()=>{const b=path([[0,.44],[8,3.4]],5,.14);clampR(b,9,.2);return b})();
const HERO=[...RNG,BIG,...PB,RT,...RL];
const ALT=(()=>{const b=path([[0,2.6],[8,4.4]],17,.15);clampR(b,9,2.0);return[...RNG,BIG,...b]})();
const redE=()=>M.red({emissive:new T.Color(.5,.02,.01)});
// horizontal level line with optional tag
function hline(g,c,v,w,x,mat,tg,tc='#e9bd68'){const e=bar(g,1,.035,.07,mat||M.gold()),l=tg?add(g,tag(tg,tc,.22)):null;return(k,tx)=>{e.visible=k>0;e.scale.x=Math.max(.001,w*k);e.position.set(x-w/2+w*k/2,c.y(v),.2);if(l){l.position.set(tx??(x-w/2+l.w/2+.1),c.y(v)+.2,.3);l.op(out((k-.5)*2))}return e}}
const fly=(t,t0,t1,...w)=>{const q=inn(seg(t,t0,t1));if(q>0)w.forEach(m=>{m.position.y+=q*4;m.material.clippingPlanes=null;if(q>=1)m.visible=false})};
const CH={U:1.0,y0:-2.2,floor:-4.4,gap:.24,w:.17,x0:-2.75};

// 1 HOOK: the huge gold candle, you buy the top (0 - 3.9)
mk(0,3.9,g=>{const c=chart(g,HERO,{U:1.6,y0:-2.7,floor:-5.2,gap:.34,w:.25,x0:-9*.34}),buy=bar(g,1.1,.06,.14,M.ivory({emissive:new T.Color(.9,.8,.6)})),bt=add(g,tag('YOU BUY HERE','#f6e3b8',.26)),ex=add(g,label('XAUUSD   EXAMPLE',44,{ls:5,h:.19,color:'#a88c5c'}));
 const a=add(g,word('A HUGE',.8,'ivory')),b=add(g,word('GOLD CANDLE.',1.25,'gold',{maxW:4.2,dep:.24})),d=add(g,word('YOU BUY',.8,'ivory')),e=add(g,word('THE TOP.',1.9,'gold',{maxW:4.2,dep:.26}));
 return t=>{c.up(9+.999*io(seg(t,.35,2.2)));const k=expo((t-2.75)/.35),top=c.y(2.74);buy.visible=k>0;buy.position.set(0,top+.08,mix(5,.1,k));bt.position.set(1.35,top+.08,.3);bt.op(k);ex.position.set(-1.35,-.9,.3);ex.op(.85);
  a.rise(t,.5,0,3.55,0,.4);b.rise(t,1.0,0,2.25,0,.45);fly(t,2.25,2.45,a,b);d.rise(t,2.45,0,3.6,0,.35);e.rise(t,2.86,0,2.05,0,.45);
  const s=t>2.2?Math.exp(-(t-2.2)*7):0;look(mix(1.6,-.6,io(t/3.9))+Math.sin(t*88)*.08*s,mix(-2.2,.2,io(seg(t,0,3.9))),mix(16.6,18.8,out(t/3.9)),0,mix(.2,.4,io(t/3.9)),0,mix(.05,-.02,t/3.9));return{focus:cam.position.length(),range:6,blur:22,sh:1,flash:.04*s}}});
// 2 sound familiar? that's FOMO (3.9 - 6.5)
mk(3.9,6.5,g=>{seed(71);const o=new T.Group();o.position.set(0,-2.5,-15);g.add(o);const B=[...Array(26)].map((_,i)=>{const up=rnd()>.35,h=.4+rnd()*2.6,m=bar(o,.5,h,.5,up?M.gold():M.red());m.position.set((i-12.5)*.9,-3+h/2+rnd()*.6,-rnd()*5);return m});
 const a=add(g,word('SOUND FAMILIAR?',.95,'ivory',{maxW:4.2})),b=add(g,word("THAT'S",.8,'ivory')),d=add(g,word('FOMO.',2.7,'gold',{maxW:4.2,dep:.34}));
 return t=>{o.rotation.y=.25-(t-3.9)*.12;o.position.x=-(t-3.9)*.6;a.rise(t,3.94,0,.2,0,.4);fly(t,4.85,5.08,a);b.rise(t,5.1,0,1.5,0,.35);noClip(d);d.visible=t>5.55;const k=expo((t-5.55)/.4);d.position.set(0,-1.6,mix(10,0,k));d.rotation.x=mix(-.9,0,k);
  const s=t>5.7?Math.exp(-(t-5.7)*7):0;look(mix(-1.2,.9,io(seg(t,3.9,6.5)))+Math.sin(t*90)*.1*s,mix(.6,-.2,seg(t,3.9,6.5)),mix(18,19.2,seg(t,3.9,6.5)),0,0,0);return{focus:cam.position.length(),range:4,blur:26,sh:.8,flash:.05*s}}});
// 3 you chase, stop miles away, price pulls back through it (6.5 - 11.3)
mk(6.5,11.3,g=>{const c=chart(g,HERO,CH),X=c.x(10)+.2,en=hline(g,c,2.6,4.2,c.x(7.5),M.ivory({emissive:new T.Color(.7,.62,.5)}),'ENTRY: CHASE','#f6e3b8'),st=hline(g,c,1.2,4.2,c.x(7.5),redE(),'YOUR STOP','#ff9a80'),Z=zone(g,redC,M.red({emissive:new T.Color(.4,.02,.01)}),1.4,X);
 const hit=add(g,tag('STOPPED OUT','#ff7a60',.3)),ex=add(g,label('XAUUSD   EXAMPLE',44,{ls:5,h:.19,color:'#a88c5c'}));
 const a=add(g,word('YOU CHASE.',1.4,'gold',{maxW:4.2,dep:.22})),b=add(g,word('YOUR STOP SITS',.75,'ivory',{maxW:4.2})),d=add(g,word('MILES AWAY.',1.3,'gold',{maxW:4.2})),e=add(g,word('PRICE PULLS BACK',.8,'ivory',{maxW:4.2})),f=add(g,word('RIGHT THROUGH IT.',1.05,redT(),{maxW:4.2}));
 return t=>{const n=10+5*io(seg(t,9.5,10.9));c.up(n);en(expo((t-6.8)/.5),c.x(10)-1.15);const r=expo((t-7.75)/.55);Z.set(c.y(2.6),c.y(2.6)+(c.y(1.2)-c.y(2.6))*r,r);const se=st(r,c.x(10)-1.15);
  const h=t>10.25,hk=expo((t-10.25)/.3);se.material.emissiveIntensity=h?1+2.5*Math.exp(-(t-10.25)*3):1;hit.position.set(c.x(12)+1.05,c.y(1.2)-.32,.35);hit.op(hk);ex.position.set(0,-3.75,.3);ex.op(.85);
  a.rise(t,6.56,0,2.9,0,.4);fly(t,7.5,7.7,a);b.rise(t,7.6,0,3.5,0,.35);d.rise(t,8.24,0,2.15,0,.45);fly(t,9.2,9.42,b,d);e.rise(t,9.44,0,3.5,0,.35);f.rise(t,10.3,0,2.3,0,.45);
  const k=seg(t,6.5,11.3),s=h?Math.exp(-(t-10.25)*8):0;look(mix(-1.6,.2,io(k))+Math.sin(t*92)*.1*s,mix(-.4,.4,k)+Math.cos(t*81)*.08*s,mix(17.8,18.9,k),0,mix(-.3,0,k),0);return{focus:cam.position.length(),range:5,blur:20,sh:.9,flash:.04*s}}});
// 4 damn (11.3 - 12.4)
mk(11.3,12.4,g=>{const w=add(g,word('DAMN.',2.6,redT(),{maxW:4.2,dep:.45}));noClip(w);const fl=new T.Mesh(new T.PlaneGeometry(30,30),new T.MeshStandardMaterial({color:0x080605,metalness:.8,roughness:.3}));fl.rotation.x=-Math.PI/2;fl.position.y=-1.9;g.add(fl);
 return t=>{const k=inn(seg(t,11.36,11.56));w.visible=true;w.position.set(0,mix(6,-1.9,k),0);w.rotation.z=mix(.25,0,k);const s=t>11.56?Math.exp(-(t-11.56)*7):0;look(Math.sin(t*95)*.18*s,1.2+Math.cos(t*77)*.14*s,mix(17.5,18.6,seg(t,11.3,12.4)),0,-.6,0);return{focus:18.4,range:4,blur:14,sh:.4}}});
// 5 here's the fix (12.4 - 13.7)
mk(12.4,13.7,g=>{const ln=bar(g,1,.03,.05,M.gold({emissive:new T.Color(.5,.3,.08)})),a=add(g,word("HERE'S",.85,'ivory')),b=add(g,word('THE FIX.',2.1,'gold',{maxW:4.2,dep:.26}));
 return t=>{a.rise(t,12.46,0,.75,0,.35);b.rise(t,12.86,0,-1.6,0,.45);ln.scale.x=Math.max(.001,4.9*io(seg(t,12.5,13.2)));ln.position.set(0,-1.95,0);const k=seg(t,12.4,13.7);look(mix(1.2,-.6,out(k)),mix(-.6,.2,k),mix(17.2,18.8,out(k)),0,-.2,0);return{focus:cam.position.length(),range:5,blur:16,sh:.8}}});
// 6 the plan: mark / retest / enter tight (13.7 - 21.1)
mk(13.7,21.1,g=>{const c=chart(g,HERO,CH),lv=hline(g,c,0,5.6,0,M.gold({emissive:new T.Color(.4,.24,.06)}),'BROKEN LEVEL'),X=c.x(15)+.2,Z=zone(g,redC,M.red({emissive:new T.Color(.4,.02,.01)}),1.2,X),en=hline(g,c,.05,1.6,X+.6,M.ivory({emissive:new T.Color(.7,.62,.5)}));
 const ok=new T.Mesh(new T.TorusGeometry(.36,.032,14,60),M.gold({emissive:new T.Color(.5,.28,.07)}));g.add(ok);const rt=add(g,tag('RETEST','#f0c878',.24)),et=add(g,tag('ENTRY','#f6e3b8',.22)),sk=add(g,tag('TIGHT STOP','#ffb09c',.22)),ex=add(g,label('XAUUSD   EXAMPLE',44,{ls:5,h:.19,color:'#a88c5c'}));
 const T3=[['1','MARK THE LEVEL','IT BROKE.',13.76,14.64],['2','WAIT FOR PRICE','TO RETEST IT.',15.52,16.9],['3','ENTER WITH A','TIGHT STOP.',18.16,19.3]].map(([n,a,b,t0,t1])=>{const w=[word(n,1.55,'gold',{dep:.24}),word(a,.62,'ivory',{maxW:3.1}),word(b,.95,'gold',{maxW:3.1})];g.add(...w);return{w,t0,t1}});const E=[15.45,18.1,99];
 return t=>{const n=t<15.6?10:10+6*io(seg(t,15.6,17.2));c.up(n);lv(expo((t-14.15)/.6),c.x(0)+.6);
  T3.forEach((o,i)=>{const[a,b,d]=o.w,L=-.85;a.rise(t,o.t0,-1.8,2.1,.3,.4);b.rise(t,o.t0+.06,L+b.w/2-.25,2.95,0,.4);d.rise(t,o.t1,L+d.w/2-.25,1.8,0,.45);const q=inn(seg(t,E[i]-.2,E[i]));if(q>0)o.w.forEach(m=>{m.position.y+=q*4;m.material.clippingPlanes=null;if(q>=1)m.visible=false})});
  const k=expo((t-17.0)/.5);ok.visible=k>0;ok.position.set(c.x(15),c.y(-.02),.35);ok.scale.setScalar(Math.max(.01,mix(2.4,1,k)));rt.position.set(c.x(15)-.95,c.y(-.02)-.42,.35);rt.op(k*(1-seg(t,18.0,18.3)));
  en(expo((t-18.3)/.4));et.position.set(X+.6,c.y(.05)+.25,.35);et.op(seg(t,18.5,18.8));const r=expo((t-19.6)/.5);Z.set(c.y(.05),c.y(.05)+(c.y(-.35)-c.y(.05))*r,r);sk.position.set(X+.6,c.y(-.35)-.25,.35);sk.op(seg(t,19.9,20.2));ex.position.set(0,-3.75,.3);ex.op(.85);
  const a=io(seg(t,15.4,16.6)),b=io(seg(t,18.0,19.2));look(mix(mix(-1.4,.2,a),.1,b),mix(mix(-.3,-.5,a),-.7,b),mix(18.8,mix(18.2,17.9,b),a),mix(-.4,mix(0,0,b),a),mix(-.4,mix(-.4,-.6,b),a),0);return{focus:cam.position.length(),range:5,blur:20,sh:.8}}});
// 7 smaller stop, same risk (21.1 - 24.3)
mk(21.1,24.3,g=>{const L=bar(g,1,1,1,M.red({emissive:new T.Color(.3,.015,.01)})),R=bar(g,1,1,1,M.red({emissive:new T.Color(.3,.015,.01)})),G1=bar(g,1,1,1,M.gold()),G2=bar(g,1,1,1,M.gold());
 const l1=add(g,tag('CHASE STOP','#ff9a80',.25)),l2=add(g,tag('RETEST STOP','#ff9a80',.25)),g1=add(g,tag('RISK 1%','#f0c878',.25)),g2=add(g,tag('RISK 1%','#f0c878',.25)),ex=add(g,label('EXAMPLE: SAME % RISK, SMALLER SIZE WHEN THE STOP IS WIDER',40,{ls:2,h:.17,color:'#a88c5c'}));
 const a=add(g,word('SMALLER STOP.',1.2,'gold',{maxW:4.2})),b=add(g,word('SAME RISK.',.95,'ivory',{maxW:4.2})),d=add(g,word('CLEANER TRADE.',.95,'gold',{maxW:4.2}));
 return t=>{const base=-2.4,k1=expo((t-21.15)/.6),k2=expo((t-21.5)/.6),hL=2.6*k1,hR=.65*k2;L.visible=k1>0;R.visible=k2>0;L.scale.set(1.3,Math.max(.01,hL),.9);L.position.set(-1.3,base+hL/2,0);R.scale.set(1.3,Math.max(.01,hR),.9);R.position.set(1.3,base+hR/2,0);
  const gk=expo((t-22.35)/.5);G1.visible=G2.visible=gk>0;[G1,G2].forEach((m,i)=>{m.scale.set(1.3*gk+.001,.14,.9);m.position.set(i?1.3:-1.3,base-.2,0)});
  l1.position.set(-1.3,base+hL+.25,.5);l1.op(k1);l2.position.set(1.3,base+hR+.25,.5);l2.op(k2);g1.position.set(-1.3,base-.58,.5);g2.position.set(1.3,base-.58,.5);g1.op(gk);g2.op(gk);ex.position.set(0,-3.55,.5);ex.op(seg(t,22.6,23));
  a.rise(t,21.2,0,3.45,0,.4);b.rise(t,22.32,0,2.3,0,.4);d.rise(t,23.2,0,1.15,0,.4);const k=seg(t,21.1,24.3);look(mix(-2.2,1.6,io(k)),mix(1.4,.4,k),mix(17.2,18.8,k),0,mix(0,.2,k),0,mix(-.03,.02,k));return{focus:cam.position.length(),range:6,blur:16,sh:.9}}});
// 8 never comes back? let it go (24.3 - 26.8)
mk(24.3,26.8,g=>{const c=chart(g,ALT,{U:.7,y0:-2.7,floor:-4.4,gap:.26,w:.18,x0:-2.5}),lv=hline(g,c,0,5.2,0,M.gold(),'NO RETEST'),ex=add(g,label('XAUUSD   EXAMPLE',44,{ls:5,h:.19,color:'#a88c5c'}));
 const a=add(g,word('NEVER COMES BACK?',1.0,'ivory',{maxW:4.2})),b=add(g,word('LET IT GO.',1.9,'gold',{maxW:4.2,dep:.26}));
 return t=>{c.up(10+8*io(seg(t,24.3,25.9)));lv(expo((t-24.35)/.5),c.x(0)+.6);ex.position.set(0,-3.75,.3);ex.op(.85);a.rise(t,24.55,0,3.5,0,.4);b.rise(t,25.95,0,1.75,0,.45);const k=seg(t,24.3,26.8);look(mix(-1.3,1.0,io(k)),mix(-1.2,.5,k),mix(17.2,18.9,k),0,mix(-.8,0,k),0);return{focus:cam.position.length(),range:5,blur:18,sh:.9}}});
// 9 another candle always comes (26.8 - 29.1)
mk(26.8,29.1,g=>{seed(19);const o=new T.Group();g.add(o);const B=[...Array(40)].map((_,i)=>{const up=rnd()>.4,h=.4+rnd()*1.6,m=bar(o,.32,h,.32,up?M.gold():M.red());m.p=[i*.55-11,-2.6+h/2+Math.sin(i*.7)*.5,-1.5-(i%3)*1.2];return m});
 const a=add(g,word('ANOTHER CANDLE',1.0,'ivory',{maxW:4.2})),b=add(g,word('ALWAYS COMES.',1.45,'gold',{maxW:4.2,dep:.26}));
 return t=>{const u=t-26.8;B.forEach((m,i)=>{m.position.set(m.p[0]+u*1.8,m.p[1],m.p[2])});a.rise(t,26.88,0,1.9,0,.4);b.rise(t,27.74,0,.45,0,.45);look(mix(-1.4,.4,io(u/2.3)),mix(.5,1.1,u/2.3),mix(17.6,18.9,u/2.3),0,.6,0);return{focus:18.4,range:4,blur:22,sh:1}}});
function logo(w=4.9,h=1.22){const x=word('XAU',h,'gold',{dep:.3}),y=word('DISTRICT',h,'ivory',{dep:.3}),tw=x.w+y.w+.2,o=new T.Group();o.add(x,y);o.s=w/tw;o.scale.setScalar(o.s);noClip(x,y);x.position.x=-tw/2+x.w/2;y.position.x=tw/2-y.w/2;x.material.envMap=y.material.envMap=scene.environment;o.sw=v=>{x.material.envMapIntensity=1.1+v*1.6;y.material.envMapIntensity=.7+v};o.sw(0);return o}
mk(29.1,33.2,g=>{const lg=add(g,logo(4.3)),ln=bar(g,1,.035,.05,M.gold()),c=add(g,label('FOLLOW FOR MORE GOLD LESSONS',60,{font:'Anton',ls:7,h:.34,color:'#eac276'})),d=add(g,label('Trading involves a high risk of loss. Not financial advice.',50,{h:.22,color:'#a89672'}));
 return t=>{const q=t-29.1,k=out(q/1.1);lg.rotation.y=mix(1.1,0,k)+Math.sin(q*.6)*.03;lg.position.set(0,mix(.1,.2,k),mix(5,0,k));lg.sw(Math.exp(-Math.pow((q-1.1)*3,2)));ln.scale.x=Math.max(.001,4.3*io(seg(q,.6,1.3)));ln.position.set(0,-.32,0);c.position.set(0,-.95,0);c.op(out((q-.85)/.5));d.position.set(0,-1.55,0);d.op(out((q-1.1)/.5));look(mix(.8,0,k),.1,mix(17.5,19,out(q/3)),0,-.1,0);return{focus:cam.position.length()-.1,range:5,blur:18,sh:1,fade:1-seg(t,32.4,33.0)}}});
const BUR=[[2.2,0,1],[5.62,0,-1.5],[10.25,-.1,-1.2],[17.0,.6,-2.2],[27.78,0,.5],[30.1,0,0]];
// watermark, drawn after depth of field
import {ps} from './core.js';const WMK=label('XAUDISTRICT',60,{font:'Anton',ls:22,h:.26,color:'#f3e2bd'});WMK.material.depthTest=false;WMK.material.alphaTest=0;WMK.op(.13);ps.add(WMK);
function set(t){let F;for(const s of S){const on=t>=s.a&&t<s.b;s.g.visible=on;if(on){F=s.f(t);const d=s.b-t,e=t-s.a;if(s.b<29.1&&d<.1)cam.translateZ(-Math.pow(1-d/.1,2)*3.2);if(s.a>0&&e<.22)cam.translateZ((1-expo(e/.22))*2.2)}}cam.updateMatrixWorld();WMK.position.set(0,-4.55,-19).applyMatrix4(cam.matrixWorld);WMK.quaternion.copy(cam.quaternion);WMK.visible=t<29.1&&ps.userData.first;atmosphere(t,F.focus,BUR);shaft(t,F.sh??1);return F}
const C=document.querySelector('canvas');
const CUT=S.map(s=>s.b);window.draw=(t,n=0,q=.95)=>{if(!n){const b=BUR.some(([a])=>t>a-.05&&t<a+.45),c=CUT.some(a=>t>a-.12&&t<a+.2);n=b?9:c?6:2}const f=1/30*.5,ts=[...Array(n)].map((_,i)=>Math.max(0,t+(i/n-.5)*f));const s=S.find(s=>t>=s.a&&t<s.b);shoot(ts.map(x=>cl(x,s.a,s.b-1e-4)),set);return C.toDataURL('image/jpeg',q)};
window.ready=1;
