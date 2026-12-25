import numpy as np,glob,os,csv,sys
def load(f):
    L=open(f).read().split('MOTION'); par,off,names,ch,st=[],[],[],[],[]; end=False
    for l in L[0].splitlines():
        w=l.split()
        if not w: continue
        if w[0] in('ROOT','JOINT'): par.append(st[-1] if st else -1); names.append(w[1]); off.append(None); ch.append([]); cur=len(names)-1
        elif w[0]=='End': end=True
        elif w[0]=='{': st.append(-9 if end else cur)
        elif w[0]=='}':
            if st.pop()==-9: end=False
        elif w[0]=='OFFSET' and not end: off[cur]=[float(x) for x in w[1:4]]
        elif w[0]=='CHANNELS': ch[cur]=w[2:]
    M=L[1].strip().splitlines(); D=np.array([np.fromstring(r,sep=' ') for r in M[2:]]) if 0 else np.loadtxt(M[2:]); n=len(D); G=np.zeros((n,len(names),3,3)); P=np.zeros((n,len(names),3)); c=0; ft=float(M[1].split()[-1])
    def rot(ax,a):
        a=np.radians(a); k,s=np.cos(a),np.sin(a); R=np.zeros((n,3,3)); i,j,l=dict(X=(0,1,2),Y=(1,2,0),Z=(2,0,1))[ax]; R[:,i,i]=1; R[:,j,j]=k; R[:,l,l]=k; R[:,j,l]=-s; R[:,l,j]=s; return R
    for j in range(len(names)):
        R=np.tile(np.eye(3),(n,1,1)); t=np.tile(np.array(off[j]),(n,1))
        for q in ch[j]:
            v=D[:,c]; c+=1
            if q.endswith('position'): t[:,'XYZ'.index(q[0])]=v
            else: R=R@rot(q[0],v)
        if par[j]<0: G[:,j]=R; P[:,j]=t
        else: G[:,j]=G[:,par[j]]@R; P[:,j]=P[:,par[j]]+np.einsum('nij,nj->ni',G[:,par[j]],t)
    return names,par,np.array(off),G,P,ft
if __name__=="__main__":
    for f in sorted(glob.glob(r"C:\BattleOfGods\Art\mocap100\*_FR.bvh")):
        N,par,off,G,P,ft=load(f); i={n:k for k,n in enumerate(N)}
        if 'Angry' in f: print(N); print(np.round(P[0],0).tolist()[:4], ft)
        h=P[:,0]; v=np.linalg.norm(np.gradient(h[:,[0,2]],axis=0),axis=1)/ft; v=np.convolve(v,np.ones(31)/31,'same'); s=v>np.percentile(v,60); leg=np.linalg.norm(P[0,i['LeftHip']]-P[0,i['LeftAnkle']]) if 'LeftAnkle' in i else 0
        z=h[s,1]; a=[n for n in N if 'Ankle' in n or 'Foot' in n]; F=np.abs(np.fft.rfft(P[:,i[a[0]],1]-P[:,i[a[0]],1].mean())); fr=np.fft.rfftfreq(len(P),ft); m=(fr>.6)&(fr<2.5); print(os.path.basename(f),len(P),"speed p50 %.0f p80 %.0f max %.0f  hipz sd %.1f  stride/s %.2f"%(np.median(v),np.percentile(v,80),v.max(),z.std(),fr[m][F[m].argmax()]),a[:2])
