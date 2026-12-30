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
        s.v=n.endswith('.mp4');s.d=None
        if s.v:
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
tag=lay(lambda d:(d.text((W/2,1700),'@arkivongroupltd',font=font(34,700),fill=WH+(200,),anchor='mm'),d.text((W/2,1742),'Scenes made with AI',font=font(24,600),fill=WH+(150,),anchor='mm')))
lg=Image.open(LOGO).convert('RGBA');lg=lg.resize((640,int(640*lg.height/lg.width)),Image.LANCZOS)
def endl():
    im=Image.new('RGBA',(W,H),NAVY+(180,));d=ImageDraw.Draw(im);d.rounded_rectangle((140,470,940,790),44,fill=WH+(255,));im.paste(lg,(220,630-lg.height//2),lg)
    d.text((W/2,900),'One roof tip a day.',font=font(72,900),fill=GOLD+(255,),anchor='mm');d.text((W/2,1000),'Follow @arkivongroupltd',font=font(50,700),fill=WH+(255,),anchor='mm');d.text((W/2,1560),'WhatsApp 07754 690740',font=font(42,600),fill=WH+(255,),anchor='mm');return arr(im)
END=endl();cache={}
def ring(fr,geo,s,r,t):
    a=min(t/.45,1);a=1-(1-a)**3;k,x0,y0=geo;c=(int((r[0]*s.w-x0)*k),int((r[1]*s.h-y0)*k));ax=(int(r[3]*s.h*k),int(r[2]*s.w*k));L=np.zeros((H,W),np.uint8);cv2.ellipse(L,c,ax,-90,0,360*a,255,11,cv2.LINE_AA)
    m=(L/255.)[...,None].astype(np.float32);sh=cv2.GaussianBlur(L,(0,0),9)[...,None]/255.*.6;fr*=1-sh;fr*=1-m;fr+=m*np.float32(GOLD)
def slope(fr,t):
    """side view of a flat roof: level, then it tips and the water runs into the gutter"""
    S=2;im=Image.new('RGBA',(W*S//2,H*S//2));d=ImageDraw.Draw(im);q=lambda *p:[(x*S/2,y*S/2) for x,y in p];e=min(max((t-.35)/.7,0),1);e=e*e*(3-2*e);dy=62*e;y=720
    d.rounded_rectangle([v*S/2 for v in(60,470,1020,1190)],40,fill=NAVY+(225,))
    d.polygon(q((190,y+60),(870,y+60+dy),(870,1130),(190,1130)),fill=(196,160,120,255))
    for r in range(7):
        yr=y+135+r*42;d.line(q((190,yr),(870,yr)),fill=(150,116,84,255),width=2)
    d.polygon(q((160,y),(900,y+dy),(900,y+60+dy),(160,y+60)),fill=(52,56,64,255));d.line(q((160,y),(900,y+dy)),fill=WH+(255,),width=6)
    d.arc([v*S/2 for v in(890,y+dy-5,970,y+dy+75)],0,180,fill=WH+(255,),width=9)
    if e<.35:d.ellipse([v*S/2 for v in(330,y-26,730,y+14)],fill=(88,170,235,int(255*(1-e/.35))))
    else:
        for r in range(9):
            u=((t*.55+r/9)%1);x=190+u*720;yy_=y+dy*(x-160)/740-13
            if x>900:yy_+= (x-900)*1.2
            d.ellipse([v*S/2 for v in(x-15,yy_-11,x+15,yy_+11)],fill=(88,170,235,255))
    d.text((W*S/4,560*S/2),'Level: rain sits there' if e<.35 else 'Sloped: rain runs off',font=font(27*S,900),fill=(WH if e<.35 else GOLD)+(255,),anchor='mm')
    over(fr,arr(im.resize((W,H),Image.LANCZOS)),min(t/.25,1))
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
    im=s.at(t-b+x.get('off',0),sp);fr,geo=view(s,im,cam,mv,t if 'ripple' in fx else None)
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
    if 'slope' in fx:slope(fr,t-b)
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
if NAME=='door':[add(knock(),x,.5) for x in(.02,.2,.38)]
env=np.convolve(np.abs(vo),np.ones(4800)/4800,'same');dk=1-.55*np.clip(env/.05,0,1)
ir=np.zeros(int(.22*SR));ir[0]=1;q=np.arange(len(ir))/SR;ir+=rg.normal(0,.016,len(ir))*np.exp(-26*q)*(q>.008);v=np.convolve(vo,ir)[:n];v+=.18*filt(v,90,220);v/=np.abs(v).max()
mix=v*.84+(bed*.30+fx)*dk*np.clip((T-t)/1.1,0,1);wv=OUTF[:-4]+'.wav';sf.write(wv,mix/np.abs(mix).max()*.9,SR)
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i',wv,'-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-c:v','libx264','-threads','2','-preset','medium','-crf','21','-maxrate','7M','-bufsize','14M','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',OUTF],stdin=subprocess.PIPE)
for k in range(int(T*30)):p.stdin.write(frame(k/30,k).tobytes())
p.stdin.close();print(OUTF,round(T,1),p.wait())
