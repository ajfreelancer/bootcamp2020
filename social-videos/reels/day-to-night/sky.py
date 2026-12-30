import cv2,numpy as np,sys,subprocess
from concurrent.futures import ProcessPoolExecutor
cv2.setNumThreads(1)
FPS=30;DUR=14.0;N=int(FPS*DUR);CW,CH=1200,2133;OY=CH-1600;OW,OH=1080,1920;HZ=OY+590
src=cv2.imread('ph2/hip-roof-r_0.jpg').astype(np.float32)/255
S=1200/1100
def ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def matte():
    L=cv2.cvtColor(src,cv2.COLOR_BGR2LAB);l,a,b=cv2.split(L)
    ok=((l>50)&(a<4)&(b<6)).astype(np.uint8)
    ok[int(600*S):]=0
    n,lab,st,_=cv2.connectedComponentsWithStats(ok,connectivity=4)
    keep=np.zeros_like(ok)
    for i in range(1,n):
        x,y,w,h,A=st[i]
        if A>12 and (y<int(330*S) or i==lab[5,5]) :keep[lab==i]=1
    m=lab==lab[5,5];keep=(keep|m).astype(np.uint8)
    # tiny holes between antenna bars belong to the sky only if they are bright
    sk=keep.astype(np.float32)
    # local sky brightness, from sky pixels only
    w=cv2.GaussianBlur(sk,(0,0),14)+1e-3;ls=cv2.GaussianBlur(l*sk,(0,0),14)/w
    hard=cv2.GaussianBlur(cv2.erode(keep,np.ones((3,3))).astype(np.float32),(0,0),1.0)
    thin=np.clip((ls-l)/(ls-22)*1.35-.08,0,1)          # dark thin things in the sky
    big=cv2.morphologyEx(1-keep,cv2.MORPH_OPEN,np.ones((9,9)));near=cv2.GaussianBlur(big.astype(np.float32),(0,0),1.2)
    fg=np.where(l<ls-7,thin,0);fg=np.maximum(fg,near);fg=np.maximum(fg,1-np.clip(hard*1.15,0,1))*1.0
    fg[int(600*S):]=1
    # colour without the bright sky fringe
    e=cv2.erode(src,np.ones((5,5)));k=cv2.GaussianBlur(cv2.dilate(keep,np.ones((7,7))).astype(np.float32),(0,0),1.5)[...,None]
    return np.clip(fg,0,1),src*(1-k)+np.minimum(src,e*1.05)*k
def tex(seed,beta,n=1024):
    r=np.random.default_rng(seed);f=np.fft.fftfreq(n)*n;fx,fy=np.meshgrid(f,f);k=np.hypot(fx,fy);k[0,0]=1
    q=np.fft.ifft2(np.fft.fft2(r.standard_normal((n,n)))*k**(-beta/2)*(k>1.2)).real
    q=(q-q.mean())/q.std();return np.clip(q*.19+.5,0,1).astype(np.float32)
T1,T2,T3=tex(3,3.3),tex(8,2.7),tex(21,3.6)
def samp(T,u,v):
    n=T.shape[0];return cv2.remap(T,np.mod(u,n).astype(np.float32),np.mod(v,n).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
K=[0,.30,.50,.73]                       # day, golden, dusk, night
def key(t,v):
    v=np.array(v,np.float32);i=min(max(np.searchsorted(K,t,'right')-1,0),2);f=ss(K[i],K[i+1],t);return v[i]*(1-f)+v[i+1]*f
rgb=lambda *c:[[x[2]/255,x[1]/255,x[0]/255] for x in c]
ZEN=rgb((84,120,158),(78,98,136),(24,42,86),(7,15,38));MID=rgb((142,170,196),(164,146,146),(62,72,118),(15,30,66));HOR=rgb((206,212,214),(250,184,116),(222,128,84),(52,62,98))
LIT=rgb((246,246,244),(255,196,152),(176,112,116),(38,52,86));SHD=rgb((128,142,158),(112,100,118),(40,46,78),(9,15,34))
yy,xx=np.mgrid[0:HZ+40,0:CW].astype(np.float32)
el=np.clip((HZ+30-yy)/HZ,.012,None);pv=1/(el+.16);pu=(xx-CW*.42)/CW*pv
def sky(t):
    s=t*DUR;hh=(1-np.clip(yy/HZ,0,1))[...,None]
    z,m,h=key(t,ZEN),key(t,MID),key(t,HOR)
    f=ss(0,.42,hh);g=ss(.35,1,hh);c=h*(1-f)+m*f;c=c*(1-g)+z*g
    # low sun glow behind the roof, on the left
    G=key(t,[.10,.62,.42,0]);d=np.exp(-(((xx-CW*.16)/520)**2+((yy-HZ+60)/330)**2))[...,None];c=c+d*G*np.array([.18,.42,.78],np.float32)
    w1=samp(T3,pu*150+s*9,pv*110+s*5)-.5
    U=pu*330+s*26+w1*95;V=pv*250+s*13+w1*70
    def den(du=0,dv=0):return .72*samp(T1,U+du,V+dv)+.20*samp(T2,(U+du)*1.7+s*9,(V+dv)*1.7)+.08*samp(T2,(U+du)*4.3-s*14,(V+dv)*4.3+300)
    D=den();cov=key(t,[.42,.44,.455,.47]);a=ss(cov,cov+.27,D)
    lit=ss(-.05,1.1,.56+(D-den(-20,26))*4.0-(D-cov-.13)*1.3)[...,None]
    cl=key(t,SHD)*(1-lit)+key(t,LIT)*lit
    haze=ss(.02,.30,hh);cl=cl*haze+(cl*.35+c*.65)*(1-haze)
    a=(a*key(t,[.96,.92,.86,.70]))[...,None];c=c*(1-a)+cl*a
    if t>.56:
        q=ss(.58,.80,t);r=np.random.default_rng(5);st=np.zeros(yy.shape,np.float32);X=r.integers(0,CW,240);Y=(r.random(240)**1.4*HZ*.62).astype(int);st[Y,X]=r.random(240)**2.2*1.5+.15
        c=c+(cv2.GaussianBlur(st,(0,0),.95)*4.2)[...,None]*q*(1-a)
    return c
A,FG=matte()
X,Y=np.meshgrid(np.arange(1200,dtype=np.float32),np.arange(1600,dtype=np.float32))
hipx=(402+(Y/S-230)*(640-402)/(1290-230))*S;hw=20+Y*.055
RP=ss(-hw,hw,X-hipx)[...,None]                       # 0 left slope, 1 right slope
dep=ss(200*S,1250*S,Y)[...,None]
WIN=np.zeros((1600,1200),np.float32);cv2.fillPoly(WIN,[(np.array([[822,403],[846,405],[934,474],[916,476]])*S).astype(np.int32)],1.0);WIN=cv2.GaussianBlur(WIN,(0,0),1.1)
WG=cv2.GaussianBlur(WIN,(0,0),26)+.6*cv2.GaussianBlur(WIN,(0,0),70)
def roof(t):
    L=FG**1.0;g=L.mean(2,keepdims=True)
    sat=key(t,[1.10,1.12,.86,.60]);c=g+(L-g)*sat
    left=key(t,rgb((250,255,262),(342,238,176),(128,104,140),(58,74,122)));right=key(t,rgb((272,272,272),(196,164,160),(92,94,140),(46,64,112)))
    c=c*(left*(1-RP)+right*RP)
    # crisper tiles in raking evening light
    r=key(t,[.25,.75,.45,.3]);c=c*(1+r*DET)
    n=ss(.46,.70,t)
    if n>0:
        lamp=np.exp(-(((X-90)/520)**2+((Y-1330)/430)**2))[...,None];c=c+FG*lamp*n*np.array([.16,.40,.74],np.float32)*.85
        c=c+WG[...,None]*n*np.array([.10,.36,.72],np.float32)*1.0*FG*2.2
        c=c*(1-WIN[...,None]*n)+WIN[...,None]*n*np.array([.34,.66,.92],np.float32)*(.72+.35*ss(395*S,480*S,Y)[...,None])
    c=c*(1-.40*ss(880*S,1420*S,Y)[...,None]*(.55+.45*n))
    return c
gr=FG.mean(2);DET=np.clip((gr-cv2.GaussianBlur(gr,(0,0),7))/(cv2.GaussianBlur(gr,(0,0),7)+.12),-.6,.8)[...,None]
AA=A[...,None]
def frame(i):
    t=i/(N-1);p=np.zeros((CH,CW,3),np.float32);k=sky(t)
    p[:k.shape[0]]=k;p[k.shape[0]:]=k[-1:].mean((0,1))
    e=ss(0,1,t)*.35+t*.65
    def warp(im,z,fx,fy):
        w=CW/z;h=w*OH/OW;x0=np.clip(fx*CW-w/2,0,CW-w);y0=np.clip(fy*CH-h/2,0,CH-h);M=np.array([[OW/w,0,-x0*OW/w],[0,OW/w,-y0*OW/w]],np.float32)
        return cv2.warpAffine(im,M,(OW,OH),flags=cv2.INTER_CUBIC if im.ndim==3 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    bg=warp(p,1.0+.035*e,.5,.45)
    r=roof(t);full=np.zeros((CH,CW,3),np.float32);full[OY:]=r;af=np.zeros((CH,CW),np.float32);af[OY:]=A
    z=1.0+.13*e;fg=warp(full,z,.43,.62);al=warp(af,z,.43,.62)[...,None]
    o=bg*(1-al)+fg*al
    b=cv2.GaussianBlur(np.clip(o-.62,0,None),(0,0),22);o=o+b*.5
    o=np.clip(o,0,None);o=o/(1+.18*o**2)*1.12
    q=np.random.default_rng(i).standard_normal((OH,OW)).astype(np.float32)[...,None]*.007
    return (np.clip(o+q,0,1)*255).astype(np.uint8)
def part(a):
    k,x,y=a;p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{OW}x{OH}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','12','-preset','fast','-pix_fmt','yuv420p',f'seg{k}.mp4'],stdin=subprocess.PIPE)
    for i in range(x,y):p.stdin.write(frame(i).tobytes())
    p.stdin.close();p.wait()
if __name__=='__main__':
    if sys.argv[1]=='test':
        with ProcessPoolExecutor(4) as e:F=list(e.map(frame,[int(float(a)*(N-1)) for a in sys.argv[2:]]))
        cv2.imwrite('test.jpg',np.hstack([cv2.resize(f,(540,960),interpolation=cv2.INTER_AREA) for f in F]),[1,88])
    else:
        c=np.linspace(0,N,5).astype(int)
        with ProcessPoolExecutor(4) as e:list(e.map(part,[(k,c[k],c[k+1]) for k in range(4)]))
        open('l.txt','w').write(''.join(f"file 'seg{k}.mp4'\n" for k in range(4)));subprocess.run('ffmpeg -v error -y -f concat -safe 0 -i l.txt -c:v libx264 -crf 14 -g 15 -preset medium -pix_fmt yuv420p bg.mp4',shell=True)
