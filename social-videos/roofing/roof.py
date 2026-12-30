"""Roofing tip reels from stills (3D camera move from a depth map) and short AI clips, cut to the voice.
roof.py <name> <pictures_dir> <voice.wav> <depth.onnx> <logo.png> <font> <out.mp4> [--still]    shots and texts are in roof.json"""
import sys,os,re,json,subprocess
here=os.path.dirname(os.path.abspath(__file__));av=sys.argv
NAME,PIC,VO,DM,LOGO,FT,OUTF=av[1:8]
sys.argv=['x','0',PIC,'',FT,'']
src=open(here+'/../make.py').read().split('def build(')[0];exec(src.replace("vids=json.load(open(here+'/videos.json'))",'').replace("here=os.path.dirname(os.path.abspath(__file__))",''))
import onnxruntime as ort
C=json.load(open(here+'/roof.json'))[NAME];J=json.load(open(VO[:-4]+'.json'));vo,_=sf.read(VO);T=J['total'];seg=J['seg'];N=len(seg);WH=(255,255,255)
cuts=[0]+[(seg[q][1]+seg[q+1][0])/2 for q in range(N-1)]+[T]
so=ort.SessionOptions();so.intra_op_num_threads=1;net=ort.InferenceSession(DM,so)
caps=[]
for j,l in enumerate(J['lines']):
    ws=l.split();wt=[len(re.sub(r'\W','',w))+1.5+(4 if w[-1] in '.?!' else 1.5 if w[-1]==',' else 0) for w in ws];wt[-1]-=3.5;t0,t1=seg[j];e=np.cumsum([0]+wt)/sum(wt)*(t1-t0-.06)+t0;q=0
    for c in chunks(l):
        for h in range(len(c)):caps.append((e[q+h],e[q+h+1],c,h,j))
        q+=len(c)
def when(w,j):return next(c[0] for c in caps if c[4]==j and re.sub(r'\W','',c[2][c[3]]).lower()==w)
class Src:
    def __init__(s,n):
        s.v=n.endswith('.mp4');s.d=None;s.q=n.startswith('3d:');s.c={}
        if s.q:
            # a rendered 3D shot; frames between the rendered ones are made with optical flow
            import glob
            s.f=[cv2.cvtColor(cv2.imread(x),cv2.COLOR_BGR2RGB) for x in sorted(glob.glob(f'{PIC}/3d/{n[3:]}/*.jpg'))];s.h,s.w=s.f[0].shape[:2];s.L=json.load(open(f'{PIC}/3d/{n[3:]}/labels.json'))
        elif s.v:
            c=cv2.VideoCapture(f'{PIC}/{n}');s.r=c.get(5);s.f=[]
            while 1:
                ok,f=c.read()
                if not ok:break
                s.f.append(cv2.cvtColor(f,cv2.COLOR_BGR2RGB))
            s.h,s.w=s.f[0].shape[:2]
        else:
            im=cv2.cvtColor(cv2.imread(f'{PIC}/{n}'),cv2.COLOR_BGR2RGB);s.im=im;s.h,s.w=im.shape[:2]
            x=(cv2.resize(im,(518,518),interpolation=cv2.INTER_AREA).astype(np.float32)/255-[.485,.456,.406])/[.229,.224,.225]
            d=net.run(None,{net.get_inputs()[0].name:x.transpose(2,0,1)[None].astype(np.float32)})[0][0];lo,hi=np.percentile(d,(2,98));d=np.clip((d-lo)/(hi-lo),0,1)
            d=cv2.GaussianBlur(cv2.dilate(d,np.ones((5,5))),(0,0),3);s.d=cv2.resize(d,(s.w,s.h),interpolation=cv2.INTER_CUBIC).astype(np.float32)
    def flow(s,q):
        if q not in s.c:
            g=lambda x:cv2.cvtColor(x,cv2.COLOR_RGB2GRAY);d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);s.c={q:(d.calc(g(s.f[q]),g(s.f[q+1]),None),d.calc(g(s.f[q+1]),g(s.f[q]),None))}
        return s.c[q]
    def seq(s,u):
        x=min(max(u,0)*(len(s.f)-1),len(s.f)-1.001);q=int(x);v=float(x-q);s.x=x
        if v<.03:return s.f[q]
        a,b=s.flow(q);gx,gy=np.meshgrid(np.arange(s.w,dtype=np.float32),np.arange(s.h,dtype=np.float32));m=lambda i,f,k:cv2.remap(i,(gx-f[...,0]*k).astype(np.float32),(gy-f[...,1]*k).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        return cv2.addWeighted(m(s.f[q],a,v),1-v,m(s.f[q+1],b,1-v),v,0)
    def at(s,t,sp):
        if not s.v:return s.im
        x=min(max(t*sp*s.r,0),len(s.f)-1.001);q=int(x);return cv2.addWeighted(s.f[q],1-(x-q),s.f[q+1],x-q,0)
GX,GY=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32));rng=np.random.default_rng(4)
DROPS=[(rng.uniform(.05,.6),rng.uniform(.5,.95),rng.uniform(0,2.2)) for _ in range(14)]
WATER=np.zeros((H,W),np.float32);cv2.fillPoly(WATER,[np.int32([(0,.43*H),(.78*W,.43*H),(.88*W,.53*H),(.58*W,.75*H),(.36*W,H),(0,H)])],1.);WATER=cv2.GaussianBlur(WATER,(0,0),30)
def view(s,im,cam,mv,ripple=None):
    fx,fy,z=cam;k=max(W/s.w,H/s.h)*z;cw,ch=W/k,H/k;x0=np.clip(fx*s.w-cw/2,0,s.w-cw);y0=np.clip(fy*s.h-ch/2,0,s.h-ch)
    k,x0,y0,cw,ch=map(float,(k,x0,y0,cw,ch));mv=[float(m) for m in mv];X=GX/k+x0;Y=GY/k+y0;sx,sy=X,Y
    if s.d is not None and any(mv):
        for _ in range(3):
            d=cv2.remap(s.d,sx,sy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)-.45
            sx=X-(mv[0]*W/k+(X-x0-cw/2)*mv[2])*d;sy=Y-(mv[1]*W/k+(Y-y0-ch/2)*mv[2])*d
    if ripple is not None:
        u,v=X/s.w,Y/s.h;wm=cv2.remap(WATER,(u*W).astype(np.float32),(v*H).astype(np.float32),cv2.INTER_LINEAR);a=np.zeros_like(X)
        for px,py,p in DROPS:
            q=(ripple+p)%2.2;r=np.sqrt((u-px)**2+((v-py)*3.4)**2);w=r-.16*q;a+=np.exp(-(w/.018)**2)*np.sin(w*260)*np.exp(-1.5*q)
        a+=.12*np.sin(v*240+3*ripple+4*np.sin(u*9))
        sx=sx+a*wm*13;sy=sy+a*wm*16
    o=cv2.remap(im,sx.astype(np.float32),sy.astype(np.float32),cv2.INTER_CUBIC if k>1 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    return cv2.addWeighted(o,1.3,cv2.GaussianBlur(o,(0,0),1.6),-.3,0).astype(np.float32),(k,x0,y0)
def rainlayer(n,ln,al,sd):
    r=np.random.default_rng(sd);L=np.zeros((H,W),np.uint8)
    for _ in range(n):
        x,y=int(r.uniform(0,W)),int(r.uniform(0,H));b=int(r.uniform(.4,1)*al)
        for oy in(-H,0):cv2.line(L,(x,y+oy),(x-int(ln*.1),y+oy+ln),b,1 if ln<90 else 2,cv2.LINE_AA)
    return cv2.GaussianBlur(L,(0,0),.8 if ln<90 else 2)
RL=[(rainlayer(420,70,70,1),2300),(rainlayer(60,170,75,2),3900)]
DU=[(rng.uniform(0,W),rng.uniform(0,H),rng.uniform(-14,14),rng.uniform(-20,8),rng.uniform(1.5,4)) for _ in range(90)]
def dust(fr,t):
    L=np.zeros((H,W),np.uint8)
    for x,y,a,b,r in DU:cv2.circle(L,(int((x+a*t)%W),int((y+b*t)%H)),int(r),int(90+60*np.sin(t*1.5+x)),-1,cv2.LINE_AA)
    fr+=cv2.GaussianBlur(L,(0,0),1.6)[...,None]*np.float32([.8,.7,.5])
yy,xx=np.mgrid[0:H,0:W];vig=(1-.3*np.clip(((xx/W-.5)**2*1.6+(yy/H-.5)**2*1.5)*2,0,1)).astype(np.float32)[...,None]
shade=(1-.62*np.clip((860-yy)/420,0,1)).astype(np.float32)[...,None]
gr=[cv2.resize(rng.normal(0,3,(H//2,W//2)).astype(np.float32),(W,H))[...,None] for _ in range(6)]
def lay(fn):
    im=Image.new('RGBA',(W,H));fn(ImageDraw.Draw(im));return arr(im)
def fitf(x,w,sz):
    while font(sz,900).getlength(x)>w:sz-=2
    return font(sz,900)
HK=[lay(lambda d,x=x,r=r:text(d,(W/2,300+r*118),x,fitf(x,930,104),GOLD if r==C['gold'] else WH)) for r,x in enumerate(C['hook'])]
tag=lay(lambda d:(d.text((W/2,1700),'@arkivongroupltd',font=font(34,700),fill=WH+(200,),anchor='mm')))
lg=Image.open(LOGO).convert('RGBA');lg=lg.resize((640,int(640*lg.height/lg.width)),Image.LANCZOS)
def endl():
    im=Image.new('RGBA',(W,H),NAVY+(180,));d=ImageDraw.Draw(im);d.rounded_rectangle((140,470,940,790),44,fill=WH+(255,));im.paste(lg,(220,630-lg.height//2),lg)
    d.text((W/2,900),'One roof tip a day.',font=font(72,900),fill=GOLD+(255,),anchor='mm');d.text((W/2,1000),'Follow @arkivongroupltd',font=font(50,700),fill=WH+(255,),anchor='mm');d.text((W/2,1560),'WhatsApp 07754 690740',font=font(42,600),fill=WH+(255,),anchor='mm');return arr(im)
END=endl();cache={}
def ring(fr,geo,s,r,t):
    a=min(t/.45,1);a=1-(1-a)**3;k,x0,y0=geo;c=(int((r[0]*s.w-x0)*k),int((r[1]*s.h-y0)*k));ax=(int(r[3]*s.h*k),int(r[2]*s.w*k));L=np.zeros((H,W),np.uint8);cv2.ellipse(L,c,ax,-90,0,360*a,255,11,cv2.LINE_AA)
    m=(L/255.)[...,None].astype(np.float32);sh=cv2.GaussianBlur(L,(0,0),9)[...,None]/255.*.6;fr*=1-sh;fr*=1-m;fr+=m*np.float32(GOLD)
def damp(s,u):
    """a damp patch that grows down the wall beside the window: blotchy, darker at old tide lines, with faint runs"""
    if not hasattr(s,'dm'):
        k=.5;h,w=int(s.h*k),int(s.w*k);r=np.random.default_rng(11)
        def fr_(ax,ay,o0,o1,p=2):
            n=sum(cv2.resize(r.random((int(ay*2**o)+2,int(ax*2**o)+2)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)/p**(o-o0) for o in range(o0,o1));return (n-n.mean())/n.std()
        m=np.zeros((h,w),np.float32);cv2.fillPoly(m,[np.int32([(a*w,b*h) for a,b in ((.498,.169),(.653,.169),(.643,.41),(.60,.425),(.498,.425))])],1.);y,x=np.mgrid[0:h,0:w].astype(np.float32)
        big=fr_(3,4,1,8,1.7);run=fr_(40,2,0,4);fine=fr_(3,4,5,9,1.4);d=np.sqrt(((x/w-.572)/.46)**2+((y/h-.15)/1.25)**2)
        s.dm=(cv2.GaussianBlur(m,(0,0),1.6),d+.026*big+.012*run,big,run,fine)
    m,d,big,run,fine=s.dm;f=.05+.115*u-d;st=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1));up=lambda a:cv2.resize(a.astype(np.float32),(s.w,s.h),interpolation=cv2.INTER_LINEAR)[...,None]
    wet=st(-.012,.03,f)*(.50+.35*st(.0,.09,f)+.10*np.clip(big,-1,1)+.07*np.clip(run,-1,1)+.05*np.clip(fine,-1,1))*m;rim=np.exp(-((f-.002)/.0045)**2)*m*(.30+.12*np.clip(big,-1,1));old=np.exp(-((f-.042)/.004)**2)*m*(.22+.14*np.clip(big,-1,1));mould=st(1.1,2.2,fine)*st(.05,.11,f)*m
    g=s.im.astype(np.float32);g*=1-up(np.clip(wet,0,1))*np.float32([.22,.30,.41]);g*=1-up(np.clip(rim+old,0,1))*np.float32([.24,.36,.50]);g*=1-up(mould)*np.float32([.5,.5,.48]);return np.clip(g,0,255).astype(np.uint8)
def finder(fr,t,shots,z):
    """what a phone camera shows; a white blink for every picture taken"""
    im=Image.new('RGBA',(W,H));d=ImageDraw.Draw(im);x0,y0,x1,y1=90,330,990,1240;L=90
    for cx,cy,a,b in((x0,y0,1,1),(x1,y0,-1,1),(x0,y1,1,-1),(x1,y1,-1,-1)):d.line((cx,cy,cx+a*L,cy),fill=WH+(240,),width=9);d.line((cx,cy,cx,cy+b*L),fill=WH+(240,),width=9)
    for q in(1,2):d.line((x0+q*300,y0+30,x0+q*300,y1-30),fill=WH+(70,),width=2);d.line((x0+30,y0+q*303,x1-30,y0+q*303),fill=WH+(70,),width=2)
    d.rounded_rectangle((W/2-62,y1-92,W/2+62,y1-32),30,fill=(0,0,0,150));d.text((W/2,y1-62),z,font=font(32,800),fill=GOLD+(255,),anchor='mm')
    over(fr,arr(im),min(t/.2,1))
    for q in shots:
        if 0<=t-q<.22:fr+=(255-fr)*.85*(1-(t-q)/.22)
def quote(fr,t,rows=("What's included","What's not included",'Photos of the damage','The full price, in writing')):
    a=min(t/.3,1);a=1-(1-a)**3;S=2;im=Image.new('RGBA',(W,H));d=ImageDraw.Draw(im);d.rounded_rectangle((128,366,968,1228),26,fill=(0,0,0,110));d.rounded_rectangle((120,350,960,1210),26,fill=(250,248,243,255));d.rounded_rectangle((120,350,960,500),26,fill=NAVY+(255,));d.rectangle((120,460,960,500),fill=NAVY+(255,));d.text((W/2,425),'WRITTEN QUOTE',font=font(62,900),fill=GOLD+(255,),anchor='mm')
    for r,x in enumerate(rows):
        y=590+r*150;q=min(max((t-.25-r*.22)/.2,0),1);d.line((180,y+75,900,y+75),fill=(214,208,196,255),width=3) if r<3 else None;d.text((290,y),x,font=fitf(x,610,48),fill=NAVY+(255,),anchor='lm')
        d.rounded_rectangle((190,y-32,254,y+32),14,outline=NAVY+(255,),width=5)
        if q>0:p=[(202,y+2),(217,y+18),(244,y-18)];d.line([p[0],p[1]] if q<.5 else p,fill=(34,140,80,255),width=11,joint='curve')
    over(fr,arr(im),a,int(60*(1-a)))
def shut(fr,geo,s,t,D):
    """the daylight in the doorway narrows to nothing, as when a door closes"""
    u=min(max(t/D,0),1);u=u*u;k,x0,y0=geo;c=(.565*s.w-x0)*k;hw=.17*s.w*k*(1-u);m=1/(1+np.exp((np.abs(xx[0]-c-hw*.9*u)-hw)/12.))*(1-np.clip((u-.9)/.1,0,1));fr*=(.10+.90*np.maximum(m,(1-u)**1.5))[None,:,None].astype(np.float32)
def labels(fr,s,geo,x,u):
    k,x0,y0=geo;im=Image.new('RGBA',(W,H));d=ImageDraw.Draw(im);q=int(s.x)
    for n,(a,b,lx,ly) in x['labels'].items():
        al=min(max((u-a)/.05,0),1)*min(max((b-u)/.04,0),1)
        if al<=0:continue
        v=s.x-q;L=s.L[q];M=s.L[min(q+1,len(s.L)-1)];i=[r[0] for r in L].index(n);px,py=[L[i][r]*(1-v)+M[i][r]*v for r in(1,2)];px,py=(px*s.w-x0)*k,((1-py)*s.h-y0)*k;A=int(255*al);f=font(46,900);w=d.textlength(n,font=f);lx=min(max(lx,w/2+60),W-w/2-60)
        d.line((lx,ly,px,py),fill=GOLD+(A,),width=5);d.ellipse((px-13,py-13,px+13,py+13),fill=GOLD+(A,));d.rounded_rectangle((lx-w/2-30,ly-44,lx+w/2+30,ly+44),44,fill=GOLD+(A,));d.text((lx,ly),n,font=f,fill=NAVY+(A,),anchor='mm')
    over(fr,arr(im)) if im.getbbox() else None
S={}
SH=[]
for x in C['shots']:
    b=cuts[x['line']] if 'word' not in x else when(x['word'],x['line'])-.1;SH.append((b,x));S.setdefault(x['src'],None)
for n in S:S[n]=Src(n)
SH.append((cuts[N-1],dict(C['shots'][0],fx=[],end=1)));EDG=[b for b,_ in SH]+[T]
assert EDG==sorted(EDG),EDG
def frame(t,k=0):
    q=int(np.searchsorted(EDG[:-1],t,'right'))-1;b,x=SH[q];D=EDG[q+1]-b;u=(t-b)/D;s=S[x['src']];fx=x.get('fx',[])
    c0,c1=x['cam'];ez=u*.6+.4*u*u*(3-2*u);cam=[a+(e-a)*ez for a,e in zip(c0,c1)];cam[2]*=1+.07*(1-min((t-b)/.28,1))**3*(q>0)
    mv=[m*(ez-.5) for m in x.get('move',(.05,0,.10))];sp=1
    if s.v:sp=min(x.get('speed',1),(len(s.f)-1.2)/s.r/(D+x.get('off',0)));
    im=s.seq(u) if s.q else damp(s,ez) if 'damp' in fx else s.at(t-b+x.get('off',0),sp);fr,geo=view(s,im,cam,mv,t if 'ripple' in fx else None)
    if 'end' in x:fr=cv2.GaussianBlur(cv2.resize(fr,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),3);fr=cv2.resize(fr,(W,H))
    if 'dark' in fx:fr=cv2.GaussianBlur(fr,(0,0),8)*.6
    if 'rain' in fx:
        for L,v in RL:fr+=np.roll(L,int(t*v)%H,0)[...,None]*np.float32([.75,.85,1])
    if 'dust' in fx:dust(fr,t)
    # one look for every shot: a little more contrast, cooler shadows, warmer lights
    g=fr/255;l=g.mean(2,keepdims=True);g=g+(g-.5)*.08;g=g+(1-l)*np.float32([-.012,0,.016])+l*np.float32([.018,.004,-.014]);fr=np.clip(g,0,1.05)*255
    fr=fr*vig+gr[k%6]
    if q==0:fr*=shade
    if 'ring' in x:ring(fr,geo,s,x['ring'],max(t-b-x.get('wait',.3),0)) if t-b>x.get('wait',.3) else None
    if 'gloom' in fx:fr*=np.float32([.62,.70,.80])
    if 'finder' in x:finder(fr,t-b,[v*D for v in x['finder']],x.get('zoom','1x'))
    if 'quote' in fx:quote(fr,t-b)
    if 'shut' in x and t>when(x['shut'],x['line']):w0=when(x['shut'],x['line']);shut(fr,geo,s,t-w0,min(.75,EDG[q+1]-w0-.1))
    if 'labels' in x:labels(fr,s,geo,x,u)
    j=min(int(np.searchsorted(cuts,t,'right'))-1,N-1)
    if j==0:
        for r,l_ in enumerate(HK):
            a=min(max((t-.02-r*.10)/.16,0),1) if k>0 else 1
            if a>0:over(fr,l_,a,int(26*(1-a)**2))
    if j<N-1:over(fr,tag)
    else:over(fr,END,min((t-cuts[-2])/.35,1))
    cur=[c for c in caps if c[0]<=t+.03]
    if cur and j>0:
        c=cur[-1]
        if c[4]==j and t<c[1]+.3:
            key=(id(c[2]),c[3])
            if key not in cache:cache.clear();cache[key]=capl(c[2],c[3])
            over(fr,cache[key])
    if q and t-b<.1:fr=fr+(255-fr)*.12*(1-(t-b)/.1)
    p=int(W*min(t/(T-.1),1));fr[H-10:,:p]=GOLD
    return np.clip(fr,0,255).astype(np.uint8)
if '--at' in av:
    cv2.imwrite(OUTF,cv2.cvtColor(np.hstack([cv2.resize(frame(float(z),1),(360,640),interpolation=cv2.INTER_AREA) for z in av[av.index('--at')+1].split(',')]),cv2.COLOR_RGB2BGR));sys.exit()
if '--still' in av:
    cv2.imwrite(OUTF,cv2.cvtColor(np.hstack([cv2.resize(frame((a+b)/2+.2*(b-a),1),(300,533),interpolation=cv2.INTER_AREA) for a,b in zip(EDG,EDG[1:])]),cv2.COLOR_RGB2BGR));sys.exit()
# sound: low bed, whooshes, hits, rain or spray where the picture has it
n=len(vo);t=np.arange(n)/SR;rg=np.random.default_rng(3)
def filt(x,lo,hi):
    X=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);X*=1/(1+(f/hi)**4)*(f/lo)**4/(1+(f/lo)**4);return np.fft.irfft(X,len(x))
bed=np.zeros(n);bar=3.2;RT=[[55,43.65,65.41,49],[58.27,46.25,69.3,51.91],[49,65.41,55,43.65]][C.get('key',0)]
for b in range(int(T/bar)+1):
    root=RT[b%4];s=int(b*bar*SR);L=min(int((bar+1.6)*SR),n-s)
    if L<=0:break
    tt=np.arange(L)/SR;en=np.minimum(tt/1.2,1)*np.clip((bar+1.6-tt)/1.6,0,1)
    for m,g in((1,.5),(2,.3),(3,.16),(4,.12),(4.757,.09),(6,.07)):
        for d in(-.3,.3):bed[s:s+L]+=g*.5*en*np.sin(2*np.pi*(root*m+d)*tt+m)
    for q in range(8):
        p=s+int(q*bar/8*SR);M=min(int(1.6*SR),n-p)
        if M>0:tq=np.arange(M)/SR;fq=root*[8,12,9.514,16,12,9.514,16,12][q];bed[p:p+M]+=.09*np.exp(-3.2*tq)*np.minimum(tq/.006,1)*np.sin(2*np.pi*fq*tq)
bed/=np.abs(bed).max();fx=np.zeros(n)
def add(x,at,g):
    p=max(0,int(at*SR));m=min(len(x),n-p);fx[p:p+m]+=x[:m]*g
def whoosh(d=.6):
    m=int(d*SR);return filt(rg.normal(0,1,m),300,2600)*np.sin(np.linspace(0,np.pi,m))**2
def hit():
    m=int(1.4*SR);q=np.arange(m)/SR;return np.sin(2*np.pi*(48*q+22*(1-np.exp(-9*q))/9*2))*np.exp(-3.2*q)
def knock():
    m=int(.16*SR);q=np.arange(m)/SR;return (np.sin(2*np.pi*170*q)+.5*np.sin(2*np.pi*310*q))*np.exp(-38*q)
for kind,lo,hi in(('rain',900,7500),('spray',1800,9000)):
    w=filt(rg.normal(0,1,n),lo,hi);w/=np.abs(w).max();e=np.zeros(n)
    for q,(b,x) in enumerate(SH):
        if kind in x.get('fx',[]):e[int(b*SR):int(EDG[q+1]*SR)]=1
    if e.any():fx+=w*np.convolve(e,np.ones(4800)/4800,'same')*(.13 if kind=='rain' else .16)
add(hit(),0,.45);[add(whoosh(),c-.3,.10) for c in EDG[1:-1]];add(hit(),EDG[-2],.35)
for q,(b,x) in enumerate(SH[:-1]):
    for v in x.get('finder',[]):
        ck=rg.normal(0,1,500)*np.exp(-np.arange(500)/70);add(ck,b+v*(EDG[q+1]-b),.13);add(ck,b+v*(EDG[q+1]-b)+.07,.1)
    if 'shut' in x:add(hit(),min(when(x['shut'],x['line'])+.72,EDG[q+1]-.12),.75)
if NAME=='door':[add(knock(),x,.5) for x in(.02,.2,.38)]
env=np.convolve(np.abs(vo),np.ones(4800)/4800,'same');dk=1-.55*np.clip(env/.05,0,1)
ir=np.zeros(int(.22*SR));ir[0]=1;q=np.arange(len(ir))/SR;ir+=rg.normal(0,.016,len(ir))*np.exp(-26*q)*(q>.008);v=np.convolve(vo,ir)[:n];v+=.18*filt(v,90,220);v/=np.abs(v).max()
mix=v*.84+(bed*.30+fx)*dk*np.clip((T-t)/1.1,0,1);wv=OUTF[:-4]+'.wav';sf.write(wv,mix/np.abs(mix).max()*.9,SR)
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i',wv,'-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-c:v','libx264','-threads','2','-preset','slow','-crf','18','-maxrate','10M','-bufsize','20M','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-c:a','aac','-b:a','256k','-movflags','+faststart','-shortest',OUTF],stdin=subprocess.PIPE)
for k in range(int(T*30)):p.stdin.write(frame(k/30,k).tobytes())
p.stdin.close();print(OUTF,round(T,1),p.wait())
