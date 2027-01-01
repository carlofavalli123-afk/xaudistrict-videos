import numpy as np,wave
from scipy.signal import butter,sosfilt,fftconvolve
SR=44100;D=44.6;N=int(SR*D);rg=np.random.default_rng(5);dry=np.zeros((N,2));wet=np.zeros((N,2))
nf=lambda m:440*2**((m-69)/12);T=lambda d:np.arange(int(d*SR))/SR
def F(x,f,k,o=2):return sosfilt(butter(o,f,k,fs=SR,output='sos'),x)
def add(s,t,g=1,p=0,w=.3):
    i=int(max(0,t)*SR);s=s[:max(0,N-i)];a=np.stack([s*min(1,1-p),s*min(1,1+p)],1)*g;dry[i:i+len(s)]+=a;wet[i:i+len(s)]+=a*w
def impact(big=1):
    t=T(2.6);f=31+75*np.exp(-t*17);s=np.tanh(2.4*np.sin(2*np.pi*np.cumsum(f)/SR))*np.exp(-t*(2.2 if big>.8 else 4));n=F(rg.standard_normal(len(t)),[90,900],'band')*np.exp(-t*9)*1.6;c=F(rg.standard_normal(len(t)),2500,'high')*np.exp(-t*26)*.25;return s+n+c
def whoosh(d=.6):
    t=T(d);e=np.sin(np.pi*(t/d)**2.2)**2;n=rg.standard_normal(len(t));o=np.zeros(len(t))
    for a,b,c in((250,700,0),(700,2200,.4),(2200,7000,.7)):o+=F(n,[a,b],'band')*np.clip(1-abs(t/d-c)*1.6,0,1)
    return o*e*1.1
def shing(f=1900,d=2.2):
    t=T(d);return sum(np.sin(2*np.pi*f*r*t+rg.uniform(0,6))*np.exp(-t*(2+i*.9))/(1+i*.5) for i,r in enumerate((1,1.504,2.13,2.76,3.61,4.53)))*np.minimum(1,t/.004)*.22
def tick(f=2600):t=T(.05);return(np.sin(2*np.pi*f*t)*.6+F(rg.standard_normal(len(t)),4000,'high')*.5)*np.exp(-t*130)
def strings(ms,d,br=1100,a=.5):
    t=T(d);s=np.zeros(len(t))
    for m in ms:
        for c in(-.09,-.03,.04,.1):ph=rg.uniform();v=1+.0016*np.sin(2*np.pi*5.1*t+ph*6);s+=2*((np.cumsum(nf(m+c)*v)/SR+ph)%1)-1
    return F(s/len(ms)/4,br,'low')*np.minimum(1,t/a)*np.minimum(1,(d-t)/.45)
def stac(m,g=1):t=T(.3);f=nf(m);s=sum(2*((f*(1+c)*t+rg.uniform())%1)-1 for c in(-.003,.003,0))/3;return F(s,1700+900*g,'low')*np.exp(-t*13)*np.minimum(1,t/.006)
def drum():t=T(.8);f=52+60*np.exp(-t*28);return np.tanh(1.8*np.sin(2*np.pi*np.cumsum(f)/SR))*np.exp(-t*6)+F(rg.standard_normal(len(t)),[150,1200],'band')*np.exp(-t*28)*.8

for a,b,ch,g in[(0,3.3,(38,50),.34),(3.2,7.1,(38,50,57),.34),(7.0,9.1,(34,46,53),.42),(9.0,11.3,(41,53,57,60,65),.5),(12.3,18.7,(38,50,53,57),.34),(18.6,20.1,(33,45,52),.42),(20.0,26.9,(34,50,53,58,62),.42),(26.8,28.8,(33,49,57,61),.5),(28.7,33.2,(38,50,57,62,66),.56),(33.1,36.4,(43,55,59,62,67),.54),(36.3,38.3,(33,49,57,61,64),.58)]:add(strings(ch,b-a+.4,720+a*26),a,g,0,.5)
B=60/96;t=3.28;k=0
QUIET=[(8.15,9.05),(11.2,12.35),(18.6,20.05),(36.3,38.25)];qq=lambda x:any(a<=x<b for a,b in QUIET)
while t<38.2:
    rt=[38,34,41,33,38,38,34,33,38,43][min(9,int(t/4))];lv=.10+.0062*t
    for j in range(4):
        tt=t+j*B/4
        if tt<38.2 and not qq(tt):add(stac(rt+24+[0,7,12,15 if rt not in(38,43) or t<28 else 16][j],lv),tt,lv*(1.3 if j==0 else .85),.35*(-1)**j,.35)
    if t>9 and k%2==0 and not qq(t):add(drum(),t,.32+.006*t,0,.25)
    if t>20 and k%2==1 and not qq(t):add(drum(),t+B*.5,.28,0,.25)
    if t>20:
        for j in(0,.5):
            if not qq(t+j*B):add(F(rg.standard_normal(2600),6000,'high')*np.exp(-np.arange(2600)/SR*70),t+j*B,.07,.3,.2)
    t+=B;k+=1
for h,g in((.02,.5),(2.4,1),(4.08,.55),(5.55,.4),(7.64,1),(8.5,1),(9.85,.6),(11.36,.85),(13.28,.7),(18.8,.9),(19.14,.55),(20.7,.75),(23.1,.7),(25.25,.7),(26.92,.8),(27.9,.95),(28.95,.9),(30.64,.6),(31.52,.7),(32.0,.9),(33.3,.5),(34.1,.5),(37.2,.8),(39.0,1.1)):add(impact(g),h,g*.6,0,.35)
for c in(3.26,5.5,7.06,8.2,9.08,11.24,12.34,14.02,16.25,18.68,20.06,21.5,24.3,26.84,28.74,33.1,34.0,36.36,38.2,38.98):add(whoosh(.5),c-.4,.28,rg.uniform(-.4,.4),.4)
for h,f in((2.42,1700),(3.86,2300),(9.9,1900),(12.74,1600),(23.12,2200),(29.6,1850),(32.05,2050),(37.3,1700),(39.02,1500),(39.05,2260),(40.7,2480)):add(shing(f),h,.19,rg.uniform(-.3,.3),.9)
for i in range(26):add(tick(900+rg.uniform(0,700)),5.5+i*.045,.16,rg.uniform(-.7,.7),.5)
for i in range(40):add(tick(700+rg.uniform(0,900)),14.1+i*.03,.10,rg.uniform(-.7,.7),.5)
x=rg.standard_normal(int(.9*SR));add(F(x,[1800,9000],'band')*np.exp(-np.arange(len(x))/SR*7),7.63,.45,0,.6)
for i in range(16):add(shing(2600+rg.uniform(-700,1600),.35),7.64+rg.uniform(0,.35),.09,rg.uniform(-.8,.8),.6)
for a,b in((1.3,2.38),(6.9,7.62),(17.6,18.75),(27.7,28.8),(37.5,39.0)):
    d=b-a;x=T(d);add(F(rg.standard_normal(len(x)),1200,'high')*(x/d)**3*.3+np.sin(2*np.pi*np.cumsum(120*2**(x/d*2))/SR)*(x/d)**2*.10,a,.5,0,.4)
add(strings((38,50,57,62,66,69),6.2,2200,.2),38.2,.6,0,.7)
ir=rg.standard_normal((int(2.6*SR),2))*np.exp(-np.arange(int(2.6*SR))/SR*2.5)[:,None];ir=np.stack([F(ir[:,i],[180,5200],'band') for i in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
W=np.stack([fftconvolve(wet[:,i],ir[:,i])[:N] for i in(0,1)],1)
m=np.tanh((dry+W*.75)*.9);m/=abs(m).max()/.89;e=np.ones(N);i=int(42.6*SR);e[i:]=np.linspace(1,0,N-i)**1.6;m*=e[:,None]
w=wave.open('score.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((m*32767).astype('<i2').tobytes())
