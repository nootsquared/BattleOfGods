import numpy as np
def save(name,V,F,mat,uv=None,col=None,smooth=True):
    F=np.asarray(F,int); u,inv=np.unique(F,return_inverse=True); F=inv.reshape(F.shape); V=np.asarray(V,'f4')[u]; np.savez(f"npz/{name}.npz",V=V,F=F.astype('i4'),mat=mat,smooth=smooth,uv=np.zeros((0,2),'f4') if uv is None else np.asarray(uv,'f4')[u],col=np.zeros((0,4),'f4') if col is None else np.asarray(col,'f4')[u]); print(name,len(V),"points",len(F),"faces")
