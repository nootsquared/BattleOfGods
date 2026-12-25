"""What each recording is like: length, where its loudest moment is, how fast it dies, and how its weight is spread. A stand-in for listening."""
import numpy as np,soundfile as sf,glob,os,scipy.signal as S
from concurrent.futures import ThreadPoolExecutor
def one(f):
    x,r=sf.read(f); x=x.mean(1) if x.ndim>1 else x; e=np.sqrt(np.convolve(x*x,np.ones(r//100)/(r//100),"same"))+1e-9; e/=e.max(); p=e.argmax(); f0,P=S.welch(x,r,nperseg=8192); b=lambda a,c:int(100*P[(f0>=a)&(f0<c)].sum()/P.sum()); n=20; o=np.nonzero(e[p:]<.1)[0]
    return f"{os.path.basename(f)[:-4]:>7} {len(x)/r:5.1f}s pk {p/r:5.2f} -20dB {o[0]/r if len(o) else 9:4.2f} "+"".join("0123456789"[int(9*e[int(i*len(e)/n):int((i+1)*len(e)/n)].max())] for i in range(n))+f" <90:{b(0,90)} <300:{b(90,300)} <1k:{b(300,1000)} <4k:{b(1000,4000)} air:{b(4000,2e4)}"
print("\n".join(ThreadPoolExecutor(8).map(one,sorted(glob.glob("C:/BattleOfGods/Art/sound_src/war/*.mp3")))))
