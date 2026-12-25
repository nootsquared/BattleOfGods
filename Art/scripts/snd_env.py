import soundfile as sf,numpy as np,glob,os,sys
for f in sorted(glob.glob("C:/BattleOfGods/Art/sound_src/wrath/*.mp3")):
    x,r=sf.read(f); x=x.mean(1) if x.ndim>1 else x; n=48; e=[np.sqrt((x[int(i*len(x)/n):int((i+1)*len(x)/n)]**2).mean()) for i in range(n)]; m=max(e); s=abs(np.fft.rfft(x)); fr=np.fft.rfftfreq(len(x),1/r); c=(s**2*fr).sum()/(s**2).sum(); print(f"{os.path.basename(f)[:-4]:>7} {len(x)/r:5.1f}s pk {abs(x).max():.2f} cen {c:5.0f} "+"".join("0123456789"[int(9*v/m)] for v in e))
