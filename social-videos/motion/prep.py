"""prep.py <photo_dir> <depth_anything_v2_vitb_indoor_dynamic.onnx> <out_dir>: each photo at twice the size, sharpened, plus its depth (.npy)"""
import cv2,numpy as np,onnxruntime as ort,glob,os,sys
D,M,O=sys.argv[1:4];n=ort.InferenceSession(M);os.makedirs(O,exist_ok=True)
for f in sorted(glob.glob(D+'/*.jpg')):
    m=cv2.imread(f);h,w=m.shape[:2];k=os.path.basename(f)[:-4]
    x=(cv2.resize(m[...,::-1],(518,686),interpolation=cv2.INTER_AREA).astype(np.float32)/255-[.485,.456,.406])/[.229,.224,.225]
    d=n.run(None,{'image':x.transpose(2,0,1)[None].astype(np.float32)})[0].squeeze();np.save(f'{O}/{k}.npy',cv2.bilateralFilter(d.astype(np.float32),7,.25,5))
    u=cv2.resize(m,None,fx=2,fy=2,interpolation=cv2.INTER_LANCZOS4);cv2.imwrite(f'{O}/{k}.png',cv2.addWeighted(u,1.5,cv2.GaussianBlur(u,(0,0),2.2),-.5,0));print(k,w,h)
