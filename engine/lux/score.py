import numpy as np,wave
from scipy.signal import butter,sosfilt,fftconvolve
SR=44100;D=33.;N=int(SR*D);rg=np.random.default_rng(5);dry=np.zeros((N,2));wet=np.zeros((N,2))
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
# beds: D minor, tension building
for a,b,ch,g in[(0,2.5,(38,50),.30),(3.2,7.6,(38,50,57),.3),(7.5,11.7,(34,50,53,58),.36),(11.6,15.1,(31,50,55,58),.42),(15,17.8,(33,49,52,57),.44),(17.6,22.1,(38,50,53,57,62),.46),(22,25.9,(34,53,58,62,65),.52),(25.8,28.5,(33,49,57,61,64),.58)]:add(strings(ch,b-a+.4,700+a*38),a,g,0,.5)
B=60/104;t=3.52;k=0
while t<28.3:
    if not 10.55<t<11.6:
        lv=.10+.011*(t-3.5);rt=[38,38,34,31,33,38,34,33][min(7,int((t-3.5)/3.2))]
        for j in range(4):
            tt=t+j*B/4
            if tt<28.3 and not 10.55<tt<11.6:add(stac(rt+24+[0,7,12,7][j],lv),tt,lv*(1.35 if j==0 else .9),.35*(-1)**j,.35)
        if t>11.5 and k%2==0:add(drum(),t,.34+.012*(t-11.5),0,.25)
        if t>17.5 and k%2==1:add(drum(),t+B*.5,.28,0,.25)
        if t>11.5:
            for j in(0,.5):add(F(rg.standard_normal(2600),6000,'high')*np.exp(-np.arange(2600)/SR*70),t+j*B,.07,.3,.2)
    t+=B;k+=1
for h,g in((.02,.35),(2.44,1),(5.84,.4),(7.55,.55),(8.45,.5),(10.72,.75),(11.92,.9),(16.42,.9),(18.1,.7),(18.42,.7),(19.0,1),(22.05,.45),(24.0,.5),(26.28,1),(27.55,.7),(28.5,1.05)):add(impact(g),h,g*.62,0,.35)
for c in(2.35,3.24,4.5,7.5,10.66,11.62,15.0,17.6,22.0,23.95,25.8,28.4):add(whoosh(.55),c-.42,.30,rg.uniform(-.4,.4),.4)
for h,f in((1.5,1500),(3.68,1900),(5.86,2100),(14.0,1700),(16.44,2200),(19.02,2000),(26.3,1600),(29.6,1850),(30.0,2480)):add(shing(f),h,.20,rg.uniform(-.3,.3),.9)
for i in range(0,67,3):
    from math import acos
    x=i/67;q=(x/8)**.25 if x<.5 else 1-((1-x)*2)**.25/2;add(tick(1800+i*14),7.45+1.05*q,.13,.2,.2)
for i in range(0,34,3):add(tick(2800-i*30),15.6+.8*i/34,.13,-.2,.2)
for a,b in((1.5,2.42),(10.9,11.9),(17.9,19.0),(27.5,28.5)):
    d=b-a;x=T(d);add(F(rg.standard_normal(len(x)),1200,'high')*(x/d)**3*.3+np.sin(2*np.pi*np.cumsum(120*2**(x/d*2))/SR)*(x/d)**2*.10,a,.5,0,.4)
add(strings((38,50,57,62,66,69),4.4,2400,.15),28.45,.62,0,.7)
ir=rg.standard_normal((int(2.6*SR),2))*np.exp(-np.arange(int(2.6*SR))/SR*2.5)[:,None];ir=np.stack([F(ir[:,i],[180,5200],'band') for i in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
W=np.stack([fftconvolve(wet[:,i],ir[:,i])[:N] for i in(0,1)],1)
m=np.tanh((dry+W*.75)*.9);m/=abs(m).max()/.89;e=np.ones(N);i=int(31.3*SR);e[i:]=np.linspace(1,0,N-i)**1.6;m*=e[:,None]
w=wave.open('score.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((m*32767).astype('<i2').tobytes())
