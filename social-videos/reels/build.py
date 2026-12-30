"""Make HyperFrames projects from reels.json. usage: build.py <photos> <models> <shared> <out> [id-prefix ...]
<shared> holds Montserrat.ttf, gsap.min.js, logo.svg. Voice: bm_lewis (British male)."""
import sys,json,os,re,shutil,html,hashlib
import numpy as np,cv2,soundfile as sf
PH,MD,SH,OUT=sys.argv[1:5];only=sys.argv[5:];HERE=os.path.dirname(os.path.abspath(__file__));SR=24000;W,H=1080,1440
V=[v for v in json.load(open(HERE+'/reels.json')) if not only or v['id'].split('-')[0] in only]
TPL=open(HERE+'/template.html').read()
from kokoro_onnx import Kokoro
K=Kokoro(MD+'/kokoro-v1.0.onnx',MD+'/voices-v1.0.bin')
plain=lambda s:s.replace('*','')
def tts(s):
    # said as one word inside a sentence, "lean-to" is clearer
    p=K.tokenizer.phonemize(s,'en-gb').replace(' lˈiːn tuː',' lˈiːntuː')
    a,_=K.create(p,voice='bm_lewis',speed=1.05,is_phonemes=True);n=np.where(np.abs(a)>.01)[0];return a[max(0,n[0]-400):n[-1]+1300]
WEAK={'the','a','an','to','of','in','with','and','is','it','you','your','this','each','for','or','but','one','are','may','can','so','into','be','under','new','old','on','has','we','they'}
def chunks(words):
    """Split into short phrases: break at punctuation, never strand one word, avoid ending on a small word."""
    P=[plain(w) for w in words];n=len(P);best=[0]+[(1e9)]*n;prev=[0]*(n+1)
    for j in range(1,n+1):
        for i in range(max(0,j-5),j):
            t=' '.join(P[i:j]);L=len(t)
            if L>20 and j-i>1:continue
            c=(L-15)**2/22+3
            if j-i==1 and n>1:c+=9
            if j<n and P[j-1].lower() in WEAK:c+=5
            if j<n and P[j-1][-1] in ',':c-=5
            if j<n and (P[j-1].lower(),P[j].lower()) in {('notting','hill'),('shower','room')}:c+=14
            c+=4*sum(1 for w in P[i:j-1] if w[-1] in ',.?!')
            if best[i]+c<best[j]:best[j]=best[i]+c;prev[j]=i
    o=[];j=n
    while j:o.append(list(range(prev[j],j)));j=prev[j]
    return o[::-1]
def rich(words,idx):
    # *...* may run over several words
    o=[];g=False
    for i,w in enumerate(words):
        a=w.startswith('*');b=w.endswith('*') and (len(w)>1);g=g or a
        if i in idx:o.append((g,plain(w)))
        if b:g=False
    s='';p=False
    for g,w in o:
        if g and not p:s+=(' ' if s else '')+'<b>'+html.escape(w,False)
        elif p and not g:s+='</b> '+html.escape(w,False)
        else:s+=(' ' if s else '')+html.escape(w,False)
        p=g
    return s+('</b>' if p else '')
def gold(l):return re.sub(r'\*(.+?)\*',r'<b>\1</b>',l)
def music(n,seed):
    rng=np.random.default_rng(seed);root=[220,196,207.65,233.08][seed%4];t=np.arange(n)/SR;o=np.zeros(n)
    ch=[(0,4,7,11),(-3,0,4,7),(-7,-3,0,4),(-5,-1,2,5)];bar=2.4
    for b in range(int(n/SR/bar)+1):
        c=ch[b%4];s=int(b*bar*SR);L=min(int((bar+1)*SR),n-s)
        if L<=0:break
        tt=np.arange(L)/SR;env=np.minimum(tt/.9,1)*np.clip((bar+1-tt)/1.0,0,1)
        for k in c:
            f=root*2**(k/12)
            for d in(-.4,.4):o[s:s+L]+=.05*env*np.sin(2*np.pi*(f+d)*tt)
        o[s:s+L]+=.09*env*np.sin(2*np.pi*root/2*2**(c[0]/12)*tt)
        for q in range(8):
            p=s+int(q*bar/8*SR);M=min(int(1.2*SR),n-p)
            if M<=0:break
            tq=np.arange(M)/SR;f=2*root*2**(c[[0,2,1,3,2,1,3,2][q]]/12)
            o[p:p+M]+=.06*np.exp(-4*tq)*np.minimum(tq/.005,1)*(np.sin(2*np.pi*f*tq)+.25*np.sin(4*np.pi*f*tq))
            if q%2==0:
                M=min(int(.16*SR),n-p);tq=np.arange(M)/SR;o[p:p+M]+=.13*np.exp(-26*tq)*np.sin(2*np.pi*(52+60*np.exp(-40*tq))*tq)
    o*=np.minimum(t/.3,1)*np.clip((n/SR-t)/1.4,0,1);return o/np.abs(o).max()
def sfx(n,wh,tk):
    rng=np.random.default_rng(4);o=np.zeros(n)
    for t,d in wh:
        s=max(0,int(t*SR));L=min(int(d*SR),n-s);x=rng.standard_normal(L);u=np.linspace(0,1,L);y=np.zeros(L);v=0;f=.03+.2*u
        for i in range(L):v+=f[i]*(x[i]-v);y[i]=v
        o[s:s+L]+=y*np.sin(np.pi*u)**1.5*.8
    for t in tk:
        s=int(t*SR);L=min(int(.07*SR),n-s);q=np.arange(L)/SR;o[s:s+L]+=.4*np.exp(-70*q)*(np.sin(2*np.pi*1500*q)+.5*rng.standard_normal(L)*np.exp(-160*q))
    return o/max(1e-6,np.abs(o).max())
GRID={'stripes':(12,1),'tiles':(4,5),'slats':(18,1),'slide':(1,1),'courses':(1,10),'studs':(6,1)}
for vi,v in enumerate(V):
    D=f"{OUT}/{v['id']}";os.makedirs(D+'/assets',exist_ok=True)
    for f in('Montserrat.ttf','gsap.min.js','logo.svg'):shutil.copy(f'{SH}/{f}',D+'/assets/')
    # voice, one sentence at a time so sentence starts are exact
    au=[np.zeros(int(.12*SR))];pos=.12;caps=[];spans=[]
    for li,l in enumerate([x['say'] for x in v['lines']]+[v['cta']]):
        t0=pos;ss=re.findall(r'.+?[.?!]\*?(?:\s|$)',l) or [l];carry=False
        for si,s in enumerate(ss):
            a=tts(plain(s).strip());d=len(a)/SR;ws=s.split();wt=[len(re.sub(r'\W','',w))+1.6+(2.2 if plain(w)[-1]==',' else 0) for w in ws]
            e=np.cumsum([0]+wt)/sum(wt)*(d-.05)+pos
            if li<len(v['lines']):
                for c in chunks(ws):caps.append([rich(ws,c),round(e[c[0]],3),round(e[c[-1]+1],3)])
            g=.17 if si<len(ss)-1 else .3;au+=[a,np.zeros(int(g*SR))];pos+=d+g
        spans.append((t0,pos-.3))
    endt=spans[-1][0]-.18;T=round(max(spans[-1][1]+.9,endt+3.9),2)
    vo=np.concatenate(au);vo=np.pad(vo,(0,max(0,int(T*SR)-len(vo))))[:int(T*SR)];vo*=.89/np.abs(vo).max();n=len(vo)
    for i,c in enumerate(caps):
        nx=caps[i+1][1] if i+1<len(caps) else endt
        c[2]=round(nx if nx-c[2]<.45 else c[2]+.15,3)
        c[2]=min(c[2],round(endt,3))
    # shots
    shots=[];wh=[];tk=[];labs=[]
    for li,l in enumerate(v['lines']):
        a=0 if li==0 else spans[li][0]-.2;z=spans[li+1][0]-.2 if li+1<len(v['lines']) else endt+.6
        if l.get('lab'):labs.append([li,l['lab'],round(a+.16,3),round((z if li+1<len(v['lines']) else endt)-.02,3)])
        q=a
        for s in l['shots']:
            e=q+(z-a)*s[3];shots.append(dict(n=s[0],a=s[1],b=s[2],t=round(q,3),e=round(e,3),call=s[4:]));q=e
    cams=[];js=[]
    gc,gr=GRID[v['move']]
    for i,s in enumerate(shots):
        fit=str(s['n']).endswith('f');im=cv2.imread(f"{PH}/{v['p']}-{str(s['n']).rstrip('f')}.jpg");h,w=im.shape[:2]
        if fit:
            # whole landscape photo on a soft, dark copy of itself
            H2=int(w*H/W);bg=cv2.resize(im,(int(np.ceil(w*H2/h)),H2));o=(bg.shape[1]-w)//2;bg=cv2.GaussianBlur(bg[:,o:o+w],(0,0),w/40)*.42;y=(H2-h)//2;bg[y:y+h]=im
            s['call']=[[a,(y+q*h)/H2,t] for a,q,t in s['call']];im=bg.astype(np.uint8);h,w=im.shape[:2]
        c=max(W/w,H/h);cw,ch=int(np.ceil(w*c)),int(np.ceil(h*c));zm=max(s['a'][2],s['b'][2])
        k=c*min(zm,1.6)
        if k>1:im=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_LANCZOS4)
        im=cv2.addWeighted(im,1.3,cv2.GaussianBlur(im,(0,0),1.8),-.3,0)
        lab=cv2.cvtColor(im,cv2.COLOR_BGR2LAB);lab[...,0]=cv2.addWeighted(lab[...,0],.72,cv2.createCLAHE(1.6,(6,6)).apply(lab[...,0]),.28,0);im=cv2.cvtColor(lab,cv2.COLOR_LAB2BGR)
        cv2.imwrite(f'{D}/assets/p{i}.jpg',im,[1,90])
        def cam(p):
            fx,fy,z=p;return [round(float(np.clip(fx*cw*z,W/2,cw*z-W/2)-W/2),1),round(float(np.clip(fy*ch*z,H/2,ch*z-H/2)-H/2),1),z]
        A,B=cam(s['a']),cam(s['b']);z0=A[2]
        # pieces cover the window seen at the start, plus a margin
        x0=max(0,A[0]/z0-60);y0=max(0,A[1]/z0-60);x1=min(cw,(A[0]+W)/z0+60);y1=min(ch,(A[1]+H)/z0+60)
        pc=''
        if i:
            xs=np.round(np.linspace(x0,x1,gc+1)).astype(int);ys=np.round(np.linspace(y0,y1,gr+1)).astype(int)
            for r in range(gr):
                for q in range(gc):pc+=f'<i style="left:{xs[q]}px;top:{ys[r]}px;width:{xs[q+1]-xs[q]+1}px;height:{ys[r+1]-ys[r]+1}px;background:url(assets/p{i}.jpg) -{xs[q]}px -{ys[r]}px/{cw}px {ch}px"></i>'
        cl='';zc=round(1/((A[2]+B[2])/2),3)
        for j,(px,py,tx) in enumerate(s['call']):
            tc=round(s['t']+(.75 if i else 1.2)+j*.5,3);left=px*cw*B[2]-B[0]>W*.52
            sty=f'right:{cw-px*cw-19:.0f}px;flex-direction:row-reverse;transform-origin:calc(100% - 19px) 50%' if left else f'left:{px*cw-19:.0f}px;transform-origin:19px 50%'
            cl+=f'<div class="call" id="k{i}{j}" style="top:{py*ch-35:.0f}px;{sty};transform:scale({zc})"><s></s><u style="transform-origin:{"100%" if left else "0"} 50%"></u><em>{tx}</em></div>'
            js.append(f'call("#k{i}{j}",{tc},{round(s["e"]-.1,3)});');tk.append(tc)
        cams.append(f'<div class="cam" id="c{i}" style="width:{cw}px;height:{ch}px">{pc}<img class="full" src="assets/p{i}.jpg" alt="" />{cl}</div>')
        js.append(f'cam({i},{json.dumps(A)},{json.dumps(B)},{s["t"]},{s["e"]});')
        if i:wh.append((s['t']-.05,.6))
    wh.append((endt-.05,.55))
    hk=round(min(spans[0][1]-.15,3.3),3)
    H_=''.join(f'<span>{gold(x)}</span>' for x in v['hook'])
    L_=''.join(f'<div id="l{i}" class="clip fill" data-start="{a}" data-duration="{z-a:.3f}" data-track-index="1" style="z-index:3"><div class="step"><div class="num">{i}</div><div class="lab"><b>{t}</b></div></div></div>' for i,t,a,z in labs)
    E_=(f'<div class="ep">{v["pre"]}</div>' if v.get('pre') else '')+'<div class="eh">'+''.join(f'<span>{gold(x)}</span>' for x in v['end'])+'</div>'+(f'<div class="ep">{v["post"]}</div>' if v.get('post') else '')
    m=max(len(plain(x)) for x in v['end']);es=min(128,int(1130/m));hm=max(len(plain(x)) for x in v['hook']);hs=min(112,int(1130/hm))
    js.append('labs('+json.dumps([[f'#l{i}',a,z] for i,_,a,z in labs])+');');js.append(f'hook({hk});');js.append('caps('+json.dumps(caps)+');');js.append(f'end({round(endt,3)});')
    R={'TITLE':v['id'],'DUR':T,'CAMS':''.join(cams),'HOOK':H_,'HOOKEND':round(hk+.35,3),'PLACE':v['place'],'LABS':L_,'END':E_,'ENDT':round(endt,3),'ENDD':round(T-endt,3),'LAST':v.get('bg',len(shots)-1),'ES':es,'HS':hs,'MOVE':v['move'],'JS':'\n'.join(js)}
    h=TPL
    for k,x in R.items():h=h.replace('{{'+k+'}}',str(x))
    assert '{{' not in h
    open(D+'/index.html','w').write(h)
    sf.write(D+'/assets/voice.wav',vo,SR);sf.write(D+'/assets/music.wav',music(n,vi+int(v['id'].split('-')[0]))*.5,SR);sf.write(D+'/assets/sfx.wav',sfx(n,wh,tk)*.6,SR)
    for f in('package.json','hyperframes.json'):
        if os.path.exists(f'{SH}/{f}'):shutil.copy(f'{SH}/{f}',D)
    print(v["id"],"%.1fs"%T,"|".join(re.sub("<.*?>","",c[0]) for c in caps))
