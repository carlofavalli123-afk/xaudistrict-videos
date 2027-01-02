import numpy as np,wave
from scipy.signal import butter,sosfilt,fftconvolve
SR=44100;D=33.4;N=int(SR*D);rg=np.random.default_rng(5);dry=np.zeros((N,2));wet=np.zeros((N,2))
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

for a,b,ch,g in[(0,3.9,(40,52),.34),(3.8,6.5,(40,52,59),.36),(6.4,11.3,(36,48,55,59),.42),(11.2,12.4,(35,47,54),.44),(12.3,13.7,(40,52,55,59),.4),(13.6,21.1,(36,52,55,60,64),.42),(21.0,24.3,(38,50,57,62),.46),(24.2,26.8,(35,51,54,59),.48),(26.7,29.1,(36,48,55,60,64),.52)]:add(strings(ch,b-a+.4,720+a*30),a,g,0,.5)
B=60/100;t=3.9;k=0
QUIET=[(11.25,12.4),(25.9,26.6)];qq=lambda x:any(a<=x<b for a,b in QUIET)
while t<29.0:
    rt=[40,40,36,36,40,36,38,35][min(7,int(t/4))];lv=.10+.0075*t
    for j in range(4):
        tt=t+j*B/4
        if tt<29.0 and not qq(tt):add(stac(rt+24+[0,7,12,15][j],lv),tt,lv*(1.3 if j==0 else .85),.35*(-1)**j,.35)
    if t>6.5 and k%2==0 and not qq(t):add(drum(),t,.32+.007*t,0,.25)
    if t>13.7 and k%2==1 and not qq(t):add(drum(),t+B*.5,.28,0,.25)
    if t>13.7:
        for j in(0,.5):
            if not qq(t+j*B):add(F(rg.standard_normal(2600),6000,'high')*np.exp(-np.arange(2600)/SR*70),t+j*B,.07,.3,.2)
    t+=B;k+=1
for h,g in((.02,.5),(2.2,1),(2.9,.6),(5.6,1),(6.58,.6),(7.75,.5),(10.25,1),(11.56,1.1),(12.9,.8),(13.78,.6),(14.2,.5),(15.55,.6),(17.0,.7),(18.2,.6),(19.6,.6),(21.2,.7),(22.35,.6),(23.2,.6),(25.95,.9),(27.76,.8),(29.3,.9),(30.2,1.1)):add(impact(g),h,g*.6,0,.35)
for c in(2.25,3.9,4.9,6.5,7.5,9.2,11.3,12.4,13.7,15.45,18.1,21.1,24.3,26.8,29.1):add(whoosh(.5),c-.4,.28,rg.uniform(-.4,.4),.4)
for h,f in((1.0,1700),(2.9,2300),(5.6,1900),(12.9,1600),(17.0,2200),(18.3,2000),(27.8,1850),(30.2,1500),(30.25,2260),(31.5,2480)):add(shing(f),h,.19,rg.uniform(-.3,.3),.9)
for i in range(30):add(tick(900+rg.uniform(0,700)),.4+i*.06,.12,rg.uniform(-.7,.7),.5)
for i in range(24):add(tick(700+rg.uniform(0,900)),9.5+i*.06,.12,rg.uniform(-.7,.7),.5)
for i in range(24):add(tick(800+rg.uniform(0,900)),15.6+i*.065,.10,rg.uniform(-.7,.7),.5)
x=rg.standard_normal(int(.9*SR));add(F(x,[1800,9000],'band')*np.exp(-np.arange(len(x))/SR*7),10.24,.45,0,.6)
for a,b in((1.2,2.2),(4.6,5.58),(9.8,10.25),(28.0,29.1)):
    d=b-a;x=T(d);add(F(rg.standard_normal(len(x)),1200,'high')*(x/d)**3*.3+np.sin(2*np.pi*np.cumsum(120*2**(x/d*2))/SR)*(x/d)**2*.10,a,.5,0,.4)
add(strings((40,52,59,64,67,71),4.3,2200,.2),29.1,.6,0,.7)
ir=rg.standard_normal((int(2.6*SR),2))*np.exp(-np.arange(int(2.6*SR))/SR*2.5)[:,None];ir=np.stack([F(ir[:,i],[180,5200],'band') for i in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
W=np.stack([fftconvolve(wet[:,i],ir[:,i])[:N] for i in(0,1)],1)
m=np.tanh((dry+W*.75)*.9);m/=abs(m).max()/.89;e=np.ones(N);i=int(32.3*SR);e[i:]=np.linspace(1,0,N-i)**1.6;m*=e[:,None]
w=wave.open('score.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((m*32767).astype('<i2').tobytes())
