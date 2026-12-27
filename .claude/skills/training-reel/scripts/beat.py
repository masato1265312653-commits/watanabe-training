import numpy as np,wave
sr=48000;T=38;n=sr*T;rng=np.random.default_rng(7)
bus={k:np.zeros((n,2)) for k in('drum','bass','mel','fx')}
def add(b,t,x,g=1,pan=0):
    i=int(round(t*sr));x=x[:max(0,n-i)]
    bus[b][i:i+len(x),0]+=x*g*np.cos((pan+1)*np.pi/4)*1.414;bus[b][i:i+len(x),1]+=x*g*np.sin((pan+1)*np.pi/4)*1.414
def tt(d):return np.arange(int(d*sr))/sr
def filt(x,lo=0,hi=1e9):
    F=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/sr);F*=1/(1+(lo/np.maximum(f,1))**4)/(1+(f/hi)**4);return np.fft.irfft(F,len(x))
def nz(d,lo,hi=1e9):x=filt(rng.standard_normal(int(d*sr)),lo,hi);return x/np.abs(x).max()
def midi(m):return 440*2**((m-69)/12)
a=tt(.3);kick=np.tanh(3*np.sin(2*np.pi*(50*a+170/35*(1-np.exp(-35*a))))*np.exp(-11*a));kick[:240]+=nz(.005,2000)*.4
a=tt(.28);snare=np.tanh(2.5*(nz(.28,1200)*np.exp(-17*a)+.7*np.sin(2*np.pi*(185*a+3*(1-np.exp(-40*a))))*np.exp(-24*a)))
clap=sum(np.pad(nz(.18,1000,9000)*np.exp(-26*tt(.18)),(int(o*sr),int((.03-o)*sr)))[:int(.2*sr)] for o in(0,.011,.022))
hat=nz(.045,8000)*np.exp(-95*tt(.045));oh=nz(.28,7000)*np.exp(-13*tt(.28))
def b808(m,d,to=None):
    a=tt(d);f=np.full(len(a),midi(m))
    if to: s=int(.55*len(a));f[s:]=np.geomspace(midi(m),midi(to),len(a)-s)
    f=f+60*np.exp(-45*a);x=np.sin(2*np.pi*np.cumsum(f)/sr);x=np.tanh(4.5*x)*.75+.25*x
    return filt(x,25,2600)*np.exp(-.9*a)*np.minimum(1,(d-a)*50)*np.minimum(1,a*400)
def bell(m,d=1.2):
    a=tt(d);f=midi(m);return (np.sin(2*np.pi*f*a+2.2*np.exp(-5*a)*np.sin(2*np.pi*f*3.5*a))+.35*np.sin(2*np.pi*f*2.01*a))*np.exp(-4*a)
def brass(ms,d):
    a=tt(d);x=sum((2*((midi(m)*k*a)%1)-1) for m in ms for k in(.996,1,1.005));x=filt(x,90,2400);return x/np.abs(x).max()*np.minimum(1,a*70)*np.exp(-2.5*a)
a=tt(1.6);imp=np.tanh(2*np.sin(2*np.pi*(34*a+60/9*(1-np.exp(-9*a)))))*np.exp(-2.6*a)+.35*nz(1.6,300,7000)*np.exp(-5*a)
crash=nz(1.8,4500)*np.exp(-2.8*tt(1.8))
def riser(d):a=tt(d);return nz(d,1500)*(a/d)**3
R=[35,35,31,30]            # B B G F#
M=[71,74,78,77,71,74,79,78]
MT=[0,.25,.75,1,1.25,1.5,1.75,1.875]
def melody(t,g,bar,hi=0):
    for i,(o,m) in enumerate(zip(MT,M)):
        m=m+hi-(1 if bar%4==3 and i>5 else 0);add('mel',t+o,bell(m),g,(-.4,.4)[i%2]);add('mel',t+o+.375,bell(m,.7),g*.28,(.6,-.6)[i%2])
# intro 0-4
for b in(0,1): melody(b*2,.16+.03*b,b)
add('fx',0,imp,.45);add('fx',1.75,riser(2.05),.32)
for k in np.r_[np.arange(2,3,.25),np.arange(3,3.5,.125),np.arange(3.5,3.8,.0625)]: add('drum',k,snare,.10+.17*(k-2)/2)
# main 4-34, 2s bars
def bar(t,b,half=False,hard=False):
    r=R[b%4];L=1 if half else 2
    ks=[(0,1),(.75,.8),(1.25,.95)]+([(1.625,.8),(.375,.7)] if hard else [])
    for o,g in ks:
        if o<L: add('drum',t+o,kick,.85*g)
    for o,d,to in((0,.72,None),(.75,.48,r+12 if b%2 else None),(1.25,.72,r-2 if b%4==3 else None)):
        if o<L: add('bass',t+o,b808(r,d,to),.62)
    for o in(.5,1.5):
        if o<L: add('drum',t+o,snare,.5);add('drum',t+o,clap,.42)
    hs=list(np.arange(0,L,.125))
    if b%2: hs+=[1.0625,1.1875]+[1.75+i/24 for i in range(1,6)] if L==2 else []
    else: hs+=[.6875,.8125]
    for i,o in enumerate(hs): add('drum',t+o,hat,.13+.08*(i%4==0),.25*np.sin(i))
    if L==2: add('drum',t+1.375,oh,.13,-.3)
    melody(t,.13 if not hard else .11,b)
    if hard or b%4 in(0,3):
        for o,d in((0,.4),(.75,.25),(1.25,.5)): 
            if o<L: add('mel',t+o,brass([r+24,r+31,r+36],d),.24 if hard else .16)
for b in range(15):
    t=4+2*b
    if b==10:   # breakdown 24-26
        melody(t,.2,b,0);add('bass',t,b808(35,1.8,30),.5);add('fx',t+.3,riser(1.65),.3)
        for k in np.r_[np.arange(1,1.5,.125),np.arange(1.5,1.85,.0625)]: add('drum',t+k,snare,.12+.12*(k-1))
        continue
    bar(t,b,hard=b>=11 or b in(4,5,6))
for c in(4,8,11,15,18,21,24,28,31,34): add('fx',c,imp,.42);add('fx',c,crash,.17)
for c in(26,): add('fx',c,imp,.5);add('fx',c,crash,.2)
add('mel',34,brass([35,47,54,59],2.4),.32);add('bass',34,b808(35,3),.6);add('drum',34,kick,.9)
for i,m in enumerate((71,74,78,83)): add('mel',34.5+i*.5,bell(m,2),.14,(-.4,.4)[i%2])
# sidechain
env=np.ones(n)
kon=[4+2*b+o for b in range(15) if b!=10 for o in(0,.75,1.25)]
for k in kon:
    i=int(k*sr);d=int(.16*sr);env[i:i+d]=np.minimum(env[i:i+d],.45+.55*np.linspace(0,1,d))
def hp(x,lo,hi=1e9): return np.stack([filt(x[:,c],lo,hi) for c in(0,1)],1)
grit=np.tanh(5*hp(bus['bass'],140,3000))
drum=bus['drum']+1.1*hp(bus['drum'],1500)
mix=.72*drum+(.40*bus['bass']+.30*grit)*(.55+.45*env[:,None])+2.0*bus['mel']*(.6+.4*env[:,None])+.8*bus['fx']+.5*hp(bus['fx'],1500)
for s,e in((3.82,4),(25.88,26)): mix[int(s*sr):int(e*sr)-60]*=.02
mix[-int(1.6*sr):]*=np.linspace(1,0,int(1.6*sr))[:,None]**1.5
mix=np.tanh(mix*1.15);mix*=.80/np.abs(mix).max()
w=wave.open('trap120.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((mix*32767).astype('<i2').tobytes());w.close()
m=np.abs(mix).mean(1);r=lambda a,b:20*np.log10(np.sqrt((mix[int(a*sr):int(b*sr)]**2).mean())+1e-9)
print('rms dB',{f'{a}-{b}':round(r(a,b),1) for a,b in((0,2),(2,3.8),(3.85,3.99),(4,8),(12,18),(24,26),(26,34),(34,36),(37.5,38))})
F=np.abs(np.fft.rfft(mix[4*sr:34*sr].mean(1)))**2;f=np.fft.rfftfreq(30*sr,1/sr)
for a,b in((20,120),(120,500),(500,2000),(2000,6000),(6000,16000)): print(a,b,round(10*np.log10(F[(f>=a)&(f<b)].sum()/F.sum()),1))
i=np.argmax(m[int(3.85*sr):]>.15)+int(3.85*sr);print('drop onset',i/sr)
