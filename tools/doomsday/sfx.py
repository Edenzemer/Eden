import numpy as np,wave
sr=48000; dur=91.0; rng=np.random.default_rng(5)
def whoosh(n=.5):
    n=int(n*sr); x=rng.standard_normal(n); X=np.fft.rfft(x); f=np.fft.rfftfreq(n,1/sr)
    X*=np.exp(-((f-700)/700)**2)+.5*np.exp(-((f-2400)/1400)**2); x=np.fft.irfft(X,n)
    t=np.arange(n)/n; e=(t**2.2)*np.exp(-((t-.8)/.18)**2)+0.0; e=np.where(t<.8,t/.8,np.exp(-(t-.8)/.06))**2; return x*e/np.abs(x*e).max()
def impact():
    n=int(1.4*sr); t=np.arange(n)/sr
    sub=np.sin(2*np.pi*(55+40*np.exp(-t/.05))*t)*np.exp(-t/.25)            # low boom
    y=0
    for m,a,d in [(1,1,.45),(2.76,.55,.28),(5.4,.3,.16),(8.9,.15,.09)]: y=y+a*np.sin(2*np.pi*190*m*t)*np.exp(-t/d)  # metal ring
    click=rng.standard_normal(n)*np.exp(-t/.006)
    s=.9*sub+.45*y/np.abs(y).max()+.25*click; s*=np.minimum(t/.002,1); return s/np.abs(s).max()
def zap():
    n=int(.35*sr); t=np.arange(n)/sr; x=rng.standard_normal(n)
    buzz=np.sign(np.sin(2*np.pi*(120+60*np.sin(2*np.pi*9*t))*t))*(rng.random(n)>.55)
    X=np.fft.rfft(x*.6+buzz*.4); f=np.fft.rfftfreq(n,1/sr); X*=(f>1500)*np.exp(-((f-4500)/2500)**2); y=np.fft.irfft(X,n)
    y*=np.exp(-t/.12)*(0.6+0.4*(rng.random(n)>.3)); return y/np.abs(y).max()
mix=np.zeros(int(dur*sr))
def add(s,t,g):
    i=int(t*sr); mix[i:i+len(s)]+=g*s[:len(mix)-i]
Wh,Im,Z=whoosh(),impact(),zap()
for t in [10.00,20.62,22.02,25.02,34.06,36.48,61.05]:
    add(Wh,t-.40,.22); add(Im,t,.30); add(Z,t+.04,.12)
pcm=(np.clip(np.stack([mix,mix],1),-1,1)*32767).astype('<i2')
w=wave.open('work/sfx.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes()); w.close()
print('peak',np.abs(mix).max())
