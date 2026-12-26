"""Listens to every orchestra note once: which pitch it really is, where it starts and how long it lasts. -> dl/orch/index.json"""
import numpy as np,soundfile as sf,glob,os,re,json
from concurrent.futures import ProcessPoolExecutor
D="C:/BattleOfGods/Art/map/dl/orch/"; N={k:i for i,k in enumerate(("C","Cs","D","Ds","E","F","Fs","G","Gs","A","As","B"))}
def one(f):
    x,r=sf.read(f,always_2d=True); m=x.mean(1); b=os.path.basename(f); a=abs(m); w=int(.01*r); e=np.sqrt(np.convolve(m*m,np.ones(w)/w,"same")); p=e.max(); on=int((e>p*.06).argmax()); end=len(e)-int((e[::-1]>p*.04).argmax()); k=re.search(r"_([A-G]s?)(\d)_",b); o={"f":b,"r":r,"ch":x.shape[1],"on":on/r,"end":end/r,"pk":float(a.max()),"top":float(e.argmax()/r)}
    if k:
        n0=12*(int(k[2])+1)+N[k[1]]; s=m[on+int(.12*r):on+int(.12*r)+int(.5*r)]
        if len(s)<.2*r: s=m[on:on+int(.4*r)]
        n=1<<19; S=abs(np.fft.rfft(s*np.hanning(len(s)),n)); best=[]
        for oc in(0,12,24):
            for c in np.arange(-.7,.71,.05):
                f0=440*2**((n0+oc+c-69)/12); h=[S[int(f0*j*n/r)-1:int(f0*j*n/r)+2].max() if f0*j<r/2-100 else 0 for j in range(1,9)]; hm=[S[int(f0*(j+.5)*n/r)] for j in range(0,8) if f0*(j+.5)<r/2-100]; best.append((sum(np.sqrt(h))-sum(np.sqrt(hm)),n0+oc+c))
        o["n0"]=n0; o["n"]=round(max(best)[1],2)
    return o
if __name__=="__main__":
    with ProcessPoolExecutor(8) as P: I=list(P.map(one,sorted(glob.glob(D+"*.wav"))))
    json.dump(I,open(D+"index.json","w")); 
    for i in I: print(i["f"].split("~",1)[-1][-52:],i["ch"],round(i["on"],2),round(i["end"],1),i.get("n0"),i.get("n"),round(i["pk"],2))
