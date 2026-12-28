# trilha original sintetizada (tropical house, 100 BPM)
import numpy as np, wave
from scipy.signal import fftconvolve,butter,sosfilt
SR=48000;BPM=100;B=60/BPM;BAR=4*B;NB=40;N=int((NB*BAR+1.0)*SR);rng=np.random.default_rng(3)
def f(m):return 440*2**((m-69)/12)
def tt(d):return np.arange(int(d*SR))/SR
def filt(x,k,fc):return sosfilt(butter(2,fc,k,fs=SR,output='sos'),x)
bus={k:np.zeros((2,N)) for k in('dr','bass','pad','plk','fx')}
def put(b,x,t,g=1,p=0):
    i=int(t*SR);
    if i>=N:return
    x=x[:N-i];bus[b][0,i:i+len(x)]+=x*g*(1-max(p,0));bus[b][1,i:i+len(x)]+=x*g*(1+min(p,0))
t=tt(.32);kick=np.sin(2*np.pi*(48*t+ 95/28*(1-np.exp(-28*t))))*np.exp(-9*t);kick[:200]+=np.linspace(.4,0,200)
t=tt(.2);clap=filt(rng.standard_normal(len(t)),'bp' if 0 else 'highpass',1100)*(np.exp(-22*t)+.6*np.exp(-160*np.abs(t-.012)))*.4
t=tt(.07);shk=filt(rng.standard_normal(len(t)),'highpass',6500)*np.sin(np.pi*np.minimum(t/.07,1))**2*.3
t=tt(.25);oh=filt(rng.standard_normal(len(t)),'highpass',7500)*np.exp(-16*t)*.3
def marimba(m,d=.7):
    t=tt(d);F=f(m);return (np.sin(2*np.pi*F*t)*np.exp(-6*t)+.35*np.sin(2*np.pi*3.93*F*t)*np.exp(-20*t)+.15*np.sin(2*np.pi*2*F*t)*np.exp(-9*t))*np.minimum(t/.003,1)
def bass(m,d):
    t=tt(d);F=f(m);x=np.sin(2*np.pi*F*t)+.35*np.sin(4*np.pi*F*t)+.12*np.sin(6*np.pi*F*t);return x*np.minimum(t/.008,1)*np.minimum((d-t)/.04,1)*np.exp(-1.2*t)
def pad(m,d):
    t=tt(d);x=0
    for det in(-.07,0,.08):
        F=f(m+det)
        for h in range(1,7):x=x+np.sin(2*np.pi*F*h*t+h*det*40)/h**1.8
    return x/3*np.minimum(t/.35,1)*np.minimum((d-t)/.3,1).clip(0)
def flute(m,d):
    t=tt(d);v=.004*np.sin(2*np.pi*5.2*t)*np.minimum(t/.3,1);ph=2*np.pi*f(m)*(t+np.cumsum(v)/SR)
    return (np.sin(ph)+.25*np.sin(2*ph)+.08*np.sin(3*ph))*np.minimum(t/.04,1)*np.minimum((d-t)/.08,1).clip(0)
# D  A  Bm  G (com sétimas/nonas)
CH=[([62,66,69,73],38),([61,64,69,71],33),([62,66,69,71],35),([59,62,66,69],31)]
PAT=[0,3,6,8,11,14]; 
MEL=[[(0,78,.75),(1,76,.5),(1.5,74,1),(3,69,.75)],[(0,76,.75),(1,73,.5),(1.5,71,1.5),(3.5,73,.5)],[(0,74,.75),(1,78,.5),(1.5,81,1),(3,78,.75)],[(0,79,.75),(1,78,.5),(1.5,74,2.2)]]
for b in range(NB):
    T=b*BAR;notes,root=CH[b%4]
    intro=b<3;brk=19<=b<24;end=b>=NB-1;full=not(intro or brk or end)
    for m in notes:put('pad',pad(m,BAR+.25),T,.10 if not brk else .15,(-.4,.4,-.2,.2)[notes.index(m)])
    if end:
        for j,m in enumerate(notes+[74,78]):put('plk',marimba(m+0,1.6),T+j*.09,.3)
        put('bass',bass(38,2),T,.4);continue
    for s in PAT:
        for j,k in enumerate((s%4,(s+2)%4)):
            put('plk',marimba(notes[k]+12*(j==0)),T+s*B/4,(.20 if not brk else .13)*rng.uniform(.8,1.05),(-.35,.35)[j])
    if full:
        for q in range(4):put('dr',kick,T+q*B,.85)
        for q in(1,3):put('dr',clap,T+q*B,.55)
        for q in range(4):put('dr',oh,T+(q+.5)*B,.4,.15)
        for st,d in((.5,.4),(1.5,.4),(2,.3),(2.5,.4),(3.5,.4)):put('bass',bass(root,d*BPM/100),T+st*B,.5)
    elif brk:put('bass',bass(root,BAR*.9),T,.3)
    else:
        put('bass',bass(root,BAR*.9),T,.3)
        for q in((0,2) if b else (0,)):put('dr',kick,T+q*B,.6)
    if not brk:
        for s in range(16):put('dr',shk,T+(s+(.12 if s%2 else 0))*B/4,(.55 if s%4==2 else .3),-.25)
    if (7<=b<19 and (b//4)%2==1) or 24<=b<39 or brk:
        for st,m,d in MEL[b%4]:put('plk',flute(m,d*B),T+st*B,.085 if not brk else .06,.1)
# risers + impactos
for b in(3,24):
    d=BAR;t=tt(d);r=rng.standard_normal(len(t));put('fx',filt(r,'highpass',2500)*(t/d)**3*.22,b*BAR-d)
    t=tt(2);put('fx',filt(rng.standard_normal(len(t)),'highpass',3500)*np.exp(-2.6*t)*.22,b*BAR)
# mar sintético (abertura, ilha, final)
t=np.arange(N)/SR
def env(a,b,fd=1.5):return np.clip((t-a)/fd,0,1)*np.clip((b-t)/fd,0,1)
e=env(-2,9)+env(15*BAR,24*BAR)*1.1+env(37*BAR,NB*BAR+1)
for ch in(0,1):
    n=filt(filt(rng.standard_normal(N),'lowpass',1800),'highpass',150)
    bus['fx'][ch]+=n*(.35+.65*(.5+.5*np.sin(2*np.pi*t/6.1+ch*.7))**2)*e*.16
sc=np.ones(N)
for b in range(NB):
    if 3<=b<19 or 24<=b<NB-1:
        for q in range(4):
            i=int((b*4+q)*B*SR);n=int(.32*SR);sc[i:i+n]=np.minimum(sc[i:i+n],.35+.65*np.linspace(0,1,n)**.7)
L=int(1.8*SR);tr=np.arange(L)/SR;ir=[filt(rng.standard_normal(L)*np.exp(-3.6*tr),'highpass',300) for _ in(0,1)]
ir=[x/np.sqrt((x**2).sum()) for x in ir]
mix=np.zeros((2,N))
for c in(0,1):
    s=bus['pad'][c]+bus['plk'][c]
    dl=np.zeros(N);k=int(.75*B*SR);dl[k:]=bus['plk'][1-c][:-k]*.25
    wet=fftconvolve(s+dl,ir[c])[:N]*.28
    mix[c]=(s+dl+wet)*(.3+.7*sc)+bus['bass'][c]*sc+bus['dr'][c]+bus['fx'][c]
mix=np.tanh(mix/np.percentile(np.abs(mix),99.7)*.95)
fo=int(2.2*SR);mix[:,-fo:]*=np.linspace(1,0,fo)**1.3
w=wave.open('w/m.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix.T*.9*32767).astype('<i2').tobytes())
