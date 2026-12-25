import numpy as np,glob,os,re
src=open("bvh.py").read().replace(r"Art\mocap\{name}",r"Art\mocap_run\{name}"); exec(src)
for f in sorted(glob.glob(r"C:\BattleOfGods\Art\mocap_run\*.bvh")):
    k=os.path.basename(f)[:-4]; ft=float(re.search(r"Frame Time:\s*([\d.]+)",open(f).read()).group(1))
    N,par,off,G,P=load(k,1); i={n:j for j,n in enumerate(N)}; h=P[:,0]; w=max(3,int(.2/ft)); v=np.linalg.norm(h[w:,:2]-h[:-w,:2],axis=1)/(w*ft); a=P[:,i['LeftFoot'],2]; leg=np.linalg.norm(P[1,i['LeftUpLeg']]-P[1,i['LeftLeg']])+np.linalg.norm(P[1,i['LeftLeg']]-P[1,i['LeftFoot']])
    F=np.abs(np.fft.rfft((a-a.mean())*np.hanning(len(a)),4096)); fr=np.fft.rfftfreq(4096,ft); m=(fr>.6)&(fr<2.6); print(k,len(P),"ft %.4f dur %.1f leg %.2f speed p10 %.1f p50 %.1f max %.1f  stride/s %.2f hip bounce sd %.3f"%(ft,len(P)*ft,leg,np.percentile(v,10),np.median(v),v.max(),fr[m][F[m].argmax()],h[:,2].std()))
