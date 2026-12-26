"""python sound_make.py [names or parts of names ...]   makes Barrow's sounds -> Art/map/snd/*.wav and prints what each is like (loudness, peak, seam, shape, weight)."""
import sys,importlib,traceback; from sound_lib import *; from concurrent.futures import ProcessPoolExecutor
MODS=[m for m in("sound_steps","sound_things","sound_giant","sound_beds","sound_under") if os.path.exists(SRC+f"map/{m}.py")]
def jobs(): return [(m,n,k,Z[n][0]) for m in MODS for Z in [importlib.import_module(m).Z] for n in Z for k in range(Z[n][0])]
def look(f):
    x,_=sf.read(f,always_2d=True); y=x.mean(1); e=env(y,.02)+1e-9; f0,P=S.welch(y,R,nperseg=8192); P[f0<20]=0; b=lambda a,c:int(round(100*P[(f0>=a)&(f0<c)].sum()/P.sum())); E=e/e.max(); n=30; c=(f0*P).sum()/P.sum()
    h=lufs(x),20*np.log10(abs(x).max()); o=np.nonzero(E>.25)[0][0]/R; return f"{len(y)/R:5.1f}s {'st' if x.shape[1]>1 else 'mo'} M{h[0]:6.1f} pk{h[1]:6.1f} hit@{E.argmax()/R:5.2f} start{o:5.2f} cen{c:5.0f} "+"".join("0123456789"[int(9*E[int(i*len(E)/n):int((i+1)*len(E)/n)].max())] for i in range(n))+f" <90:{b(0,90)} <300:{b(90,300)} <1k:{b(300,1000)} <4k:{b(1000,4000)} air:{b(4000,24000)}"
def one(j):
    m,n,k,t=j
    try:
        z=importlib.import_module(m).Z[n]; name=n+(str(k+1) if t>1 else ""); x=z[2](k,np.random.default_rng(sum(map(ord,n))*31+k)); lp=len(z)>3 and z[3]; x=save(name,x,z[1],lp); s=""
        if lp:
            q=x if x.ndim==1 else x.mean(1); w=int(.1*R); d=abs(np.diff(q)); lv=[np.sqrt((q[i:i+w]**2).mean()) for i in range(0,len(q)-w,w)]; r=np.sqrt((np.r_[q[-w//2:],q[:w//2]]**2).mean()); s=f" seam: jump {abs(q[0]-q[-1])/(np.percentile(d,99.9)+1e-9):.2f} of a normal one, level there {20*np.log10(r/np.median(lv)):+.1f} dB (usual spread {20*np.log10(np.percentile(lv,90)/np.percentile(lv,10)):.1f}), whole {lufs(x,True):.1f}"
        return f"{name:12} "+look(OUT+name+".wav")+s
    except BaseException: return n+" FAILED "+traceback.format_exc(limit=-2)[-260:]
if __name__=="__main__":
    a=sys.argv[1:]; J=[j for j in jobs() if not a or any(j[1]==q or (q.endswith("*") and j[1].startswith(q[:-1])) or q==j[0] for q in a)]
    with ProcessPoolExecutor(min(5,max(1,len(J)))) as e:
        for r in e.map(one,J): print(r,flush=True)
