"""Cuts Higgsfield clips and the 3D layer shot to the voice, adds captions, layer labels, sound and end card.
edit.py <frames_dir> <voice.wav> <logo.png> <font> <out.mp4> <clips_dir> [--still]   clips: hero, macro, bath, ceiling, brush, phone, damp (.mp4)"""
import sys,json,os,re,glob,subprocess,numpy as np,cv2,soundfile as sf
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
FD,VO,LOGO,FT,OUT,CD=sys.argv[1:7];av=sys.argv;sys.argv=['x','0',os.path.dirname(LOGO),'',FT,'']
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','make.py')).read().split('def build(')[0];exec(src.replace("vids=json.load(open(here+'/videos.json'))",''))
OUT=av[5];SRF=12;J=json.load(open(VO[:-4]+'.json'));vo,_=sf.read(VO);T=J['total'];seg=J['seg'];SH=['layers']
cuts=[0]+[(seg[q][1]+seg[q+1][0])/2 for q in range(6)]+[T]
ims={s:[cv2.cvtColor(cv2.imread(p),cv2.COLOR_BGR2RGB) for p in sorted(glob.glob(f'{FD}/{s}/{s}_*.jpg'))] for s in SH}
# smooth 12 -> 30 fps with optical flow
def clip(n):
    c=cv2.VideoCapture(f'{CD}/{n}.mp4');r=c.get(cv2.CAP_PROP_FPS);L=[]
    while 1:
        ok,f=c.read()
        if not ok:break
        h,w=f.shape[:2];z=max(W/w,H/h);f=cv2.resize(f,(round(w*z),round(h*z)),interpolation=cv2.INTER_CUBIC);y,x=(f.shape[0]-H)//2,(f.shape[1]-W)//2
        L.append(cv2.cvtColor(f[y:y+H,x:x+W],cv2.COLOR_BGR2RGB))
    return r,L
CL={n:clip(n) for n in('hero','macro','bath','ceiling','brush','phone','damp')}
OFF={'brush':1.9}
def mov(n,t,d):
    t+=OFF.get(n,0);d+=OFF.get(n,0)
    r,L=CL[n];sp=min(1,(len(L)-1)/r/d) # stretch a clip that is shorter than its line
    x=min(t*sp*r,len(L)-1.001);q=int(x);u=float(x-q)
    return L[round(x)].astype(np.float32) if sp>.97 else L[q].astype(np.float32)*(1-u)+L[q+1].astype(np.float32)*u
def flow(a,b):
    g=lambda x:cv2.resize(cv2.cvtColor(x,cv2.COLOR_RGB2GRAY),None,fx=.5,fy=.5)
    d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);f=d.calc(g(a),g(b),None);return cv2.resize(f,(a.shape[1],a.shape[0]))*2
fc={}
def pic(s,t):
    L=ims[s];x=min(max(t*SRF,0),len(L)-1.001) if len(L)>1 else 0;q=int(x);u=float(x-q)
    if u<.02 or len(L)<2:im=L[q].astype(np.float32)
    elif s=='hero':im=L[q].astype(np.float32)*(1-u)+L[q+1].astype(np.float32)*u
    else:
        if (s,q) not in fc:fc.clear();fc[(s,q)]=(flow(L[q],L[q+1]),flow(L[q+1],L[q]))
        f,b=fc[(s,q)];h,w=f.shape[:2];gx,gy=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32))
        A=cv2.remap(L[q],gx-f[...,0]*u,gy-f[...,1]*u,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32);B=cv2.remap(L[q+1],gx-b[...,0]*(1-u),gy-b[...,1]*(1-u),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32);im=A*(1-u)+B*u
    im=cv2.resize(im,(W,H),interpolation=cv2.INTER_CUBIC);return cv2.addWeighted(im,1.35,cv2.GaussianBlur(im,(0,0),1.8),-.35,0)
yy,xx=np.mgrid[0:H,0:W];vig=(1-.28*np.clip(((xx/W-.5)**2*1.6+(yy/H-.5)**2*1.5)*2,0,1)).astype(np.float32)[...,None]
rng=np.random.default_rng(1);gr=[cv2.resize(rng.normal(0,3.2,(H//2,W//2)).astype(np.float32),(W,H))[...,None] for _ in range(6)]
# captions
caps=[]
for j,l in enumerate(J['lines']):
    ws=l.split();wt=[len(re.sub(r'\W','',w))+1.5+(4 if w[-1] in '.?!' else 1.5 if w[-1]==',' else 0) for w in ws];wt[-1]-=3.5;t0,t1=seg[j];e=np.cumsum([0]+wt)/sum(wt)*(t1-t0-.06)+t0;q=0
    for c in chunks(l):
        for h in range(len(c)):caps.append((e[q+h],e[q+h+1],c,h,j))
        q+=len(c)
def wt(word,j):
    return next(c[0] for c in caps if c[4]==j and re.sub(r'\W','',c[2][c[3]]).lower()==word)
def shots():
    # (start, name) for every cut; two lines are split at a word
    one=max(c[0] for c in caps if c[4]==4 and re.sub(r'\W','',c[2][c[3]]).lower()=='and')-.12
    ph=[c[0] for c in caps if c[4]==5 and c[2][c[3]].lower()=='a'][-1]-.15
    return [(0,'hero'),(cuts[1],'macro'),(cuts[2],'layers'),(cuts[3],'bath'),(cuts[4],'damp'),(one,'ceiling'),(cuts[5],'brush'),(ph,'phone'),(cuts[6],'end')]
ST=shots();EDG=[x for x,_ in ST]
def lay(fn):
    im=Image.new('RGBA',(W,H));fn(ImageDraw.Draw(im));return arr(im)
def big(lines,y,sz):
    def f(d):
        for r,(x,c) in enumerate(lines):text(d,(W/2,y+r*sz*1.1),x,font(sz,900),c)
    return lay(f)
WH=(255,255,255);hook=big([('YOUR SHOWER',WH),('TILES ARE',WH),('NOT WATERPROOF',GOLD)],330,92)
NAMES=['Tiles','Adhesive','TANKING','Wall board','Timber frame'];LT=[1.7,2.0,2.3,2.6,2.9]
def labels(fr,t):
    q=min(int(t*SRF),len(ims['layers'])-2);u=t*SRF-q;im=None
    for i,(n,t0) in enumerate(zip(NAMES,LT)):
        a=min(max((t-t0)/.35,0),1)
        if a<=0:continue
        hot=n=='TANKING'
        # labels stand in a neat stair above the stack
        lx,ly={0:(900,490),1:(700,390),2:(470,270),3:(300,390),4:(180,490)}[i]
        im=im or Image.new('RGBA',(W,H));d=ImageDraw.Draw(im);A=int(255*a);f=font(58 if hot else 38,900 if hot else 700);w=d.textlength(n,font=f)
        top=TOPS(i,q,u);d.line((lx,ly,top[0],top[1]),fill=(GOLD if hot else WH)+(int(A*.8),),width=4 if hot else 3);d.ellipse((top[0]-9,top[1]-9,top[0]+9,top[1]+9),fill=(GOLD if hot else WH)+(A,))
        hh=46 if hot else 32;d.rounded_rectangle((lx-w/2-26,ly-hh,lx+w/2+26,ly+hh),hh,fill=(GOLD if hot else NAVY)+(A,));d.text((lx,ly),n,font=f,fill=(NAVY if hot else WH)+(A,),anchor='mm')
    if im:over(fr,arr(im))
# where each layer shows, in pixels of the 648 wide render, at frames 20, 35 and 60: tiles, adhesive, tanking, board, frame
PX=[(340,380,414),(197,243,289),(143,168,194),(108,108,112),(75,42,22)]
def TOPS(i,q,u):return float(np.interp(q+u,(20,35,60),PX[i]))*W/648,700
tag=lay(lambda d:(d.rounded_rectangle((60,150,60+420,150),1,fill=(0,0,0,0)),d.text((W/2,1720),'@arkivongroupltd',font=font(34,700),fill=WH+(190,),anchor='mm')))
lg=Image.open(LOGO).convert('RGBA');lg=lg.resize((640,int(640*lg.height/lg.width)),Image.LANCZOS)
def endl():
    im=Image.new('RGBA',(W,H),NAVY+(185,));d=ImageDraw.Draw(im);d.rounded_rectangle((140,470,940,790),44,fill=WH+(255,));im.paste(lg,(220,630-lg.height//2),lg)
    d.text((W/2,900),'One tip. Every day.',font=font(70,900),fill=GOLD+(255,),anchor='mm');d.text((W/2,1000),'Follow @arkivongroupltd',font=font(50,700),fill=WH+(255,),anchor='mm');d.text((W/2,1560),'WhatsApp 07754 690740',font=font(42,600),fill=WH+(255,),anchor='mm');return arr(im)
END=endl();cache={}
def frame(t,k=0):
    j=min(int(np.searchsorted(cuts,t,'right'))-1,6);a=cuts[j]
    k2=int(np.searchsorted(EDG,t,'right'))-1;b0,n=ST[k2];b1=(EDG+[T])[k2+1]
    if n=='layers':fr=pic(n,t-b0)
    elif n!='end':fr=mov(n,t-b0,b1-b0)
    else:fr=cv2.GaussianBlur(mov('hero',t-b0,T-b0),(0,0),7)
    fr=fr*vig+gr[k%6]
    if j==0:
        s=min(t/.18,1);over(fr,hook,s)
    if j==2:labels(fr,t-a)
    if j<6:over(fr,tag)
    else:over(fr,END,min((t-a)/.35,1))
    cur=[c for c in caps if c[0]<=t+.03]
    if cur and 0<j:
        c=cur[-1]
        if c[4]==j and t<c[1]+.3:
            key=(id(c[2]),c[3])
            if key not in cache:cache.clear();cache[key]=capl(c[2],c[3])
            over(fr,cache[key])
    if 0<k2 and t-b0<.1:fr=fr+(255-fr)*.14*(1-(t-b0)/.1)
    return np.clip(fr,0,255).astype(np.uint8)
if '--still' in av:
    ts=[(x+y)/2+.25*(y-x) for x,y in zip(EDG,EDG[1:]+[T])];cv2.imwrite(OUT,cv2.cvtColor(np.hstack([cv2.resize(frame(t),(360,640),interpolation=cv2.INTER_AREA) for t in ts]),cv2.COLOR_RGB2BGR));sys.exit()
# sound: low cinematic bed, water, whooshes, hits, drips
n=len(vo);t=np.arange(n)/SR;rg=np.random.default_rng(3)
def filt(x,lo,hi):
    X=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);X*=1/(1+(f/hi)**4)*(f/lo)**4/(1+(f/lo)**4);return np.fft.irfft(X,len(x))
bed=np.zeros(n);bar=3.4
for b in range(int(T/bar)+1):
    root=[55,43.65,65.41,49][b%4];s=int(b*bar*SR);L=min(int((bar+1.6)*SR),n-s)
    if L<=0:break
    tt=np.arange(L)/SR;en=np.minimum(tt/1.2,1)*np.clip((bar+1.6-tt)/1.6,0,1)
    for m,g in((1,.5),(2,.3),(3,.16),(4,.12),(4.757,.09),(6,.07)):
        for d in(-.3,.3):bed[s:s+L]+=g*.5*en*np.sin(2*np.pi*(root*m+d)*tt+m)
    for q in range(4):
        p=s+int(q*bar/4*SR);M=min(int(2*SR),n-p)
        if M>0:
            tq=np.arange(M)/SR;fq=root*[8,12,9.514,16][q];bed[p:p+M]+=.13*np.exp(-2.6*tq)*np.minimum(tq/.006,1)*np.sin(2*np.pi*fq*tq)
bed/=np.abs(bed).max();fx=np.zeros(n)
def add(x,at,g):
    p=max(0,int(at*SR));m=min(len(x),n-p);fx[p:p+m]+=x[:m]*g
def whoosh(d=.7):
    m=int(d*SR);e=np.sin(np.linspace(0,np.pi,m))**2;return filt(rg.normal(0,1,m),300,2600)*e
def hit():
    m=int(1.4*SR);q=np.arange(m)/SR;return np.sin(2*np.pi*(48*q+22*(1-np.exp(-9*q))/9*2))*np.exp(-3.2*q)
def drip():
    m=int(.22*SR);q=np.arange(m)/SR;return np.sin(2*np.pi*(900*q+2600*q*q))*np.exp(-22*q)
w=filt(rg.normal(0,1,n),700,7000);w/=np.abs(w).max();ew=np.clip((cuts[2]-t)/.5,0,1)*np.minimum(t/.1,1)*np.where(t<cuts[1],1,.45);fx+=w*ew*.16
add(hit(),0,.5);[add(whoosh(),c-.35,.10) for c in EDG[1:-1]];add(whoosh(1.9),cuts[2]+.2,.12);add(hit(),wt('tanking',2),.4);add(hit(),EDG[5]+.02,.35)
for q in range(4):add(drip(),EDG[5]+.5+q*.8,.2) if EDG[5]+.5+q*.8<cuts[5] else None
[add(drip(),cuts[1]+x,.09) for x in(.7,1.9,2.6,3.8)]
ck=rg.normal(0,1,500)*np.exp(-np.arange(500)/70);sh=min(wt('photo',5)+.1,cuts[6]-.2);add(ck,sh,.12);add(ck,sh+.07,.1)
env=np.convolve(np.abs(vo),np.ones(4800)/4800,'same');dk=1-.55*np.clip(env/.05,0,1)
# a touch of room around the voice so it does not sound dry
ir=np.zeros(int(.22*SR));ir[0]=1;q=np.arange(len(ir))/SR;ir+=rg.normal(0,.018,len(ir))*np.exp(-26*q)*(q>.008);v=np.convolve(vo,ir)[:n];v+=.18*filt(v,90,220);v/=np.abs(v).max()
fade=np.clip((T-t)/1.1,0,1);mix=v*.82+(bed*.30+fx)*dk*fade;sf.write(OUT[:-4]+'.wav',mix/np.abs(mix).max()*.9,SR)
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i',OUT[:-4]+'.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-c:v','libx264','-preset','medium','-crf','20','-maxrate','8M','-bufsize','16M','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',OUT],stdin=subprocess.PIPE)
for k in range(int(T*30)):p.stdin.write(frame(k/30,k).tobytes())
p.stdin.close();print(OUT,round(T,1),p.wait())
