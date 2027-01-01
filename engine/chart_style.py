import sys,os,math,random,subprocess
import numpy as np, cv2, cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont
import render as R
from render import W,H,clip,eo,eback,rrect,FONT
DUR=32.0; END=28.55
UP=(22,214,150); DN=(255,61,87); GOLD=(255,205,60); WH=(245,247,250); GR=(140,150,165); BLK=(8,10,14)
C=lambda c,a=1:(c[0]/255,c[1]/255,c[2]/255,a)
_c={}
def spr(s,size,color,st=0,w=900):
    k=(s,size,color,st,w)
    if k not in _c:
        f=ImageFont.truetype(FONT,size); f.set_variation_by_axes([w])
        l,t,r,b=f.getbbox(s,stroke_width=st); im=Image.new("RGBA",(r-l+8,b-t+8),(0,0,0,0))
        ImageDraw.Draw(im).text((4-l,4-t),s,font=f,fill=color+(255,),stroke_width=st,stroke_fill=BLK+(255,))
        a=np.array(im).astype(np.float32); al=a[...,3:]/255; g=np.concatenate([a[...,2:3]*al,a[...,1:2]*al,a[...,:1]*al,a[...,3:]],2).astype(np.uint8)
        h,wd=g.shape[:2]; _c[k]=(cairo.ImageSurface.create_for_data(bytearray(g.tobytes()),cairo.FORMAT_ARGB32,wd,h,wd*4),wd,h,-t+4)
    return _c[k]
def tx(c,s,size,color,x,y,a=1,sc=1,anchor="c",st=0,w=900):
    if a<=.003: return
    sf,wd,h,_=spr(s,size,color,st,w); c.save(); c.translate(x,y); c.scale(sc,sc)
    c.set_source_surface(sf,{"c":-wd/2,"l":0,"r":-wd}[anchor],-h/2); c.paint_with_alpha(clip(a)); c.restore()
def box(c,x,y,w,h,r,col,a,line=None,lw=4):
    rrect(c,x,y,w,h,r); c.set_source_rgba(*C(col,a)); c.fill_preserve()
    if line: c.set_source_rgba(*C(line,min(1,a*1.6))); c.set_line_width(lw); c.stroke()
    c.new_path()
def pill(c,s,x,y,col,a=1,sc=1,size=40,fg=BLK):
    wd=spr(s,size,fg)[1]; c.save(); c.translate(x,y); c.scale(sc,sc); box(c,-wd/2-24,-38,wd+48,76,18,col,a); c.restore(); tx(c,s,size,fg,x,y,a,sc)
# ---- price paths, in units of risk (R) ----
def path(pts,seed,vol):
    rr=random.Random(seed); out=[]; p=pts[0][1]
    for (i0,v0),(i1,v1) in zip(pts,pts[1:]):
        for i in range(i0,i1):
            q=v0+(v1-v0)*(i+1-i0)/(i1-i0)+(rr.uniform(-vol,vol) if i+1<i1 else 0); out.append((p,q,max(p,q)+rr.uniform(.02,vol*.8),min(p,q)-rr.uniform(.02,vol*.8))); p=q
    return out
P0=path([(0,1.5),(5,1.9),(16,-1.7)],3,.22)
P1=path([(0,-.5),(6,-.15),(10,0),(15,-.35),(20,.28),(23,.5),(27,.35),(35,2.0)],5,.13)
P2=path([(0,-.6),(8,0),(13,.45),(16,.3),(24,2.05)],9,.13)
P3=path([(0,.6),(7,0),(12,-.95),(15,-.8),(22,-2.2)],11,.13)
def candles(c,P,n,ym,a=1,cw=34,gap=46,xr=760,dim=None):
    sh=max(0,n*gap-(xr-60))
    for i,(o,q,hi,lo) in enumerate(P):
        k=clip(n-i)
        if k<=0: break
        x=60+i*gap-sh
        if x<-60: continue
        cl=o+(q-o)*k; col=UP if cl>=o else DN; al=a*(.25 if dim is not None and i>=dim else 1)
        c.set_source_rgba(*C(col,al)); c.set_line_width(4); c.move_to(x+cw/2,ym(max(o,cl)+(hi-max(o,q))*k)); c.line_to(x+cw/2,ym(min(o,cl)-(min(o,q)-lo)*k)); c.stroke()
        y0,y1=ym(max(o,cl)),ym(min(o,cl)); rrect(c,x,y0,cw,max(5,y1-y0),4); c.fill()
    i=min(int(n),len(P)-1); o,q=P[i][:2]; cur=o+(q-o)*clip(n-i) if n<len(P) else q
    return cur,60+min(n,len(P))*gap-sh
def live(c,v,ym,a=1):
    y=ym(v); c.set_source_rgba(*C(GOLD,.8*a)); c.set_line_width(3); c.set_dash([10,10]); c.move_to(0,y); c.line_to(W,y); c.stroke(); c.set_dash([])
def zone(c,x,v0,v1,ym,col,lab,a=1,x2=1010):
    y0,y1=sorted((ym(v0),ym(v1)))
    if y1-y0<2: return
    c.rectangle(x,y0,x2-x,y1-y0); c.set_source_rgba(*C(col,.20*a)); c.fill()
    y=ym(v1); c.set_source_rgba(*C(col,a)); c.set_line_width(5); c.move_to(x,y); c.line_to(x2,y); c.stroke()
    if lab: pill(c,lab,x2-20-spr(lab,40,BLK)[1]/2-24,y,col,a)
def gauge(c,v,a,col,t0,t):
    if a<=0: return
    box(c,70,215,940,215,32,(20,24,32),.94*a,(60,68,82),3)
    tx(c,"WIN RATE TO BREAK EVEN",34,GR,110,265,a,anchor="l",w=700); tx(c,f"{round(v)}%",118,col,970,330,a,1+.12*clip(1-(t-t0)/.25) if t>=t0 else 1,anchor="r")
    box(c,110,368,560,34,17,(48,55,68),a); box(c,110,368,max(34,560*v/100),34,17,col,a)
# ---- word captions ----
Q=[[("YOU",0),("THINK",.16)],[("YOU NEED",.4),("TO WIN",.64)],[("MOST OF",1.04),("YOUR",1.4),("TRADES?",1.52)],[("WRONG.",2.4,DN)],[("LOOK AT",3.28),("THE",3.52),("MATH.",3.68)],
[("RISK",4.56),("$1",4.96,DN)],[("TO MAKE",5.52),("$0.50",5.84,UP)],[("YOU NEED",6.96),("TO WIN",7.24)],[("67%",7.6,DN),("OF THE",8.68),("TIME",8.88)],[("JUST TO",9.36),("BREAK",9.68),("EVEN.",9.92)],[("DAMN.",10.72,DN)],
[("NOW",11.68),("FLIP",11.92),("IT.",12.16)],[("RISK",12.8),("$1",13.12,DN)],[("TO MAKE",13.76),("$2",14.24,UP)],[("BREAK",15.04),("EVEN",15.28)],[("DROPS",15.6),("TO",15.96),("33%",16.16,UP)],
[("YOU CAN",17.68),("LOSE",17.92,DN)],[("2 TRADES",18.16),("OUT OF 3",18.72)],[("AND STILL",19.36),("BE",19.84),("FLAT",20.0)],[("BEFORE",20.64),("COSTS.",21.12)],
[("SO STOP",22.08),("CUTTING",22.56,DN)],[("YOUR",22.88),("WINNERS",22.96),("EARLY.",23.36)],[("STOP",24.08),("MOVING",24.48,DN)],[("YOUR",24.76),("STOP",24.88),("LOSS.",25.2)],
[("FIX",25.92),("THE",26.2),("RATIO,",26.32,UP)],[("NOT",27.2),("YOUR",27.44),("EGO.",27.6,DN)]]
def caps(c,t):
    for i,q in enumerate(Q):
        e=Q[i+1][0][1] if i+1<len(Q) else END
        if not q[0][1]<=t<e: continue
        size=128 if len(q)>1 else 190; sp=30
        ws=[spr(w[0],size,WH,12)[1] for w in q]; lines=[[]]; cur=0
        for w,x in zip(q,ws):
            if lines[-1] and cur+sp+x>930: lines.append([]); cur=0
            lines[-1].append((w,x)); cur+=x+sp
        act=max(j for j,w in enumerate(q) if w[1]<=t); pp=.82+.18*eback((t-q[0][1])/.16); j=0
        for li,L in enumerate(lines):
            tot=sum(x for _,x in L)+sp*(len(L)-1); k=min(1,930/tot)*pp; x=W/2-tot*k/2; y=1440+(li-(len(lines)-1)/2)*size*1.12
            for w,wd in L:
                on=j==act; colr=w[2] if len(w)>2 and w[1]<=t else (GOLD if on else WH)
                s2=k*(1+.10*clip(1-(t-w[1])/.16) if on else 1); tx(c,w[0],size,colr,x+wd*k/2,y,1 if w[1]<=t else .45,s2,st=12); x+=(wd+sp)*k; j+=1
def bg():
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(s); g=cairo.LinearGradient(0,0,0,H)
    g.add_color_stop_rgba(0,.055,.07,.11,1); g.add_color_stop_rgba(.6,.035,.045,.07,1); g.add_color_stop_rgba(1,.02,.025,.04,1); c.set_source(g); c.paint()
    tx(c,"XAUDISTRICT",128,WH,W/2,880,.045); return s
B=bg()
def scene(c,t):
    off=(t*26)%108; c.set_source_rgba(1,1,1,.055); c.set_line_width(2)
    for i in range(12): c.move_to(i*108-off,0); c.line_to(i*108-off,H)
    for i in range(18): c.move_to(0,i*108+20); c.line_to(W,i*108+20)
    c.stroke()
    if t<4.5:
        ym=lambda v:830-v*200; n=3+13*eo(t/4.2)**1.0*clip(.35+t/4); v,x=candles(c,P0,min(n,16),ym); live(c,v,ym)
        pill(c,"XAUUSD  EXAMPLE",250,265,(38,44,56),1,size=34,fg=WH)
        if t>=2.4:
            k=clip(1-(t-2.4)/.35); c.set_source_rgba(*C(DN,.45*k)); c.paint()
    elif t<17.62:
        f=eo((t-11.9)/.7); U=400-170*f; yb=800+165*f; ym=lambda v:yb-v*U
        n=10+10*clip((t-5)/6.4)+2*0+ (15*eo((t-12.4)/4.8)**1.3 if t>12.4 else 0); xe=430
        a=eo((t-4.7)/.35); tp=.5+1.5*f
        zone(c,xe,0,-eo((t-4.75)/.35),ym,DN,"RISK $1" if t>4.96 else None,a); g=eo((t-5.7)/.35); zone(c,xe,0,tp*g,ym,UP,("REWARD $2" if t>12.3 else "REWARD $0.50") if t>5.84 else None,a*g)
        v,x=candles(c,P1,n,ym,xr=720); live(c,v,ym)
        c.set_source_rgba(*C(WH,.9*a)); c.set_line_width(4); c.move_to(xe,ym(0)); c.line_to(1010,ym(0)); c.stroke(); tx(c,"ENTRY",30,WH,xe+12,ym(0)-24,a,anchor="l",w=800)
        val=67*eo((t-7.6)/.7)-34*eo((t-16.1)/.5); gauge(c,val,eo((t-7.0)/.3),DN if t<16.1 else UP,16.16 if t>=16 else 7.6,t)
    elif t<22.0:
        rows=[(18.16,"TRADE 1","-$1",DN),(18.5,"TRADE 2","-$1",DN),(19.04,"TRADE 3","+$2",UP)]; bal=0
        for i,(tt,l,v,col) in enumerate(rows):
            p=(t-tt)/.3; box(c,90,300+i*200,900,165,32,(22,27,36),.95*eo((t-17.66-i*.06)/.25),(52,60,74),3); tx(c,l,58,WH,140,382+i*200,eo((t-17.66-i*.06)/.25),anchor="l")
            if p>0: bal+=(2 if i==2 else -1); box(c,90,300+i*200,900,165,32,col,.20*eo(p),col,5); tx(c,v,100,col,940,382+i*200,eo(p),.7+.3*eback(p),anchor="r")
        a=eo((t-17.9)/.3); tx(c,"BALANCE",44,GR,140,985,a,anchor="l",w=800); col=WH if t<19.04 else GOLD
        s="$0" if bal==0 else f"-${-bal}"; tx(c,s,190 if t>=19.04 else 140,DN if bal<0 else col,940,1030,a,1+.14*clip(1-(t-20.0)/.25)*(t>=20),anchor="r")
        if t>20.64: tx(c,"before spread & fees",40,GR,940,1160,eo((t-20.64)/.2),anchor="r",w=700)
    elif t<24.0:
        ym=lambda v:950-v*215; zone(c,430,0,2,ym,UP,"TARGET $2"); zone(c,430,0,-1,ym,DN,None)
        n=8+5*clip((t-22)/.9)+11*eo((t-23.05)/.9) if t>23.05 else 8+5*clip((t-22)/.9)
        v,x=candles(c,P2,n,ym,xr=900,dim=13,gap=40,cw=30)
        if t>22.96: p=(t-22.96)/.25; pill(c,"CLOSED AT +$0.45",W/2,290,GOLD,eo(p),.7+.3*eback(p),size=46)
        if t>23.5: pill(c,"MISSED",W/2,390,DN,eo((t-23.5)/.15),1,46,WH)
    elif t<25.84:
        d=-1-1.25*eo((t-24.5)/.9); ym=lambda v:640-v*225
        zone(c,430,0,d,ym,DN,"STOP"); v,x=candles(c,P3,7+15*clip((t-24)/1.75),ym,xr=900,gap=40,cw=30); live(c,v,ym)
        c.set_source_rgba(*C(WH,.5)); c.set_line_width(3); c.set_dash([12,10]); c.move_to(430,ym(-1)); c.line_to(1010,ym(-1)); c.stroke(); c.set_dash([]); tx(c,"ORIGINAL STOP",30,WH,442,ym(-1)-24,.8,anchor="l",w=800)
        y=ym(d); c.move_to(700,y); [c.line_to(700+a,y+b) for a,b in((0,62),(15,48),(27,74),(39,68),(27,43),(46,43))]; c.close_path(); c.set_source_rgba(1,1,1,1); c.fill_preserve(); c.set_source_rgba(0,0,0,1); c.set_line_width(4); c.stroke()
        k=eo((t-25.0)/.2); tx(c,f"-${max(1,-v):.2f}" if v<-1 else "-$1.00",130,DN,W/2,330,k)
    else:
        ym=lambda v:900-v*275; g=eo((t-25.9)/.4); zone(c,120,0,-g,ym,DN,"RISK 1",g,960); g2=eo((t-26.25)/.5); zone(c,120,0,2*g2,ym,UP,"REWARD 2",g2,960)
        tx(c,"1 : 2",230,WH,W/2,ym(1),eo((t-26.5)/.25),.7+.3*eback((t-26.5)/.3))
        c.set_source_rgba(1,1,1,.9); c.set_line_width(4); c.move_to(120,ym(0)); c.line_to(960,ym(0)); c.stroke()
CUTS=[4.5,17.62,22.0,24.0,25.84]; HIT=[2.4,7.6,10.72,11.92,16.16,18.16,18.5,19.04,20.0,22.96,27.6]
def frame(t):
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(s); c.set_source_surface(B,0,0); c.paint()
    if t<END+.25:
        st=max([0]+[x for x in CUTS if x<=t]); z=1+.07*(1-eo((t-st)/.3))+.006*(t-st); k=max([clip(1-(t-h)/.22) for h in HIT if t>=h]+[0])
        c.save(); c.translate(W/2+math.sin(t*95)*13*k,800+math.cos(t*81)*9*k); c.scale(z,z); c.translate(-W/2,-800); scene(c,min(t,END)); c.restore()
        g=cairo.LinearGradient(0,1235,0,1420); g.add_color_stop_rgba(0,.03,.04,.06,0); g.add_color_stop_rgba(1,.03,.04,.06,.88); c.set_source(g); c.rectangle(0,1235,W,H-1235); c.fill(); caps(c,t)
    e=clip((t-END)/.25)
    if e>0:
        c.set_source_rgba(0,0,0,e); c.paint(); a=eo((t-END-.15)/.35); w1=spr("XAU",124,GOLD)[1]; w2=spr("DISTRICT",124,WH)[1]; x=W/2-(w1+w2+8)/2
        tx(c,"XAU",124,GOLD,x,830,a,anchor="l"); tx(c,"DISTRICT",124,WH,x+w1+8,830,a,anchor="l")
        p=(t-END-.4)/.3; c.save(); pill(c,"FOLLOW FOR MORE GOLD LESSONS",W/2,1000,GOLD,eo(p),.8+.2*eback(p),size=42); c.restore()
        tx(c,"Trading involves risk. Not financial advice.",32,GR,W/2,1150,eo((t-END-.7)/.3),w=600)
    s.flush(); im=np.ndarray((H,W,4),np.uint8,s.get_data())[...,:3].copy()
    b=cv2.GaussianBlur(cv2.resize(im,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),6); im=cv2.addWeighted(im,1,cv2.resize(b,(W,H)),.28,0)
    f=clip((t-DUR+.5)/.5); return cv2.convertScaleAbs(im,alpha=1-f) if f>0 else im
if sys.argv[1]=="still":
    I=[cv2.resize(frame(float(x)),(400,711),interpolation=cv2.INTER_AREA) for x in sys.argv[2:]]; n=len(I)//2; cv2.imwrite("n.jpg",np.vstack([np.hstack(I[:n]),np.hstack(I[n:])]))
else:
    a,b,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; p=subprocess.Popen(f"ffmpeg -y -v error -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p {o}".split(),stdin=subprocess.PIPE)
    for i in range(a,b): p.stdin.write(frame(i/30).tobytes())
    p.stdin.close(); sys.exit(p.wait())
