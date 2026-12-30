"""More natural voice: Pocket TTS (CC-BY-4.0, Kyutai) with a computer-made reference voice. voice.py <pocket_dir> <kokoro_dir> <whisper_dir> <out.wav> <voice>"""
import sys,json,re,difflib,numpy as np,soundfile as sf,sherpa_onnx as so
from scipy.signal import resample_poly
from kokoro_onnx import Kokoro
P,K,A,OUT,V=sys.argv[1:6];LINES=json.load(open(sys.argv[6]))
a,sr=Kokoro(K+'/kokoro-v1.0.onnx',K+'/voices-v1.0.bin').create("Good morning. Last summer, I walked past the castle, across the grass, and down the garden path. It was rather lovely, and honestly, I can't recall a better afternoon.",voice=V,lang='en-gb')
t=so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(pocket=so.OfflineTtsPocketModelConfig(lm_flow=P+'/lm_flow.onnx',lm_main=P+'/lm_main.onnx',encoder=P+'/encoder.onnx',decoder=P+'/decoder.onnx',text_conditioner=P+'/text_conditioner.onnx',vocab_json=P+'/vocab.json',token_scores_json=P+'/token_scores.json'),num_threads=2)))
rec=so.OfflineRecognizer.from_whisper(encoder=A+'/base.en-encoder.int8.onnx',decoder=A+'/base.en-decoder.int8.onnx',tokens=A+'/base.en-tokens.txt',num_threads=2)
g=so.GenerationConfig();g.reference_audio=a.astype('float32');g.reference_sample_rate=sr;g.num_steps=12
nz=lambda s:re.sub(r"[^a-z' ]",' ',s.lower()).split()
seg=[];out=[np.zeros(int(.2*24000))];pos=len(out[0])
for l,gap in LINES:
    # six takes; each is read back clean and with noise on top, and the clearest one stays
    best=None;rg=np.random.default_rng(1)
    for n in range(14):
        r=t.generate(l,g);x=np.array(r.samples,dtype='float32');q=np.where(np.abs(x)>.012)[0];x=x[max(0,q[0]-900):q[-1]+2200].copy();x[:200]*=np.linspace(0,1,200);x[-1500:]*=np.linspace(1,0,1500);S=[]
        for nl in(0,.06,.12):
            z=x+rg.normal(0,nl*np.sqrt(np.mean(x**2))*2,len(x));s=rec.create_stream();s.accept_waveform(16000,resample_poly(np.concatenate([np.zeros(6000),z,np.zeros(6000)]),2,3).astype('float32'));rec.decode_stream(s);h=s.result.text
            S.append(difflib.SequenceMatcher(None,nz(l),nz(h)).ratio()-(.2 if nz(l)[0]!=(nz(h) or [""])[0] else 0))
            if not nl:h0=h
        sc=S[0]*2+S[1]+S[2]
        if best is None or sc>best[0]:best=(sc,x,h0)
        if n>=5 and best[0]>3.9:break
    sc,x,h=best;print(round(sc/4,2),round(len(x)/24000,2),h,flush=True);x/=np.abs(x).max()/.85
    seg.append((pos/24000,(pos+len(x))/24000));out+=[x,np.zeros(int(gap*24000))];pos+=len(x)+int(gap*24000)
sf.write(OUT,np.concatenate(out),24000);json.dump(dict(seg=seg,lines=[l for l,_ in LINES],total=pos/24000),open(OUT[:-4]+'.json','w'))
