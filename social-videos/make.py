"""Arkivon voiced reels. usage: [VOICE=dir] make.py <index|all> <photos> <models> <font> <outdir> [--still]"""
import sys,json,os,subprocess,re
import numpy as np,cv2,soundfile as sf
from PIL import Image,ImageDraw,ImageFont
W,H,FPS,SR=1080,1920,30,24000
NAVY=(11,31,58);GOLD=(224,185,58);DG=(201,162,39)
i,PH,MD,FT,OUT=sys.argv[1:6];here=os.path.dirname(os.path.abspath(__file__))
vids=json.load(open(here+'/videos.json'))
cv2.setNumThreads(1)
def font(s,w=800):
    f=ImageFont.truetype(FT,s);f.set_variation_by_axes([w]);return f
def trim(a):
    n=np.where(np.abs(a)>0.01)[0];return a[max(0,n[0]-600):n[-1]+1800]
def music(n,seed):
    rng=np.random.default_rng(seed);root=[220,196,207.65,233.08][seed%4];t=np.arange(n)/SR;o=np.zeros(n)
    ch=[(0,4,7,11),(-3,0,4,7),(-7,-3,0,4),(-5,-1,2,5)];bar=2.6
    for b in range(int(n/SR/bar)+1):
        c=ch[b%4];s=int(b*bar*SR);L=min(int((bar+1)*SR),n-s)
        if L<=0:break
        tt=np.arange(L)/SR;env=np.minimum(tt/0.9,1)*np.clip((bar+1-tt)/1.0,0,1)
        for k in c:
            f=root*2**(k/12)
            for d in(-.4,.4):o[s:s+L]+=.05*env*np.sin(2*np.pi*(f+d)*tt)
        o[s:s+L]+=.09*env*np.sin(2*np.pi*root/2*2**(c[0]/12)*tt)
        for q in range(8):
            p=s+int(q*bar/8*SR);M=min(int(1.2*SR),n-p)
            if M<=0:break
            tq=np.arange(M)/SR;f=2*root*2**(c[[0,2,1,3,2,1,3,2][q]]/12)
            o[p:p+M]+=.06*np.exp(-4*tq)*np.minimum(tq/.005,1)*(np.sin(2*np.pi*f*tq)+.25*np.sin(4*np.pi*f*tq))
    o*=np.minimum(t/.4,1)*np.clip((n/SR-t)/1.5,0,1);return o/np.abs(o).max()
def text(d,xy,s,f,fill,anchor='mm'):
    d.text((xy[0]+3,xy[1]+4),s,font=f,fill=(0,0,0,150),anchor=anchor,stroke_width=3,stroke_fill=(0,0,0,110));d.text(xy,s,font=f,fill=fill,anchor=anchor)
def arr(im):
    a=np.asarray(im).astype(np.float32);return a[...,:3],a[...,3:]/255
def over(fr,l,al=1.0,dy=0):
    rgb,a=l
    if dy:rgb=np.roll(rgb,dy,0);a=np.roll(a,dy,0)
    ys=np.where(a.max((1,2))>0)[0];y0,y1=ys[0],ys[-1]+1;a=a[y0:y1]*al
    fr[y0:y1]=fr[y0:y1]*(1-a)+rgb[y0:y1]*a
def load(p,n):
    im=cv2.cvtColor(cv2.imread(f'{PH}/{p}-{n}.jpg'),cv2.COLOR_BGR2RGB);s=H*1.2/im.shape[0]
    s=max(s,W*1.2/im.shape[1])
    if s>1:
        im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_LANCZOS4);im=cv2.addWeighted(im,1.45,cv2.GaussianBlur(im,(0,0),2),-.45,0)
    return im
def shot(im,a,b,u):
    u=u*u*(3-2*u)*.5+u*.5;fx,fy,z=[a[k]+(b[k]-a[k])*u for k in range(3)]
    h,w=im.shape[:2];s=max(W/w,H/h)*z;cw,ch=W/s,H/s
    x=np.clip(fx*w,cw/2,w-cw/2)-cw/2;y=np.clip(fy*h,ch/2,h-ch/2)-ch/2
    return cv2.warpAffine(im,np.float32([[s,0,-x*s],[0,s,-y*s]]),(W,H),flags=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC).astype(np.float32)
def chunks(line):
    ws=line.split();out=[];c=[]
    for w in ws:
        c.append(w)
        if len(c)>=4 or w[-1] in '.,?!' and len(c)>=2 or len(' '.join(c))>17:out.append(c);c=[]
    if c:
        if out and len(c)==1 and len(out[-1])<4 and out[-1][-1][-1] not in '.?!':out[-1]+=c
        else:out.append(c)
    return out
def capl(ws,hi):
    im=Image.new('RGBA',(W,H));d=ImageDraw.Draw(im);f=font(74);sp=20
    lines=[[]]
    for k,w in enumerate(ws):
        if sum(d.textlength(x,font=f)+sp for _,x in lines[-1])+d.textlength(w,font=f)>860:lines.append([])
        lines[-1].append((k,w))
    bw=max(sum(d.textlength(w,font=f)+sp for _,w in l)-sp for l in lines);d.rounded_rectangle((W/2-bw/2-38,1350-62,W/2+bw/2+38,1350+94*(len(lines)-1)+62),30,fill=NAVY+(205,))
    for r,l in enumerate(lines):
        x=W/2-(sum(d.textlength(w,font=f)+sp for _,w in l)-sp)/2
        for k,w in l:text(d,(x,1350+r*94),w,f,GOLD if k==hi else (255,255,255),'lm');x+=d.textlength(w,font=f)+sp
    return arr(im)
def build(v,seed):
    vd=os.environ.get('VOICE')
    if vd:
        # natural narration made by cinematic/voice.py: <VOICE>/v_<id>.wav and .json
        vw,_=sf.read(f"{vd}/v_{v['id']}.wav");vs=json.load(open(f"{vd}/v_{v['id']}.json"))['seg'];say=lambda j,l:vw[int(vs[j][0]*SR):int(vs[j][1]*SR)]
    else:
        from kokoro_onnx import Kokoro
        k=Kokoro(MD+'/kokoro-v1.0.onnx',MD+'/voices-v1.0.bin');say=lambda j,l:trim(k.create(l,voice='bm_george',speed=1.02,lang='en-gb')[0])
    segs=[(s[1]) for s in v['scenes']]+[v['cta']];au=[];caps=[];cuts=[0];pos=int(.25*SR);au.append(np.zeros(pos))
    for j,l in enumerate(segs):
        a=say(j,l);dur=len(a)/SR;t0=pos/SR
        ws=l.split();wt=[len(re.sub(r'\W','',w))+1.5+(3.5 if w[-1] in '.?!' else 2 if w[-1]==',' else 0) for w in ws];wt[-1]-=3 if ws[-1][-1] in '.?!' else 0
        e=np.cumsum([0]+wt)/sum(wt)*(dur-.08)+t0;q=0
        for c in chunks(l):
            for h in range(len(c)):caps.append((e[q+h],e[q+h+1],c,h,j))
            q+=len(c)
        g=np.zeros(int(.28*SR));au+= [a,g];pos+=len(a)+len(g);cuts.append(pos/SR-.14)
    tail=2.2;au.append(np.zeros(int(tail*SR)));vo=np.concatenate(au);vo/=np.abs(vo).max();T=len(vo)/SR
    env=np.convolve(np.abs(vo),np.ones(4800)/4800,'same');duck=.26-.14*np.clip(env/.06,0,1)
    mix=vo*.85+music(len(vo),seed)*duck
    wav=f"{OUT}/{v['id']}.wav";sf.write(wav,mix,SR);sf.write(f"{OUT}/{v['id']}-voice.wav",vo,SR)
    cuts[-1]=T;n=len(v['scenes']);ims=[load(v['p'],s[0]) for s in v['scenes']]
    g=np.zeros((H,W,4),np.float32);y=np.arange(H)/H;al=np.clip((y-.62)/.38,0,1)*.5;ht=np.clip((.46-y)/.16,0,1)*.62;grad=(np.ones((H,W,3),np.float32)*NAVY,np.repeat(al[:,None,None],W,1).astype(np.float32));hg=(grad[0],np.repeat(ht[:,None,None],W,1).astype(np.float32))
    im=Image.new('RGBA',(W,H));d=ImageDraw.Draw(im);f=font(34,700);s='ARKIVON GROUP  |  '+v['place'];w=d.textlength(s,font=f)
    d.rounded_rectangle((60,235,60+w+56,301),33,fill=NAVY+(225,));d.text((88,268),s,font=f,fill=GOLD,anchor='lm');tag=arr(im)
    im=Image.new('RGBA',(W,H));d=ImageDraw.Draw(im);sz=132
    while max(d.textlength(x,font=font(sz,900)) for x in v['hook'])>940:sz-=2
    for r,x in enumerate(v['hook']):text(d,(64,410+r*int(sz*1.08)),x,font(sz,900),GOLD if r==len(v['hook'])-1 else (255,255,255),'lm')
    hook=arr(im)
    # end card
    ec=Image.new('RGB',(W,H),NAVY);d=ImageDraw.Draw(ec);d.rounded_rectangle((110,400,970,760),44,fill=(255,255,255))
    lg=Image.open(PH+'/logo.png').convert('RGBA');lg=lg.resize((680,int(680*lg.height/lg.width)),Image.LANCZOS);ec.paste(lg,(200,580-lg.height//2),lg)
    d.text((540,880),'Family-run builders in London',font=font(46,600),fill=(255,255,255),anchor='mm');d.rectangle((480,950,600,956),fill=DG)
    d.text((540,1050),'WhatsApp',font=font(48,600),fill=(255,255,255),anchor='mm');d.text((540,1140),'07754 690740',font=font(96,900),fill=GOLD,anchor='mm')
    d.text((540,1610),'Follow @arkivongroupltd',font=font(44,700),fill=(255,255,255),anchor='mm');end=np.asarray(ec).astype(np.float32)
    cache={}
    def frame(t):
        j=min(np.searchsorted(cuts,t,'right')-1,n)
        def sc(j):
            if j==n:return end.copy()
            s=v['scenes'][j];a,b=cuts[j],cuts[j+1]+.3;return shot(ims[j],s[2],s[3],min(max((t-a)/(b-a),0),1))
        fr=sc(j)
        if j>0 and t-cuts[j]<.3:
            u=(t-cuts[j])/.3;fr=sc(j-1)*(1-u)+fr*u
        ga=1 if j<n else max(0,1-(t-cuts[n])/.3)
        if ga>0:
            over(fr,grad,ga);over(fr,tag,ga)
            ha=1 if t<cuts[1]-.25 else max(0,1-(t-cuts[1]+.25)/.25)
            if ha>0:over(fr,hg,ha);over(fr,tag);over(fr,hook,ha)
        cur=[c for c in caps if c[0]<=t+.04]
        if cur:
            c=cur[-1]
            if t<c[1]+.25 and c[4]==j or t<c[1]:
                key=(id(c[2]),c[3])
                if key not in cache:cache.clear();cache[key]=capl(c[2],c[3])
                over(fr,cache[key])
        return np.clip(fr,0,255).astype(np.uint8)
    if '--still' in sys.argv:
        ts=[.6]+[(cuts[q]+cuts[q+1])/2 for q in range(1,n)]+[T-3]
        cv2.imwrite(f"{OUT}/{v['id']}-still.jpg",cv2.cvtColor(np.hstack([cv2.resize(frame(t),(360,640),interpolation=cv2.INTER_AREA) for t in ts]),cv2.COLOR_RGB2BGR));print(v['id'],round(T,1));return
    out=f"{OUT}/{v['id']}.mp4"
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',wav,'-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',out],stdin=subprocess.PIPE)
    for q in range(int(T*FPS)):p.stdin.write(frame(q/FPS).tobytes())
    p.stdin.close();print(out,round(T,1),p.wait())
for q,v in enumerate(vids):
    if i in('all',str(q+1)):build(v,q)
