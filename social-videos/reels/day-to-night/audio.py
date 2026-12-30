import numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
from scipy.signal import butter,sosfilt,fftconvolve
SR=24000;D=14.0;n=int(D*SR)
K=Kokoro('../tts/kokoro-v1.0.onnx','../tts/voices-v1.0.bin')
v=np.zeros(n)
for t,s,sp in [(.45,'Morning cloud.',.92),(3.35,'Evening wind.',.92),(6.3,'A cold London night.',.92),(9.25,'A roof, for every sky.',.92),(11.55,'ˈɑːkɪvˌɒn ɡɹˈuːp.',.86)]:
    a,_=K.create(s,voice='bm_lewis',speed=sp,lang='en-gb',is_phonemes='ɑ' in s);k=np.where(abs(a)>.01)[0];a=a[max(0,k[0]-300):k[-1]+1500];i=int(t*SR);v[i:i+len(a)]+=a;print(s,t,round(t+len(a)/SR,2))
r=np.random.default_rng(2);ir=r.standard_normal((int(2.6*SR),2))*np.exp(-np.arange(int(2.6*SR))/SR*2.4)[:,None];ir=sosfilt(butter(2,[180,5200],'band',fs=SR,output='sos'),ir,axis=0);ir/=np.sqrt((ir**2).sum(0))
v=v*.86/abs(v).max();wet=fftconvolve(v,ir[:,0])[:n]*.10;sf.write('voice.wav',v+wet,SR)
# slow pad and a few soft piano notes
t=np.arange(n)/SR;m=np.zeros((n,2));H=lambda k:440*2**((k-69)/12)
CH=[(0,3.6,[38,50,57,61,64,66]),(3.4,3.6,[35,47,54,57,62,66]),(6.6,3.4,[31,43,55,59,62,66]),(9.2,5.2,[38,50,57,62,66,69])]
for s,d,ks in CH:
    q=t-s;e=np.clip(q/1.3,0,1)*np.clip((s+d+1.2-t)/1.8,0,1);e=e*e*(3-2*e)
    for j,k in enumerate(ks):
        for c,dt in((0,-.0018),(1,.0021)):
            f=H(k)*(1+dt);m[:,c]+=e*sum(np.sin(2*np.pi*f*h*t+j+h)/h**2.1 for h in range(1,6))*(.075 if k<45 else .045)
def pn(s,k,g):
    i=int(s*SR);q=np.arange(min(n-i,int(3.5*SR)))/SR;f=H(k);x=sum(np.sin(2*np.pi*f*h*(1+.0004*h*h)*q)*np.exp(-q*(1.1+.8*h))/h**1.5 for h in range(1,7))*np.clip(q/.006,0,1)*g
    p=.35+.3*((k*7)%10)/10;m[i:i+len(x),0]+=x*(1-p);m[i:i+len(x),1]+=x*p
for s,k,g in[(0,69,.20),(1.5,74,.15),(2.3,73,.12),(3.4,66,.18),(4.9,74,.14),(5.7,69,.12),(6.6,71,.18),(8.0,74,.13),(9.2,62,.24),(9.2,74,.2),(10.0,78,.15),(10.8,81,.13),(11.6,86,.12)]:pn(s,k,g)
m=m+np.stack([fftconvolve(m[:,c],ir[:,c])[:n] for c in(0,1)],1)*.42
w=r.standard_normal(n);w=sosfilt(butter(2,[220,900],'band',fs=SR,output='sos'),w);w*=np.exp(-((t-4.2)/1.9)**2)+.3*np.exp(-((t-8.6)/1.6)**2);m+=(w/abs(w).max()*.10)[:,None]
m*=(np.clip(t/.25,0,1)*np.clip((D-t)/1.3,0,1))[:,None];sf.write('music.wav',m/abs(m).max()*.42,SR)
