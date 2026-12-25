"""giant_finish.py part... : last weathering, shade masks, final arrays (blend/giant/SM_G_*.npz)"""
import sys; from giant_lib import *; from giant_see import get
NAME=dict(hand="SM_G_Hand",arm="SM_G_Arm",head="SM_G_Head",trunk="SM_G_Trunk",ribs="SM_G_Ribs",spine="SM_G_Spine",skinPalm="SM_G_SkinPalm",skinJaw="SM_G_SkinJaw"); BONE=("ribs","spine")
ALL=[n for n in NAME if os.path.exists(W+rf"\_{n}.npz")]
def go(n,sc):
    P,Q=get(n)
    if not n.startswith("skin"):
        N=normals(P,Q); a=pnoise(P,1.5,21,3); b=pnoise(P,.6,22,2); reg=sst(-.1,.35,pnoise(P,7.,23,2)); ck=np.abs(pnoise(P,5.5,24,3)); fine=.35 if n=="head" else 1.
        d=-.10*fine*np.maximum(a-.45,0)*reg-.018*b*fine; crack=np.exp(-(ck/.018)**2)*reg; d-=.13*crack*(1 if n!="head" else .6); P=P+N*d[:,None]
    else: crack=np.zeros(len(P))
    c=masks(P,Q,sc,5.,28); c[:,3]=np.maximum(c[:,3],crack*.9); c[:,2]=0
    if n=="trunk": x,y,z=P.T; c[:,2]=sst(4.6,8.5,z)*sst(44,52,x)*sst(92,84,x)
    if n=="ribs": x,y,z=P.T; c[:,2]=sst(3.4,9.5,z)
    save(NAME[n],P,Q,c,"GBone" if n in BONE else "GTongue" if n=="skinJaw" else "GSkin")
if __name__=="__main__":
    L=sys.argv[1:] or ALL; sc=scene(*[get(n) for n in ALL],floor_mesh()); [go(n,sc) for n in L]
