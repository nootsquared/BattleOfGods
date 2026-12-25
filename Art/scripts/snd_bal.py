import numpy as np,soundfile as sf,sys,scipy.signal as S,glob
def bands(m,R):
    q=lambda x,w: 20*np.log10(np.sqrt(np.convolve(x*x,np.ones(w)/w,"same")).max()+1e-9); o=[]
    for lo,hi in((25,120),(120,500),(500,2000),(2000,7000)): o.append(q(S.sosfiltfilt(S.butter(3,[lo,hi],"bp",fs=R,output="sos"),m),int(.06*R)))
    return np.array(o)
if __name__=="__main__":
    for a in sys.argv[1:]:
        for f in sorted(glob.glob(a)): m,R=sf.read(f); b=bands(m,R); print(f[-22:],b.round(1),"rel to 120-500",(b-b[1]).round(1))
