import numpy as np, wave, sys
SR=44100; out=sys.argv[1]; STEP=float(sys.argv[2]); LEAD=float(sys.argv[3]); DUR=float(sys.argv[4]); n=int(SR*DUR)  # usage: make_audio.py <dir> STEP LEAD TOTAL
def tt(d): return np.arange(int(SR*d))/SR
def add(buf,at,x):
    i=int(at*SR); x=x[:max(0,n-i)]; buf[i:i+len(x)]+=x
rng=np.random.RandomState(3)
def whoosh():
    x=tt(0.22); nz=rng.randn(len(x)); k=12; y=nz-np.convolve(nz,np.ones(k)/k,'same')
    return y*np.sin(np.pi*x/0.22)**2*0.22
def pop(f):
    x=tt(0.25); return np.sin(2*np.pi*(f+300*np.exp(-x*40))*x)*np.exp(-x*14)*0.6
def tick():
    x=tt(0.04); return np.sin(2*np.pi*2200*x)*np.exp(-x*90)*0.12
sfx=np.zeros(n)
for k in range(10):
    t=LEAD+k*STEP
    add(sfx,t-0.04,whoosh()); add(sfx,t,pop(300+k*38))
    for j in range(10): add(sfx,t+0.05+j*0.07,tick())
for i,f in enumerate([523.25,659.25,783.99,1046.5]):
    x=tt(1.4); add(sfx,LEAD+9*STEP+0.2+i*0.08,(np.sin(2*np.pi*f*x))*np.exp(-x*3)*0.25)
def save(name,a,peak):
    a=a/max(1e-9,np.abs(a).max())*peak
    w=wave.open(name,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((a*32767).astype('<i2').tobytes()); w.close()
save(out+'/sfx.wav',sfx,0.9)
mus=np.zeros(n); beat=60/112; bar=4*beat
ch=[[220,261.63,329.63],[174.61,220,261.63],[261.63,329.63,392],[196,246.94,293.66]]; bs=[110,87.31,130.81,98]
for b in range(int(DUR/bar)+1):
    c=ch[b%4]; at=b*bar; x=tt(bar*1.05); env=np.minimum(1,x/0.2)*np.exp(-x*0.5)
    for f in c: add(mus,at,np.sin(2*np.pi*f*x)*env*0.1)
    add(mus,at,np.sin(2*np.pi*bs[b%4]*x)*np.minimum(1,x/0.04)*np.exp(-x*1.4)*0.35)
    for j in range(8):
        y=tt(0.3); add(mus,at+j*beat/2,np.sin(2*np.pi*c[[0,1,2,1,0,2,1,2][j]]*2*y)*np.exp(-y*10)*0.09)
    for j in range(4):
        y=tt(0.12); add(mus,at+j*beat,np.sin(2*np.pi*60*np.exp(-y*20)*y)*np.exp(-y*25)*0.5)
fade=np.minimum(1,np.minimum(np.arange(n)/(SR*0.4),(n-np.arange(n))/(SR*1.0)))
save(out+'/music.wav',mus*fade,0.5)
