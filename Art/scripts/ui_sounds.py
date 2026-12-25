"""Small struck-metal sounds for the menus, built from decaying partials. -> Art/ui/S_UI_*.wav"""
import numpy as np,wave
R=48000; r=np.random.default_rng(3)
def bell(f,L,part=((1,1,1),(2.76,.55,.6),(5.4,.32,.35),(8.93,.18,.22)),d=.25): t=np.arange(int(L*R))/R; return sum(a*np.exp(-t/(d*k))*np.sin(2*np.pi*f*m*t+r.random()*6) for m,a,k in part)
def tick(L,lo,hi,d): n=r.normal(0,1,int(L*R)); F=np.fft.rfft(n); f=np.fft.rfftfreq(len(n),1/R); F*=np.exp(-((np.log(f+1)-np.log((lo*hi)**.5))/.6)**2); n=np.fft.irfft(F,len(n)); return n/np.abs(n).max()*np.exp(-np.arange(len(n))/R/d)
def put(L,*p): o=np.zeros(int(L*R)); [o.__setitem__(slice(int(a*R),int(a*R)+len(x[:len(o)-int(a*R)])),o[int(a*R):int(a*R)+len(x[:len(o)-int(a*R)])]+x[:len(o)-int(a*R)]*g) for a,g,x in p]; return o
def save(n,x,pk): x=x/np.abs(x).max()*pk; e=int(.004*R); x[-e:]*=np.linspace(1,0,e); x[:48]*=np.linspace(0,1,48); w=wave.open(f"C:/BattleOfGods/Art/ui/S_UI_{n}.wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
save("Hover",put(.12,(0,.7,tick(.05,1500,4200,.006)),(0,.35,bell(1480,.12,d=.03))),.30)
save("Press",put(.45,(0,1,tick(.08,300,1400,.014)),(0,.8,bell(392,.45,d=.10)),(.012,.35,bell(784,.4,d=.09))),.6)
save("Open",put(.8,(0,.8,tick(.35,160,700,.09)),(.03,.5,bell(196,.75,d=.2)),(.09,.32,bell(294,.7,d=.2))),.6)
save("Close",put(.45,(0,.7,tick(.2,140,600,.05)),(0,.45,bell(220,.45,d=.10))),.45)
save("No",put(.22,(0,1,tick(.12,120,420,.03)),(0,.5,bell(147,.22,d=.05))),.5)
save("Ready",put(.7,(0,.5,bell(880,.7,d=.16)),(.05,.6,bell(1318.5,.65,d=.18))),.4)
save("Warn",put(.6,(0,.8,tick(.05,900,3000,.01)),(0,.9,bell(660,.6,d=.12)),(.09,.9,bell(660,.5,d=.12))),.7)
t=np.arange(int(2.2*R))/R; env=np.minimum(t/.12,1)*np.exp(-np.maximum(t-.5,0)/.55); horn=sum(np.sin(2*np.pi*f*k*t+.3*np.sin(2*np.pi*5*t)*k*.06)*env**(1+k*.22)/k**1.15*g for f,g in((146.8,1),(220,.7),(293.7,.45)) for k in range(1,9)); save("Horn",put(2.2,(0,1,horn/np.abs(horn).max()),(0,.35,tick(1.2,60,240,.3))),.7)
