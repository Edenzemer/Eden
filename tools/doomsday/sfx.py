import numpy as np,wave
sr=48000; dur=91.5; rng=np.random.default_rng(5)
def whoosh():
    n=int(.45*sr); x=rng.standard_normal(n); X=np.fft.rfft(x); f=np.fft.rfftfreq(n,1/sr)
    X*=np.exp(-((f-900)/900)**2)+.4*np.exp(-((f-2600)/1500)**2); x=np.fft.irfft(X,n)
    e=np.sin(np.pi*np.arange(n)/n)**3; x*=e; return x/np.abs(x).max()
def metal(f0=180):
    n=int(1.2*sr); t=np.arange(n)/sr; y=0
    for m,a,d in [(1,1,.5),(2.76,.5,.3),(5.4,.25,.18),(8.9,.12,.1)]: y=y+a*np.sin(2*np.pi*f0*m*t)*np.exp(-t/d)
    y*=np.minimum(t/.003,1); return y/np.abs(y).max()
def beep():
    n=int(.18*sr); t=np.arange(n)/sr; y=np.sin(2*np.pi*1320*t)*np.exp(-t/.05)+.5*np.sin(2*np.pi*1980*t)*np.exp(-t/.04); return y/np.abs(y).max()
mix=np.zeros(int(dur*sr))
def add(s,t,g):
    i=int(t*sr); mix[i:i+len(s)]+=g*s[:len(mix)-i]
W=whoosh(); Mt=metal(); B=beep()
for t in [10.00,20.62,22.02,25.02,34.06,36.48,61.05]:
    add(W,t-.12,.10); add(Mt,t+.08,.07)
for t in [10.45,61.5]: add(B,t,.05); add(B,t+.09,.04)
pcm=(np.clip(np.stack([mix,mix],1),-1,1)*32767).astype('<i2')
w=wave.open('work/sfx.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes()); w.close()
print('peak',np.abs(mix).max())
