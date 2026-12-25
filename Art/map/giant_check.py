"""does anything of the giant stand in the room people need? floor+0.4 .. floor+4.5 m, cover 0, edge 0. Counts only what is more than 15 cm inside (the wall rule lets skin stand up to 15 cm proud)"""
import sys; from giant_lib import *; IN=distance_transform_edt(OPENF&(COVER==0))*C
SPOT=dict(SM_G_Heart=(68.4,33.6,9.4),SM_StatueA=(-63,18,None),SM_StatueB=(68,18,None))
for f in sorted(os.listdir(W)):
    if not f.startswith(("SM_G_","SM_Statue")) or "Skin" in f: continue
    d=np.load(W+"\\"+f); P=d['P'].astype(float); n=f[:-4]; at=SPOT.get(n)
    if at: P=P+[at[0],at[1],at[2] if at[2] is not None else float(FLOOR[int((at[1]+R)/C),int((at[0]+R)/C)])]
    i=((P[:,1]+R)/C).astype(int).clip(0,895); j=((P[:,0]+R)/C).astype(int).clip(0,895); fl=FLOOR[i,j]; ok=OPENF[i,j]&(COVER[i,j]==0); h=P[:,2]-fl; lim=np.where(np.array(NAMES)[ZONE[i,j].clip(0)]=="Jaw",4.5,4.5); bad=ok&(h>.4)&(h<lim)&(IN[i,j]>.4)
    print(f"{n:18s} verts {len(P):7d} inside {ok.sum():6d} bad {bad.sum():6d}",end=" ")
    if bad.any():
        q=P[bad]; key=np.round(q[:,:2]/3)*3; u,c=np.unique(key,axis=0,return_counts=True); o=c.argsort()[::-1][:5]; print([(tuple(u[k].astype(int)),int(c[k]),"h",h[bad][(key==u[k]).all(1)].min().round(1),h[bad][(key==u[k]).all(1)].max().round(1),"deep",IN[i,j][bad][(key==u[k]).all(1)].max().round(1)) for k in o],end="")
    print()
