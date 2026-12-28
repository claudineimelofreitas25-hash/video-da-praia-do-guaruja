import cv2,json,sys,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from multiprocessing import Pool
W,H,FPS,BF=1920,1080,30,72
A='fonts/Anton-Regular.ttf';P='fonts/Pacifico-Regular.ttf';I='/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
Y=(255,214,51);WH=(255,255,255)
# (inicio, fim, compassos, estilo, linhas, zoom0, zoom1, cx, cy)
S=[(421,424,1,'big',['É SEGUNDA-FEIRA...'],1,1.05,.5,.5),
(245,253,2,'big',['...E A PRAIA','JÁ ESTÁ *LOTADA!*'],1,1.04,.6,.6),
(13,32,4,'title',['Guarujá','LITORAL DE SÃO PAULO'],1,1,.5,.5),
(180,185.2,2,'cap',['PRAIA DE *PITANGUEIRAS*','Segunda-feira, 28 de dezembro de 2026'],1,1.03,.4,.5),
(420.2,427.3,2,'cap',['GUARDA-SOL COLADO','EM *GUARDA-SOL*'],1,1,.5,.5),
(270,284,2,'cap',['GENTE ATÉ ONDE','A *VISTA ALCANÇA*'],1,1.03,.4,.5),
(464,476,2,'cap',['ÁGUA *CALMA* E *MORNA*','Dá vontade de entrar agora'],1,1.03,.7,.6),
(495.7,500.4,2,'cap',['E OLHA ESSA *COR!*'],1,1.02,.5,.5),
(502,511.4,2,'cap',['TÃO *TRANSPARENTE*','que dá pra ver as pedras no fundo'],1,1.05,.6,.6),
(0,9.4,3,'cap',['ILHA DA *POMPEBA*','Em frente à praia de Pitangueiras'],1,1,.5,.5),
(142,150,2,'cap',['A ILHA VISTA','*DO ALTO DA CIDADE*'],1.0,1.08,.62,.45),
(101.5,104.4,2,'boat',['BARQUINHO *CRUZANDO A BAÍA*'],1.35,1.6,0,0),
(50,64,2,'cap',['UM *MAR DE PRÉDIOS*'],1,1,.5,.5),
(217,226.8,2,'cap',['COLADINHO *NA AREIA*'],1,1,.5,.5),
(115,123,2,'cap',['O MORRO *TODO VERDE*','Mata Atlântica abraçando a cidade'],1,1,.5,.5),
(207.7,209.9,3,'santos',['LÁ NO FUNDO: *SANTOS*'],1.15,1.55,.52,.30),
(160,170,2,'cap',['GUARUJÁ É *ISSO AQUI*'],1,1.03,.5,.5),
(440,454,3,'end',['VOCÊ ENCARAVA?','Comenta aqui e se inscreve no canal!'],1,1.03,.4,.5)]
assert sum(s[2] for s in S)==40
boat={int(k):v for k,v in json.load(open('w/boat.json')).items()}
def boatpos(fi):
    k=int(np.clip(round(fi),min(boat),max(boat)));x,y=boat[k];i=k-3000
    return x+np.interp(i,[15,75,125],[7,0,-5]),y+np.interp(i,[15,75,125],[-10,0,8])
def line(txt,font,fill=WH):
    """linha com trechos *destacados* em amarelo + sombra"""
    parts=txt.split('*');w=sum(font.getlength(p) for p in parts);a,d=font.getmetrics();pad=40
    im=Image.new('RGBA',(int(w)+2*pad,a+d+2*pad));sh=Image.new('RGBA',im.size);x=pad
    dr=ImageDraw.Draw(im);ds=ImageDraw.Draw(sh)
    for i,p in enumerate(parts):
        ds.text((x+3,pad+5),p,font=font,fill=(0,0,0,230),stroke_width=3,stroke_fill=(0,0,0,230));dr.text((x,pad),p,font=font,fill=Y if i%2 else fill);x+=font.getlength(p)
    out=Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)),im);return np.array(out).astype(np.float32),pad
def paste(f,im,x,y,al=1,wipe=1):
    h,w=im.shape[:2];x,y=int(round(x)),int(round(y));w=int(w*wipe)
    x0,y0,x1,y1=max(x,0),max(y,0),min(x+w,W),min(y+h,H)
    if x1<=x0 or y1<=y0 or al<=0:return
    s=im[y0-y:y1-y,x0-x:x1-x];a=s[...,3:]/255*al;r=f[y0:y1,x0:x1];r[:]=r*(1-a)+s[...,2::-1]*a
ease=lambda t:1-(1-np.clip(t,0,1))**3
LUT=np.array([255*np.clip((lambda v:v+.09*np.sin(2*np.pi*(v-.5))*.9+.015)(i/255),0,1) for i in range(256)]).astype(np.uint8)
yy=np.linspace(0,1,H)[:,None,None].astype(np.float32);GR=1-.5*np.clip((yy-.58)/.42,0,1)**1.4
def grade(f):
    f=cv2.LUT(f,LUT);h=cv2.cvtColor(f,cv2.COLOR_BGR2HSV).astype(np.float32)
    s=h[...,1];h[...,1]=np.clip(s*(1.38-.25*s/255),0,255);f=cv2.cvtColor(h.astype(np.uint8),cv2.COLOR_HSV2BGR).astype(np.float32)
    f[...,2]*=1.025;f[...,0]*=.985;return f
def view(f,z,cx,cy):
    h,w=f.shape[:2];cw,ch=w/z,h/z;x=np.clip(cx*w-cw/2,0,w-cw);y=np.clip(cy*h-ch/2,0,h-ch)
    M=np.float32([[W/cw,0,-x*W/cw],[0,H/ch,-y*H/ch]])
    g=cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE)
    return g,lambda px,py:((px-x)*W/cw,(py-y)*H/ch)
def sharp(g):return cv2.addWeighted(g,1.55,cv2.GaussianBlur(g,(0,0),2.6),-.55,0)
def shot(n):
    a,b,bars,st,tx,z0,z1,cx,cy=S[n];N=bars*BF;c=cv2.VideoCapture('w/in.mp4');fa=a*30;c.set(cv2.CAP_PROP_POS_FRAMES,int(fa))
    out=f'w/s{n:02d}.mp4';p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -vf scale=out_color_matrix=bt709:out_range=tv -c:v libx264 -preset medium -crf 15 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 {out}'.split(),stdin=subprocess.PIPE)
    fz={'big':150,'title':150,'cap':92,'boat':92,'santos':92,'end':150}[st]
    L=[]
    for i,t in enumerate(tx):
        small=i>0 and not t.isupper()
        if st=='title':ft=ImageFont.truetype(P if i==0 else A,250 if i==0 else 74)
        else:ft=ImageFont.truetype(I if small else A,50 if small else fz)
        L.append(line(t,ft))
    step=(b-a)*30/N;cur=int(fa);ok,f0=c.read();ok,f1=c.read()
    for k in range(N):
        pos=fa+k*step
        while cur<int(pos):
            f0=f1;ok,q=c.read();f1=q if ok else f1;cur+=1
        fr=pos-cur;f=cv2.addWeighted(f0,1-fr,f1,fr,0) if step<1 and fr>.02 else f0
        f=cv2.bilateralFilter(f,5,14,3)
        u=k/(N-1);e=u*u*(3-2*u);z=z0+(z1-z0)*e
        if st=='boat':
            bx,by=boatpos(pos);g,m=view(f,z,bx/640+.12,by/360+.02)
        else:g,m=view(f,z,cx,cy)
        g=grade(sharp(g))
        t=k/FPS;T=N/FPS;fo=np.clip((T-t)/.25,0,1) if st!='end' else 1
        if st in('cap','boat','santos'):g*=GR
        else:g*=.8 if st!='title' else .86
        if st in('big','title','end'):
            hs=[im.shape[0]-2*pd for im,pd in L];tot=sum(hs);y=H/2-tot/2-(20 if st=='title' else 0)
            for i,(im,pd) in enumerate(L):
                q=ease((t-.05-.22*i)/.45);sc=im
                if st=='big' and q<1:
                    s=1.25-.25*q;sc=cv2.resize(im,None,fx=s,fy=s)
                x=W/2-sc.shape[1]/2;paste(g,sc,x,y-pd-(sc.shape[0]-im.shape[0])/2+(1-q)*(0 if st=='big' else 50),q*fo);y+=hs[i]
        else:
            hs=[im.shape[0]-2*pd for im,pd in L];y=H-95-sum(hs)
            q=ease((t-.1)/.4);cv2.rectangle(g,(96,int(H-95-sum(hs)*q+14)),(106,H-95),Y[::-1],-1) if fo>.5 else None
            for i,(im,pd) in enumerate(L):
                q=ease((t-.15-.16*i)/.5);paste(g,im,130-pd-(1-q)*60,y-pd,q*fo);y+=hs[i]
        if st in('boat','santos'):
            q=ease((t-.35)/.5)*fo
            if q>.02:
                X,YY=m(*(boatpos(pos) if st=='boat' else (.52*640,.312*360)));o=g.copy();R=int((58 if st=='boat' else 105)+5*np.sin(t*5))
                if st=='boat':cv2.circle(o,(int(X),int(YY)),R,Y[::-1],5,cv2.LINE_AA)
                else:cv2.ellipse(o,(int(X),int(YY)),(int(R*1.7),int(R*.55)),0,0,360,Y[::-1],5,cv2.LINE_AA)
                g=g*(1-q)+o*q
        if st=='title' and n==2 and k<8:g=g+(255-g)*(1-k/8)*.6
        if n==17 and T-t<1:g*=np.clip((T-t)/1,0,1)
        if n==0 and k==0:pass
        p.stdin.write(np.clip(g,0,255).astype(np.uint8).tobytes())
    p.stdin.close();p.wait();return out
if __name__=='__main__':
    cv2.setNumThreads(1);ids=[int(x) for x in sys.argv[1:]] or range(len(S))
    with Pool(4) as pool:
        for o in pool.imap_unordered(shot,ids):print(o,flush=True)
