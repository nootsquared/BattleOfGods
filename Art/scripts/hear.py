import soundfile as sf,numpy as np
from scipy.signal import stft
from PIL import Image
x,sr=sf.read(r"C:\BattleOfGods\Saved\Rec\arena_mix.wav",always_2d=True); print(sr,x.shape,"peak",abs(x).max().round(2),"clipped",int((abs(x)>.995).sum()))
print("dB per s L",[int(20*np.log10(np.sqrt((x[i*sr:(i+1)*sr]**2).mean())+1e-6)) for i in range(len(x)//sr)])
a,b=x[2*sr:,0],x[2*sr:,1%x.shape[1]]; print("L/R correlation",round(float(np.corrcoef(a,b)[0,1]),2))
f,t,Z=stft(x.mean(1),sr,nperseg=4096); P=20*np.log10(abs(Z)+1e-7)
for lo,hi in((40,150),(150,500),(500,1500),(1500,4000),(4000,9000),(9000,16000)): k=(f>=lo)&(f<hi); print(lo,hi,round(float(10*np.log10((abs(Z[k])**2).sum(0).mean()+1e-12)),1))
r=np.geomspace(50,15000,420); im=np.stack([P[np.argmin(abs(f-q))] for q in r[::-1]]); im=np.clip((im+95)/65,0,1); Image.fromarray((im*255).astype('uint8')).resize((1400,420)).save(r"C:\BattleOfGods\Art\previews\_spec.png")
