import cv2,json,numpy as np
c=cv2.VideoCapture('w/in.mp4');c.set(1,3000);fr=[cv2.cvtColor(c.read()[1],cv2.COLOR_BGR2GRAY) for _ in range(150)]
P={90:(129.6,175.)}
def go(rng,d):
    x,y=P[90]
    for i in rng:
        a,b=fr[i],fr[i+d]
        # local background flow around boat
        t=cv2.getRectSubPix(a,(37,21),(x,y));R=16
        x0=int(round(x))-18-R;y0=int(round(y))-10-R
        X0=max(0,x0);Y0=max(0,y0)
        s=b[Y0:y0+21+2*R,X0:x0+37+2*R]
        if s.shape[1]<37 or x<19:break
        r=cv2.matchTemplate(s,t,cv2.TM_CCOEFF_NORMED);_,v,_,m=cv2.minMaxLoc(r)
        x,y=X0+m[0]+18,Y0+m[1]+10
        P[i+d]=(float(x),float(y))
go(range(90,149),1);go(range(90,0,-1),-1)
json.dump({str(3000+k):v for k,v in sorted(P.items())},open('w/boat.json','w'))
T=[]
for i in range(15,135,10):
    if i not in P:continue
    x,y=P[i];g=cv2.cvtColor(fr[i],8);cv2.circle(g,(int(x),int(y)),12,(0,255,255),1)
    X=int(np.clip(x-100,0,440));T.append(cv2.resize(g[110:230,X:X+200],(500,300)))
while len(T)%3:T.append(T[-1]*0)
cv2.imwrite('w/track.png',np.vstack([np.hstack(T[k:k+3]) for k in range(0,len(T),3)]))
