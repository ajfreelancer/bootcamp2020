"""Line up progress photos of one roof (re5..re8.jpg) so they play like a time-lapse. usage: align.py <photo folder>; writes s5..s8.jpg there."""
import sys,cv2,numpy as np
A=sys.argv[1]+'/'
im={n:cv2.imread(f'{A}re{n}.jpg') for n in (5,6,7,8)}
sift=cv2.SIFT_create(8000,contrastThreshold=.02)
f={}
for n,i in im.items():
    g=cv2.createCLAHE(3,(8,8)).apply(cv2.cvtColor(i,cv2.COLOR_BGR2GRAY)); f[n]=sift.detectAndCompute(g,None)
def m(a,b):
    r=cv2.BFMatcher().knnMatch(f[a][1],f[b][1],k=2); g=[x for x,y in r if x.distance<.78*y.distance]
    P=np.float32([f[a][0][x.queryIdx].pt for x in g]);Q=np.float32([f[b][0][x.trainIdx].pt for x in g])
    M,I=cv2.estimateAffinePartial2D(P,Q,ransacReprojThreshold=14,maxIters=20000)
    H,J=cv2.findHomography(P,Q,cv2.RANSAC,10)
    return M,int(I.sum()),H,int(J.sum()),len(g)
h,w=im[8].shape[:2]
P=500;W,H=w+2*P,h+2*P
T={8:np.float32([[1,0,P],[0,1,P]])}
for n in (5,6,7):
    M,i,Hm,j,t=m(n,8);T[n]=M+np.float32([[0,0,P],[0,0,P]]);print(n,i)
mask=np.ones((H,W),np.uint8)
for n in T:
    k=cv2.warpAffine(np.ones(im[n].shape[:2],np.uint8),T[n].astype(np.float32),(W,H));mask&=k
I=cv2.integral(mask);best=None
R=3/4
for rw in range(1100,200,-8):
    rh=int(rw/R)
    if rh>=H:continue
    S=I[rh:,rw:]-I[:-rh,rw:]-I[rh:,:-rw]+I[:-rh,:-rw]
    y,x=np.unravel_index(S.argmax(),S.shape)
    if S[y,x]>=rw*rh*.985:best=(x,y,rw,rh);break
print('best',best,'mask bbox',cv2.boundingRect(mask))
x,y,rw,rh=best;s=1200/rw
for n in (5,6,7,8):
    M=T[n].astype(np.float64).copy();M[:,2]-=[x,y];M*=s
    a=cv2.warpAffine(im[n],M,(1200,1600),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);cv2.imwrite(f'{A}s{n}.jpg',a,[1,93])
    print(n,'upscale %.2f'%np.hypot(*M[:,0]))
