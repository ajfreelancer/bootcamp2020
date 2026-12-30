"""Strong-motion reels: the camera flies inside real photos (3D from a depth map) and the rooms break up and rebuild.
motion.py <name> <pics> <voice.wav> <logo.png> <font> <out.mp4> [--at t,t,.. | --part i/n | --join n | --sound]     shots are in reels.py"""
import sys,os,re,json,subprocess,math
from scipy.ndimage import map_coordinates
here=os.path.dirname(os.path.abspath(__file__));av=sys.argv
NAME,PIC,VO,LOGO,FT,OUTF=av[1:7]
sys.argv=['x','0',PIC,'',FT,'']
src=open(here+'/../make.py').read().split('def build(')[0];exec(src.replace("vids=json.load(open(here+'/videos.json'))",'').replace("here=os.path.dirname(os.path.abspath(__file__))",''))
sys.path.insert(0,here);from reels import REELS,PAIRS,SOFT
C=REELS[NAME];J=json.load(open(VO[:-4]+'.json'));vo,_=sf.read(VO);T=J['total'];seg=J['seg'];N=len(seg);WH=(255,255,255)
cuts=[0]+[(seg[q][1]+seg[q+1][0])/2 for q in range(N-1)]+[T]
caps=[]
for j,l in enumerate(J['lines']):
    ws=l.split();wt=[len(re.sub(r'\W','',w))+1.5+(4 if w[-1] in '.?!' else 1.5 if w[-1]==',' else 0) for w in ws];wt[-1]-=3.5;t0,t1=seg[j];e=np.cumsum([0]+wt)/sum(wt)*(t1-t0-.06)+t0;q=0
    for c in chunks(l):
        for h in range(len(c)):caps.append((e[q+h],e[q+h+1],c,h,j))
        q+=len(c)
def when(s,b=0,e=0):
    """'2' start of line 2, '2:tiles+.1' a word, '+.5' after the shot starts, '-.3' before it ends"""
    s=str(s)
    if s[0]=='+':return b+float(s[1:])
    if s[0]=='-':return e-float(s[1:])
    m=re.match(r'(\d+)(?::(\w+))?([+-][\d.]+)?$',s);j=int(m[1]);o=float(m[3] or 0)
    return (cuts[j] if not m[2] else next(c[0] for c in caps if c[4]==j and re.sub(r'\W','',c[2][c[3]]).lower()==m[2]))+o
SH=C['shots']
for q,s in enumerate(SH):s['b']=when(s['at'])
for q,s in enumerate(SH):
    s['e']=SH[q+1]['b'] if q+1<len(SH) else T;assert s['e']>s['b']+.15,(q,s['b'],s['e'])
    s['K']=[(when(k.pop('t'),s['b'],s['e']),k) for k in s['cam']]
    for k in('brk','xray','snap'):
        if k in s:s[k]=dict(s[k],t=[when(x,s['b'],s['e']) for x in s[k]['t']])
HITS=[(s['brk']['t'][0],1.) for s in SH if 'brk' in s]+[(s['b'],.55) for s in SH[1:]]+[(x,.5) for s in SH if 'snap' in s for x in s['snap']['t']]
# ---------- 3D
VS='''#version 330
in vec2 uv;in vec2 c;in float z;in float zc;in vec3 rnd;
uniform float asp,T,spread,cr,sr;uniform int mode,style;uniform vec3 E;uniform vec2 F,sh,off,org;
out vec2 v;out float p;out vec3 wp;out vec2 loc;uniform vec2 cell;
vec3 ray(vec2 u){return vec3((u.x-.5)*asp*2.,(.5-u.y)*2.,1.);}
mat3 rot(vec3 a,float t){float s=sin(t),k=cos(t),o=1.-k;return mat3(o*a.x*a.x+k,o*a.x*a.y-a.z*s,o*a.z*a.x+a.y*s,o*a.x*a.y+a.z*s,o*a.y*a.y+k,o*a.y*a.z-a.x*s,o*a.z*a.x-a.y*s,o*a.y*a.z+a.x*s,o*a.z*a.z+k);}
void main(){
 vec3 P=ray(uv)*z;v=uv;p=0.;loc=(uv-c)/cell+.5;
 if(style>0){
  vec3 K=ray(c)*zc;vec2 d=(c-org)*vec2(asp,1.);float dl=mode==0?length(d)/1.1:mode==1?c.x:mode==2?1.-c.y:mode==3?rnd.x:mode==4?c.y:1.-c.x;
  dl=clamp(dl*.85+rnd.y*.15,0.,1.);p=clamp((T-dl*spread)/(1.-spread),0.,1.);
  vec3 l=P-K;
  if(style==1){float q=p*p*(1.+.6*p);vec3 a=normalize(rnd*2.-1.+vec3(.01));l=rot(a,q*(3.+5.*rnd.z))*l*(1.-.3*p)*(1.-smoothstep(.5,.97,p));
   vec2 n=d/(length(d)+.15);K+=vec3(n.x,-n.y,0.)*zc*q*(1.1+1.2*rnd.x)-vec3(0,1,0)*q*p*zc*.35;K-=(K-E)*min(q*(.25+.40*rnd.y),.62);}
  if(style==2||style==3){float a=p*1.5708;l=rot(style==2?vec3(0,1,0):vec3(1,0,0),a)*l;K-=(K-E)*.18*sin(p*3.1416);}
  if(style==4){float q=p*p*p;l=rot(normalize(vec3(rnd.x-.5,.3,rnd.z-.5)),q*1.6)*l;K+=vec3((rnd.x-.5)*.4,2.6*(rnd.y>.5?1.:-1.),0.)*q*zc;}
  P=K+l;}
 wp=P;vec3 q=P-E;vec2 s=(q.xy-sh*q.z)*F;s=vec2(s.x*540.,s.y*960.);s=vec2(cr*s.x-sr*s.y,sr*s.x+cr*s.y)/vec2(540.,960.)+off*q.z;
 gl_Position=vec4(s,(60.05/59.95)*q.z-2.*60.*.05/59.95,q.z);if(style>0&&p>=1.)gl_Position=vec4(9,9,9,1);
}'''
FS='''#version 330
in vec2 v;in float p;in vec3 wp;in vec2 loc;out vec4 o;uniform sampler2D A,B;uniform vec2 cell;uniform float asp;uniform int style,xr;uniform vec3 circ;uniform mat3 HB;uniform float glow;
void main(){vec3 c=texture(A,1.-abs(mod(v,2.)-1.)).rgb;
 if(xr>0){vec2 d=gl_FragCoord.xy-circ.xy;float r=length(d);vec3 h=HB*vec3(v,1.);vec2 b=h.xy/h.z;float m=smoothstep(circ.z+1.5,circ.z-1.5,r);c=mix(c*mix(1.,.55,smoothstep(0.,60.,circ.z)),texture(B,b).rgb*1.08,m);
  float w=exp(-pow((r-circ.z)/5.,2.));float g=exp(-abs(r-circ.z)/26.);if(circ.z>4.)c=mix(c,vec3(1.,.83,.36),clamp(w+.45*g,0.,1.));}
 if(style>0&&p>0.){vec3 n=normalize(cross(dFdx(wp),dFdy(wp)));float s=min(p*5.,1.);c*=mix(1.,.45+.7*abs(n.z),s);vec2 e=min(loc,1.-loc)*cell*vec2(asp,1.);float k=min(e.x,e.y);c=mix(c,vec3(1.,.80,.32),glow*smoothstep(.0042,.0,k)*smoothstep(0.,.08,p)*(1.-.5*p));}
 o=vec4(c,1.);}'''
GL={}
def gl():
    if GL:return GL
    import moderngl as M
    x=M.create_context(standalone=True,backend='egl');GL.update(M=M,x=x,p=x.program(vertex_shader=VS,fragment_shader=FS),s={},v={},f=x.framebuffer([x.texture((W,H),3)],x.depth_renderbuffer((W,H))));x.enable(M.DEPTH_TEST);return GL
def pic(n):
    g=gl()
    if n not in g['s']:
        im=cv2.cvtColor(cv2.imread(f'{PIC}/{n}.png'),cv2.COLOR_BGR2RGB);h,w=im.shape[:2];t=g['x'].texture((w,h),3,im.tobytes(),alignment=1);t.build_mipmaps();t.filter=(g['M'].LINEAR_MIPMAP_LINEAR,g['M'].LINEAR);t.anisotropy=8;t.repeat_x=t.repeat_y=False;d=np.load(f'{PIC}/{n}.npy').astype(np.float32);
        # only the shape of the room is kept: thin things (studs, spindles, pipes) stay flat on their wall, so no edge tears when the camera moves
        d=1/cv2.GaussianBlur(cv2.medianBlur((1/d).astype(np.float32),5),(0,0),SOFT.get(n,16),borderType=cv2.BORDER_REFLECT)
        d=d/np.median(d)*3;g['s'][n]=(t,w//2,h//2,d)
    return g['s'][n]
def size(n):_,w,h,d=pic(n);return w,h
def z_at(d,u,v):
    a=np.abs(((u+1)%2)-1);b=np.abs(((v+1)%2)-1);h,w=d.shape
    return map_coordinates(d,[b*(h-1),a*(w-1)],order=1)
def mesh(n,nx,ny):
    """cells over the photo and, mirrored, over a border round it, each cut into small quads"""
    g=gl();k=(n,nx,ny)
    if k in g['v']:return g['v'][k]
    d=pic(n)[3];ex,ey=int(np.ceil(nx*.8)),int(np.ceil(ny*.7));sx,sy=max(1,round(132/nx)),max(1,round(216/ny));r=np.random.default_rng(5);out=[]
    ci,cj=np.meshgrid(np.arange(-ex,nx+ex),np.arange(-ey,ny+ey));ci,cj=ci.ravel(),cj.ravel();m=len(ci);R=r.random((m,3))
    a,b=np.meshgrid(np.arange(sx),np.arange(sy));a,b=a.ravel(),b.ravel();o=np.array([(0,0),(1,0),(1,1),(0,0),(1,1),(0,1)])
    la=(a[:,None]+o[None,:,0]).ravel()/sx;lb=(b[:,None]+o[None,:,1]).ravel()/sy;U=(ci[:,None]+la[None])/nx;V=(cj[:,None]+lb[None])/ny
    cu,cv=(ci+.5)/nx,(cj+.5)/ny;Z=z_at(d,U,V);zc=z_at(d,cu,cv);L=U.shape[1];e=lambda q:np.broadcast_to(q[:,None],(m,L))
    D=np.stack([U,V,e(cu),e(cv),Z,e(zc)]+[e(R[:,q]) for q in range(3)],-1).astype('f4').reshape(-1,9)
    vb=g['x'].buffer(D.tobytes());g['v'][k]=g['x'].vertex_array(g['p'],[(vb,'2f 2f 1f 1f 3f','uv','c','z','zc','rnd')],skip_errors=True);return g['v'][k]
EASE=dict(io=lambda u:u*u*(3-2*u),lin=lambda u:u,out=lambda u:1-(1-u)**4,**{'in':lambda u:u**4},snap=lambda u:.5*(2*u)**5 if u<.5 else 1-.5*(2-2*u)**5,back=lambda u:1+2.4*(u-1)**3+1.4*(u-1)**2)
DEF=dict(x=.5,y=.5,z=1.,d=0.,dx=0.,dy=0.,r=0.,ox=0.,oy=0.)
def pose(s,t):
    K=s['K'];cur=dict(DEF);full=[]
    for a,k in K:cur=dict(cur,**{q:v for q,v in k.items() if q!='e'});full.append((a,cur,k.get('e','io')))
    if t<=full[0][0]:p=dict(full[0][1])
    elif t>=full[-1][0]:p=dict(full[-1][1])
    else:
        i=next(q for q in range(len(full)) if full[q][0]>t);a,b=full[i-1],full[i];u=EASE[b[2]]((t-a[0])/(b[0]-a[0]));p={q:a[1][q]+(b[1][q]-a[1][q])*u for q in DEF}
    q=SH.index(s);D=.2
    def tr(x,e,o):
        if x=='whipL':p['ox']-=o*1.5*e
        if x=='whipR':p['ox']+=o*1.5*e
        if x=='whipU':p['oy']+=o*.85*e
        if x=='whipD':p['oy']-=o*.85*e
        if x=='spin':p['r']+=o*170*e;p['z']*=1+.5*e
        if x=='roll':p['r']-=o*80*e;p['z']*=1+.8*e
        if x=='crash':p['z']*=(1+2.2*e if o>0 else 1-.42*e);p['d']+=.35*e if o>0 else 0
        if x=='pull':p['z']*=(1-.42*e if o>0 else 1+2.2*e)
    if t-s['b']<D and q:tr(s.get('tr'),(1-(t-s['b'])/D)**3,-1)
    if s['e']-t<D and q+1<len(SH):tr(SH[q+1].get('tr'),(1-(s['e']-t)/D)**3,1)
    for h,a in HITS:
        if 0<=t-h<.45:w=a*math.exp(-9*(t-h));p['ox']+=.022*w*math.sin(71*(t-h)+h);p['oy']+=.016*w*math.sin(83*(t-h)+2*h);p['r']+=1.5*w*math.sin(63*(t-h)+3*h)
    p['ox']+=.004*math.sin(t*2.1);p['oy']+=.003*math.sin(t*2.7+1);p['r']+=.35*math.sin(t*1.7);return p
def other(p,a,b,w,h,w2,h2):
    """the same framing in the partner photo"""
    r=PAIRS[a+'>'+b];ca=min(w,h*9/16)/p['z'];cb=ca/r[4];q=dict(p);q['x']=(r[2]+(p['x']*w-r[0])/r[4])/w2;q['y']=(r[3]+(p['y']*h-r[1])/r[4])/h2;q['z']=min(w2,h2*9/16)/cb;return q
def setup(n,p):
    w,h=size(n);d=pic(n)[3];z=p['z'];cw=min(w,h*9/16)/max(z,1);ch=cw*16/9;x=float(np.clip(p['x']*w,cw/2,w-cw/2))/w;y=float(np.clip(p['y']*h,ch/2,h-ch/2))/h
    asp=w/h;ra=np.array([(x-.5)*asp*2,(.5-y)*2,1.]);za=float(np.median(z_at(d,np.linspace(x-.06,x+.06,5),np.full(5,y))));A=ra*za;E=A*p['d']+np.array([p['dx'],p['dy'],0])*za;q=A-E
    f=.5*h*(1080/min(w,h*9/16))*z;return dict(asp=asp,E=tuple(E),F=(f/540,f/960),sh=(q[0]/q[2],q[1]/q[2]),off=(p['ox']*2,p['oy']*2),cr=math.cos(math.radians(p['r'])),sr=math.sin(math.radians(p['r'])))
def proj(n,p,u,v):
    S=setup(n,p);z=float(z_at(pic(n)[3],np.array([u]),np.array([v]))[0]);P=np.array([(u-.5)*S['asp']*2,(.5-v)*2,1])*z-np.array(S['E']);x,y=(P[0]/P[2]-S['sh'][0])*S['F'][0]*540,(P[1]/P[2]-S['sh'][1])*S['F'][1]*960
    x,y=S['cr']*x-S['sr']*y,S['sr']*x+S['cr']*y;return W/2+x+S['off'][0]*540,H/2-y-S['off'][1]*960
def draw(n,p,style=0,Tm=0,grid=(1,1),mode=0,org=(.5,.5),spread=.55,xr=None,glow=1.):
    g=gl();P=g['p'];S=setup(n,p);va=mesh(n,*grid);v=dict(S,T=Tm,spread=spread,mode=mode,style=style,org=org,cell=(1/grid[0],1/grid[1]),xr=0,glow=glow,A=0,B=1)
    pic(n)[0].use(0)
    if xr:v.update(xr=1,circ=xr[1],HB=tuple(np.asarray(xr[2],float).T.ravel()));pic(xr[0])[0].use(1)
    for k,x in v.items():
        if k in P:P[k].value=x
    va.render()
STY=dict(explode=1,flip=2,flipx=3,planks=4)
def sub(s,t):
    g=gl();g['f'].use();g['x'].clear(0,0,0,depth=1.);p=pose(s,t);n=s['src'];w,h=size(n);b=s.get('brk')
    if b:
        t0,t1=b['t'];u=min(max((t-t0)/(t1-t0),0),1);to=s['to'];q=other(p,n,to,w,h,*size(to)) if n+'>'+to in PAIRS else dict(p,x=b.get('xy',(.5,.5))[0],y=b.get('xy',(.5,.5))[1]);kw=dict(grid=b.get('grid',(9,16)),mode=b.get('mode',0),org=b.get('org',(.5,.5)),spread=b.get('spread',.5));st=STY[b['style']]
        if b['style'] in('flip','flipx'):
            if u>0:draw(to,q);clear_depth()
            if u<1:draw(n,p,st,u,**kw)
        elif b.get('rev'):
            draw(n,p);clear_depth()
            if u>0:draw(to,q,st,1-u,**kw)
        else:
            if u>0:draw(to,q);clear_depth()
            if u<1:draw(n,p,st,u,**kw)
    elif 'xray' in s:
        x=s['xray'];ts=x['t'];K=x['to'];i=min(max(int(np.searchsorted(ts,t))-1,0),len(ts)-2);u=EASE['io'](min(max((t-ts[i])/(ts[i+1]-ts[i]),0),1));c=[a+(e-a)*u for a,e in zip(K[i],K[i+1])];sx,sy=proj(n,p,c[0]/w,c[1]/h);w2,h2=size(x['src'])
        HM=np.diag([1/w2,1/h2,1])@np.array(PAIRS['H:'+n+'>'+x['src']]())@np.diag([w,h,1]);draw(n,p,xr=(x['src'],(sx,H-sy,max(c[2],.01)),HM))
    else:draw(n,p)
    return np.frombuffer(g['f'].read(components=3,alignment=1),np.uint8).reshape(H,W,3)
def clear_depth():
    g=gl();f=g['f'];f.color_mask=(False,)*4;f.clear(depth=1.);f.color_mask=(True,)*4;f.use()
JIT=np.random.default_rng(0).permutation(64)/64
def shoot(s,t):
    """one frame, with real motion blur: more moments are mixed when the camera is fast"""
    dt=.6/30;a,b=pose(s,max(t,s['b'])),pose(s,min(t+dt,s['e']-1e-4));m=1080*abs(a['ox']-b['ox'])+1920*abs(a['oy']-b['oy'])+960*abs(math.log(b['z']/a['z']))+16*abs(a['r']-b['r'])+1300*abs(a['d']-b['d'])+900*(abs(a['dx']-b['dx'])+abs(a['dy']-b['dy']));k=int(np.clip(m/8,3,30));bx,by=[int(v*.9/k)|1 for v in(1080*abs(a['ox']-b['ox']),1920*abs(a['oy']-b['oy']))]
    if 'brk' in s and s['brk']['t'][0]<=t<=s['brk']['t'][1]:k=max(k,16)
    o=np.zeros((H,W,3),np.uint16)
    for q in range(k):o+=sub(s,min(t+dt*(q+.5)/k,s['e']-1e-4))
    o=o[::-1].astype(np.float32)/k;return cv2.blur(o,(bx,by)) if bx>1 or by>1 else o
# ---------- pictures on top
yy,xx=np.mgrid[0:H,0:W];vig=(1-.30*np.clip(((xx/W-.5)**2*1.6+(yy/H-.5)**2*1.5)*2,0,1)).astype(np.float32)[...,None];rng=np.random.default_rng(4)
gr=[cv2.resize(rng.normal(0,2.4,(H//2,W//2)).astype(np.float32),(W,H))[...,None] for _ in range(6)]
shade=(1-.58*np.clip((860-yy)/420,0,1)).astype(np.float32)[...,None]
def lay(fn):
    im=Image.new('RGBA',(W,H));fn(ImageDraw.Draw(im));return arr(im)
def fitf(x,w,sz):
    while font(sz,900).getlength(x)>w:sz-=2
    return font(sz,900)
HK=[lay(lambda d,x=x,r=r:text(d,(W/2,300+r*122),x,fitf(x,930,112),GOLD if r==C['gold'] else WH)) for r,x in enumerate(C['hook'])]
tag=lay(lambda d:(d.text((W/2,1700),'@arkivongroupltd',font=font(34,700),fill=WH+(200,),anchor='mm')))
lg=Image.open(LOGO).convert('RGBA');lg=lg.resize((640,int(640*lg.height/lg.width)),Image.LANCZOS)
def endl():
    im=Image.new('RGBA',(W,H),NAVY+(180,));d=ImageDraw.Draw(im);d.rounded_rectangle((140,470,940,790),44,fill=WH+(255,));im.paste(lg,(220,630-lg.height//2),lg)
    d.text((W/2,900),C['end'],font=fitf(C['end'],940,72),fill=GOLD+(255,),anchor='mm');d.text((W/2,1000),'Follow @arkivongroupltd',font=font(50,700),fill=WH+(255,),anchor='mm');d.text((W/2,1560),'WhatsApp 07754 690740',font=font(42,600),fill=WH+(255,),anchor='mm');return arr(im)
END=endl();cache={}
def pop(fr,l,u,cy):
    """a line of text slams in from large to its size"""
    if u>=1:return over(fr,l)
    k=1+.9*(1-u)**3;M=np.float32([[k,0,W/2*(1-k)],[0,k,cy*(1-k)]]);over(fr,(cv2.warpAffine(l[0],M,(W,H)),cv2.warpAffine(l[1],M,(W,H))[...,None]))
def labels(fr,s,t):
    im=Image.new('RGBA',(W,H));d=ImageDraw.Draw(im);p=pose(s,t);w,h=size(s['src'])
    for n,(a,px,py,lx,ly,*z) in s['labels'].items():
        a=when(a,s['b'],s['e']);u=min(max((t-a)/.22,0),1)
        if u<=0:continue
        A=int(255*min(max(((when(z[0],s['b'],s['e']) if z else s['brk']['t'][0] if 'brk' in s else s['e']-.12)-t)/.12,0),1))
        if A<=0:continue
        e=EASE['back'](u);x,y=proj(s['src'],p,px/w,py/h);f=font(max(int(46*e),4),900);tw=d.textlength(n,font=f)
        d.line((lx,ly,lx+(x-lx)*u,ly+(y-ly)*u),fill=GOLD+(A,),width=6);r=15*u+10*max(0,math.sin(9*(t-a)))*u;d.ellipse((x-r,y-r,x+r,y+r),outline=GOLD+(A,),width=6) if u>.9 else None;d.rounded_rectangle((lx-tw/2-30*e,ly-44*e,lx+tw/2+30*e,ly+44*e),40*e,fill=GOLD+(A,));d.text((lx,ly),n,font=f,fill=NAVY+(A,),anchor='mm')
    if im.getbbox():over(fr,arr(im))
def prints(fr,s,t):
    """every flash leaves a paper photo that flies up to a pile"""
    i=SH.index(s)
    while i and 'snap' in SH[i-1]:i-=1
    for q,(s,t0,(cx,cy,ro)) in enumerate([(a,x,y) for a in SH[i:SH.index(s)+1] for x,y in zip(a['snap']['t'],a['snap']['to'])]):
        if t<t0+.05:continue
        k=(NAME,q,t0)
        if k not in cache:
            o=np.full((900,720,3),250,np.float32);g=sub(s,(s['b']+s['e'])/2)[::-1].astype(np.float32);o[36:36+728,36:684]=cv2.resize(g[430:1644],(648,728),interpolation=cv2.INTER_AREA);cache[k]=o
        o=cache[k];u=EASE['out'](min((t-t0-.05)/.42,1));z=1.55+(.52-1.55)*u;an=math.radians(ro*u+(1-u)*-14*(1 if q%2 else -1));x=W/2+(cx-W/2)*u;y=960+(cy-960)*u;ca,sa=math.cos(an)*z,math.sin(an)*z;M=np.float32([[ca,-sa,x-ca*360+sa*450],[sa,ca,y-sa*360-ca*450]])
        m=cv2.warpAffine(np.ones((900,720),np.float32),M,(W,H),flags=cv2.INTER_LINEAR);sd=cv2.GaussianBlur(np.roll(m,16,0),(0,0),16)[...,None]*.5;fr*=1-sd;m=m[...,None];fr*=1-m;fr+=cv2.warpAffine(o,M,(W,H),flags=cv2.INTER_AREA)*m
def finder(fr,t):
    im=Image.new('RGBA',(W,H));d=ImageDraw.Draw(im);x0,y0,x1,y1=90,430,990,1300;L=90
    for cx,cy,a,b in((x0,y0,1,1),(x1,y0,-1,1),(x0,y1,1,-1),(x1,y1,-1,-1)):d.line((cx,cy,cx+a*L,cy),fill=WH+(235,),width=9);d.line((cx,cy,cx,cy+b*L),fill=WH+(235,),width=9)
    over(fr,arr(im),min(t/.15,1))
def frame(t,k=0):
    q=max(i for i in range(len(SH)) if SH[i]['b']<=t+1e-6);s=SH[q];fr=shoot(s,t)
    hv=max([a*math.exp(-11*(t-h)) for h,a in HITS if 0<=t-h<.4] or [0])
    if hv>.05:
        e=.010*hv
        for ch,z in((0,1+e),(2,1-e*.6)):fr[...,ch]=cv2.warpAffine(fr[...,ch].copy(),np.float32([[z,0,W/2*(1-z)],[0,z,H/2*(1-z)]]),(W,H),borderMode=cv2.BORDER_REFLECT)
    if s.get('end'):fr=cv2.resize(cv2.GaussianBlur(cv2.resize(fr,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),2.4),(W,H))
    g=fr/255;l=g.mean(2,keepdims=True);g=g+(g-.5)*.10;g=g+(1-l)*np.float32([-.012,0,.016])+l*np.float32([.018,.004,-.014]);fr=np.clip(g,0,1.05)*255*vig+gr[k%6]
    if s['b']<cuts[1]:fr*=shade
    if 'snap' in s:
        for x in s['snap']['t']:
            if 0<=t-x<.2:fr+=(255-fr)*.9*(1-(t-x)/.2)
        finder(fr,t-s['b']);prints(fr,s,t)
    if 'labels' in s:labels(fr,s,t)
    j=min(int(np.searchsorted(cuts,t,'right'))-1,N-1)
    if j==0:
        for r,l_ in enumerate(HK):pop(fr,l_,min(max((t+.14-r*.04)/.24,.5),1),300+r*122)
    if j<N-1:over(fr,tag)
    else:over(fr,END,min((t-cuts[-2])/.3,1))
    cur=[c for c in caps if c[0]<=t+.03]
    if cur and j>0:
        c=cur[-1]
        if c[4]==j and t<c[1]+.3:
            key=(id(c[2]),c[3])
            if key not in cache:cache[key]=capl(c[2],c[3])
            over(fr,cache[key])
    if 0<=t-s['b']<.07 and q:fr=fr+(255-fr)*.16
    fr[H-10:,:int(W*min(t/(T-.1),1))]=GOLD
    return np.clip(fr,0,255).astype(np.uint8)
def sound():
    n=len(vo);rg=np.random.default_rng(3);B=60/C.get('bpm',112);fx=np.zeros(n);bed=np.zeros(n)
    def filt(x,lo,hi):
        X=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);X*=1/(1+(f/hi)**4)*(f/lo)**4/(1+(f/lo)**4);return np.fft.irfft(X,len(x))
    def add(a,x,at,g):
        p=int(at*SR);x=x[max(0,-p):];p=max(p,0);m=min(len(x),n-p)
        if m>0:a[p:p+m]+=x[:m]*g
    ar=lambda d:np.arange(int(d*SR))/SR
    q=ar(.32);kick=np.sin(2*np.pi*(46*q+30*(1-np.exp(-28*q))/28*4))*np.exp(-10*q);q=ar(.06);hat=filt(rg.normal(0,1,len(q)),6000,11000)*np.exp(-70*q);hat/=np.abs(hat).max();q=ar(.2);clap=filt(rg.normal(0,1,len(q)),900,5200)*np.exp(-22*q);clap/=np.abs(clap).max()
    root=[55,49,43.65,49]
    for b in range(int(T/B)+1):
        t0=b*B;r=root[(b//8)%4];add(bed,kick,t0,.95);add(bed,hat,t0+B/2,.20);add(bed,hat,t0+B*.75,.09)
        if b%2:add(bed,clap,t0,.26)
        for h,(o,g) in enumerate(((0,.5),(B/2,.38),(B*.75,.3))):
            q=ar(B*.42);add(bed,(np.sin(2*np.pi*r*q)+.45*np.sin(2*np.pi*2*r*q)+.2*np.sin(2*np.pi*3*r*q))*np.exp(-5*q)*np.minimum(q/.006,1),t0+o,g)
        q=ar(1.1);add(bed,sum(np.sin(2*np.pi*r*m*q) for m in((8,9.514,12) if b%4<2 else (8,12,14.27)))*np.exp(-4.5*q)*np.minimum(q/.004,1),t0+(B/2 if b%2 else 0),.055)
    def whoosh(d,lo=300,hi=3400):x=filt(rg.normal(0,1,int(d*SR)),lo,hi)*np.sin(np.linspace(0,np.pi,int(d*SR)))**3;return x/np.abs(x).max()
    def boom():q=ar(1.2);return np.sin(2*np.pi*(40*q+26*(1-np.exp(-10*q))/10*2))*np.exp(-3.6*q)
    def rise(d):q=np.linspace(0,1,int(d*SR));x=filt(rg.normal(0,1,len(q)),700,7000)*q**3;return x/np.abs(x).max()
    def shards(d,k,rev=False):
        x=np.zeros(int((d+.3)*SR));r=np.random.default_rng(9)
        for _ in range(k):
            at=int((d*r.beta(1.2,2.6))*SR);q=ar(r.uniform(.03,.12));f=r.uniform(500,3400);y=(np.sin(2*np.pi*f*q)+.6*r.normal(0,1,len(q)))*np.exp(-r.uniform(40,110)*q)*r.uniform(.2,1);x[at:at+len(y)]+=y[:len(x)-at]
        x/=np.abs(x).max();return x[::-1] if rev else x
    add(fx,boom(),0,.55)
    for q,s in enumerate(SH):
        if q:add(fx,whoosh(.42),s['b']-.24,.24);add(fx,boom(),s['b'],.22)
        if 'brk' in s:
            a,b=s['brk']['t'];rv=s['brk'].get('rev') or s['brk']['style']!='explode';add(fx,rise(.5),a-.5,.13);add(fx,boom(),b-.12 if rv else a,.62);add(fx,shards(b-a,70,rv),a,.26)
        for x in s.get('snap',{}).get('t',[]):ck=rg.normal(0,1,520)*np.exp(-np.arange(520)/70);add(fx,ck,x,.12);add(fx,ck,x+.07,.09);add(fx,whoosh(.35),x+.06,.12)
        for v in s.get('labels',{}).values():q_=ar(.09);add(fx,np.sin(2*np.pi*1250*q_)*np.exp(-45*q_),when(v[0],s['b'],s['e']),.10)
    bed/=np.abs(bed).max();env=np.convolve(np.abs(vo),np.ones(4800)/4800,'same');dk=1-.60*np.clip(env/.05,0,1)
    ir=np.zeros(int(.22*SR));ir[0]=1;q=np.arange(len(ir))/SR;ir+=rg.normal(0,.016,len(ir))*np.exp(-26*q)*(q>.008);v=np.convolve(vo,ir)[:n];v+=.18*filt(v,90,220);v/=np.abs(v).max();t=np.arange(n)/SR
    # deep hits stay strong under the voice; everything that sits where speech sits steps well back
    k=np.convolve(np.abs(v),np.ones(2400)/2400,'same');v=v/np.maximum(k/k.max(),.22)**.35;v/=np.abs(v).max();m=bed*.34+fx;lo=filt(m,14,240);d2=1-.80*np.clip(env/.03,0,1)
    mix=np.tanh((v*.95+(lo*dk+(m-lo)*d2)*np.clip((T-t)/1.0,0,1))*1.5);sf.write(OUTF[:-4]+'.wav',mix/np.abs(mix).max()*.9,SR)
if '--at' in av:
    z=av[av.index('--at')+1].split(',');cv2.imwrite(OUTF,cv2.cvtColor(np.hstack([cv2.resize(frame(float(x),1),(360,640),interpolation=cv2.INTER_AREA) for x in z]),cv2.COLOR_RGB2BGR));sys.exit()
if '--part' in av:
    i,n=map(int,av[av.index('--part')+1].split('/'));F=int(T*30);a,b=F*i//n,F*(i+1)//n
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-threads','1','-preset','veryfast','-crf','9','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709',f'{OUTF[:-4]}-p{i:02d}.mp4'],stdin=subprocess.PIPE)
    for k in range(a,b):p.stdin.write(frame(k/30,k).tobytes())
    p.stdin.close();print(i,p.wait());sys.exit()
if '--sound' in av: # new sound on a finished video
    sound();os.replace(OUTF,OUTF+'.old.mp4');print(subprocess.call(['ffmpeg','-v','error','-y','-i',OUTF+'.old.mp4','-i',OUTF[:-4]+'.wav','-map','0:v','-map','1:a','-c:v','copy','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-c:a','aac','-b:a','256k','-movflags','+faststart',OUTF]));os.remove(OUTF+'.old.mp4');sys.exit()
if __name__=='__main__':
    sound();n=int(av[av.index('--join')+1]);open(OUTF[:-4]+'.txt','w').write(''.join(f"file '{os.path.abspath(OUTF[:-4])}-p{i:02d}.mp4'\n" for i in range(n)))
    print(OUTF,round(T,1),subprocess.call(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',OUTF[:-4]+'.txt','-i',OUTF[:-4]+'.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-c:v','libx264','-preset','slow','-crf','18','-maxrate','14M','-bufsize','28M','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart','-shortest',OUTF]))
