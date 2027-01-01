import * as T from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {FullScreenQuad} from 'three/addons/postprocessing/Pass.js';
export {T,RoundedBoxGeometry};
export function slab(w,h,d,s=5,rd=.06){const g=new RoundedBoxGeometry(w,h,d,s,rd),p=g.attributes.position,n=g.attributes.normal;for(let i=0;i<p.count;i++)if(n.getZ(i)>.97){const v=new T.Vector3(p.getX(i)/w*.45,p.getY(i)/h*1.0,1).normalize();n.setXYZ(i,v.x,v.y,v.z)}return g}
export const W=1080,H=1920;
export const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)), seg=(t,a,b)=>cl((t-a)/(b-a)), mix=(a,b,k)=>a+(b-a)*k;
export const out=x=>1-Math.pow(1-cl(x),4), expo=x=>x<=0?0:x>=1?1:1-Math.pow(2,-10*x), io=x=>{x=cl(x);return x<.5?8*x**4:1-Math.pow(-2*x+2,4)/2}, inn=x=>cl(x)**3;
let sd=7;export const rnd=()=>{sd=(sd*16807)%2147483647;return sd/2147483647}, seed=s=>{sd=s};
export const r=new T.WebGLRenderer({antialias:false,preserveDrawingBuffer:true,powerPreference:'high-performance'});
r.setSize(W,H);r.localClippingEnabled=true;r.toneMapping=T.NoToneMapping;document.body.append(r.domElement);
export const scene=new T.Scene();scene.background=new T.Color(0x000000);scene.fog=new T.FogExp2(0x030202,.018);
export const cam=new T.PerspectiveCamera(30,W/H,.3,120);
// softbox studio environment
{const e=new T.Scene();e.background=new T.Color(0x050403);const bx=(x,y,z,w,h,c,i)=>{const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({color:new T.Color(c).multiplyScalar(i),side:2}));m.position.set(x,y,z);m.lookAt(0,0,0);e.add(m)};
bx(0,9,5,16,2.2,0xfff0d8,9);bx(0,3.2,10,14,.7,0xffe2b0,5);bx(-10,2,3,2,12,0xffc98a,5);bx(10,1,4,1.2,12,0xfff4e4,6);bx(0,-7,7,14,1.4,0xb06a2c,2.2);bx(0,0,-10,20,3,0x8a5a2c,1.2);bx(5,6,9,3,2,0xffffff,7);
scene.environment=new T.PMREMGenerator(r).fromScene(e,.025).texture;}
const key=new T.DirectionalLight(0xffe6c0,1.6);key.position.set(-4,8,9);scene.add(key);const rim=new T.DirectionalLight(0xffb060,1.2);rim.position.set(6,3,-6);scene.add(rim);
// micro-brushed roughness
const nc=document.createElement('canvas');nc.width=nc.height=512;{const g=nc.getContext('2d'),d=g.createImageData(512,512);seed(3);let p=0;for(let y=0;y<512;y++){for(let x=0;x<512;x++){p=p*.9+(rnd()-.5)*.5;const v=150+p*70+(rnd()-.5)*22,i=(y*512+x)*4;d.data[i]=d.data[i+1]=d.data[i+2]=v;d.data[i+3]=255}}g.putImageData(d,0,0)}
const nt=new T.CanvasTexture(nc);nt.wrapS=nt.wrapT=T.RepeatWrapping;nt.repeat.set(.35,.35);
export const M={gold:(o={})=>new T.MeshStandardMaterial({color:new T.Color(1,.66,.27),metalness:1,roughness:.42,roughnessMap:nt,envMapIntensity:1.25,...o}),
ivory:(o={})=>new T.MeshStandardMaterial({color:new T.Color(.86,.79,.67),metalness:.1,roughness:.5,envMapIntensity:.75,emissive:new T.Color(.20,.172,.13),...o}),
dark:(o={})=>new T.MeshStandardMaterial({color:new T.Color(.05,.043,.037),metalness:.9,roughness:.45,roughnessMap:nt,envMapIntensity:1,...o}),
red:(o={})=>new T.MeshStandardMaterial({color:new T.Color(.42,.035,.03),metalness:.85,roughness:.42,roughnessMap:nt,envMapIntensity:1.5,...o}),
glass:(c,op)=>new T.MeshBasicMaterial({color:c,transparent:true,opacity:op,depthWrite:false,side:2,blending:T.AdditiveBlending})};
// extruded type
let font;export const loadFont=async()=>{font=opentype.parse(await(await fetch('anton.ttf')).arrayBuffer());await document.fonts.load('40px Anton');await document.fonts.load('40px IB')};
const gc={};
function geo(s,h,dep,ls=0){const k=[s,h,dep,ls].join('|');if(gc[k])return gc[k];const sz=h/(font.tables.os2.sCapHeight/font.unitsPerEm),sp=new T.ShapePath();let x=0;
for(const ch of s){const g=font.charToGlyph(ch);for(const c of g.getPath(x,0,sz).commands){if(c.type=='M')sp.moveTo(c.x,-c.y);if(c.type=='L')sp.lineTo(c.x,-c.y);if(c.type=='Q')sp.quadraticCurveTo(c.x1,-c.y1,c.x,-c.y);if(c.type=='C')sp.bezierCurveTo(c.x1,-c.y1,c.x2,-c.y2,c.x,-c.y)}x+=g.advanceWidth/font.unitsPerEm*sz+ls*h}
const b=h*.018,g=new T.ExtrudeGeometry(sp.toShapes(false),{depth:dep*h,bevelEnabled:true,bevelSize:b,bevelThickness:b*1.3,bevelSegments:3,curveSegments:8});
g.computeBoundingBox();const w=x-ls*h;g.translate(-w/2,0,-dep*h);const p=g.attributes.position,n=g.attributes.normal;
for(let i=0;i<p.count;i++)if(n.getZ(i)>.97){const v=new T.Vector3((p.getX(i)/w)*.35,((p.getY(i)/h)-.5)*.95,1).normalize();n.setXYZ(i,v.x,v.y,v.z)}
g.userData.w=w;return gc[k]=g}
// word: masked rise, world-space clip plane on its baseline
export function word(s,h,mat='gold',{dep=.16,ls=.02,maxW=0}={}){let g=geo(s,h,dep,ls);if(maxW&&g.userData.w>maxW){h*=maxW/g.userData.w;g=geo(s,h,dep,ls)}
const m=typeof mat=='string'?M[mat]():mat,o=new T.Mesh(g,m);o.w=g.userData.w;o.h=h;o.castShadow=false;const pl=new T.Plane(new T.Vector3(0,1,0),0);
o.rise=(t,t0,x,y,z=0,d=.5)=>{const k=expo((t-t0)/d);o.visible=t>=t0;m.clippingPlanes=k<1?[pl]:null;m.needsUpdate=false;pl.constant=-(y-h*.04);o.position.set(x,y-(1-k)*h*1.15,z)};
m.clippingPlanes=[pl];return o}
export function label(s,px,{font='IB',color='#e9dcc2',ls=0,h=.3}={}){const c=document.createElement('canvas'),g=c.getContext('2d');g.font=`${px}px ${font}`;g.letterSpacing=ls+'px';const w=Math.ceil(g.measureText(s).width)+20;c.width=w;c.height=Math.ceil(px*1.4);g.font=`${px}px ${font}`;g.letterSpacing=ls+'px';g.textBaseline='middle';g.fillStyle=color;g.fillText(s,10,c.height*.52);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;const m=new T.Mesh(new T.PlaneGeometry(h*w/c.height,h),new T.MeshBasicMaterial({map:t,transparent:true,depthWrite:true,alphaTest:.03,fog:false}));m.w=h*w/c.height;m.op=v=>{m.material.opacity=v;m.visible=v>.003};return m}
// atmosphere
export const ps=new T.Scene();const pv=`attribute float s;attribute float a;uniform float foc;varying float v;varying float b;varying float zz;void main(){vec4 m=modelViewMatrix*vec4(position,1.);float d=-m.z;zz=d;b=clamp(abs(d-foc)/9.,0.,1.);gl_PointSize=(s*(1.+b*7.))*900./d/20.;v=a/(1.+b*b*22.);gl_Position=projectionMatrix*m;}`,pf=`uniform vec3 c;uniform float kk,zn,zf;uniform sampler2D dp;varying float v;varying float b;varying float zz;void main(){float q=texture2D(dp,gl_FragCoord.xy/vec2(1080.,1920.)).x*2.-1.;if(2.*zn*zf/(zf+zn-q*(zf-zn))<zz-.05)discard;float r=length(gl_PointCoord-.5)*2.;if(r>1.)discard;float k=mix(exp(-r*r*5.),smoothstep(1.,.82,r)*(.65+.35*r),b);gl_FragColor=vec4(c*k*v*kk,1.);}`;
export function points(n,box,sz){const p=new Float32Array(n*3),s=new Float32Array(n),a=new Float32Array(n),b=[];for(let i=0;i<n;i++){b.push([(rnd()-.5)*box[0],(rnd()-.5)*box[1],(rnd()-.5)*box[2],rnd()*6.28,.15+rnd()*.5]);s[i]=sz*(.5+rnd()*1.6);a[i]=.16+rnd()*rnd()*1.1}const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(p,3));g.setAttribute('s',new T.BufferAttribute(s,1));g.setAttribute('a',new T.BufferAttribute(a,1));
const m=new T.ShaderMaterial({uniforms:{foc:{value:20},kk:{value:1},zn:{value:.3},zf:{value:120},dp:{value:null},c:{value:new T.Color(1.5,.92,.4)}},vertexShader:pv,fragmentShader:pf,transparent:true,depthWrite:false,blending:T.AdditiveBlending});const o=new T.Points(g,m);o.frustumCulled=false;o.b=b;o.p=p;return o}
const dust=points(420,[16,20,26],1.5);ps.add(dust);
const bur=points(500,[1,1,1],1.9);ps.add(bur);bur.visible=false;seed(91);bur.b.forEach(b=>{const th=rnd()*6.28,u=rnd()*2-1,q=Math.sqrt(1-u*u),v=3+rnd()*rnd()*17;b[0]=q*Math.cos(th)*v;b[1]=u*v*.9;b[2]=q*Math.sin(th)*v*.8});
export function atmosphere(t,f,bursts){dust.b.forEach((b,i)=>{dust.p[i*3]=b[0]+Math.sin(t*b[4]+b[3])*.5;dust.p[i*3+1]=((b[1]+t*b[4]*.7+10+40)%20)-10;dust.p[i*3+2]=b[2]+Math.cos(t*b[4]*.7+b[3])*.4-3});dust.geometry.attributes.position.needsUpdate=true;dust.material.uniforms.foc.value=f;
bur.visible=false;for(const[q,x,y]of bursts){const d=t-q;if(d>0&&d<1.5){bur.visible=true;const k=1-Math.exp(-d*3.2);bur.b.forEach((b,i)=>{bur.p[i*3]=x+b[0]*k*.5;bur.p[i*3+1]=y+b[1]*k*.5-d*d*.8;bur.p[i*3+2]=b[2]*k*.5});bur.geometry.attributes.position.needsUpdate=true;bur.material.uniforms.foc.value=f;bur.material.uniforms.c.value.setRGB(2.6,1.5,.6).multiplyScalar(Math.pow(1-d/1.5,1.6))}}}
// volumetric shafts
const sm=new T.ShaderMaterial({uniforms:{t:{value:0},k:{value:1}},transparent:true,depthWrite:false,blending:T.AdditiveBlending,vertexShader:`varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,fragmentShader:`uniform float t,k;varying vec2 u;float h(float x){return fract(sin(x*91.3)*4375.5);}float n(float x){float i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(h(i),h(i+1.),f);}void main(){vec2 p=u-vec2(.22,1.12);float a=atan(p.x,-p.y),d=length(p);float s=pow(n(a*9.+t*.12)*.6+n(a*23.-t*.2)*.4,2.2);float e=smoothstep(1.35,.1,d)*smoothstep(-.75,-.05,a)*smoothstep(1.1,.35,a);float g=exp(-pow(length((u-vec2(.5,.52))*vec2(1.,1.25))*2.6,2.));gl_FragColor=vec4(vec3(1.,.62,.27)*(s*e*.07+g*.009)*k,1.);}`});
const sh=new T.Mesh(new T.PlaneGeometry(34,40),sm);sh.position.z=-16;scene.add(sh);export const shaft=(t,k=1)=>{sm.uniforms.t.value=t;sm.uniforms.k.value=k};
// post
const rt=(o={})=>new T.WebGLRenderTarget(W,H,{type:T.HalfFloatType,...o});
const A=rt({samples:4,depthTexture:new T.DepthTexture(W,H,T.UnsignedIntType)}),acc=rt(),D=rt(),out2=rt();
const V=`varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}`;
const add=new FullScreenQuad(new T.ShaderMaterial({uniforms:{a:{value:null},k:{value:1}},vertexShader:V,fragmentShader:`uniform sampler2D a;uniform float k;varying vec2 u;void main(){gl_FragColor=vec4(min(texture2D(a,u).rgb,vec3(12.))*k,1.);}`,blending:T.AdditiveBlending,depthTest:false,depthWrite:false,transparent:true}));
const dof=new FullScreenQuad(new T.ShaderMaterial({uniforms:{a:{value:acc.texture},d:{value:A.depthTexture},f:{value:20},rg:{value:8},mx:{value:20},n:{value:.3},fr:{value:120}},vertexShader:V,fragmentShader:`uniform sampler2D a,d;uniform float f,rg,mx,n,fr;varying vec2 u;float z(vec2 p){float q=texture2D(d,p).x*2.-1.;return 2.*n*fr/(fr+n-q*(fr-n));}float co(float q){return clamp((abs(q-f)-1.2)/rg,0.,1.)*mx;}void main(){float c0=co(z(u));vec3 s=texture2D(a,u).rgb;float w=1.;if(mx>.5){for(int i=1;i<30;i++){float r=sqrt(float(i)/30.)*mx,t=float(i)*2.39996;vec2 p=u+vec2(cos(t),sin(t))*r/vec2(1080.,1920.);float zz=z(p),c=co(zz);if(zz>f)c=min(c,max(c0,.0)*1.2);float k=smoothstep(r-1.5,r+1.5,c);vec3 q=texture2D(a,p).rgb;k*=1.+dot(q,vec3(.3))*.6;s+=q*k;w+=k;}}gl_FragColor=vec4(s/w,1.);}`}));
const bloom=new UnrealBloomPass(new T.Vector2(W/2,H/2),.20,.7,.9);
const fin=new FullScreenQuad(new T.ShaderMaterial({uniforms:{a:{value:null},t:{value:0},fade:{value:1},fl:{value:0}},vertexShader:V,fragmentShader:`uniform sampler2D a;uniform float t,fade,fl;varying vec2 u;float h(vec2 p){return fract(sin(dot(p,vec2(12.98,78.23))+t*7.13)*43758.5);}vec3 ac(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}void main(){vec2 q=u-.5;float e=dot(q,q);vec3 c=vec3(texture2D(a,u+q*e*.004).r,texture2D(a,u).g,texture2D(a,u-q*e*.004).b);c+=vec3(1.,.7,.35)*fl;c*=1.-e*.95;c=ac(c*.92);c=pow(c,vec3(1./2.2));float l=dot(c,vec3(.33));c+=(h(u*vec2(1080.,1920.))-.5)*.032*(1.-l*.6);gl_FragColor=vec4(c*fade,1.);}`}));
export function shoot(ts,set,o){const k=ts.length;r.autoClear=true;r.setRenderTarget(acc);r.setClearColor(0,1);r.clear();let F;for(const t of ts){F=set(t);r.setRenderTarget(A);r.clear();r.render(scene,cam);r.autoClear=false;add.material.uniforms.a.value=A.texture;add.material.uniforms.k.value=1/k;r.setRenderTarget(acc);add.render(r);r.autoClear=true}
Object.assign(dof.material.uniforms.f,{value:F.focus});dof.material.uniforms.rg.value=F.range??8;dof.material.uniforms.mx.value=F.blur??20;r.setRenderTarget(D);dof.render(r);r.autoClear=false;let fi=true;for(const t of ts){ps.userData.first=fi;fi=false;set(t);for(const o of [dust,bur]){o.material.depthTest=false;o.material.uniforms.kk.value=1/k;o.material.uniforms.dp.value=A.depthTexture}r.render(ps,cam)}bloom.render(r,out2,D,0,false);r.autoClear=true;const f=fin.material.uniforms;f.a.value=D.texture;f.t.value=ts[0]%3;f.fade.value=F.fade??1;f.fl.value=F.flash??0;r.setRenderTarget(null);fin.render(r)}
